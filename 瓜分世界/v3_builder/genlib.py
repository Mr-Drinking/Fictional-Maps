"""Helpers shared by the generators: file writing, data tables, localisation, Paradox script parsing."""
import glob
import importlib.util
import io
import os
import re
import sys

import guafen_config as cfg


def write_utf8_bom(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(content)


# ---------------------------------------------------------------- python modules by path
def load_module(path, name):
    """Import a .py file by path, without touching sys.path (so no name can shadow another)."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_data(name):
    """data/<name>.py as a module (the data table owned by gen_<name>.py)."""
    return load_module(os.path.join(cfg.DATA_DIR, name + ".py"), "guafen_data_" + name)


# ---------------------------------------------------------------- localisation
def write_loc(stem, zh=None, en=None):
    """Write localization/<lang>/replace/guafen_<stem>_l_<lang>.yml. Each generator uses its own stem,
    so no two owners share a file. Nothing is written for an empty table.
    Do not repeat a key that another mod file already defines (validate_mod.py rejects it)."""
    for lang, table in (("simp_chinese", zh), ("english", en)):
        if not table:
            continue
        lines = [f"l_{lang}:"]
        for k, v in table.items():
            v = str(v).replace("\n", "\\n")
            lines.append(f' {k}: "{v}"')
        write_utf8_bom(os.path.join(cfg.MOD_DIR, "localization", lang, "replace", f"guafen_{stem}_l_{lang}.yml"),
                       "\n".join(lines) + "\n")


# ---------------------------------------------------------------- tiny Paradox script parser
_TOK = re.compile(r'"[^"\n]*"|#[^\n]*|\{|\}|[<>!?]?=|[<>]|[^\s{}=<>!?"#]+|\?')
_OPS = ("=", "?=", "<", ">", "<=", ">=", "!=", "?")
_PREFIX = re.compile(r"(REPLACE_OR_CREATE|TRY_REPLACE|REPLACE|TRY_INJECT|INJECT_OR_CREATE|INJECT):(.+)")


def read_text(path):
    with io.open(path, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def _parse_block(tk, i):
    """list of (key, op, value); value is a str or a list; bare words become (None, None, word)."""
    out = []
    n = len(tk)
    while i < n:
        a = tk[i]
        if a == "}":
            return out, i + 1
        if a == "{":
            v, i = _parse_block(tk, i + 1)
            out.append((None, None, v))
            continue
        if i + 1 < n and tk[i + 1] in _OPS:
            op = tk[i + 1]
            j = i + 2
            if op == "?" and j < n and tk[j] == "=":
                j += 1
            if j < n and tk[j] == "{":
                v, i = _parse_block(tk, j + 1)
            else:
                v, i = (tk[j].strip('"') if j < n else ""), j + 1
            out.append((a.strip('"'), op, v))
        else:
            out.append((None, None, a.strip('"')))
            i += 1
    return out, i


def parse(text):
    tk = [t for t in _TOK.findall(text) if not t.startswith("#")]
    out, i = _parse_block(tk, 0)
    while i < len(tk):  # a stray closing brace must not drop the rest of the file
        more, i = _parse_block(tk, i)
        out += more
    return out


def load_db(sub, bases=None):
    """{name: block} of common/<sub>. Later base overrides a same-named file; REPLACE:/INJECT: honoured."""
    bases = bases or (cfg.V3_DIR, cfg.ZTR_DIR)
    files = {}
    for rank, b in enumerate(bases):
        root = os.path.join(b, "common", sub)
        for fp in sorted(glob.glob(os.path.join(root, "**", "*.txt"), recursive=True)):
            files[os.path.relpath(fp, root).lower()] = (rank, fp)
    db = {}
    for _, (_, fp) in sorted(files.items(), key=lambda kv: (kv[1][0], kv[0])):
        for k, _, v in parse(read_text(fp)):
            if k is None or not isinstance(v, list):
                continue
            m = _PREFIX.match(k)
            if m:
                mode, name = m.groups()
                db[name] = db.get(name, []) + v if "INJECT" in mode else v
            else:
                db[k] = v
    return db


def words(block, key):
    """All values of `key` in a block, flattening `key = { a b c }` lists."""
    out = []
    for k, _, v in block:
        if k != key:
            continue
        if isinstance(v, list):
            out += [w for kk, _, w in v if kk is None and isinstance(w, str)]
        else:
            out.append(v)
    return out


def get(block, key, default=None):
    for k, _, v in block:
        if k == key:
            default = v
    return default
