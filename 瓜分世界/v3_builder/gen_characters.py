"""history/characters: monarchs, heirs, party leaders and colonial governors. Tables: data/characters.py.

Writes common/history/characters/00_guafen_characters.txt and
localization/<lang>/replace/zz_guafen_characters_l_<lang>.yml (every scripted name has its own gfc_ key).

Runs after gen_countries_loc and gen_politics and reads their output, so that
  * a country whose subject type shares the overlord's ruler (personal union, patched crown lands) gets no
    ruler or heir of its own;
  * an heir is only written where the start-game laws make the country a monarchy.
The table is checked against the game files; any invalid key, date or double office stops the build.
"""
import glob
import os
import re
import unicodedata
import zlib

import guafen_config as cfg
import genlib
import catalog

MOD_DIR = cfg.MOD_DIR
T = genlib.load_data("characters")

START = (1938, 6, 24)
MONARCHY_LAWS = {"law_monarchy", "law_social_monarchy"}
BASES = (cfg.V3_DIR, cfg.ZTR_DIR)


# ---------------------------------------------------------------- what the other steps decided
def shared_ruler_tags():
    """Subjects whose subject type has use_overlord_ruler = yes."""
    types = genlib.load_db("subject_types", BASES + (MOD_DIR,))
    out = set()
    for tag, d in catalog.COUNTRIES.items():
        st = d.get("subject_type")
        if st and genlib.get(types.get("subject_type_" + st, []), "use_overlord_ruler") == "yes":
            out.add(tag)
    return out


def start_laws():
    """{tag: set of laws} from history/countries of the mod being built."""
    out = {}
    for fp in glob.glob(os.path.join(MOD_DIR, "common", "history", "countries", "*.txt")):
        for _, _, block in genlib.parse(genlib.read_text(fp)):
            if not isinstance(block, list):
                continue
            for k, _, v in block:
                if k and k.startswith("c:") and isinstance(v, list):
                    out.setdefault(k[2:], set()).update(
                        x.split(":")[-1] for kk, _, x in v if kk == "activate_law")
    return out


def is_monarchy(tag, laws):
    if tag in laws:
        return bool(laws[tag] & MONARCHY_LAWS)
    return catalog.COUNTRIES[tag]["gov"] == "monarchy"  # standalone run without history/countries


# ---------------------------------------------------------------- game keys
def game_keys():
    dna = set()
    for base in BASES:
        for fp in glob.glob(os.path.join(base, "common", "dna_data", "*.txt")):
            dna.update(re.findall(r"^\s*(dna_\w+)\s*=", genlib.read_text(fp), re.M))
    return {
        "culture": set(genlib.load_db("cultures", BASES)),
        "religion": set(genlib.load_db("religions", BASES)),
        "ideology": {k for k, v in genlib.load_db("ideologies", BASES).items()
                     if genlib.get(v, "character_ideology") == "yes"},
        "ig": set(genlib.load_db("interest_groups", BASES)),
        "trait": set(genlib.load_db("character_traits", BASES)),
        "dna": dna,
    }


def date_of(value):
    parts = str(value).split(".")
    return tuple(int(x) for x in parts) + (1,) * (3 - len(parts))


def check_person(p, keys):
    who = f"{p['first'][0]} {p['last'][0]} ({'/'.join(p['tags'])})"
    errs = []
    for tag in p["tags"]:
        if tag not in catalog.COUNTRIES:
            errs.append(f"{who}: unknown tag {tag}")
    for field in ("culture", "religion", "ideology", "ig"):
        if p[field] not in keys[field]:
            errs.append(f"{who}: unknown {field} {p[field]}")
    for field in ("alt_ig", "shared_ig", "colony_ig"):
        if field in p and p[field] not in keys["ig"]:
            errs.append(f"{who}: unknown {field} {p[field]}")
    for tr in p.get("traits", ()):
        if tr not in keys["trait"]:
            errs.append(f"{who}: unknown trait {tr}")
    if "dna" in p and p["dna"] not in keys["dna"]:
        errs.append(f"{who}: unknown dna {p['dna']}")
    born = date_of(p["born"])
    age = START[0] - born[0] - (START[1:] < born[1:])
    if born >= START:
        errs.append(f"{who}: born after the start date")
    if p["role"] != "heir" and age < 18:
        errs.append(f"{who}: {p['role']} aged {age}")
    if age > 95:
        errs.append(f"{who}: aged {age}")
    died = p.get("died")
    if died is not None:
        # a bare year is only unambiguous after the start year
        if isinstance(died, int):
            if died <= START[0]:
                errs.append(f"{who}: died {died}, give a full date or remove the person")
        elif date_of(died) <= START:
            errs.append(f"{who}: dead before the start date ({died})")
    for half in ("first", "last"):
        en, zh = p[half]
        if not en.strip() or not zh.strip() or not re.search(r"[\u4e00-\u9fff]", zh):
            errs.append(f"{who}: {half} name needs an English and a Chinese text")
    return errs


