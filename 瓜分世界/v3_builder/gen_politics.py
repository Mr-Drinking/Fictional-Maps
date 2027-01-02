"""history/countries (technology, laws, ruling groups, institution levels) and government types.
Tables: data/politics.py; institution levels come from data/econ_*.json. Taxes, wage levels and
treasuries are written by gen_econ.py (common/history/countries/01_guafen_economy.txt).

Other generators may import tech_sets(), laws_for(), valid_laws() and institutions_for()
(all read-only).
"""
import json
import os

import guafen_config as cfg
import genlib
import catalog
import econ_pops
import scriptedit

MOD_DIR = cfg.MOD_DIR
T = genlib.load_data("politics")

VOTING_LAWS = ("law_landed_voting", "law_wealth_voting", "law_census_voting", "law_universal_suffrage")
REPUBLIC_LAWS = ("law_presidential_republic", "law_parliamentary_republic")
_cache = {}


def _techs():
    if "techs" not in _cache:
        with open(os.path.join(cfg.WORK_DIR, "ztr_techs.json"), encoding="utf-8") as f:
            _cache["techs"] = json.load(f)
    return _cache["techs"]


def _laws():
    if "laws" not in _cache:
        _cache["laws"] = {k: v for k, v in genlib.load_db("laws").items() if k.startswith("law_")}
    return _cache["laws"]


def _close_prereqs(seed):
    techs = _techs()
    out = set(seed)
    changed = True
    while changed:
        changed = False
        for t in list(out):
            for r in techs.get(t, {}).get("reqs", []):
                if r in techs and r not in out:
                    out.add(r)
                    changed = True
    return sorted(out)


def tech_sets():
    """{tier 1..5: sorted tech list}, closed over all prerequisites in V3 + Tech & Res."""
    techs = _techs()

    def up_to(era, extra=()):
        return _close_prereqs([t for t, v in techs.items() if v["era"] <= era] + [t for t in extra if t in techs])

    t1 = _close_prereqs(
        [t for t, v in techs.items() if v["era"] <= 5 and t not in T.EXCLUDED_ERA5]
        + [t for t in T.EARLY_ERA6_TIER1 if t in techs]
    )
    t2 = _close_prereqs(
        [t for t, v in techs.items() if v["era"] <= 4]
        + [t for t, v in techs.items() if v["era"] == 5 and t not in T.EXCLUDED_ERA5 and t not in T.TIER2_SKIPPED_ERA5]
        + [t for t in T.EARLY_ERA6_TIER2 if t in techs]
    )
    return {1: t1, 2: t2, 3: up_to(4, T.TIER3_EXTRA), 4: up_to(3, T.TIER4_EXTRA), 5: up_to(2, T.TIER5_EXTRA)}


def country_techs(tag, tier, sets=None):
    sets = sets or tech_sets()
    extra = T.COUNTRY_EXTRA_TECH.get(tag)
    return _close_prereqs(sets[tier] + list(extra)) if extra else sets[tier]


def valid_laws():
    return set(_laws())


def profile_for(tag, d):
    """(profile name, override) of one catalog entry."""
    if tag in T.COUNTRY_LAWS:
        return T.COUNTRY_LAWS[tag]
    if d["subject_type"] == "colony":
        return T.COLONY_PROFILE_BY_TIER[d["tech_tier"]], T.COLONY_OVERRIDES.get(tag, "")
    raise SystemExit(f"data/politics.py has no law profile for {tag} ({d['subject_type']})")


def _group(law):
    return genlib.get(_laws()[law], "group").replace("lawgroup_", "")


def laws_for(tag, d, valid):
    """Laws activated at game start for one catalog entry, in activation order."""
    profile, override = profile_for(tag, d)
    chosen = {}
    for text in (T.BASE, T.GRID_LAW if d["tech_tier"] in T.GRID_TIERS else "", T.PROFILES[profile], override):
        for name in text.split():
            law = "law_" + name
            if law not in valid:
                raise SystemExit(f"{tag}: unknown law {law}")
            chosen[_group(law)] = law
    unknown = set(chosen) - set(T.GROUP_ORDER)
    if unknown:
        raise SystemExit(f"{tag}: law groups missing from GROUP_ORDER: {sorted(unknown)}")
    return [chosen[g] for g in T.GROUP_ORDER if g in chosen]


def check_laws(tag, laws, techs):
    """Problems the engine would report as 'not permitted to retain law'."""
    db = _laws()
    have = set(laws) | {genlib.get(db[x], "parent") for x in laws if genlib.get(db[x], "parent")}
    out = []
    for law in laws:
        block = db[law]
        miss = [t for t in genlib.words(block, "unlocking_technologies") if t not in techs]
        if miss:
            out.append(f"{tag}: {law} needs technology {miss}")
        bad = [x for x in genlib.words(block, "disallowing_laws") if x in have]
        if bad:
            out.append(f"{tag}: {law} is disallowed by {bad}")
        need = genlib.words(block, "unlocking_laws")
        if need and not set(need) & have:
            out.append(f"{tag}: {law} needs one of {need}")
    return out


def institutions_for(tag):
    """Institutions that the starting laws of `tag` give access to."""
    d = catalog.COUNTRIES[tag]
    return sorted({genlib.get(_laws()[x], "institution") for x in laws_for(tag, d, valid_laws())
                   if genlib.get(_laws()[x], "institution")})


