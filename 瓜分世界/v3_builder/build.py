"""One-command clean build of the guafen_1938 mod.

  python build.py                        build into build/stage_mod, validate, compare with the live mod
  python build.py --mod-dir DIR          ... then write the finished mod to DIR (a sandbox)
  python build.py --deploy               ... then install into the live mod (backup first)
  python build.py --deploy --force       overwrite even if the target holds files edited since the last build

Properties
  * each build starts from an empty staging folder and no intermediate *.json (nothing stale)
  * the target folder is written only after every step and validate_mod.py passed
  * build steps are refused any write outside the work folder, so a stray path cannot leak
  * anything under Documents/Paradox Interactive is written only with --deploy
  * --mod-dir DIR (or env GUAFEN_MOD_DIR) uses DIR_build as work folder: parallel builds do not collide
"""
import argparse
import ast
import datetime
import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import guafen_config as C  # noqa: E402

# Order is significant:
#   gen_data           tech / production-method tables from the game + Tech & Res
#   map_patcher        vanilla provinces.png + carved provinces, state_regions
#   geom_exact         exact_splits.json   (must see the carved, UNSLICED png)
#   state_assignments  ownership.json      (needs exact_splits.json)
#   border_slicer      re-runs map_patcher, then slices pixels (needs ownership.json)
#   gen_politics       history/countries
#   gen_states_...     states, pops, buildings, barracks_plan.json (needs ownership.json)
#   gen_military       (needs barracks_plan.json)
STEPS = [
    "gen_data",
    "gen_countries_loc",
    "map_patcher",
    "geom_exact",
    "state_assignments",
    "border_slicer",
    "gen_politics",
    "gen_states_pops_econ",
    "gen_diplomacy",
    "gen_characters",
    "gen_military",
]
# Optional modules, run only if the file exists: (name, run right after this step; None = last).
# A module with a top-level `REPLACES = ("gen_military",)` makes the build skip those steps.
OPTIONAL = [("gen_econ", "gen_states_pops_econ"), ("gen_suppress", "gen_military"), ("gen_post", None)]
MANIFEST = ".guafen_manifest.json"
MARKER = ".guafen_build_dir"  # only a folder carrying this marker (or an empty one) is ever cleared


def plan():
    steps = list(STEPS)
    replaced = set()
    for name, after in OPTIONAL:
        path = os.path.join(HERE, name + ".py")
        if not os.path.exists(path):
            continue
        steps.insert(steps.index(after) + 1 if after else len(steps), name)
        with open(path, encoding="utf-8-sig") as f:
            for node in ast.parse(f.read()).body:
                if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "REPLACES" for t in node.targets):
                    replaced |= set(ast.literal_eval(node.value))
    return [s for s in steps if s not in replaced] + ["validate_mod"]


# ----------------------------------------------------------------- child process: one step
def _guard(allowed_root):
    root = os.path.normcase(os.path.abspath(allowed_root)) + os.sep

    def inside(p):
        if p is None or isinstance(p, int):
            return True
        p = os.fsdecode(p)
        if p.lower() in ("nul", os.devnull) or p.startswith("\\\\.\\"):
            return True
        return (os.path.normcase(os.path.abspath(p)) + os.sep).startswith(root)

    def hook(event, a):
        if event == "open":
            path, mode, flags = a
            w = bool(mode and any(c in mode for c in "wax+"))
            if not w and isinstance(flags, int):
                w = bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if w and not inside(path):
                raise PermissionError(f"build step tried to write outside the work dir: {path!r}")
        elif event in ("os.remove", "os.rmdir", "os.mkdir", "os.truncate", "shutil.rmtree"):
            if not inside(a[0]):
                raise PermissionError(f"build step tried {event} outside the work dir: {a[0]!r}")
        elif event in ("os.rename", "shutil.move", "shutil.copyfile", "shutil.copytree"):
            if not inside(a[1]):
                raise PermissionError(f"build step tried {event} outside the work dir: {a[1]!r}")

    sys.addaudithook(hook)


def run_step(step):
    work = os.environ["GUAFEN_GUARD"]
    os.environ["MPLCONFIGDIR"] = os.path.join(work, "mpl")
    _guard(work)
    module = importlib.import_module(step)
    if os.path.normcase(os.path.dirname(os.path.abspath(module.__file__))) != os.path.normcase(HERE):
        raise SystemExit(f"{step} was imported from {module.__file__}, expected {HERE}")
    module.main()


