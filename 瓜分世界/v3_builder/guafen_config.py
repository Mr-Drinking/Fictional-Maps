"""Single source of every path used by v3_builder. Override any of them with an environment variable.

Defaults are safe on purpose: running a generator by hand writes into v3_builder/build/stage_mod,
never into the live mod. The live mod is only written by `build.py --deploy`.

  GUAFEN_MOD_DIR       mod folder to produce (build.py --mod-dir); steps get the staging folder
  GUAFEN_WORK_DIR      intermediate *.json (ownership.json, barracks_plan.json, ...)
  GUAFEN_LIVE_MOD_DIR  the installed mod that --deploy writes
  GUAFEN_REPO          map project root (contains tools/)
  GUAFEN_DATA_DIR      data tables (*.py, econ_*.json)
  VIC3_GAME_DIR, ZTR_DIR, HANHUA_DIR   game folder, Tech & Res, Chinese translation mod
"""
import os
import sys

# tools/ belongs to the map project and must never be written, not even __pycache__
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))


def _env(name, default):
    return os.path.abspath(os.environ.get(name) or default)


def _default_repo():
    parent = os.path.dirname(HERE)
    if os.path.exists(os.path.join(parent, "tools", "polities.py")):
        return parent
    return r"C:\Users\ShenZehou\Fictional-Maps\瓜分世界"  # builder copied elsewhere (sandbox)


# --- inputs (read only) ---
REPO_DIR = _env("GUAFEN_REPO", _default_repo())
TOOLS_DIR = os.path.join(REPO_DIR, "tools")
V3_DIR = _env("VIC3_GAME_DIR", r"D:\SteamLibrary\steamapps\common\Victoria 3\game")
V3_MAP = os.path.join(V3_DIR, "map_data")
ZTR_DIR = _env("ZTR_DIR", r"D:\SteamLibrary\steamapps\workshop\content\529340\3472248460")
HANHUA_DIR = _env("HANHUA_DIR", r"D:\SteamLibrary\steamapps\workshop\content\529340\2880069248")
DATA_DIR = _env("GUAFEN_DATA_DIR", os.path.join(HERE, "data"))

# --- outputs ---
MOD_DIR = _env("GUAFEN_MOD_DIR", os.path.join(HERE, "build", "stage_mod"))  # build.py's staging folder
WORK_DIR = _env("GUAFEN_WORK_DIR", os.path.join(HERE, "build", "json"))
PREVIEW_DIR = os.path.join(WORK_DIR, "preview")

# --- where `build.py --deploy` installs to ---
PARADOX_DIR = os.path.join(os.path.expanduser("~"), "Documents", "Paradox Interactive", "Victoria 3")
LIVE_MOD_DIR = _env("GUAFEN_LIVE_MOD_DIR", os.path.join(PARADOX_DIR, "mod", "guafen_1938"))
