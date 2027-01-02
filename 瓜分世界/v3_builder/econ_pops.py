"""1938 populations for gen_econ.py: the five data/econ_*.json tables reconciled with ownership.json,
culture x religion pairing, and the common/history/population file (literacy and wealth at game start)."""
import collections
import json
import os

import guafen_config as cfg
import catalog

FILES = ("econ_british.json", "econ_french_benelux_swiss.json", "econ_german_austrian_nordic_ottoman_italian.json",
         "econ_japanese_iberian.json", "econ_russian_usa.json")


def load_tables():
    states, countries, resources = {}, {}, collections.defaultdict(dict)
    for fn in FILES:
        with open(os.path.join(cfg.DATA_DIR, fn), encoding="utf-8-sig") as f:
            d = json.load(f)
        for st, v in d["states"].items():
            if st in states:
                raise SystemExit(f"{fn}: {st} is already given by another table")
            states[st] = v
        for tag, v in d["countries"].items():
            if tag in countries:
                raise SystemExit(f"{fn}: country {tag} is already given by another table")
            countries[tag] = v
        for st, v in d.get("resources", {}).items():
            for k, n in v.items():
                resources[st][k] = max(resources[st].get(k, 0), n)
    missing = [t for t in catalog.COUNTRIES if t not in countries]
    if missing:
        raise SystemExit(f"no economy table entry for {missing}")
    return states, countries, dict(resources)