# ----------------------------------------------------------------- parent process
def inside(child, parent):
    c = os.path.normcase(os.path.realpath(child)) + os.sep
    return c.startswith(os.path.normcase(os.path.realpath(parent)).rstrip("\\/") + os.sep)


def check_writable(path, what):
    """Refuse folders that hold sources or somebody else's files."""
    own_build = os.path.join(HERE, "build")
    if inside(path, own_build):
        return
    for protected in (C.REPO_DIR, HERE, C.V3_DIR, C.ZTR_DIR, C.HANHUA_DIR):
        if inside(path, protected) or inside(protected, path):
            raise SystemExit(f"{what} {path} overlaps {protected}; choose another folder")


def hashes(root):
    out = {}
    for r, _, files in os.walk(root):
        for f in files:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root).replace("\\", "/")
            if rel != MANIFEST:
                with open(p, "rb") as fh:
                    out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def game_running():
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq victoria3.exe"], capture_output=True, text=True, errors="replace").stdout
        return "victoria3.exe" in out.lower()
    except OSError:
        return False


def lock(work):
    """One build per work folder; the OS drops the lock when the process ends."""
    handle = open(os.path.join(work, ".lock"), "a+")
    try:
        import msvcrt
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except ImportError:
        pass
    except OSError:
        raise SystemExit(f"another build is using {work}; pass --work or --mod-dir with your own folder")
    return handle


