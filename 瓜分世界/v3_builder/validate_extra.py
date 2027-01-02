"""Extra static checks that validate_mod.py does not do. Read-only; exit code 1 if anything is found.

usage: python validate_extra.py [mod_dir] [--v3 DIR] [--base-mod DIR] [--dump DIR]

The tech / law / resource rules were calibrated against the messages Victoria 3 1.15 logged for this
mod (create_building "must have researched", "not permitted to retain law", "can only support N",
missing character loc keys). The port rule is a HEURISTIC: it predicted only 10 of 26 logged HQ errors,
because the game really uses port spline anchors. Always also read error.log after a test launch.
"""
import argparse
import collections
import glob
import io
import os
import re

import guafen_config as cfg
import genlib
from genlib import parse, get, words

ap = argparse.ArgumentParser()
ap.add_argument("mod", nargs="?", default=cfg.MOD_DIR)
ap.add_argument("--v3", default=cfg.V3_DIR)
ap.add_argument("--base-mod", default=cfg.ZTR_DIR)
ap.add_argument("--dump", help="write the full list of each category into this directory")
args = ap.parse_args()
BASES = [args.v3, args.base_mod, args.mod]
read = genlib.read_text


def load_db(sub):
    return genlib.load_db(sub, BASES)


def history(folder):
    """(key, op, value) entries inside every top-level block of common/history/<folder>/*.txt."""
    out = []
    for fp in sorted(glob.glob(os.path.join(args.mod, "common", "history", folder, "*.txt"))):
        for _, _, block in parse(read(fp)):
            if isinstance(block, list):
                out += block
    return out


techs = load_db("technology/technologies")
laws = load_db("laws")
blds = load_db("buildings")
bgroups = load_db("building_groups")
pmgs = load_db("production_method_groups")
pms = load_db("production_methods")
units = load_db("combat_unit_types")
ships = load_db("ship_types")
cultures = load_db("cultures")
sregions = load_db("strategic_regions")

findings = collections.defaultdict(list)


def add(kind, msg):
    findings[kind].append(msg)


# ---------------------------------------------------------------- countries
ctech, claws = {}, {}
for k, _, v in history("countries"):
    tag = k.split(":")[1]
    ctech.setdefault(tag, set()).update(x for kk, _, x in v if kk == "add_technology_researched")
    claws.setdefault(tag, []).extend(x.split(":")[1] for kk, _, x in v if kk == "activate_law")

for tag, tl in ctech.items():
    groups = collections.Counter()
    for lw in claws[tag]:
        d = laws.get(lw, [])
        groups[get(d, "group", "?")] += 1
        miss = [p for p in words(d, "unlocking_technologies") if p not in tl]
        if miss:
            add("law_tech_missing", f"{tag}: {lw} needs tech {miss}")
        dis = [x for x in words(d, "disallowing_laws") if x in claws[tag]]
        if dis:
            add("law_conflict", f"{tag}: {lw} disallowed by {dis}")
        ul = words(d, "unlocking_laws")
        if ul and not set(ul) & set(claws[tag]):
            add("law_unlocking_missing", f"{tag}: {lw} needs one of {ul}")
    for g, n in groups.items():
        if n > 1:
            add("law_two_in_group", f"{tag}: {n} laws in {g}")

# ---------------------------------------------------------------- states / regions
states = {}
for k, _, v in history("states"):
    st = k.split(":")[1]
    for kk, _, vv in v:
        if kk == "create_state":
            tag = get(vv, "country").split(":")[1]
            states[(st, tag)] = {p.upper() for p in words(vv, "owned_provinces")}

sr = {}
for base in (args.v3, args.base_mod, args.mod):
    for fp in sorted(glob.glob(os.path.join(base, "map_data", "state_regions", "*.txt"))):
        if os.path.basename(fp).startswith("99"):
            continue
        for k, _, v in parse(read(fp)):
            if k and k.startswith("STATE_"):
                sr[k] = v


def hubs(st):
    return {h: get(sr[st], h).upper() for h in ("city", "port", "farm", "mine", "wood") if get(sr[st], h)}


def capped(st):
    out = {}
    c = get(sr[st], "capped_resources", [])
    for k, _, v in c:
        out[k] = out.get(k, 0) + int(v)
    for k, _, v in sr[st]:
        if k == "resource":
            out[get(v, "type")] = out.get(get(v, "type"), 0) + int(get(v, "discovered_amount", 0))  # undiscovered cannot be built at start
    return out


