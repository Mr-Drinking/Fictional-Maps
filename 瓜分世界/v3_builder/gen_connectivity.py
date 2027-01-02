"""No isolated states (孤立地区): every part of a country can reach its market capital. Run by gen_post.

Engine rule (game concepts "isolated state", "port connection"): a state is isolated unless it touches
its market capital over land, or touches over land a port with a port connection to it (a port at both
ends). "Over land" = shared province borders or a strait in adjacencies.csv, through states of the same
market. A market is an overlord with its subjects (minus grant_own_market) and its customs union.

A usable port needs
  * a coastal state part (building_port: potential = is_coastal) and the port technology,
  * a travel position: the part owns the state region's port hub, or one of its coastal provinces has a
    harbor node in common/travel_network/naval_network.txt (else the engine logs "missing its required
    naval connection"). map_nav.py adds nodes for carved provinces; a part that still has none gets one
    here, appended to the mod's network file.
Vanilla has no port hub, harbor node or port on impassable ground. An island part with no other coast
(Seychelles, St Helena, Christmas and Easter Island) is therefore made passable in the mod's state
regions, as map_patcher does for Pitcairn.
So is the ground of a split part that is nothing but impassable (a desert or jungle sliver): see open_shut_parts.

Everything is derived from the built mod, so later map or ownership changes are picked up by itself.
Parts that no port can help (no coast) are reported as WARNING, never changed.

  python gen_connectivity.py MODDIR     report only, writes nothing (also usable on a finished mod)

In game: trigger `is_isolated_from_market = yes` (state scope), `isolated_states > 0` (country scope).
"""
import collections
import glob
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image

import guafen_config as cfg
import genlib
import scriptedit
from genlib import parse, get, words

Image.MAX_IMAGE_PIXELS = None

PORT = "building_port"
PORTS_FILE = "zz_guafen_connectivity_ports.txt"
TECH_FILE = "zz_guafen_connectivity_tech.txt"
NETWORK = ("common", "travel_network", "naval_network.txt")
# Vanilla gives small overseas holdings a pm_anchorage port (100 jobs, no inputs, no merchant marine): the
# same here below this population. Bigger parts and the capital end get an ordinary port.
ANCHORAGE_BELOW = 200_000


# ---------------------------------------------------------------- reading
def mod_or_game(mod, *rel):
    path = os.path.join(mod, *rel)
    return path if os.path.exists(path) else os.path.join(cfg.V3_DIR, *rel)


def history(mod, folder, skip=()):
    """(key, op, value) entries inside every top-level block of common/history/<folder>/*.txt."""
    for fp in sorted(glob.glob(os.path.join(mod, "common", "history", folder, "*.txt"))):
        if os.path.basename(fp) in skip:
            continue
        for _, _, block in parse(genlib.read_text(fp)):
            if isinstance(block, list):
                yield from block


def tag_of(ref):
    return ref.split(":", 1)[1] if isinstance(ref, str) and ref.startswith("c:") else None