def build(work, previews, strict):
    stage, js, logs = (os.path.join(work, d) for d in ("stage_mod", "json", "logs"))
    for d in (stage, js, logs):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    env = dict(
        os.environ, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8",
        GUAFEN_GUARD=work, GUAFEN_MOD_DIR=stage, GUAFEN_WORK_DIR=js, GUAFEN_DATA_DIR=C.DATA_DIR,
        GUAFEN_REPO=C.REPO_DIR, VIC3_GAME_DIR=C.V3_DIR, ZTR_DIR=C.ZTR_DIR, HANHUA_DIR=C.HANHUA_DIR,
        GUAFEN_PREVIEWS="1" if previews else "0",
    )
    steps = plan()
    notes = []
    for i, step in enumerate(steps, 1):
        log = os.path.join(logs, f"{i:02d}_{step}.log")
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--_step", step],
                           env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        with open(log, "w", encoding="utf-8") as f:
            f.write(r.stdout + r.stderr)
        print(f"[{i}/{len(steps)}] {step:26s} {'ok' if r.returncode == 0 else 'FAILED'}", flush=True)
        if r.returncode != 0:
            print((r.stdout + r.stderr)[-4000:])
            raise SystemExit(f"step {step} failed; target folder untouched (log: {log})")
        notes += [f"{step}: {ln.strip()}" for ln in r.stdout.splitlines()
                  if any(k in ln for k in ("WARNING", "MISMATCH", "[GUARD]", "[SKIP]"))]
    for n in notes:
        print("  note:", n)

    r = subprocess.run([sys.executable, os.path.join(HERE, "validate_extra.py"), stage, "--dump", os.path.join(logs, "findings")],
                       env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = os.path.join(logs, "validate_extra.log")
    with open(log, "w", encoding="utf-8") as f:
        f.write(r.stdout + r.stderr)
    head = [ln for ln in r.stdout.splitlines() if ln.startswith("[")]
    if r.returncode not in (0, 1) or (r.returncode == 1 and not head):
        raise SystemExit("validate_extra.py crashed:\n" + r.stderr[-3000:])
    print(f"validate_extra: {len(head)} finding categories (log: {log})")
    for ln in head:
        print("   ", ln)
    if strict and r.returncode:
        raise SystemExit("--strict: validate_extra findings; target folder untouched")
    return stage, js


def compare(stage, baseline):
    new, base = hashes(stage), hashes(baseline) if os.path.isdir(baseline) else {}
    changed = sorted(k for k in new if k in base and base[k] != new[k])
    added = sorted(k for k in new if k not in base)
    removed = sorted(k for k in base if k not in new)
    print(f"\ncompare with {baseline}: {len(changed)} changed, {len(added)} added, {len(removed)} only there, "
          f"{len(new) - len(changed) - len(added)} identical")
    for mark, keys in (("~", changed), ("+", added), ("-", removed)):
        for k in keys[:60]:
            print("  ", mark, k)


def install(stage, work, target, force):
    new, cur = hashes(stage), hashes(target) if os.path.isdir(target) else {}
    mpath = os.path.join(target, MANIFEST)
    old = None
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as f:
            old = json.load(f)
    changed = sorted(k for k in new if cur.get(k) != new[k])
    obsolete = sorted(k for k in (old or {}) if k not in new and k in cur)
    foreign = sorted(k for k in cur if k not in new and k not in (old or {}))
    for k in foreign:
        print("   ? not produced by the builder, left alone:", k)
    in_paradox = inside(target, C.PARADOX_DIR) or inside(target, C.LIVE_MOD_DIR)
    if in_paradox and game_running() and not force:
        raise SystemExit("victoria3.exe is running; close it first (or --force)")
    if old is None:
        suspect, why = [k for k in changed if k in cur], "no build manifest in target, cannot tell hand edits apart"
    else:
        suspect = sorted(k for k in old if k in cur and cur[k] != old[k] and cur[k] != new.get(k))
        why = "edited since the last build"
    if suspect and not force:
        raise SystemExit(f"refusing to overwrite ({why}):\n  " + "\n  ".join(suspect) + "\nre-run with --force after checking")
    if in_paradox and cur and (changed or obsolete):
        backup = os.path.join(work, "backups", datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
        shutil.copytree(target, backup)
        print("backup:", backup)
    for k in changed:
        dst = os.path.join(target, k)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(stage, k), dst + ".tmp")
        os.replace(dst + ".tmp", dst)
    for k in obsolete:
        os.remove(os.path.join(target, k))
    os.makedirs(target, exist_ok=True)
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(new, f, indent=1, sort_keys=True)
    print(f"installed into {target}: {len(changed)} files written, {len(obsolete)} obsolete removed")


def publish_json(js):
    """Refresh the snapshot of the intermediate tables next to the sources (for tools that read them)."""
    for name in sorted(os.listdir(js)):
        if name.endswith(".json"):
            shutil.copyfile(os.path.join(js, name), os.path.join(HERE, name + ".tmp"))
            os.replace(os.path.join(HERE, name + ".tmp"), os.path.join(HERE, name))
    print("published *.json to", HERE)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod-dir", default=os.environ.get("GUAFEN_MOD_DIR"), help="mod folder to produce (default: the live mod, with --deploy)")
    ap.add_argument("--work", help="scratch folder (default build/, or <mod-dir>_build)")
    ap.add_argument("--deploy", action="store_true", help="allow writing the live mod / Paradox folder")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--strict", action="store_true", help="fail on validate_extra.py findings too")
    ap.add_argument("--previews", action="store_true", help="also render ownership preview PNGs into json/preview")
    ap.add_argument("--compare", default=C.LIVE_MOD_DIR, help="folder to diff the result against (read only)")
    ap.add_argument("--publish-json", action="store_true", help="copy the intermediate *.json next to the sources (implied by a live deploy)")
    ap.add_argument("--_step", help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a._step:
        run_step(a._step)
        return

    target = os.path.abspath(a.mod_dir or C.LIVE_MOD_DIR)
    protected_target = inside(target, C.PARADOX_DIR) or inside(target, C.LIVE_MOD_DIR)
    will_install = a.deploy or bool(a.mod_dir and not protected_target)
    own_target = bool(a.mod_dir and not protected_target)
    work = os.path.abspath(a.work or (target.rstrip("\\/") + "_build" if own_target else os.path.join(HERE, "build")))

    if will_install:
        check_writable(target, "--mod-dir")
        if inside(target, work) or inside(work, target):
            raise SystemExit("--mod-dir and --work must not contain each other")
    check_writable(work, "--work")
    if inside(work, C.PARADOX_DIR) or inside(work, C.LIVE_MOD_DIR):
        raise SystemExit(f"--work {work} must not be inside the Paradox folder")
    if os.path.isdir(work) and os.listdir(work) and not os.path.exists(os.path.join(work, MARKER)):
        raise SystemExit(f"--work {work} is not empty and was not created by build.py; refusing to use it")
    os.makedirs(work, exist_ok=True)
    open(os.path.join(work, MARKER), "a").close()
    held = lock(work)

    stage, js = build(work, a.previews, a.strict)
    compare(stage, os.path.abspath(a.compare))
    if will_install:
        install(stage, work, target, a.force)
    else:
        why = f"{target} is in the Paradox folder; pass --deploy to write it" if a.mod_dir else "dry run"
        print(f"nothing installed ({why}). Staged mod: {stage}")
    live_deploy = a.deploy and os.path.normcase(target) == os.path.normcase(C.LIVE_MOD_DIR)
    if a.publish_json or live_deploy:
        publish_json(js)
    held.close()


if __name__ == "__main__":
    main()