# People of owners that hold only a sliver of a state which the tables attribute to somebody else
# (the map was corrected after the tables were written). Taken from the largest owner of the state.
SLIVERS = {
    ("STATE_NORTH_RHINE", "BEL"): 60000, ("STATE_GREATER_POLAND", "GAL"): 420000,
    ("STATE_BUKOVINA", "GAL"): 320000, ("STATE_DONGOLA", "ERI"): 15000, ("STATE_SAHARA", "MOR"): 12000,
    ("STATE_EAST_SAHARA", "LBY"): 3000, ("STATE_NIGER", "LBY"): 4000, ("STATE_CHAD", "FWA"): 5000,
    ("STATE_GUINEA", "SIL"): 45000, ("STATE_OROMIA", "ITS"): 110000, ("STATE_BAS_CONGO", "CAB"): 20000,
    ("STATE_ALASKA", "CAN"): 1500, ("STATE_QUEBEC", "NEW"): 5000, ("STATE_CHIAPAS", "MEX"): 40000,
    ("STATE_BAHAMAS", "JAM"): 6000, ("STATE_ECUADOR", "PEU"): 500000, ("STATE_ANTIOQUIA", "VNZ"): 50000,
    ("STATE_GUAVIARE", "BRZ"): 1000, ("STATE_GUAVIARE", "VNZ"): 8000, ("STATE_PASTAZA", "CLM"): 12000,
    ("STATE_BOLIVAR", "BGU"): 4000, ("STATE_ANTOFAGASTA", "CHL"): 15000, ("STATE_ANTOFAGASTA", "PEU"): 12000,
    ("STATE_SANTIAGO", "ARG"): 40000, ("STATE_LOS_RIOS", "ARG"): 12000, ("STATE_ARAUCANIA", "ARG"): 2000,
    ("STATE_CAJAMARCA", "CLM"): 100000, ("STATE_URUGUAY", "ARG"): 25000, ("STATE_AMAZONAS", "BGU"): 1000,
    ("STATE_AMAZONAS", "CLM"): 1000, ("STATE_AMAZONAS", "VNZ"): 3000, ("STATE_MATO_GROSSO", "ARG"): 2000,
    ("STATE_HEDJAZ", "JBS"): 25000, ("STATE_HEDJAZ", "NEJ"): 90000, ("STATE_SISTAN", "AFG"): 8000,
    ("STATE_TABRIZ", "TUR"): 120000, ("STATE_BALKH", "BKA"): 340000, ("STATE_BALKH", "RUS"): 30000,
    ("STATE_KABUL", "BIC"): 60000, ("STATE_NGARI", "RUS"): 1000, ("STATE_EASTERN_HIMALAYAS", "TIB"): 15000,
    ("STATE_ASSAM", "BUR"): 100000, ("STATE_AGRA", "TIB"): 20000, ("STATE_KASHMIR", "TIB"): 15000,
    ("STATE_TIANSHAN", "TIB"): 4000, ("STATE_QINGHAI", "SHG"): 90000, ("STATE_SICHUAN", "SHG"): 100000,
    ("STATE_EASTERN_HUBEI", "JNB"): 600000, ("STATE_SUZHOU", "JNB"): 1500000, ("STATE_GUANGXI", "HNA"): 1800000,
    ("STATE_JIANGSU", "GEA"): 400000, ("STATE_HENAN", "SHX"): 500000, ("STATE_ZHILI", "GEA"): 400000,
    ("STATE_UUSIMAA", "RUS"): 40000, ("STATE_OULU", "RUS"): 3000,
}
# fixed values (pop of that owner), difference taken from / given to the largest other owner
PINNED = {
    ("STATE_SINAI", "EGY"): 125000,       # Suez west bank (the canal is British)
    ("STATE_ZHILI", "GJJ"): 1400000,      # Tientsin, part of the five-power condominium
    ("STATE_PELOPONNESE", "ION"): 10000,  # Cythera only; the islands themselves are STATE_IONIAN_ISLANDS
}
# People moved between two holdings (country totals do not change unless the receiver is another country):
# (from state, owner) -> [(to state, owner, people)]. Each of these lived on a part with a few per cent of a
# state's land, so that the state's arable land had to be multiplied (Peking 340 -> 3707, Northern Manchuria
# 140 -> 2856) to give them plots. Peking is the city, its line and salt flats: Tientsin and the coast hold
# more of the five powers' ground than the Peking end does.
MOVED = {
    ("STATE_BEIJING", "GJJ"): [("STATE_ZHILI", "GJJ", 1_400_000), ("STATE_ZHILI", "JNB", 2_600_000)],
    ("STATE_NORTHERN_MANCHURIA", "DMZ"): [("STATE_SHENGJING", "DMZ", 1_250_000)],
    ("STATE_GUANGDONG", "HKG"): [("STATE_SHAOZHOU", "HKG", 1_000_000)],
    # the Tibetan government holds 55 % of Szechwan's land: 27M on the rest made it the largest arable of all
    ("STATE_SICHUAN", "SCG"): [("STATE_CHONGQING", "SCG", 5_000_000)],
    ("STATE_GANSU", "SHG"): [("STATE_XIAN", "SHG", 500_000)],
    ("STATE_QINGHAI", "SHG"): [("STATE_XIAN", "SHG", 70_000)],
    ("STATE_NEJD", "ABU"): [("STATE_ABU_DHABI", "ABU", 150_000)],
    ("STATE_LIBYA", "EGY"): [("STATE_LOWER_EGYPT", "EGY", 60_000)],
    ("STATE_EASTERN_HIMALAYAS", "BIC"): [("STATE_ASSAM", "BIC", 250_000)],
}
# foreign staff and garrisons the tables do not list separately
EXTRA_POPS = {
    ("STATE_SINAI", "EGY"): [("british", "protestant", 7000)],
    ("STATE_BEIJING", "GJJ"): [("british", "protestant", 8000), ("french", "catholic", 6000),
                               ("north_german", "protestant", 6000), ("russian", "orthodox", 9000),
                               ("japanese", "shinto", 12000)],
    ("STATE_SHANDONG", "GBR"): [("british", "protestant", 4500)],
}