class Geography:
    """provinces.png: province borders, coasts and which ocean a coast is on."""

    def __init__(self, mod):
        text = genlib.read_text(mod_or_game(mod, "map_data", "default.map"))
        text = "\n".join(line.split("#")[0] for line in text.splitlines())
        blocks = {m.group(1): {int(x, 16) for x in re.findall(r"x([0-9A-Fa-f]{6})", m.group(2))}
                  for m in re.finditer(r"(\w+)\s*=\s*\{([^}]*)\}", text)}
        self.seas = blocks["sea_starts"]
        with Image.open(mod_or_game(mod, "map_data", "provinces.png")) as img:
            a = np.array(img.convert("RGB"), dtype=np.uint32)
        self.code = (a[:, :, 0] << 16) | (a[:, :, 1] << 8) | a[:, :, 2]
        self.height, self.width = self.code.shape

        borders = []
        for axis in (0, 1):  # the map wraps east-west only
            x, y = self.code, np.roll(self.code, 1, axis=axis)
            differ = x != y
            if axis == 0:
                differ[0, :] = False
            borders.append((x[differ].astype(np.uint64) << 24) | y[differ])
        self.borders = collections.defaultdict(set)
        for v in np.unique(np.concatenate(borders)):
            p, q = int(v) >> 24, int(v) & 0xFFFFFF
            self.borders[p].add(q)
            self.borders[q].add(p)

        self.straits = []          # land province pairs
        sea_links = []             # canals / straits between two sea provinces
        for line in genlib.read_text(mod_or_game(mod, "map_data", "adjacencies.csv")).splitlines()[1:]:
            f = line.split(";")
            if len(f) < 3 or not all(re.fullmatch(r"x[0-9A-Fa-f]{6}", s) for s in f[:2]):
                continue
            p, q = int(f[0][1:], 16), int(f[1][1:], 16)
            if p in self.seas and q in self.seas:
                sea_links.append((p, q))
            elif f[2] == "sea":
                self.straits.append((p, q))

        ocean = Union(self.seas)
        for p in self.seas:
            for q in self.borders.get(p, ()):
                if q in self.seas:
                    ocean.join(p, q)
        for p, q in sea_links:
            ocean.join(p, q)
        self.ocean = {p: ocean.find(p) for p in self.seas}

    def oceans(self, province):
        if province in self.seas:
            return set()
        return {self.ocean[q] for q in self.borders.get(province, ()) if q in self.seas}

    # ------------------------------------------------------------ harbor node placement
    def coast_pixels(self, province):
        rows, cols = np.nonzero(self.code == province)
        return rows, cols

    def harbor_spot(self, province):
        """A sea pixel one or two pixels off the province's coast (as vanilla places harbor nodes)."""
        rows, cols = self.coast_pixels(province)
        cr, cc = rows.mean(), cols.mean()
        seen = set()
        for r, c in zip(rows.tolist(), cols.tolist()):
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    if dr * dr + dc * dc > 5:
                        continue
                    rr, ccc = r + dr, (c + dc) % self.width
                    if 0 <= rr < self.height and int(self.code[rr, ccc]) in self.seas:
                        seen.add((rr, ccc))
        if not seen:
            return None

        def openness(rc):
            r, c = rc
            return sum(int(self.code[rr, cc_ % self.width]) in self.seas
                       for rr in range(max(0, r - 2), min(self.height, r + 3)) for cc_ in range(c - 2, c + 3))

        return min(seen, key=lambda rc: (-openness(rc), math.hypot(rc[0] - cr, rc[1] - cc), rc))

    def all_water(self, a, b):
        n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]))) + 1
        return all(int(self.code[int(round(a[0] + (b[0] - a[0]) * i / n)),
                                 int(round(a[1] + (b[1] - a[1]) * i / n)) % self.width]) in self.seas
                   for i in range(n + 1))


