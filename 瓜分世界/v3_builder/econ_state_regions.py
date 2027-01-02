"""map_data/state_regions for gen_econ.py: read (mod over vanilla), resource caps as of 1938, and the
edited copies written back into the mod (arable_land, capped_resources, discovered oil and rubber)."""
import collections
import glob
import os
import re

import guafen_config as cfg
import genlib
from genlib import words, get

OIL, RUBBER = "building_oil_rig", "building_rubber_plantation"
# resource keys of the tables -> building
TABLE_KEYS = {"bg_oil_extraction": OIL, "bg_rubber": RUBBER, "bg_coal_mining": "building_coal_mine",
              "bg_iron_mining": "building_iron_mine", "bg_lead_mining": "building_lead_mine",
              "bg_gold_mining": "building_gold_mine"}


def coastal_provinces():
    """Land provinces of the built map that touch a sea province (upper-case x colours)."""
    import numpy as np
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    png = os.path.join(cfg.MOD_DIR, "map_data", "provinces.png")
    if not os.path.exists(png):
        png = os.path.join(cfg.V3_DIR, "map_data", "provinces.png")
    a = np.asarray(Image.open(png).convert("RGB"), dtype=np.uint32)
    code = (a[:, :, 0] << 16) | (a[:, :, 1] << 8) | a[:, :, 2]
    dm = genlib.read_text(os.path.join(cfg.V3_DIR, "map_data", "default.map"))
    seas = re.search(r"sea_starts\s*=\s*\{([^}]*)\}", dm).group(1)
    is_sea = np.isin(code, [int(x[1:], 16) for x in re.findall(r"x[0-9A-Fa-f]{6}", seas)])
    found = set()
    for axis in (0, 1):
        for shift in (1, -1):
            found |= set(np.unique(code[np.roll(is_sea, shift, axis=axis) & ~is_sea]).tolist())
    return {f"X{c:06X}" for c in found}


