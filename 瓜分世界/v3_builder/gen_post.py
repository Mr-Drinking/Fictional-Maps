"""Keeping the world as drawn while the AI runs it (runs last).

The AI keeps its peacetime army: Tech & Res caps the AI's wanted army at four units per state, so the
table armies (Italy 300 battalions) were disbanded down to a quarter.
(What the AI may annex or unify is set in diplo_rules.py.)

As in gen_suppress, the files that hold the definitions are copied from the game / Tech & Res, edited, and
written under the same relative path, so every build starts from the current sources.
"""
import os
import re

import guafen_config as cfg
import genlib
import catalog
import scriptedit
import gen_connectivity

MOD_DIR = cfg.MOD_DIR

# share of the starting army the AI does not go below
FLOOR_SOVEREIGN = 0.9
FLOOR_SUBJECT = 0.8


def starting_armies():
    path = os.path.join(MOD_DIR, "common", "history", "military_formations", "00_guafen_military.txt")
    text = genlib.read_text(path)
    armies = {}
    for _, _, bo, bc in scriptedit.blocks(text):           # MILITARY_FORMATIONS
        for key, _, o, c in scriptedit.blocks(text, bo + 1, bc):
            m = re.match(r"c:(\w+)", key)
            if m:
                armies[m.group(1)] = armies.get(m.group(1), 0) + sum(
                    int(x) for x in re.findall(r"combat_unit\s*=\s*\{[^}]*?count\s*=\s*(\d+)", text[o:c]))
    return armies


def army_floor():
    sub = "common/script_values"
    defs, _, files = scriptedit.definitions(sub)
    rel, written = defs["wanted_army_size_script_value"]
    text = genlib.read_text(files[rel])
    _, _, bo, bc = [b for b in scriptedit.blocks(text) if b[0] == written][-1]
    floor = "\t# guafen: keep the peacetime army of the 1938 tables\n" \
            "\tif = { limit = { has_variable = guafen_army_floor } min = var:guafen_army_floor }\n"
    genlib.write_utf8_bom(os.path.join(MOD_DIR, *sub.split("/"), *rel.split("/")), text[:bc] + floor + text[bc:])

    lines = ["GLOBAL = {"]
    n = 0
    for tag, men in sorted(starting_armies().items()):
        d = catalog.COUNTRIES[tag]
        value = int(men * (FLOOR_SOVEREIGN if d["overlord"] is None else FLOOR_SUBJECT))
        if value < 1:
            continue
        lines.append(f"\tc:{tag} ?= {{ set_variable = {{ name = guafen_army_floor value = {value} }} }}")
        n += 1
    lines.append("}\n")
    if not n:
        raise SystemExit("no starting armies found in 00_guafen_military.txt")
    genlib.write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "global", "zz_guafen_army_floor.txt"), "\n".join(lines))
    print(f"AI army floor set for {n} countries")


def main():
    army_floor()
    gen_connectivity.main()   # ports so that no state is cut off from its market (reads the finished mod)