def reconcile(own, states):
    """{(state, tag): people}."""
    pop = {}
    for st, entries in own.items():
        v = states.get(st)
        if v is None:
            raise SystemExit(f"{st} is in ownership.json but in no economy table")
        total = float(v["pop_1938"])
        provs = {t: len(p) for t, _, p in entries}
        n_all = sum(provs.values())
        main = max(provs, key=provs.get)
        bo = dict(v.get("by_owner") or {main: total})
        gone = [t for t in bo if t not in provs]
        for t in gone:                      # owner no longer present: its people stay in the state
            moved = bo.pop(t)
            bo[main] = bo.get(main, 0) + moved
        for t in provs:
            if t not in bo:
                n = SLIVERS.get((st, t), total * provs[t] / n_all * 0.5)
                big = max(bo, key=bo.get)
                n = min(n, bo[big] * 0.5)
                bo[big] -= n
                bo[t] = n
        for (s, t), want in PINNED.items():
            if s == st and t in bo and len(bo) > 1:
                big = max((x for x in bo if x != t), key=bo.get)
                bo[big] = max(1000, bo[big] + bo[t] - want)
                bo[t] = want
        for t, n in bo.items():
            pop[(st, t)] = max(500, int(round(n)))
    for key, moves in MOVED.items():
        for st, tag, n in moves:
            if key not in pop or (st, tag) not in pop or pop[key] <= n:
                raise SystemExit(f"MOVED: {key} -> {(st, tag)} no longer fits the map")
            pop[key] -= n
            pop[(st, tag)] += n
    return pop


def mix_of(v, tag):
    """(culture shares, religion shares) for one owner of a table state."""
    m = (v.get("mix_by_owner") or {}).get(tag, {})
    cu = m.get("cultures") or (v.get("cultures_by_owner") or {}).get(tag) or v["cultures"]
    rel = m.get("religions") or (v.get("religions_by_owner") or {}).get(tag) or v["religions"]
    return cu, rel


# religions a culture plausibly follows, relative weights (anything unlisted gets a trace)
_AFRICA = {"animist": 1.0, "catholic": 0.5, "protestant": 0.5, "sunni": 0.15, "oriental_orthodox": 0.05}
AFFINITY = {
    "han": {"confucian": 1, "mahayana": 0.6, "animist": 0.03, "catholic": 0.03, "protestant": 0.03, "sunni": 0.02, "atheist": 0.03},
    "japanese": {"shinto": 1, "mahayana": 0.9, "protestant": 0.03, "catholic": 0.02},
    "ryukyuan": {"shinto": 1, "mahayana": 0.5, "animist": 0.5},
    "korean": {"mahayana": 1, "confucian": 1, "protestant": 0.2, "catholic": 0.1, "animist": 0.1},
    "manchu": {"mahayana": 1, "confucian": 0.7, "animist": 0.4, "gelugpa": 0.3},
    "mongol": {"gelugpa": 1}, "tibetan": {"gelugpa": 1},
    "russian": {"orthodox": 1, "atheist": 0.02}, "ukrainian": {"orthodox": 1, "catholic": 0.15},
    "byelorussian": {"orthodox": 1, "catholic": 0.25}, "polish": {"catholic": 1},
    "ashkenazi": {"jewish": 1}, "sephardic": {"jewish": 1}, "mizrahi": {"jewish": 1},
    "yankee": {"protestant": 1, "catholic": 0.3, "atheist": 0.01}, "dixie": {"protestant": 1, "catholic": 0.05},
    "british": {"protestant": 1, "catholic": 0.07, "atheist": 0.02}, "scottish": {"protestant": 1, "catholic": 0.15},
    "irish": {"catholic": 1, "protestant": 0.1}, "anglo_canadian": {"protestant": 1, "catholic": 0.3},
    "north_german": {"protestant": 1, "catholic": 0.25, "atheist": 0.02}, "south_german": {"catholic": 1, "protestant": 0.3},
    "french": {"catholic": 1, "protestant": 0.04, "atheist": 0.05},
    "turkish": {"sunni": 1}, "kurdish": {"sunni": 1, "shiite": 0.1}, "persian": {"shiite": 1, "sunni": 0.08},
    "mashriqi": {"sunni": 1, "shiite": 0.2, "catholic": 0.1, "orthodox": 0.15},
    "bedouin": {"sunni": 1, "shiite": 0.03, "ibadi": 0.02}, "maghrebi": {"sunni": 1}, "berber": {"sunni": 1},
    "misri": {"sunni": 1, "oriental_orthodox": 0.09, "catholic": 0.01},
    "hindustani": {"hindu": 1, "sunni": 0.25}, "bengali": {"hindu": 0.8, "sunni": 1},
    "punjabi": {"sunni": 1, "sikh": 0.5, "hindu": 0.6}, "kashmiri": {"sunni": 1, "hindu": 0.2},
    "sindi": {"sunni": 1, "hindu": 0.3}, "tamil": {"hindu": 1, "catholic": 0.06, "sunni": 0.06},
    "filipino": {"catholic": 1, "protestant": 0.07}, "greek": {"orthodox": 1},
    "albanian": {"sunni": 1, "orthodox": 0.3, "catholic": 0.15}, "bosniak": {"sunni": 1},
}


