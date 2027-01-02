"""Derive the two tables the generators read from the game + Tech & Res, into WORK_DIR:

  ztr_techs.json      {tech: {era, cat, reqs}}
  valid_pms_era5.json {building: {production_method_group: [pm, ...]}}  (PMs needing only era <= 5 techs)

The first version of these files came from unsaved one-off snippets that let a Tech & Res `INJECT:`
body overwrite the vanilla definition, so 44 injected techs lost their `era` and were dropped
(mechanical_tools, electrical_generation, telephone, combustion_engine, ...). Regenerated on every build.
"""
import json
import os
import re

import guafen_config as cfg
import genlib

MAX_PM_ERA = 5
# dropped by the old generator; a build without them is a regression
MUST_HAVE = (
    "atmospheric_engine", "mechanical_tools", "electrical_generation", "telephone", "combustion_engine",
    "mutual_funds", "zeppelins", "radio", "steam_turbine", "reinforced_concrete", "improved_fertilizer",
    "elevator", "carrier_tech", "chemical_bleaching",
)


def build_techs():
    out = {}
    for name, block in genlib.load_db("technology/technologies").items():
        eras = re.findall(r"era_(\d+)", " ".join(genlib.words(block, "era")))
        if not eras:
            continue
        cat = genlib.words(block, "category")
        out[name] = {
            "era": int(eras[-1]),
            "cat": cat[-1] if cat else "unknown",
            "reqs": list(dict.fromkeys(genlib.words(block, "unlocking_technologies"))),
        }
    return out


def build_valid_pms(techs):
    pmgs = genlib.load_db("production_method_groups")
    pms = genlib.load_db("production_methods")
    result = {}
    for bname, block in genlib.load_db("buildings").items():
        groups = {}
        for g in dict.fromkeys(genlib.words(block, "production_method_groups")):
            ok = []
            for pm in genlib.words(pmgs.get(g, []), "production_methods"):
                if pm not in pms:
                    continue
                eras = [techs.get(t, {"era": 1})["era"] for t in genlib.words(pms[pm], "unlocking_technologies")]
                if max(eras, default=1) <= MAX_PM_ERA:
                    ok.append(pm)
            if ok:
                groups[g] = ok
        result[bname] = groups
    return result


def main():
    os.makedirs(cfg.WORK_DIR, exist_ok=True)
    techs = build_techs()
    missing = [t for t in MUST_HAVE if t not in techs]
    if missing:
        raise SystemExit(f"tech table lost entries again: {missing}")
    bad_reqs = sorted({r for v in techs.values() for r in v["reqs"] if r not in techs})
    if bad_reqs:
        print("WARNING prerequisites without a definition:", bad_reqs)
    pms = build_valid_pms(techs)
    for fn, data in (("ztr_techs.json", techs), ("valid_pms_era5.json", pms)):
        with open(os.path.join(cfg.WORK_DIR, fn), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
    print(f"ztr_techs.json: {len(techs)} techs; valid_pms_era5.json: {len(pms)} buildings")


if __name__ == "__main__":
    main()
