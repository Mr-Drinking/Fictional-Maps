"""Switch off game and Tech & Res content that contradicts this world. Tables: data/suppress.py.

Method: the file that holds the definition in effect is copied from the installed game or Tech & Res,
`always = no` is put into the targeted objects, and the copy is written under the same relative path,
so it replaces the original file. Objects stay defined (no unknown-key errors), everything else in the
file stays as it was, and every build starts again from the current game files.

Journal entries are treated more strictly: the engine evaluates every line of their triggers while a
player merely looks at a country, so the whole trigger is replaced, and comparisons with a country that
does not exist here (`c:CHI = THIS`, an "unset scope" error each time) are made tolerant (`?=`) everywhere.
"""
import os
import re

import guafen_config as cfg
import genlib
import catalog
import scriptedit

MOD_DIR = cfg.MOD_DIR
T = genlib.load_data("suppress")

EVENT_ID = re.compile(r"^[A-Za-z0-9_\-]+\.\d+$")

# journal entry triggers the engine evaluates for countries that merely look at the entry
JE_TRIGGERS = ("is_shown_in_lobby", "is_shown_when_inactive", "possible", "should_be_involved",
               "should_show_when_not_involved", "disable_evaluation")
MISSING_LEFT = re.compile(r"\bc:([A-Z0-9_]{3})(\s*)=(?!=)")
MISSING_RIGHT = re.compile(r"(?<![\w:.?!<>])(this|THIS|root|ROOT)\s*=\s*c:([A-Z0-9_]{3})\b(?![.:])")


def names(text):
    return list(dict.fromkeys(w for line in text.splitlines() for w in line.split("#")[0].split()))


class Edits:
    """Copies of the source files under one folder, edited in memory."""

    def __init__(self, sub):
        self.sub = sub
        self.defs, self.injected, self.files = scriptedit.definitions(sub)
        self.text = {}

    def get(self, rel):
        if rel not in self.text:
            self.text[rel] = genlib.read_text(self.files[rel])
        return self.text[rel]

    def block(self, rel, written):
        found = [b for b in scriptedit.blocks(self.get(rel)) if b[0] == written]
        if not found:
            raise SystemExit(f"{self.sub}/{rel}: {written} not found")
        return found[-1]

    def add(self, rel, written, child, line):
        _, _, bo, bc = self.block(rel, written)
        self.text[rel] = scriptedit.add_to_child(self.get(rel), bo, bc, child, line)

    def empty(self, rel, written):
        _, _, bo, bc = self.block(rel, written)
        self.text[rel] = scriptedit.empty_block(self.get(rel), bo, bc)

    def locate(self, key):
        if key not in self.defs:
            raise SystemExit(f"{self.sub}: {key} no longer exists, update data/suppress.py")
        return self.defs[key]

    def write(self):
        for rel, text in self.text.items():
            genlib.write_utf8_bom(os.path.join(MOD_DIR, *self.sub.split("/"), *rel.split("/")), text)
        return len(self.text)


def disable(sub, keys, children):
    e = Edits(sub)
    for key in keys:
        rel, written = e.locate(key)
        for child in children:
            e.add(rel, written, child, "always = no")
        # an INJECT elsewhere that re-adds one of the triggers would undo the edit
        for other in e.injected.get(key, []):
            for k, _, bo, bc in scriptedit.blocks(e.get(other)):
                if k.endswith(":" + key) and any(c[0] in children for c in scriptedit.blocks(e.get(other), bo + 1, bc)):
                    raise SystemExit(f"{sub}/{other} injects a trigger into {key}; handle it in data/suppress.py")
    e.text = {rel: t for rel, t in e.text.items() if t != genlib.read_text(e.files[rel])}
    return e.write()


def _tolerant(body):
    """body with `c:TAG =` made `c:TAG ?=` for tags that do not exist in this world (comments untouched)."""
    m = scriptedit.mask(body)
    found = []
    for hit in MISSING_LEFT.finditer(m):
        if hit.group(1) not in catalog.COUNTRIES:
            found.append((hit.start(), hit.end(), f"c:{hit.group(1)}{hit.group(2)}?="))
    for hit in MISSING_RIGHT.finditer(m):
        if hit.group(2) not in catalog.COUNTRIES:
            found.append((hit.start(), hit.end(), f"c:{hit.group(2)} ?= {hit.group(1)}"))
    for start, end, new in sorted(found, reverse=True):
        body = body[:start] + new + body[end:]
    return body, len(found)


def journal_entries(keys):
    """Switch `keys` off and quiet the triggers of every other entry. Returns (files, comparisons fixed)."""
    e = Edits("common/journal_entries")
    for key in keys:
        rel, written = e.locate(key)
        _, _, bo, bc = e.block(rel, written)
        present = {c[0] for c in scriptedit.blocks(e.get(rel), bo + 1, bc)}
        for child in ("is_shown_when_inactive", "possible", "is_shown_in_lobby"):
            if child == "is_shown_in_lobby" and child not in present:
                continue
            _, _, bo, bc = e.block(rel, written)
            text = e.get(rel)
            old = [c for c in scriptedit.blocks(text, bo + 1, bc) if c[0] == child]
            if old:
                _, _, o, c = old[-1]
                e.text[rel] = text[:o + 1] + " always = no " + text[c:]
            else:
                e.add(rel, written, child, "always = no")
        # an INJECT elsewhere that re-adds one of the triggers would undo the edit
        for other in e.injected.get(key, []):
            for k, _, bo, bc in scriptedit.blocks(e.get(other)):
                if k.endswith(":" + key) and any(c[0] in ("is_shown_when_inactive", "possible")
                                                 for c in scriptedit.blocks(e.get(other), bo + 1, bc)):
                    raise SystemExit(f"{e.sub}/{other} injects a trigger into {key}; handle it in data/suppress.py")

    fixed = 0
    for rel in e.files:
        text = e.get(rel)
        for _, _, bo, bc in reversed(scriptedit.blocks(text)):        # back to front keeps offsets valid
            for kind, _, o, c in reversed(scriptedit.blocks(text, bo + 1, bc)):
                if kind in JE_TRIGGERS:
                    body, n = _tolerant(text[o:c])
                    if n:
                        text = text[:o] + body + text[c:]
                        fixed += n
        e.text[rel] = text
    e.text = {rel: t for rel, t in e.text.items() if t != genlib.read_text(e.files[rel])}
    return e.write(), fixed


