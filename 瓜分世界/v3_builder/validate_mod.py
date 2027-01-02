"""Hard static validator for guafen_1938 against Victoria 3 1.15.3 + Tech & Res: a failure stops the build.

Checks the folder in GUAFEN_MOD_DIR (needs carved_provinces.json in GUAFEN_WORK_DIR).
Rule-level findings (tech / law / resource requirements ...) are in validate_extra.py.
"""
import collections
import glob
import json
import os
import re
import sys

import numpy as np
from PIL import Image

import guafen_config as cfg
import genlib
import catalog

Image.MAX_IMAGE_PIXELS = None

V3_DIR = cfg.V3_DIR
ZTR_DIR = cfg.ZTR_DIR
MOD_DIR = cfg.MOD_DIR


def ids(sub, bases=None):
    return set(genlib.load_db(sub, bases))


def history(folder):
    """Concatenated text of every common/history/<folder>/*.txt of the mod, comments removed."""
    out = []
    for fp in sorted(glob.glob(os.path.join(MOD_DIR, "common", "history", folder, "*.txt"))):
        out.append("\n".join(line.split("#")[0] for line in genlib.read_text(fp).splitlines()))
    return "\n".join(out)


def main():
    errors = []
    # 1. Brace balance in all .txt files inside guafen_1938
    for root, _, files in os.walk(MOD_DIR):
        for fn in files:
            if fn.endswith(".txt"):
                p = os.path.join(root, fn)
                clean = "\n".join(line.split("#")[0] for line in genlib.read_text(p).splitlines())
                d = clean.count("{") - clean.count("}")
                if d != 0:
                    errors.append(f"BRACE MISMATCH ({d}): {os.path.relpath(p, MOD_DIR)}")

    # 2. Check metadata.json valid JSON
    with open(os.path.join(MOD_DIR, ".metadata", "metadata.json"), encoding="utf-8") as f:
        json.load(f)

    # 3. Check provinces.png vs state_regions + default.map + province_terrains
    arr = np.array(Image.open(os.path.join(MOD_DIR, "map_data", "provinces.png")).convert("RGB"))
    code = (arr[:, :, 0].astype(np.uint32) << 16) | (arr[:, :, 1].astype(np.uint32) << 8) | arr[:, :, 2].astype(np.uint32)
    img_provs = {f"X{int(v):06X}" for v in np.unique(code)}

    dm = genlib.read_text(os.path.join(V3_DIR, "map_data", "default.map"))
    water_provs = {p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", dm)}

    sr_provs = {}
    sr_hubs = {}
    for base in (os.path.join(V3_DIR, "map_data", "state_regions"), os.path.join(MOD_DIR, "map_data", "state_regions")):
        for fp in glob.glob(os.path.join(base, "*.txt")):
            if "99_seas" in fp:
                continue
            t = genlib.read_text(fp)
            for m in re.finditer(r"^(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
                st, body = m.group(1), m.group(2)
                ps = [p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", re.search(r"provinces\s*=\s*\{([^}]*)\}", body).group(1))]
                sr_provs[st] = ps
                sr_hubs[st] = re.findall(r"\b(?:city|port|farm|mine|wood)\s*=\s*\"?(x[0-9A-Fa-f]{6})\"?", body)

    all_sr_provs = set()
    for st, ps in sr_provs.items():
        if len(ps) != len(set(ps)):
            errors.append(f"DUPLICATE PROV in state_region {st}")
        for h in sr_hubs[st]:
            if h.upper() not in set(ps):
                errors.append(f"HUB {h} missing from {st}")
            if h.upper() not in img_provs:
                errors.append(f"HUB {h} missing from provinces.png in {st}")
        all_sr_provs.update(ps)

    unmapped = img_provs - all_sr_provs - water_provs
    if unmapped:
        errors.append(f"UNMAPPED PIXELS in provinces.png ({len(unmapped)}): {sorted(unmapped)[:10]}")
    missing_from_img = all_sr_provs - img_provs
    if missing_from_img:
        errors.append(f"STATE_REGION provs missing from provinces.png ({len(missing_from_img)}): {sorted(missing_from_img)[:10]}")

    terr_txt = genlib.read_text(os.path.join(MOD_DIR, "map_data", "province_terrains.txt"))
    terr_provs = {p.upper() for p in re.findall(r"^(x[0-9A-Fa-f]{6})\s*=", terr_txt, re.M)}
    with open(os.path.join(cfg.WORK_DIR, "carved_provinces.json"), encoding="utf-8") as f:
        carved_meta = json.load(f)
    missing_terr = {v["hex"].upper() for v in carved_meta.values()} - terr_provs
    if missing_terr:
        errors.append(f"Missing terrain entries: {missing_terr}")

    # 4. Check history/states exact province match
    st_txt = history("states")
    seen_st_provs = set()
    dup_st_provs = []
    for m in re.finditer(r"s:(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\t\}", st_txt, re.M | re.S):
        st = m.group(1)
        ps = [p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", m.group(2))]
        if set(ps) != set(sr_provs.get(st, [])):
            errors.append(f"00_states mismatch in {st}: {len(ps)} vs {len(sr_provs.get(st, []))}")
        for p in ps:
            if p in seen_st_provs:
                dup_st_provs.append(p)
            seen_st_provs.add(p)
    if dup_st_provs:
        errors.append(f"Duplicate provinces in 00_states: {dup_st_provs[:10]}")

    # 5. Check buildings, PMs, techs, laws, cultures, religions, unit types, ship types, treaty articles
    bases = (V3_DIR, ZTR_DIR, MOD_DIR)
    valid_pr = set()
    for base in bases:
        for fp in glob.glob(os.path.join(base, "common", "power_bloc_principle_groups", "*.txt")):
            valid_pr.update(re.findall(r"(principle_[a-z0-9_]+)", genlib.read_text(fp)))

    def check(label, folder, pattern, valid):
        bad = sorted(set(re.findall(pattern, history(folder))) - valid)
        if bad:
            errors.append(f"BAD {label}: {bad}")

    check("BUILDINGS", "buildings", r'building\s*=\s*"?(building_[a-zA-Z0-9_]+)', ids("buildings", bases))
    pm_defs = ids("production_methods", bases)
    used_pms = set()
    for block in re.findall(r"activate_production_methods\s*=\s*\{([^}]*)\}", history("buildings")):
        used_pms.update(re.findall(r'[^\s"]+', block))
    if used_pms - pm_defs:
        errors.append(f"BAD PMs: {sorted(used_pms - pm_defs)}")
    check("TECHS", "countries", r"add_technology_researched\s*=\s*([\w\-]+)", ids("technology/technologies", bases))
    check("LAWS", "countries", r"activate_law\s*=\s*law_type:(\w+)", ids("laws", bases))
    check("POP CULTURES", "pops", r"culture\s*=\s*([a-z0-9_]+)", ids("cultures", bases))
    check("POP RELIGIONS", "pops", r"religion\s*=\s*([a-z0-9_]+)", ids("religions", bases))
    check("UNIT TYPES", "military_formations", r"unit_type:(\w+)", ids("combat_unit_types", bases))
    check("SHIP TYPES", "military_formations", r"ship_type:(\w+)", ids("ship_types", bases))
    check("TREATY ARTICLES", "treaties", r"article\s*=\s*(\w+)", ids("treaty_articles", bases))
    check("PB IDENTITIES", "power_blocs", r"identity\s*=\s*(\w+)", ids("power_bloc_identities", bases))
    check("PB PRINCIPLES", "power_blocs", r"(?:principle|add_principle)\s*=\s*(\w+)", valid_pr)
    check("IDEOLOGIES", "characters", r"ideology\s*=\s*(\w+)", ids("ideologies", bases))
    check("CHAR CULTURES", "characters", r"culture\s*=\s*cu:(\w+)", ids("cultures", bases))
    check("CHAR RELIGIONS", "characters", r"religion\s*=\s*rel:(\w+)", ids("religions", bases))

    # 6. Check all c:TAG references exist in catalog
    valid_tags = set(catalog.COUNTRIES)
    for fp in sorted(glob.glob(os.path.join(MOD_DIR, "common", "history", "**", "*.txt"), recursive=True)):
        txt = "\n".join(line.split("#")[0] for line in genlib.read_text(fp).splitlines())
        bad_tags = sorted(set(re.findall(r"\bc:([A-Z0-9_]+)", txt)) - valid_tags)
        if bad_tags:
            errors.append(f"UNKNOWN TAGS in {os.path.relpath(fp, MOD_DIR)}: {bad_tags}")

    # 7. Renamed tags must stay free in the base game and Tech & Res; the colliding old ones must not return
    base_tags = ids("country_definitions")
    clash = sorted(set(catalog.TAG_RENAMES.values()) & base_tags)
    if clash:
        errors.append(f"RENAMED TAGS collide with vanilla / Tech & Res countries: {clash}")
    back = sorted(set(catalog.TAG_RENAMES) & valid_tags)
    if back:
        errors.append(f"COLLIDING OLD TAGS in catalog (see catalog.TAG_RENAMES): {back}")

    # 8. No localisation key may be defined twice by the mod's own files (same language)
    keys = collections.defaultdict(list)
    for fp in glob.glob(os.path.join(MOD_DIR, "localization", "**", "*.yml"), recursive=True):
        lang = re.search(r"_l_(\w+)\.yml$", fp)
        for k in re.findall(r'^\s*([^\s:#]+):\d*\s*"', genlib.read_text(fp), re.M):
            keys[(lang.group(1) if lang else "?", k)].append(os.path.basename(fp))
    dup = {k: v for k, v in keys.items() if len(v) > 1}
    if dup:
        errors.append(f"DUPLICATE LOC KEYS ({len(dup)}): {sorted(dup.items())[:8]}")

    # 9. Both canals exist from the start: a strait is only open while its canal building exists
    for canal in ("building_suez_canal", "building_panama_canal"):
        if canal not in history("buildings"):
            errors.append(f"MISSING CANAL: {canal} is not created in history/buildings")

    # 10. An event option must not reuse the key of the event's title, description or flavour text
    for fp in glob.glob(os.path.join(MOD_DIR, "events", "guafen*.txt")):
        for name, _, block in genlib.parse(genlib.read_text(fp)):
            if not isinstance(block, list):
                continue
            texts = {genlib.get(block, k) for k in ("title", "desc", "flavor")}
            clash = sorted(texts & {genlib.get(v, "name") for k, _, v in block if k == "option"})
            if clash:
                errors.append(f"EVENT OPTION reuses a text key in {name}: {clash}")

    print("=== STATIC VALIDATION RESULT ===")
    print(f"Provinces in PNG: {len(img_provs)}, State regions: {len(sr_provs)}, Land provs: {len(all_sr_provs)}, Water provs: {len(water_provs)}")
    if errors:
        print(f"FAILED with {len(errors)} errors:")
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)
    else:
        print("ALL CHECKS PASSED! ZERO ERRORS!")


if __name__ == "__main__":
    main()