def _affinity(defs, culture):
    if culture in AFFINITY:
        return AFFINITY[culture], 0.002
    own = defs.cultures.get(culture)
    if culture.startswith("afro_"):
        return {"protestant": 1, "catholic": 1, "animist": 0.15}, 0.01
    if own == "animist":
        return _AFRICA, 0.01
    return ({own: 1.0, "atheist": 0.02}, 0.02) if own else ({}, 1.0)


def pair(defs, cultures, religions):
    """{(culture, religion): share} whose margins follow both tables (iterative proportional fitting)."""
    cu = {c: s for c, s in cultures.items() if s > 0 and c in defs.cultures}
    rel = {r: s for r, s in religions.items() if s > 0 and r in defs.religions}
    if not cu:
        raise SystemExit(f"no known culture in {cultures}")
    if not rel:
        rel = {defs.cultures[max(cu, key=cu.get)] or "animist": 1.0}
    m = {}
    for c in cu:
        aff, base = _affinity(defs, c)
        for r in rel:
            m[(c, r)] = aff.get(r, 0.0) + base * (0.02 if r == "jewish" else 1.0)
    tc, tr = sum(cu.values()), sum(rel.values())
    for _ in range(60):
        cols = collections.Counter()
        for (c, r), v in m.items():
            cols[r] += v
        for k in m:
            if cols[k[1]]:
                m[k] *= rel[k[1]] / tr / cols[k[1]]
        rows = collections.Counter()
        for (c, r), v in m.items():
            rows[c] += v
        for k in m:
            if rows[k[0]]:
                m[k] *= cu[k[0]] / tc / rows[k[0]]
    return m


def pop_groups(defs, people, cultures, religions):
    """[(culture, religion, size)] summing to `people`, without slivers below 0.4 % (or 400 people)."""
    m = pair(defs, cultures, religions)
    floor = max(400, people * 0.004)
    keep = {k: s * people for k, s in m.items() if s * people >= floor}
    if not keep:
        keep = {max(m, key=m.get): people}
    for k, s in m.items():
        if k in keep:
            continue
        same = [x for x in keep if x[0] == k[0]]
        if same:
            keep[max(same, key=keep.get)] += s * people
    scale = people / sum(keep.values())
    out = [(c, r, int(round(s * scale))) for (c, r), s in keep.items()]
    return sorted(out, key=lambda x: -x[2])


def write_pops(defs, own, states, pop):
    lines = ["POPS = {"]
    blocks = 0
    for st in sorted(own):
        lines.append(f"\ts:{st} = {{")
        for tag, _, _ in own[st]:
            lines.append(f"\t\tregion_state:{tag} = {{")
            groups = pop_groups(defs, pop[(st, tag)], *mix_of(states[st], tag))
            groups += EXTRA_POPS.get((st, tag), [])
            for c, r, n in groups:
                lines.append(f"\t\t\tcreate_pop = {{ culture = {c} religion = {r} size = {n} }}")
                blocks += 1
            lines.append("\t\t}")
        lines.append("\t}")
    lines.append("}\n")
    return "\n".join(lines), blocks