# ---------------------------------------------------------------- buildings
def bg_chain(g):
    seen = []
    while g and g not in seen:
        seen.append(g)
        g = get(bgroups.get(g, []), "parent_group")
    return seen


def banned_by(d):
    """Laws under which `possible = { owner = { NOT/NOR = { has_law_or_variant } } }` forbids a building."""
    out = set()

    def walk(block):
        for kk, _, vv in block:
            if isinstance(vv, list):
                walk(vv)
            elif kk in ("has_law_or_variant", "has_law"):
                out.add(vv.split(":")[-1])

    for kk, _, owner in get(d, "possible", []):
        if kk == "owner":
            for k2, _, vv in owner:
                if k2 in ("NOT", "NOR") and isinstance(vv, list):
                    walk(vv)
    return out


def barracks_limit(tag):
    return sum(int(float(get(get(laws.get(x, []), "modifier", []), "state_building_barrack_max_level_add", 0) or 0))
               for x in claws.get(tag, []))


# The engine builds barracks from the combat units of the formations, so units per state count against the
# army law's barrack cap, and history barracks on top of units would double the army.
unit_count = collections.Counter()
for k, _, v in history("military_formations"):
    for kk, _, f in v:
        if kk == "create_military_formation":
            for k3, _, u in f:
                if k3 == "combat_unit":
                    unit_count[(get(u, "state_region").split(":")[1], k.split(":")[1])] += int(get(u, "count", 1))
for (st, tag), n in sorted(unit_count.items()):
    if n > barracks_limit(tag):
        add("barracks_over_law_limit", f"{st} {tag} {n}>{barracks_limit(tag)}")
has_units = {tag for _, tag in unit_count}

bt = history("buildings")
for k, _, v in bt:
    st = k.split(":")[1]
    for kk, _, vv in v:
        tag = kk.split(":")[1]
        if (st, tag) not in states:
            add("building_in_unowned_state", f"{st} {tag}")
        for k3, _, b in vv:
            if k3 != "create_building":
                continue
            name = get(b, "building")
            d = blds.get(name)
            if d is None:
                add("building_unknown", name)
                continue
            have = ctech.get(tag, set())
            if "canal" not in name and banned_by(d) & set(claws.get(tag, [])):
                add("building_law_forbidden", f"{st} {tag} {name}")
            if name == "building_barrack" and tag in has_units:
                add("barracks_doubling_formation_units", f"{st} {tag}")
            miss = [t for t in words(d, "unlocking_technologies") if t not in have]
            if miss:
                add("building_tech_missing", f"{st} {tag} {name} needs {miss}")
            ul = words(d, "unlocking_laws")
            if ul and not set(ul) & set(claws.get(tag, [])):
                add("building_law_missing", f"{st} {tag} {name} needs {ul}")
            groups_of_b = words(d, "production_method_groups")
            allowed = {pm: g for g in groups_of_b for pm in words(pmgs.get(g, []), "production_methods")}
            used = words(b, "activate_production_methods")
            g_used = collections.Counter()
            for pm in used:
                if pm not in allowed:
                    add("pm_not_in_building", f"{name}: {pm}")
                    continue
                g_used[allowed[pm]] += 1
                p = pms.get(pm, [])
                miss = [t for t in words(p, "unlocking_technologies") if t not in have]
                if miss:
                    add("pm_tech_missing", f"{tag} {name}: {pm} needs {miss}")
                ul = words(p, "unlocking_laws")
                if ul and not set(ul) & set(claws.get(tag, [])):
                    add("pm_law_missing", f"{tag} {name}: {pm} needs law {ul}")
                dl = set(words(p, "disallowing_laws")) & set(claws.get(tag, []))
                if dl:
                    add("pm_law_forbidden", f"{tag} {name}: {pm} forbidden by {sorted(dl)}")
                need = words(p, "unlocking_production_methods")
                if need and not set(need) & set(used):
                    add("pm_needs_other_pm", f"{tag} {name}: {pm} needs one of {need}")
                gp = words(p, "unlocking_principles")
                if gp:
                    add("pm_needs_principle", f"{tag} {name}: {pm}")
                req = words(p, "unlocking_global_technologies") + words(p, "unlocking_religions")
                if req:
                    add("pm_other_requirement", f"{tag} {name}: {pm} {req}")
            for g, n in g_used.items():
                if n > 1:
                    add("pm_two_in_group", f"{name}: {g}")
            chain = bg_chain(get(d, "building_group"))
            lv = 0
            for k4, _, own in b:
                if k4 == "add_ownership":
                    for _, _, o in own:
                        lv += int(get(o, "levels", 0))
            if name != "building_water_plant" and any(x in ("bg_mining", "bg_oil_extraction", "bg_logging", "bg_rubber", "bg_gold_mining", "bg_fishing", "bg_whaling") for x in chain):
                cap = capped(st).get(name, 0)
                if cap == 0:
                    add("resource_absent_in_state", f"{st} {name}")
                elif lv > cap:
                    add("resource_over_cap", f"{st} {tag} {name} {lv}>{cap}")
            if "farm" in name or "plantation" in name or "ranch" in name:
                ar = words(sr[st], "arable_resources")
                if name not in ar and name not in capped(st):
                    add("farm_not_arable_here", f"{st} {name}")