def empty_effects(keys):
    e = Edits("common/scripted_effects")
    for key in keys:
        e.empty(*e.locate(key))
    return e.write()


def disable_events(files, ids):
    sources = scriptedit.effective_files("events")
    missing = [f for f in files if f not in sources]
    if missing:
        raise SystemExit(f"event files no longer exist: {missing}")
    todo = set(ids)
    n_files = n_events = 0
    for rel, path in sources.items():
        text = genlib.read_text(path)
        wanted = [k for k, _, _, _ in scriptedit.blocks(text)
                  if EVENT_ID.match(k) and (rel in files or k in ids)]
        if not wanted:
            continue
        for key in wanted:
            _, _, bo, bc = next(b for b in scriptedit.blocks(text) if b[0] == key)
            text = scriptedit.add_to_child(text, bo, bc, "trigger", "always = no")
            todo.discard(key)
        genlib.write_utf8_bom(os.path.join(MOD_DIR, "events", *rel.split("/")), text)
        n_files += 1
        n_events += len(wanted)
    if todo:
        raise SystemExit(f"events no longer exist: {sorted(todo)}")
    return n_files, n_events


def monarchy_hooks_wait_for_the_start():
    """law_monarchy's on_activate means "a monarchy restored during the game" and guards that with
    `game_date > 1836.1.1`. This start is in 1938 and setting up a country runs the hook, so the guard passes:
    Spain opened with a regency and the 1868 "provisional government", France with the divided-monarchists
    journal and its republican-unrest penalty (journals added this way skip their own triggers, so switching
    them off does not help). The guard now asks for a date after the start; later enactments are unchanged."""
    old, new = "game_date > 1836.1.1", "game_date > 1938.7.1"
    e = Edits("common/laws")
    rel, written = e.locate("law_monarchy")
    _, _, bo, bc = e.block(rel, written)
    text = e.get(rel)
    hooks = [b for b in scriptedit.blocks(text, bo + 1, bc) if b[0] == "on_activate"]
    if len(hooks) != 1:
        raise SystemExit(f"common/laws/{rel}: law_monarchy has no single on_activate, update gen_suppress.py")
    _, _, o, c = hooks[0]
    body = text[o:c]
    if body.count(old) != 3 or "je_spain_provisional_government" not in body or "je_divided_monarchists" not in body:
        raise SystemExit(f"common/laws/{rel}: the French and Spanish hooks have changed, update gen_suppress.py")
    e.text[rel] = text[:o] + body.replace(old, new) + text[c:]
    return e.write()


def republics_start_settled():
    """The same guard the other way round: going from the default monarchy to a republic while a country is set
    up launched "abolish the monarchy" for every republic (15 at the start, among them France, the United States
    and Switzerland). Call after empty_effects, which must not share a file with this edit."""
    old, new = "game_date <= 1836.1.2", "game_date <= 1938.7.1"
    e = Edits("common/scripted_effects")
    rel, written = e.locate("transition_off_of_monarchy_effects")
    _, _, bo, bc = e.block(rel, written)
    text = e.get(rel)
    if text.count(old, bo, bc) != 1:
        raise SystemExit(f"common/scripted_effects/{rel}: the republic hook has changed, update gen_suppress.py")
    if os.path.exists(os.path.join(MOD_DIR, *e.sub.split("/"), *rel.split("/"))):
        raise SystemExit(f"common/scripted_effects/{rel} is already written by another step")
    e.text[rel] = text[:bo] + text[bo:bc].replace(old, new) + text[bc:]
    return e.write()


def main():
    monarchy_hooks_wait_for_the_start()
    print("France and Spain start without the vanilla monarchy journals")
    je = names(T.JOURNAL_ENTRIES)
    n, fixed = journal_entries(je)
    print(f"Journal entries switched off: {len(je)}; {fixed} comparisons with absent countries made tolerant "
          f"({n} files)")
    dec = names(T.DECISIONS)
    n = disable("common/decisions", dec, ("is_shown", "possible"))
    print(f"Decisions hidden: {len(dec)} (in {n} files)")
    forms = names(T.FORMATIONS)
    n = disable("common/country_formation", forms, ("potential",))
    print(f"Formations hidden: {len(forms)} (in {n} files)")
    files, events = disable_events(names(T.EVENT_FILES), names(T.EVENTS))
    print(f"Events switched off: {events} (in {files} files)")
    effects = names(T.SCRIPTED_EFFECTS)
    n = empty_effects(effects)
    print(f"Scripted effects emptied: {len(effects)} (in {n} files)")
    republics_start_settled()
    print("Republics start without the abolish-the-monarchy journal")


if __name__ == "__main__":
    main()