class StateRegions:
    def __init__(self):
        files = {}
        for base in (cfg.V3_DIR, cfg.MOD_DIR):
            for fp in sorted(glob.glob(os.path.join(base, "map_data", "state_regions", "*.txt"))):
                files[os.path.basename(fp)] = fp
        self.files = {n: p for n, p in files.items() if not n.startswith("99")}
        self.info = {}
        for name, path in self.files.items():
            for st, _, v in genlib.parse(genlib.read_text(path)):
                if not st or not st.startswith("STATE_"):
                    continue
                capped = {k: int(n) for k, _, n in get(v, "capped_resources", [])}
                resource = {}
                for k, _, block in v:
                    if k == "resource":
                        resource[get(block, "type")] = [int(get(block, "discovered_amount", 0) or 0),
                                                        int(get(block, "undiscovered_amount", 0) or 0)]
                res_list = words(v, "arable_resources")
                self.info[st] = dict(
                    file=name, arable=int(get(v, "arable_land", 0) or 0), arable_res=set(res_list),
                    arable_res_list=res_list, capped=capped, resource=resource,
                    port=(get(v, "port") or "").upper(), naval=bool(get(v, "naval_exit_id")),
                    prime={x.upper() for x in words(v, "prime_land")},
                    impassable={x.upper() for x in words(v, "impassable")})
        self.coastal = coastal_provinces()
        self.potential = self._mod_deposits()
        self.targets = collections.defaultdict(dict)

    @staticmethod
    def _mod_deposits():
        """{(state, building): amount} that Tech & Res adds to commonores / copper / ... at game start."""
        out = collections.Counter()
        path = os.path.join(cfg.ZTR_DIR, "common", "scripted_effects", "ztr_resource_creation_scripts.txt")
        if not os.path.exists(path):
            return out
        for key, _, block in genlib.parse(genlib.read_text(path)):
            if not key or not key.endswith("_add_deposits") or not isinstance(block, list):
                continue
            for k, _, scope in block:
                if k != "every_state_region":
                    continue
                states = []

                def walk(b):
                    for kk, _, vv in b:
                        if isinstance(vv, list):
                            walk(vv)
                        elif kk == "this" and vv.startswith("s:"):
                            states.append(vv[2:])
                walk(get(scope, "limit", []))
                change = get(scope, "change_resource_potential")
                if change:
                    for st in states:
                        out[(st, get(change, "type"))] += int(get(change, "amount", 0))
        return out

    def apply_table_resources(self, resources):
        for st, res in resources.items():
            if st not in self.info:
                raise SystemExit(f"resource table names unknown state {st}")
            for key, n in res.items():
                b = TABLE_KEYS.get(key, key)
                if not b.startswith("building_"):
                    raise SystemExit(f"{st}: unknown resource key {key}")
                self.targets[st][b] = int(n)

    def cap(self, st, b):
        i = self.info[st]
        want = self.targets.get(st, {}).get(b, 0)
        if b in (OIL, RUBBER):
            return max(i["resource"].get(b, [0, 0])[0], want)
        return max(i["capped"].get(b, 0), want) + self.potential.get((st, b), 0)

    # ------------------------------------------------------------ writing
    def write(self, arable, used):
        """arable: {state: arable_land}; used: {(state, building): levels placed}. Returns edited states."""
        by_file = collections.defaultdict(dict)
        for st, i in self.info.items():
            change = {}
            if arable.get(st, i["arable"]) != i["arable"]:
                change["arable"] = arable[st]
            capped = dict(i["capped"])
            for b, n in self.targets.get(st, {}).items():
                if b not in (OIL, RUBBER):
                    capped[b] = max(capped.get(b, 0), n)
            for (s, b), n in used.items():
                if s == st and b not in (OIL, RUBBER) and n > capped.get(b, 0):
                    capped[b] = n          # a mine on a deposit Tech & Res only creates after history
            if capped != i["capped"]:
                change["capped"] = capped
            resource = {}
            for b in (OIL, RUBBER):
                disc, undisc = i["resource"].get(b, [0, 0])
                want = self.targets.get(st, {}).get(b, 0)
                if want > disc:
                    resource[b] = (want, max(0, disc + undisc - want))
            if resource:
                change["resource"] = resource
            if change:
                by_file[i["file"]][st] = change
        for name, changes in sorted(by_file.items()):
            text = genlib.read_text(self.files[name])
            for st, change in sorted(changes.items()):
                m = re.search(rf"^{st}\s*=\s*\{{.*?^\}}", text, re.M | re.S)
                if not m:
                    raise SystemExit(f"{name}: block of {st} not found")
                text = text[:m.start()] + self._edit(st, m.group(0), change) + text[m.end():]
            genlib.write_utf8_bom(os.path.join(cfg.MOD_DIR, "map_data", "state_regions", name), text)
        return sum(len(v) for v in by_file.values())

    @staticmethod
    def _append(block, text):
        end = block.rstrip().rfind("}")
        return block[:end].rstrip() + "\n" + text + "\n}"

    def _edit(self, st, block, change):
        if "arable" in change:
            block, n = re.subn(r"(\barable_land\s*=\s*)\d+", rf"\g<1>{change['arable']}", block)
            if not n:
                block = self._append(block, f"    arable_land = {change['arable']}")
        if "capped" in change:
            body = "".join(f"        {b} = {n}\n" for b, n in change["capped"].items())
            new = "capped_resources = {\n" + body + "    }"
            block, n = re.subn(r"capped_resources\s*=\s*\{[^}]*\}", lambda _: new, block)
            if not n:
                block = self._append(block, "    " + new)
        for b, (disc, undisc) in change.get("resource", {}).items():
            lines = [f"    resource = {{", f'        type = "{b}"']
            if undisc:
                lines.append(f"        undiscovered_amount = {undisc}")
            lines += [f"        discovered_amount = {disc}", "    }"]
            new = "\n".join(lines)
            for m in re.finditer(r"[ \t]*resource\s*=\s*\{[^}]*\}", block):
                if f'"{b}"' in m.group(0) or re.search(rf"type\s*=\s*{b}\b", m.group(0)):
                    block = block[:m.start()] + new + block[m.end():]
                    break
            else:
                block = self._append(block, new)
        return block