# ---------------------------------------------------------------- literacy and wealth
# literacy offsets / wealth offsets by pop type relative to the country's base value
LIT_ADD = {"bureaucrats": 0.30, "academics": 0.35, "clergymen": 0.25, "engineers": 0.30, "capitalists": 0.25,
           "aristocrats": 0.20, "officers": 0.20, "clerks": 0.15, "shopkeepers": 0.12, "farmers": 0.0,
           "machinists": 0.03, "soldiers": 0.0, "laborers": -0.02, "peasants": -0.10, "slaves": -0.2}
WEALTH_ADD = {"capitalists": 12, "aristocrats": 12, "officers": 6, "academics": 6, "engineers": 5, "bureaucrats": 5,
              "clergymen": 4, "shopkeepers": 3, "clerks": 1, "farmers": 1, "machinists": 1, "soldiers": -1,
              "laborers": -1, "peasants": -3, "slaves": -8}


def _clip(x, lo=0.01, hi=0.99):
    return max(lo, min(hi, x))


def solve_base(target, weights, adds, lo, hi):
    """base value b with sum(weight * clip(b + add)) = target (bisection)."""
    a, b = lo - 1.0 if hi <= 1 else -10.0, hi + 1.0 if hi <= 1 else 100.0
    total = sum(weights.values()) or 1.0
    for _ in range(60):
        mid = (a + b) / 2
        got = sum(w * _clip(mid + adds.get(t, 0.0), lo, hi) for t, w in weights.items()) / total
        if got < target:
            a = mid
        else:
            b = mid
    return (a + b) / 2


def population_history(plan):
    """plan: {tag: (literacy target, sol target, {pop type: working adults})}. Returns the file text."""
    lines = ["# literacy and wealth at game start (the vanilla folder is blocked by replace_paths)", "POPULATION = {"]
    for tag, (literacy, sol, types) in sorted(plan.items()):
        lit = solve_base(literacy, types, LIT_ADD, 0.01, 0.99)
        wealth = solve_base(sol, types, WEALTH_ADD, 1, 60)
        lines.append(f"\tc:{tag} ?= {{")
        lines.append("\t\tevery_scope_pop = {")
        # grouped by identical offset so the file stays small
        for effect, field, base, adds, lo, hi, fmt in (
                ("set_pop_literacy", "literacy_rate", lit, LIT_ADD, 0.01, 0.99, "{:.3f}"),
                ("set_pop_wealth", "wealth_distribution", wealth, WEALTH_ADD, 1, 60, "{:.0f}")):
            groups = collections.defaultdict(list)
            for t, add in adds.items():
                groups[fmt.format(_clip(base + add, lo, hi))].append(t)
            default = max(groups, key=lambda k: len(groups[k]))
            lines.append(f"\t\t\t{effect} = {{")
            lines.append(f"\t\t\t\t{field} = {{")
            lines.append(f"\t\t\t\t\tvalue = {default}")
            for value, ts in sorted(groups.items()):
                if value == default:
                    continue
                cond = " ".join(f"is_pop_type = {t}" for t in ts)
                cond = f"OR = {{ {cond} }}" if len(ts) > 1 else cond
                lines.append(f"\t\t\t\t\tif = {{ limit = {{ {cond} }} add = {fmt.format(float(value) - float(default))} }}")
            lines.append("\t\t\t\t}")
            if effect == "set_pop_wealth":
                lines.append("\t\t\t\tupdate_loyalties = no")
            lines.append("\t\t\t}")
        lines.append("\t\t}")
        lines.append("\t}")
    lines.append("}\n")
    return "\n".join(lines)