def institution_levels():
    """1938 levels of the economy tables (only institutions the starting laws give), then hand overrides."""
    if "levels" in _cache:
        return _cache["levels"]
    out = {}
    for tag, c in econ_pops.load_tables()[1].items():
        if tag in catalog.COUNTRIES:
            have = set(institutions_for(tag))
            out[tag] = {i: max(1, min(5, n)) for i, n in c.get("institutions", {}).items() if i in have and n > 0}
    for tag, v in T.INSTITUTION_LEVELS.items():
        out.setdefault(tag, {}).update(v)
    path = os.path.join(cfg.DATA_DIR, "institutions.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:
            for tag, v in json.load(f).items():
                if not tag.startswith("_"):
                    out.setdefault(tag, {}).update(v)
    bad = [f"{tag}: {i}" for tag, v in out.items() for i in v
           if tag not in catalog.COUNTRIES or i not in institutions_for(tag)]
    if bad:
        raise SystemExit("institution levels without an enabling law (or unknown tag): " + ", ".join(bad))
    _cache["levels"] = out
    return out


def ruler_groups():
    """{tag: interest group of the scripted head of state}, read from the characters table."""
    out = {}
    try:
        people = genlib.load_data("characters").PEOPLE
    except (OSError, AttributeError) as e:
        print("WARNING ruling groups not matched to rulers:", e)
        return out
    for p in people:
        if p.get("role") == "ruler":
            for tag in p["tags"]:
                out[tag] = p["ig"].replace("ig_", "", 1)
    return out


def ruling_for(tag, d, laws, rulers):
    profile = profile_for(tag, d)[0]
    base = T.RULING.get(tag) or T.RULING_BY_PROFILE.get(profile) or T.RULING_DEFAULT
    ig = rulers.get(tag)
    if ig and set(laws) & set(REPUBLIC_LAWS):
        # Logged by the game: a parliamentary head of government must lead the strongest ruling
        # group, a president only has to lead his own group (and be in government).
        if "law_parliamentary_republic" in laws and set(laws) & set(VOTING_LAWS):
            return (ig,)
        if ig not in base:
            return base + (ig,)
    return base


def write_countries():
    sets = tech_sets()
    valid = valid_laws()
    rulers = ruler_groups()
    levels = institution_levels()
    problems = []

    lines = ["COUNTRIES = {"]
    for tag, d in sorted(catalog.COUNTRIES.items()):
        techs = country_techs(tag, d["tech_tier"], sets)
        laws = laws_for(tag, d, valid)
        problems += check_laws(tag, laws, set(techs))
        lines.append(f"\tc:{tag} ?= {{")
        for t in techs:
            lines.append(f"\t\tadd_technology_researched = {t}")
        for lw in laws:
            lines.append(f"\t\tactivate_law = law_type:{lw}")
        for inst, level in sorted(levels.get(tag, {}).items()):
            lines.append("\t\tset_institution_investment_level = {")
            lines.append(f"\t\t\tinstitution = {inst}")
            lines.append(f"\t\t\tlevel = {level}")
            lines.append("\t\t}")
        # canal surveys, government type switches
        for var in T.COUNTRY_VARIABLES.get(tag, []):
            lines.append(f"\t\tset_variable = {var}")
        if set(laws) & set(VOTING_LAWS) and d["subject_type"] != "colony":
            lines.append(f"\t\tset_next_election_date = {T.ELECTION_DATES.get(tag, T.ELECTION_DATE_DEFAULT)}")
        for ig in ruling_for(tag, d, laws, rulers):
            lines.append(f"\t\tig:ig_{ig} ?= {{ add_ruling_interest_group = yes }}")
        lines.append("\t}")
    lines.append("}\n")
    if problems:
        raise SystemExit("invalid law sets:\n  " + "\n  ".join(problems))
    genlib.write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "countries", "00_guafen_countries.txt"), "\n".join(lines))
    print(f"Wrote 00_guafen_countries.txt ({len(catalog.COUNTRIES)} countries)")
    print("  Tech counts:", {k: len(v) for k, v in sets.items()})


def write_government_types():
    defs, _, files = scriptedit.definitions("common/government_types")
    out = ["# vanilla government types with the conditions changed for this scenario", ""]
    for key, rule in T.GOV_OVERRIDES.items():
        if key not in defs:
            raise SystemExit(f"government type {key} no longer exists")
        text = genlib.read_text(files[defs[key][0]])
        _, start, bo, bc = next(b for b in scriptedit.blocks(text) if b[0] == defs[key][1])
        block = "REPLACE:" + key + " = " + text[bo:bc + 1]
        for old, new in rule.get("swap", []):
            if block.count(old) != 1:
                raise SystemExit(f"{key}: expected exactly one {old!r} in the vanilla definition")
            block = block.replace(old, new)
        extra = ["always = no"] if rule.get("never") else []
        extra += [f"NOT = {{ c:{tag} ?= this }}" for tag in rule.get("exclude", ())]
        extra += [f"NOT = {{ {trigger} }}" for trigger in rule.get("unless", [])]
        bo2 = block.index("{")
        for line in extra:
            block = scriptedit.add_to_child(block, bo2, scriptedit.close_of(scriptedit.mask(block), bo2), "possible", line)
        out += [block, ""]
    out.append(T.NEW_GOV_TYPES)
    genlib.write_utf8_bom(os.path.join(MOD_DIR, "common", "government_types", "zz_guafen_government_types.txt"),
                          "\n".join(out))
    print(f"Wrote government types ({len(T.GOV_OVERRIDES)} overrides, 3 new)")


def main():
    write_countries()
    write_government_types()
    genlib.write_loc("politics", getattr(T, "LOC_ZH", None), getattr(T, "LOC_EN", None))


if __name__ == "__main__":
    main()
