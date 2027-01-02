"""history/military_formations and the starting commanders. Sizes come from gen_econ.py
(WORK_DIR/econ_military.json: armies matching the barracks 1:1, fleets matching the naval bases);
names and commanders from data/military.py."""
import glob
import json
import os
import re

import guafen_config as cfg
import genlib
import catalog

V3_DIR = cfg.V3_DIR
MOD_DIR = cfg.MOD_DIR
T = genlib.load_data("military")

CN_NUMBERS = ["零", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二", "十三", "十四", "十五", "十六",
              "十七", "十八", "十九", "二十"]


def state_to_strategic_region():
    out = {}
    for fp in glob.glob(os.path.join(V3_DIR, "common", "strategic_regions", "*.txt")):
        txt = open(fp, encoding="utf-8-sig").read()
        for m in re.finditer(r"^(region_[a-z_]+)\s*=\s*\{(.*?)^\}", txt, re.M | re.S):
            sm = re.search(r"states\s*=\s*\{([^}]*)\}", m.group(2), re.S)
            if sm:
                for st in re.findall(r"STATE_[A-Z0-9_]+", sm.group(1)):
                    out[st] = m.group(1)
    return out


def army_name(tag, d):
    """(zh, en) shown for the army `<tag>_1st_Army`, built on the country adjective of data/loc_names.py."""
    adj_zh, adj_en = genlib.load_data("loc_names").TEXT[tag][:2]
    if d.get("condominium"):
        return "共管区守备队", "Condominium Garrison"
    if d["overlord"] is None:
        return f"{adj_zh}陆军", f"{adj_en} Army"
    if d["subject_type"] == "colony":
        return f"{adj_zh}驻军", f"{adj_en} Garrison"
    return f"{adj_zh}军", f"{adj_en} Army"


def region_label(tag, region, special):
    return special.get((tag, region)) or T.REGION_LABEL.get(region, ("海外", "Overseas"))


def write_military(plan):
    """Returns the localisation (zh, en) of the formation names."""
    loc_zh, loc_en = {}, {}
    adjectives = genlib.load_data("loc_names").TEXT
    lines = ["MILITARY_FORMATIONS = {"]
    armies = fleets = battalions = ships = 0
    for tag in sorted(set(plan["armies"]) | set(plan["fleets"])):
        d = catalog.COUNTRIES[tag]
        lines.append(f"\tc:{tag} ?= {{")
        for i, (region, units) in enumerate(plan["armies"].get(tag, [])):
            key = f"{tag}_1st_Army" if i == 0 else f"{tag}_Army_{i + 1}"
            zh, en = army_name(tag, d)
            if i:
                label_zh, label_en = region_label(tag, region, T.ARMY_LABEL)
                zh = f"{adjectives[tag][0]}{label_zh}集团军"
                en = f"{adjectives[tag][1]} {label_en} Army Group"
                if zh in loc_zh.values():
                    zh, en = f"{zh}（{CN_NUMBERS[min(i + 1, 20)]}）", f"{en} {i + 1}"
            loc_zh[key], loc_en[key] = zh, en
            lines += ["\t\tcreate_military_formation = {", "\t\t\ttype = army", f"\t\t\thq_region = sr:{region}",
                      f'\t\t\tname = "{key}"']
            for state, unit, count in units:
                lines.append(f"\t\t\tcombat_unit = {{ type = unit_type:{unit} state_region = s:{state} count = {count} }}")
                battalions += count
            lines.append("\t\t}")
            armies += 1
        main = T.FLEETS.get(tag)
        for i, (region, squadron) in enumerate(plan["fleets"].get(tag, [])):
            adj_zh, adj_en = adjectives[tag][:2]
            zh, en = (main[2], main[3]) if main else (f"{adj_zh}海军", f"{adj_en} Navy")
            key = main[0] if main else f"{tag}_Navy"
            if i:
                label_zh, label_en = region_label(tag, region, T.FLEET_LABEL)
                key = f"{key}_{i + 1}"
                zh, en = f"{adj_zh}{label_zh}舰队", f"{adj_en} {label_en} Fleet"
            loc_zh[key], loc_en[key] = zh, en
            lines += ["\t\tcreate_military_formation = {", "\t\t\ttype = fleet", f"\t\t\thq_region = sr:{region}",
                      f'\t\t\tname = "{key}"']
            for ship, count in squadron:
                lines.append(f"\t\t\tship = {{ type = ship_type:{ship} count = {count} }}")
                ships += count
            lines.append("\t\t}")
            fleets += 1
        lines.append("\t}")
    lines.append("}\n")
    genlib.write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "military_formations", "00_guafen_military.txt"), "\n".join(lines))
    print(f"Wrote 00_guafen_military.txt ({armies} armies with {battalions} battalions, {fleets} fleets with {ships} ships)")
    return loc_zh, loc_en


def write_commanders(plan):
    loc_zh, loc_en = {}, {}
    lines = ["CHARACTERS = {"]
    count = 0
    for tag, people in sorted(T.COMMANDERS.items()):
        hq = {G: [r for r, _ in plan[k].get(tag, [])] for G, k in (("general", "armies"), ("admiral", "fleets"))}
        used = {"general": 0, "admiral": 0}
        lines.append(f"\tc:{tag} ?= {{")
        for i, (kind, first, last, born, culture, religion, rank) in enumerate(people):
            if not hq[kind]:
                continue
            region = hq[kind][used[kind] % len(hq[kind])]
            used[kind] += 1
            keys = []
            for part, (en, zh) in (("first", first), ("last", last)):
                key = f"gfm_{tag}_{i}_{part}"
                loc_en[key], loc_zh[key] = en, zh
                keys.append(key)
            lines += ["\t\tcreate_character = {", f"\t\t\tfirst_name = {keys[0]}", f"\t\t\tlast_name = {keys[1]}",
                      "\t\t\thistorical = yes", f"\t\t\tbirth_date = {born}", f"\t\t\tis_{kind} = yes",
                      f"\t\t\tcommander_rank = commander_rank_{rank}", f"\t\t\thq = {region}",
                      f"\t\t\tculture = cu:{culture}", f"\t\t\treligion = rel:{religion}",
                      "\t\t\tinterest_group = ig_armed_forces", "\t\t\tideology = ideology_moderate", "\t\t}"]
            count += 1
        lines.append("\t}")
    lines.append("}\n")
    genlib.write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "characters", "01_guafen_commanders.txt"), "\n".join(lines))
    print(f"Wrote 01_guafen_commanders.txt ({count} commanders)")
    return loc_zh, loc_en


def main():
    with open(os.path.join(cfg.WORK_DIR, "econ_military.json"), encoding="utf-8") as f:
        plan = json.load(f)
    zh, en = write_military(plan)
    czh, cen = write_commanders(plan)
    genlib.write_loc("military", {**zh, **czh}, {**en, **cen})


if __name__ == "__main__":
    main()