# capped resources summed over all owners of a split state
tot = collections.Counter()
for k, _, v in bt:
    st = k.split(":")[1]
    for kk, _, vv in v:
        for k3, _, b in vv:
            if k3 == "create_building":
                name = get(b, "building")
                lv = sum(int(get(o, "levels", 0)) for k4, _, own in b if k4 == "add_ownership" for _, _, o in own)
                tot[(st, name)] += lv
for (st, name), lv in sorted(tot.items()):
    cap = capped(st).get(name)
    if cap is not None and lv > cap:
        add("resource_over_cap_split_state", f"{st} {name} total {lv}>{cap}")

# ---------------------------------------------------------------- military: unit / ship tech, HQs
st_region = {}
for name, v in sregions.items():
    for s in words(v, "states"):
        st_region[s] = name
for k, _, v in history("military_formations"):
    tag = k.split(":")[1]
    for kk, _, f in v:
        if kk != "create_military_formation":
            continue
        typ, hq = get(f, "type"), get(f, "hq_region").split(":")[1]
        own_states = [s for (s, t) in states if t == tag]
        in_region = [s for s in own_states if st_region.get(s) == hq]
        if hq not in sregions:
            add("hq_region_unknown", f"{tag} {hq}")
        elif not in_region:
            add("hq_without_own_state", f"{tag} {typ} hq={hq}")
        elif typ == "fleet" and not any(hubs(s).get("port") in states[(s, tag)] for s in in_region):
            add("fleet_hq_without_own_port", f"{tag} hq={hq}")
        for k3, _, u in f:
            if k3 == "combat_unit":
                ut = get(u, "type").split(":")[1]
                s = get(u, "state_region").split(":")[1]
                if (s, tag) not in states:
                    add("unit_in_unowned_state", f"{tag} {s}")
                miss = [t for t in words(units.get(ut, []), "unlocking_technologies") if t not in ctech.get(tag, set())]
                if miss:
                    add("unit_tech_missing", f"{tag} {ut} needs {miss}")
            if k3 == "ship":
                st_ = get(u, "type").split(":")[1]
                miss = [t for t in words(ships.get(st_, []), "unlocking_technologies") if t not in ctech.get(tag, set())]
                if miss:
                    add("ship_tech_missing", f"{tag} {st_} needs {miss}")

# travel position: (country, strategic region) with a coastline but no owned port hub
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
png = os.path.join(args.mod, "map_data", "provinces.png")
a = np.array(Image.open(png).convert("RGB"))
code = (a[:, :, 0].astype(np.uint32) << 16) | (a[:, :, 1].astype(np.uint32) << 8) | a[:, :, 2].astype(np.uint32)
dm = read(os.path.join(args.v3, "map_data", "default.map"))
seas = {int(x[1:], 16) for x in re.findall(r"x[0-9A-Fa-f]{6}", re.search(r"sea_starts\s*=\s*\{([^}]*)\}", dm).group(1))}
is_sea = np.isin(code, list(seas))
coastal = set()
for ax in (0, 1):
    for sh in (1, -1):
        nb = np.roll(is_sea, sh, axis=ax)
        coastal |= set(np.unique(code[nb & ~is_sea]).tolist())
coast_hex = {f"X{c:06X}" for c in coastal}
# buildings whose `potential` needs a coast (the engine refuses to create them inland)
needs_coast = {n for n, d in blds.items() for k, _, v in d if k == "potential" and isinstance(v, list)
               and any(kk in ("is_coastal", "is_sea_adjacent") and vv == "yes" for kk, _, vv in v)}