class Union:
    def __init__(self, items):
        self.parent = {x: x for x in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def join(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


class NavalNetwork:
    """common/travel_network/naval_network.txt: a list of nodes and a list of edges between node indices."""

    def __init__(self, mod):
        self.source = mod_or_game(mod, *NETWORK)
        self.text = genlib.read_text(self.source)
        self.nodes = [(int(p, 16), int(x), int(y), t) for p, x, y, t in
                      re.findall(r"province=x([0-9A-Fa-f]{6}) x=(\d+) y=(\d+) type=(\w+)", self.text)]
        self.harbors = {p for p, _, _, t in self.nodes if t == "harbor"}
        self.added = []  # (province, x, y, sea node index)

    def add_harbor(self, geo, province):
        if province in self.harbors:
            return True
        spot = geo.harbor_spot(province)
        if spot is None:
            return False
        row, col = spot
        y = geo.height - 1 - row                                # network y counts from the south edge
        sea = int(geo.code[row, col])
        # vanilla links a harbor to a sea node of the same sea province, a few dozen pixels away at most;
        # around remote islands the nearest node is far: take the nearest one that is reached over water
        cands = sorted((math.hypot(nx - col, ny - y), i, nx, ny, p)
                       for i, (p, nx, ny, t) in enumerate(self.nodes) if t == "sea")

        def over_water(c):
            return geo.all_water(spot, (geo.height - 1 - c[3], c[2]))

        best = next((c for c in cands[:400] if over_water(c)), None)
        if best is None:
            best = next((c for c in cands if c[4] == sea), cands[0])
        elif best[4] != sea:
            best = next((c for c in cands[:400] if c[4] == sea and c[0] <= 1.5 * best[0] and over_water(c)), best)
        self.added.append((province, col, y, best[1]))
        self.harbors.add(province)
        return True

    def write(self, mod):
        if not self.added:
            return
        head, sep, tail = self.text.partition("connections=")
        if not sep:
            raise SystemExit(f"{self.source}: no connections list, update gen_connectivity.py")
        nodes = "".join(f" {{\nprovince=x{p:06X} x={x} y={y} type=harbor\t}}" for p, x, y, _ in self.added)
        edges = "".join(f" {{\nfrom={sea} to={len(self.nodes) + i} \t}}" for i, (_, _, _, sea) in enumerate(self.added))
        cut_n, cut_e = head.rindex("}"), tail.rindex("}")
        text = head[:cut_n].rstrip() + nodes + " }\n" + sep + tail[:cut_e].rstrip() + edges + " }\n"
        genlib.write_utf8_bom(os.path.join(mod, *NETWORK), text)


# ---------------------------------------------------------------- the world as the history files set it up
class World:
    def __init__(self, mod, skip=()):
        bases = (cfg.V3_DIR, cfg.ZTR_DIR, mod)
        self.geo = Geography(mod)
        self.network = NavalNetwork(mod)

        self.parts = collections.defaultdict(set)                       # (state, tag) -> provinces
        for k, _, v in history(mod, "states"):
            if k and k.startswith("s:"):
                for kk, _, s in v:
                    if kk == "create_state":
                        self.parts[(k[2:], tag_of(get(s, "country")))] |= {int(p[1:], 16) for p in words(s, "owned_provinces")}

        self.regions = {}
        files = {}
        for base in (cfg.V3_DIR, cfg.ZTR_DIR, mod):
            for fp in glob.glob(os.path.join(base, "map_data", "state_regions", "*.txt")):
                files[os.path.basename(fp).lower()] = fp
        for name, fp in sorted(files.items()):
            if not name.startswith("99"):
                for k, _, v in parse(genlib.read_text(fp)):
                    if k and k.startswith("STATE_"):
                        self.regions[k] = v

        defs = genlib.load_db("country_definitions", bases)
        tags = {t for _, t in self.parts}
        self.capital = {t: get(defs.get(t, []), "capital") for t in tags}
        self.decentralized = {t for t in tags if get(defs.get(t, []), "country_type") == "decentralized"}

        self.techs = collections.defaultdict(set)
        for k, _, v in history(mod, "countries"):
            tag = tag_of(k)
            for kk, _, vv in v:
                if kk == "add_technology_researched":
                    self.techs[tag].add(vv)
                elif kk == "set_market_capital":
                    self.capital[tag] = str(vv).split(":")[-1]

        self.markets = self._markets(mod, bases)

        self.buildings = genlib.load_db("buildings", bases)
        self.pm_db = genlib.load_db("production_methods", bases)
        self.port_techs = set(words(self.buildings.get(PORT, []), "unlocking_technologies"))

        self.ports = collections.Counter()                              # (state, tag) -> port levels
        self.port_pms = collections.defaultdict(collections.Counter)    # tag -> PM sets in use
        for k, _, v in history(mod, "buildings", skip):
            if not (k and k.startswith("s:")):
                continue
            for kk, _, region_state in v:
                if not (kk and kk.startswith("region_state:")):
                    continue
                tag = kk.split(":")[1]
                for k3, _, b in region_state:
                    if k3 != "create_building" or get(b, "building") != PORT:
                        continue
                    levels = sum(int(get(o, "levels", 0)) for k4, _, own in b if k4 == "add_ownership"
                                 for _, _, o in own)
                    self.ports[(k[2:], tag)] += max(levels, int(get(b, "level", 0)), 1)
                    pms = tuple(words(b, "activate_production_methods"))
                    if pms:
                        self.port_pms[tag][pms] += 1

        self.population = collections.Counter()
        for k, _, v in history(mod, "pops"):
            if k and k.startswith("s:"):
                for kk, _, region_state in v:
                    if kk and kk.startswith("region_state:"):
                        self.population[(k[2:], kk.split(":")[1])] += sum(
                            int(get(p, "size", 0)) for k3, _, p in region_state if k3 == "create_pop")

    # ------------------------------------------------------------ markets
    def _markets(self, mod, bases):
        """tag -> market owner."""
        subject_pacts = {get(d, "diplomatic_action") for d in genlib.load_db("subject_types", bases).values()}
        overlord, own_market = {}, set()
        for k, _, v in history(mod, "diplomacy"):
            for kk, _, pact in v:
                if kk != "create_diplomatic_pact":
                    continue
                other, kind = tag_of(get(pact, "country")), get(pact, "type")
                if kind == "grant_own_market":
                    own_market.add(other)
                elif kind in subject_pacts:
                    overlord[other] = tag_of(k)
        for _, _, v in history(mod, "treaties"):
            if "establish_protectorate" in repr(v) or "establish_tributary" in repr(v) or "transfer_subject" in repr(v):
                print("WARNING: a history treaty creates a subject; its market membership is not read")
            if "'treaty_port'" in repr(v):
                print("WARNING: a history treaty makes a treaty port (it trades in the ceding country's market); not read")

        union_identity = {n for n, d in genlib.load_db("power_bloc_identities", bases).items()
                          if "power_bloc_customs_union_bool" in repr(d)}
        union_principle = {n for n, d in genlib.load_db("power_bloc_principles", bases).items()
                           if "power_bloc_customs_union_bool" in repr(d)}
        union = {}
        for k, _, v in history(mod, "power_blocs"):
            leader = tag_of(k)
            flat, stack = [], [v]
            while stack:
                for kk, _, vv in stack.pop():
                    if isinstance(vv, list):
                        stack.append(vv)
                    else:
                        flat.append((kk, vv))
            if any((kk == "identity" and vv in union_identity) or (kk in ("principle", "add_principle") and vv in union_principle)
                   for kk, vv in flat):
                union.update({tag_of(vv): leader for kk, vv in flat if kk == "member"})

        def market_of(tag, seen=()):
            if tag in own_market or tag in seen:
                return tag
            up = overlord.get(tag) or union.get(tag)
            return market_of(up, seen + (tag,)) if up else tag

        return {t: market_of(t) for t in {t for _, t in self.parts}}

    # ------------------------------------------------------------ facts about one part
    def coast(self, key):
        """Coastal provinces of a part, the longest coast first; none if the state region has no naval exit."""
        if not get(self.regions.get(key[0], []), "naval_exit_id"):
            return []
        geo = self.geo
        length = {p: len([q for q in geo.borders.get(p, ()) if q in geo.seas]) for p in self.parts[key]}
        return sorted((p for p in length if length[p]), key=lambda p: (-length[p], p))

    def impassable(self, state):
        return {int(p[1:], 16) for p in words(self.regions.get(state, []), "impassable")}

    def shut_coast(self, key):
        """The coast of a part that has no port hub and no passable coastal province; else nothing."""
        coast = self.coast(key)
        return coast if not self.owns_hub(key) and set(coast) <= self.impassable(key[0]) else []

    def oceans(self, key):
        return set().union(*[self.geo.oceans(p) for p in self.coast(key)])

    def owns_hub(self, key):
        hub = get(self.regions.get(key[0], []), "port")
        return bool(hub) and int(hub[1:], 16) in self.parts[key]

    def travel_position(self, key):
        return bool(self.coast(key)) and (self.owns_hub(key) or bool(self.parts[key] & self.network.harbors))

    def usable_port(self, key):
        return self.ports[key] > 0 and self.travel_position(key)

    # ------------------------------------------------------------ land connected groups
    def groups(self):
        """[(market, [parts])]: parts of one market that reach each other over land."""
        by_province = {p: key for key, provs in self.parts.items() for p in provs}
        live = [k for k in self.parts if k[1] not in self.decentralized]
        u = Union(live)
        pairs = [(p, q) for p, qs in self.geo.borders.items() for q in qs] + self.geo.straits
        for p, q in pairs:
            a, b = by_province.get(p), by_province.get(q)
            if a in u.parent and b in u.parent and self.markets[a[1]] == self.markets[b[1]]:
                u.join(a, b)
        out = collections.defaultdict(list)
        for key in sorted(live):
            out[(self.markets[key[1]], u.find(key))].append(key)
        return [(m, parts) for (m, _), parts in sorted(out.items())]

    def analyse(self):
        """[(market, home group, [other groups])] for every market that is not one piece of land."""
        by_market = collections.defaultdict(list)
        for market, parts in self.groups():
            by_market[market].append(parts)
        out = []
        for market, groups in sorted(by_market.items()):
            capital = (self.capital.get(market), market)
            home = next((g for g in groups if capital in g), None)
            if home is None:
                own = [g for g in groups if any(t == market for _, t in g)] or groups
                home = max(own, key=lambda g: sum(self.population[k] for k in g))
                print(f"WARNING: {market} does not own its capital state {capital[0]}; market capital assumed in {home[0][0]}")
            others = [g for g in groups if g is not home]
            if others:
                out.append((market, home, others))
        return out

    def connected(self, group, home):
        """Does this group have a port connection to the market capital's group?"""
        there = set().union(set(), *[self.oceans(k) for k in home if self.usable_port(k)])
        return any(self.usable_port(k) and self.oceans(k) & there for k in group)

    def isolated(self):
        """[(market, part)] for every part that does not reach its market capital."""
        return [(m, k) for m, home, others in self.analyse() for g in others if not self.connected(g, home) for k in g]


# ---------------------------------------------------------------- fixing
class Fixer:
    def __init__(self, world):
        self.w = world
        self.new_ports = {}      # part -> (PMs, reason)
        self.new_techs = collections.defaultdict(set)
        self.opened = {}         # part -> impassable coastal provinces made passable
        self.unfixable = []      # (market, [parts], reason)

    def rank(self, key, market, home):
        w = self.w
        st, tag = key
        return (
            home and key != (w.capital.get(market), market),      # at home: the market capital itself
            home and tag != market,                               # then the market owner, not a subject
            not w.port_techs <= w.techs[tag],
            w.capital.get(tag) != st,                             # the owner's capital
            not w.owns_hub(key),                                  # the region's natural harbour
            -w.population[key],
            key,
        )

    def pms_for(self, key, home):
        w = self.w
        main = "pm_anchorage" if not home and w.population[key] < ANCHORAGE_BELOW else "pm_basic_port"
        return [p for p in (main, "pm_no_desalinated_water") if p in w.pm_db]

    def make_usable(self, key, reason, home):
        """A port with a travel position in this coastal part; adds only what is missing."""
        w = self.w
        if not w.travel_position(key):
            shut = w.impassable(key[0])
            if not any(w.network.add_harbor(w.geo, p) for p in sorted(w.coast(key), key=lambda p: p in shut)):
                return False
        if not w.ports[key]:
            tag = key[1]
            self.new_ports[key] = (self.pms_for(key, home), reason)
            self.new_techs[tag] |= w.port_techs - w.techs[tag]
            w.techs[tag] |= w.port_techs
            w.ports[key] = 1
        return True

    def port_in(self, group, market, oceans=None, home=False, reason=""):
        """Make one port of the group usable (on one of `oceans` if given). Existing ports come first."""
        w = self.w
        cands = [k for k in group if w.coast(k) and (oceans is None or w.oceans(k) & oceans)]
        for key in sorted(cands, key=lambda k: (not w.ports[k], self.rank(k, market, home))):
            if self.make_usable(key, reason, home):
                return key
        return None

    def open_shut_parts(self):
        """A part made of impassable ground only has no way to its market (in game: market access 0, no
        subsistence land, standard of living 1, turmoil). Open what touches the owner's other land."""
        w = self.w
        owner = {p: key for key, provinces in w.parts.items() for p in provinces}
        shut = {st: set(w.impassable(st)) for st, _ in w.parts}

        def closed(p):
            return p in shut[owner[p][0]]

        def own_open(p, tag):
            return [q for q in w.geo.borders.get(p, ()) if q in owner and owner[q][1] == tag and not closed(q)]

        for key in sorted(w.parts):
            provinces, tag = w.parts[key], key[1]
            if not provinces or not all(closed(p) for p in provinces):
                continue
            # breadth first from the part over the owner's closed land to its open land
            prev = {p: None for p in sorted(provinces)}
            queue = collections.deque(prev)
            goal = None
            while queue and goal is None:
                p = queue.popleft()
                for q in sorted(w.geo.borders.get(p, ())):
                    if q in prev or q not in owner or owner[q][1] != tag:
                        continue
                    prev[q] = p
                    if not closed(q):
                        goal = q
                        break
                    queue.append(q)
            if goal is None:
                if not w.coast(key):        # a lone island is opened below, with its port
                    print(f"WARNING: {describe(w, key)} is impassable ground without a way to the owner's other land")
                continue
            path, p = set(), prev[goal]
            while p is not None:
                path.add(p)
                p = prev[p]
            path |= {p for p in provinces if own_open(p, tag)}
            for p in sorted(path):
                self.opened.setdefault(owner[p], set()).add(p)
                shut[owner[p][0]].discard(p)
                if w.geo.oceans(p):
                    w.network.add_harbor(w.geo, p)

    def run(self):
        w = self.w
        self.open_shut_parts()
        for market, home, others in w.analyse():
            if not any(w.coast(k) for k in home):
                self.unfixable += [(market, g, "the market capital's land has no coast") for g in others]
                continue
            for group in sorted(others, key=lambda g: (-sum(w.population[k] for k in g), g)):
                if w.connected(group, home):
                    continue
                coast = [k for k in group if w.coast(k)]
                if not coast:
                    self.unfixable.append((market, group, "inland: no coast for a port"))
                    continue
                home_seas = set().union(*[w.oceans(k) for k in home])
                shared = set().union(*[w.oceans(k) for k in coast]) & home_seas
                if not shared:
                    self.unfixable.append((market, group, "no sea route to the market capital's coast"))
                    continue
                # the home end first: an existing usable port on a shared sea, else one is made there
                at_home = set().union(set(), *[w.oceans(k) for k in home if w.usable_port(k)])
                if not at_home & shared:
                    if self.port_in(home, market, shared, home=True, reason="market capital end") is None:
                        self.unfixable.append((market, group, "no port possible on the market capital's coast"))
                        continue
                    at_home = set().union(*[w.oceans(k) for k in home if w.usable_port(k)])
                if self.port_in(group, market, at_home, reason="link to " + market) is None:
                    self.unfixable.append((market, group, "no harbor could be placed"))
        for key in sorted(k for k, n in w.ports.items() if n and k in w.parts):
            shut = w.shut_coast(key)
            if shut:
                self.opened.setdefault(key, set()).update(shut)
                for p in shut:  # vanilla has a harbor node on every passable coastal province
                    w.network.add_harbor(w.geo, p)
        return self

    # ------------------------------------------------------------ writing
    def write(self, mod):
        if self.new_ports:
            by_state = collections.defaultdict(list)
            for st, tag in sorted(self.new_ports):
                by_state[st].append(tag)
            lines = ["# ports that keep overseas and cut-off states in their market (gen_connectivity.py)", "BUILDINGS = {"]
            for st, tags in sorted(by_state.items()):
                lines.append(f"\ts:{st} = {{")
                for tag in tags:
                    pms = " ".join(f'"{p}"' for p in self.new_ports[(st, tag)][0])
                    lines += [f"\t\tregion_state:{tag} = {{",
                              "\t\t\tcreate_building = {",
                              f'\t\t\t\tbuilding = "{PORT}"',
                              "\t\t\t\tadd_ownership = {",
                              f'\t\t\t\t\tcountry = {{ country = "c:{tag}" levels = 1 }}',
                              "\t\t\t\t}",
                              "\t\t\t\treserves = 1",
                              f"\t\t\t\tactivate_production_methods = {{ {pms} }}",
                              "\t\t\t}",
                              "\t\t}"]
                lines.append("\t}")
            lines.append("}\n")
            genlib.write_utf8_bom(os.path.join(mod, "common", "history", "buildings", PORTS_FILE), "\n".join(lines))
        techs = {t: v for t, v in self.new_techs.items() if v}
        if techs:
            lines = ["COUNTRIES = {"]
            for tag, ts in sorted(techs.items()):
                lines.append(f"\tc:{tag} ?= {{ " + " ".join(f"add_technology_researched = {t}" for t in sorted(ts)) + " }")
            lines.append("}\n")
            genlib.write_utf8_bom(os.path.join(mod, "common", "history", "countries", TECH_FILE), "\n".join(lines))
        self.open_ground(mod)
        self.w.network.write(mod)

    def open_ground(self, mod):
        """Take the opened provinces off the impassable lists of the mod's state regions."""
        wanted = collections.defaultdict(set)
        for (state, _), provinces in self.opened.items():
            wanted[state] |= set(provinces)
        for fp in sorted(glob.glob(os.path.join(mod, "map_data", "state_regions", "*.txt"))):
            text, changed = genlib.read_text(fp), False
            for state in sorted(wanted):
                for name, _, bo, bc in scriptedit.blocks(text):
                    if name != state:
                        continue
                    for child, start, co, cc in scriptedit.blocks(text, bo + 1, bc):
                        if child == "impassable":
                            left = [t for t in re.findall(r"x[0-9A-Fa-f]{6}", text[co:cc])
                                    if int(t[1:], 16) not in wanted[state]]
                            new = "impassable = { " + "".join(f'"{t}" ' for t in left) + "}" if left else ""
                            text, changed = text[:start] + new + text[cc + 1:], True
                            break
                    del wanted[state]
                    break
            if changed:
                genlib.write_utf8_bom(fp, text)
        if wanted:
            raise SystemExit(f"gen_connectivity: state regions not in the mod: {sorted(wanted)}")


def describe(world, key):
    st, tag = key
    return f"{st.replace('STATE_', '')}/{tag}(pop {world.population[key]})"


def connect(mod):
    for folder, name in (("buildings", PORTS_FILE), ("countries", TECH_FILE)):
        old = os.path.join(mod, "common", "history", folder, name)
        if os.path.exists(old):
            os.remove(old)
    world = World(mod)
    before = world.isolated()
    fix = Fixer(world).run()
    fix.write(mod)

    # read everything back from disk: nothing but what no port can fix may still be isolated
    missed = {k for _, k in World(mod).isolated()} - {k for _, group, _ in fix.unfixable for k in group}
    if missed:
        print(f"WARNING: gen_connectivity left these isolated (a bug): {sorted(missed)}")

    print(f"connectivity: {len(before)} state parts were cut off from their market; "
          f"added {len(fix.new_ports)} ports and {len(world.network.added)} harbor nodes")
    for key, (_, reason) in sorted(fix.new_ports.items()):
        print(f"  port  {describe(world, key)}  {reason}")
    for tag, ts in sorted(fix.new_techs.items()):
        if ts:
            print(f"  tech  {tag} gets {sorted(ts)} for its port")
    for key, provinces in sorted(fix.opened.items()):
        print(f"  open  {describe(world, key)}  made passable: " + " ".join(f"x{p:06X}" for p in sorted(provinces)))
    for market, group, reason in fix.unfixable:
        print(f"WARNING: isolated, market {market}: {', '.join(describe(world, k) for k in group)} - {reason}")

    report = {
        "cut_off_before": [{"market": m, "state": k[0], "country": k[1]} for m, k in before],
        "ports_added": [{"state": k[0], "country": k[1], "why": r, "pms": p} for k, (p, r) in sorted(fix.new_ports.items())],
        "harbor_nodes_added": [{"province": f"x{p:06X}", "x": x, "y": y} for p, x, y, _ in world.network.added],
        "made_passable": [{"state": k[0], "country": k[1], "provinces": [f"x{p:06X}" for p in sorted(v)]}
                          for k, v in sorted(fix.opened.items())],
        "still_isolated": [{"market": m, "state": k[0], "country": k[1], "why": r, "population": world.population[k]}
                           for m, group, r in fix.unfixable for k in group],
    }
    os.makedirs(cfg.WORK_DIR, exist_ok=True)
    with open(os.path.join(cfg.WORK_DIR, "connectivity_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)


def main():
    connect(cfg.MOD_DIR)


def report_only(mod):
    world = World(mod)
    cut = world.analyse()
    isolated = world.isolated()
    print(f"{mod}: {len(isolated)} isolated state parts")
    for market, home, others in cut:
        for group in others:
            if not world.connected(group, home):
                why = "inland" if not any(world.coast(k) for k in group) else \
                      "no usable port" if not any(world.usable_port(k) for k in group) else "no port at the capital end"
                print(f"  market {market}: {', '.join(describe(world, k) for k in group)}  [{why}]")
    return isolated


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    report_only(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else cfg.LIVE_MOD_DIR))