# ---------------------------------------------------------------- localisation keys
class Names:
    """One loc key per distinct (English, Chinese) pair, so that e.g. both kinds of 'Wang' stay apart."""

    def __init__(self):
        self.keys = {}
        self.used = set()

    def key(self, pair):
        if pair not in self.keys:
            ascii_name = unicodedata.normalize("NFKD", pair[0]).encode("ascii", "ignore").decode()
            base = "gfc_" + re.sub(r"[^A-Za-z0-9]+", "_", ascii_name).strip("_")
            k, i = base, 2
            while k in self.used:
                k, i = f"{base}_{i}", i + 1
            self.used.add(k)
            self.keys[pair] = k
        return self.keys[pair]

    def write(self):
        for lang, idx in (("simp_chinese", 1), ("english", 0)):
            lines = [f"l_{lang}:"] + [f' {k}: "{pair[idx]}"' for pair, k in self.keys.items()]
            genlib.write_utf8_bom(
                os.path.join(MOD_DIR, "localization", lang, "replace", f"zz_guafen_characters_l_{lang}.yml"),
                "\n".join(lines) + "\n")


# ---------------------------------------------------------------- who goes where
def assign(shared, laws):
    """{tag: [(office, person)]}; office = ruler / heir / leader / governor, plus notes for the log."""
    out, notes = {}, []
    for p in T.PEOPLE:
        for tag in p["tags"]:
            office, person = p["role"], p
            if office in ("ruler", "heir") and tag in shared:
                if office == "ruler" and "shared_ig" in p:
                    office, person = "leader", dict(p, ig=p["shared_ig"])
                    notes.append(f"{tag} shares its overlord's ruler: {p['first'][0]} {p['last'][0]} added as "
                                 f"{person['ig']} leader instead")
                else:
                    notes.append(f"{tag} shares its overlord's ruler: {office} {p['first'][0]} not written")
                    continue
            elif office == "ruler" and "colony_ig" in p and not is_monarchy(tag, laws):
                office, person = "leader", dict(p, ig=p["colony_ig"])
            elif office == "governor" and is_monarchy(tag, laws) and any(
                    "colony_ig" in q and tag in q["tags"] for q in T.PEOPLE):
                office = "leader"
            elif office == "heir" and not is_monarchy(tag, laws):
                if "alt_ig" in p:
                    office, person = "leader", dict(p, ig=p["alt_ig"])
                else:
                    level = "" if catalog.COUNTRIES[tag]["subject_type"] == "colony" else "WARNING "
                    notes.append(f"{level}{tag}: laws are not a monarchy, heir {p['first'][0]} not written")
                    continue
            elif office == "ruler" and p["tags"][0] != tag and not is_monarchy(tag, laws):
                notes.append(f"WARNING {tag}: shares the crown of {p['tags'][0]} but its laws are not a monarchy")
            out.setdefault(tag, []).append((office, person))
    return out, notes


def check_offices(by_tag):
    errs = []
    for tag, lst in by_tag.items():
        taken = {}
        for office, p in lst:
            slots = []
            if office in ("ruler", "governor"):
                slots.append("ruler")
            if office == "heir":
                slots.append("heir")
            if office in ("leader", "governor") or p.get("leads"):
                slots.append("leader of " + p["ig"])
            for slot in slots:
                if slot in taken:
                    errs.append(f"{tag}: two for {slot}: {taken[slot]} and {p['first'][0]} {p['last'][0]}")
                taken[slot] = f"{p['first'][0]} {p['last'][0]}"
    return errs


# ---------------------------------------------------------------- script
def character_block(office, p, tag, names):
    ruler = office in ("ruler", "governor")
    leads = office in ("leader", "governor") or p.get("leads", False)
    yn = lambda b: "yes" if b else "no"  # noqa: E731
    body = [f"first_name = {names.key(p['first'])}", f"last_name = {names.key(p['last'])}",
            f"historical = {yn(not p.get('invented'))}", f"female = {yn(p.get('female'))}"]
    if p.get("noble"):
        body.append("noble = yes")
    body += [f"culture = cu:{p['culture']}", f"religion = rel:{p['religion']}", f"birth_date = {p['born']}",
             f"interest_group = {p['ig']}", f"ideology = {p['ideology']}"]
    if "dna" in p:
        body.append(f"dna = {p['dna']}")
    if ruler:
        body.append("ruler = yes")
    if office == "heir":
        body.append("heir = yes")
    if leads:
        body.append("ig_leader = yes")
    if p.get("traits"):
        body.append("traits = { " + " ".join(p["traits"]) + " }")
    after = []
    if "flag" in p:
        after.append(f"set_variable = {p['flag']}")
    if "house" in p:
        after.append(f"set_variable = {{ name = dynasty_var value = flag:{p['house']} }}")
    if office == "governor" and catalog.COUNTRIES[tag]["subject_type"] == "colony":
        after.append("set_variable = { name = colonial_governor_term value = 0 }")  # vanilla governor rotation
    if after:
        body.append("on_created = { " + " ".join(after) + " }")
    return "\t\tcreate_character = {\n" + "".join(f"\t\t\t{x}\n" for x in body) + "\t\t}"