for k, _, v in bt:
    st = k.split(":")[1]
    for kk, _, vv in v:
        tag = kk.split(":")[1]
        for k3, _, b in vv:
            if k3 == "create_building" and get(b, "building") in needs_coast and not states.get((st, tag), set()) & coast_hex:
                add("coastal_building_inland", f"{st} {tag} {get(b, 'building')}")
by = collections.defaultdict(list)
for (s, t), ps in states.items():
    by[(t, st_region.get(s))].append(s)
for (t, reg), lst in sorted(by.items(), key=str):
    has_coast = any(states[(s, t)] & coast_hex for s in lst)
    has_port = any(hubs(s).get("port") in states[(s, t)] for s in lst)
    if has_coast and not has_port:
        add("coast_without_owned_port_hub(heuristic)", f"{t} {reg} ({','.join(sorted(lst))})")

# ---------------------------------------------------------------- characters / localisation
loc = set()
for b in BASES + [cfg.HANHUA_DIR]:
    for fp in glob.glob(os.path.join(b, "localization", "**", "*simp_chinese*.yml"), recursive=True):
        loc.update(re.findall(r'^\s*([^\s:#]+):\d*\s*"', read(fp), re.M))
heads = collections.Counter()
for k, _, v in history("characters"):
    tag = k.split(":")[1]
    for kk, _, c in v:
        if kk != "create_character":
            continue
        for fld in ("first_name", "last_name"):
            n = get(c, fld)
            if n not in loc:
                add("character_name_no_loc", f"{tag} {fld}={n!r}")
        if get(c, "ruler") == "yes":
            heads[tag] += 1
for tag, n in heads.items():
    if n > 1:
        add("two_rulers", tag)
def history_text(folder):
    return "\n".join(read(fp) for fp in sorted(glob.glob(os.path.join(args.mod, "common", "history", folder, "*.txt"))))


for kind, folder, pattern in (("power_bloc_name_no_loc", "power_blocs", r"\bname\s*=\s*(\w+)"),
                              ("treaty_name_no_loc", "treaties", r"\bname\s*=\s*(\w+)"),
                              ("formation_name_no_loc", "military_formations", r'\bname\s*=\s*"([^"]+)"')):
    for nm in re.findall(pattern, history_text(folder)):
        if nm not in loc:
            add(kind, nm)

# ---------------------------------------------------------------- country definitions, CoA textures
cd = load_db("country_definitions")
mod_defs = []
for fp in sorted(glob.glob(os.path.join(args.mod, "common", "country_definitions", "*.txt"))):
    mod_defs += parse(read(fp))
for k, _, v in mod_defs:
    name = k.split(":")[-1]
    for cu in words(v, "cultures"):
        if cu not in cultures:
            add("country_def_bad_culture", f"{name} {cu}")
    cap = get(v, "capital")
    if cap not in sr:
        add("country_def_bad_capital", f"{name} {cap}")
    elif (cap, name) not in states:
        add("capital_not_owned", f"{name} {cap}")
landed = {t for _, t in states}
for tag in ctech:
    if tag not in landed:
        add("country_without_land", tag)
have_tex = set()
for b in BASES:
    for sub in ("patterns", "colored_emblems", "textured_emblems"):
        have_tex |= {os.path.basename(p).lower() for p in glob.glob(os.path.join(b, "gfx", "coat_of_arms", sub, "*"))}
coa = "\n".join(read(fp) for fp in sorted(glob.glob(os.path.join(args.mod, "common", "coat_of_arms", "coat_of_arms", "*.txt"))))
for tex in sorted(set(re.findall(r'(?:pattern|texture)\s*=\s*"([^"]+)"', coa))):
    if tex.lower() not in have_tex:
        add("coa_texture_missing", tex)

# ---------------------------------------------------------------- report
print("parsed:", len(techs), "techs", len(laws), "laws", len(blds), "buildings", len(pms), "PMs", len(loc), "loc keys")
for kind in sorted(findings):
    items = findings[kind]
    uniq = sorted(set(items))
    print(f"[{kind}] {len(items)} ({len(uniq)} unique)")
    if args.dump:
        os.makedirs(args.dump, exist_ok=True)
        with io.open(os.path.join(args.dump, re.sub(r"\W+", "_", kind).strip("_") + ".txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(uniq))
    for x in uniq[:8]:
        print("    ", x)
raise SystemExit(1 if findings else 0)
