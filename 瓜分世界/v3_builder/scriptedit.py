"""Text-level editing of game script (owner: politics; used by gen_politics and gen_suppress).

genlib.parse() gives structure but loses the source text. To override a vanilla object the builder
copies its original text and changes only the blocks it has to, so this module works with offsets.
Every edit asserts that its target exists: a game or Tech & Res update then stops the build instead
of silently shipping a broken override.
"""
import glob
import os
import re

import guafen_config as cfg
import genlib

_NOISE = re.compile(r'"[^"\n]*"|#[^\n]*')
_KEY = re.compile(r"([^\s{}=<>!?\"#]+)\s*\??=\s*\{")
PREFIX = re.compile(r"^(REPLACE_OR_CREATE|TRY_REPLACE|REPLACE|TRY_INJECT|INJECT_OR_CREATE|INJECT):(.+)$")


def mask(text):
    """Same length as text, with comments and strings blanked, so braces can be counted."""
    return _NOISE.sub(lambda m: " " * len(m.group(0)), text)


def close_of(m, open_idx):
    depth = 0
    for i in range(open_idx, len(m)):
        if m[i] == "{":
            depth += 1
        elif m[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced braces")


def blocks(text, start=0, end=None):
    """Direct `key = { ... }` children of text[start:end]: [(key, key_start, brace_open, brace_close)]."""
    m = mask(text)
    end = len(text) if end is None else end
    out = []
    i = start
    while i < end:
        k = _KEY.search(m, i, end)
        brace = m.find("{", i, end)
        if brace < 0:
            break
        if k is None or brace < k.end() - 1:  # a bare `{ ... }`, e.g. `colour = hsv { }`
            i = close_of(m, brace) + 1
            continue
        bo = k.end() - 1
        bc = close_of(m, bo)
        out.append((k.group(1), k.start(1), bo, bc))
        i = bc + 1
    return out


def effective_files(sub, bases=None):
    """{relative path: absolute path} of <sub>/**/*.txt; a later base replaces a same-named file."""
    out = {}
    for base in bases or (cfg.V3_DIR, cfg.ZTR_DIR):
        root = os.path.join(base, *sub.split("/"))
        for fp in glob.glob(os.path.join(root, "**", "*.txt"), recursive=True):
            out[os.path.relpath(fp, root).replace("\\", "/").lower()] = (os.path.relpath(fp, root).replace("\\", "/"), fp)
    return {v[0]: v[1] for _, v in sorted(out.items())}


def definitions(sub, bases=None):
    """{name: (relative path, block name as written)} of the definition that is in effect
    (a REPLACE: beats the plain definition; INJECT: never defines)."""
    plain, replaced, injected = {}, {}, {}
    files = effective_files(sub, bases)
    for rel in sorted(files, key=lambda r: (os.path.basename(r).lower(), r.lower())):
        for key, _, _, _ in blocks(genlib.read_text(files[rel])):
            p = PREFIX.match(key)
            if not p:
                plain[key] = (rel, key)
            elif "INJECT" in p.group(1):
                injected.setdefault(p.group(2), []).append(rel)
            else:
                replaced[p.group(2)] = (rel, key)
    plain.update(replaced)
    return plain, injected, files


def add_to_child(text, key_open, key_close, child, line):
    """Add `line` as first entry of the direct child block `child` of the block at [key_open, key_close];
    create the child block when the object has none."""
    for name, _, bo, _ in blocks(text, key_open + 1, key_close):
        if name == child:
            return text[:bo + 1] + f" {line} " + text[bo + 1:]
    return text[:key_open + 1] + f"\n\t{child} = {{ {line} }}" + text[key_open + 1:]


def empty_block(text, key_open, key_close):
    return text[:key_open + 1] + " " + text[key_close:]