def filler_governors(by_tag, shared):
    """Colonies without a named governor: a metropolitan one with names from the game's culture lists."""
    loc = {}
    for lang in ("simp_chinese", "english"):
        loc[lang] = set()
        for fp in glob.glob(os.path.join(cfg.V3_DIR, "localization", lang, "*names_l_*.yml")):
            loc[lang].update(re.findall(r'^\s*([^\s:#]+):\d*\s*"', genlib.read_text(fp), re.M))
    known = loc["simp_chinese"] & loc["english"]
    cultures = genlib.load_db("cultures", BASES)
    out, used = [], set()
    for tag, d in sorted(catalog.COUNTRIES.items()):
        if d.get("subject_type") != "colony" or tag in shared:
            continue
        if any(office in ("ruler", "governor") for office, _ in by_tag.get(tag, [])):
            continue
        culture, religion = T.GOVERNOR_CULTURE[d["overlord"]]
        firsts = [n for n in genlib.words(cultures[culture], "male_common_first_names") if n in known]
        lasts = [n for n in genlib.words(cultures[culture], "common_last_names") if n in known]
        seed = zlib.crc32(tag.encode())
        i = seed % len(lasts)
        while lasts[i] in used:
            i = (i + 1) % len(lasts)
        used.add(lasts[i])
        born = f"{START[0] - 45 - seed % 18}.{1 + seed % 12}.{1 + seed % 28}"
        body = [f"first_name = {firsts[(seed >> 8) % len(firsts)]}", f"last_name = {lasts[i]}", "female = no",
                f"culture = cu:{culture}", f"religion = rel:{religion}", f"birth_date = {born}",
                "interest_group = ig_landowners", "ruler = yes", "ig_leader = yes",
                "on_created = { set_variable = { name = colonial_governor_term value = 0 } }"]
        out.append((tag, "\t\tcreate_character = {\n" + "".join(f"\t\t\t{x}\n" for x in body) + "\t\t}"))
    return out


def write_characters():
    keys = game_keys()
    errs = [e for p in T.PEOPLE for e in check_person(p, keys)]
    if errs:
        raise SystemExit("data/characters.py is invalid:\n  " + "\n  ".join(errs))
    shared, laws = shared_ruler_tags(), start_laws()
    by_tag, notes = assign(shared, laws)
    errs = check_offices(by_tag)
    if errs:
        raise SystemExit("data/characters.py gives an office twice:\n  " + "\n  ".join(errs))

    names = Names()
    blocks = {tag: [character_block(office, p, tag, names) for office, p in lst] for tag, lst in by_tag.items()}
    fillers = filler_governors(by_tag, shared)
    for tag, block in fillers:
        blocks.setdefault(tag, []).append(block)

    lines = ["CHARACTERS = {"]
    for tag in sorted(blocks):
        lines.append(f"\tc:{tag} ?= {{")
        lines += blocks[tag]
        lines.append("\t}")
    lines.append("}\n")
    genlib.write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "characters", "00_guafen_characters.txt"),
                          "\n".join(lines))
    names.write()

    for n in notes:
        print(n)
    for n in dict.fromkeys(p["note"] for lst in by_tag.values() for _, p in lst if "note" in p):
        print("choice:", n)
    rulers = {t for t, lst in by_tag.items() if any(o in ("ruler", "governor") for o, _ in lst)}
    rulers |= {t for t, _ in fillers}
    missing = sorted(set(catalog.COUNTRIES) - rulers - shared)
    if missing:
        print("WARNING countries without a scripted ruler:", " ".join(missing))
    total = sum(len(v) for v in blocks.values())
    print(f"Wrote 00_guafen_characters.txt ({total} characters in {len(blocks)} countries, "
          f"{len(fillers)} unnamed-colony governors, {len(names.keys)} name keys)")


def main():
    write_characters()


if __name__ == "__main__":
    main()
