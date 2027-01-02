"""Create surgical map_data edits in guafen_1938/map_data for 《瓜分世界》 (1938-06-24).

Carved provinces (guaranteed unused RGB hexes in xFA1001..xFA101F). "swap" = the part that stays with the
parent's owner takes the new colour, so that the small holding keeps the vanilla colour: the engine's naval
network (common/travel_network/naval_network.txt) lists harbours by vanilla colour. map_nav.py adds the
harbours that the new colours (and pixels moved by the border work) need.
  xFA1001  STATE_SHANDONG         swap: 威海卫 (eastern half of the coast strip xBAA1D3) -> GBR, western half -> GEA
  xFA1002  STATE_ZHEJIANG         swap: 三门湾 keeps xC7DEC3 -> IEA, the rest of xC7DEC3 -> ZGS    (map_pixels)
  xFA1003  STATE_EXTREMADURA      奥利文萨 (Olivenza, from x679A01) -> POR                        (map_pixels)
  xFA1006  STATE_NEWFOUNDLAND     swap: 圣皮埃尔和密克隆 keeps x1FA5AC -> SPM, its mainland -> NEW
  xFA1007  STATE_WEST_INDIES      圣马丁全岛 (x89337A comp 1, 37 px) -> GDL (FRA); the island is too small to halve
  xFA1008  STATE_EAST_MICRONESIA  中途岛及约翰斯顿环礁 (Midway + Johnston from x527F6C east of dateline) -> USA
  xFA100B  STATE_PELOPONNESE      基西拉岛 (Kythira island comp of x0055D7) -> ION (GBR)
  xFA100C  STATE_SUNDA_ISLANDS    萨武岛 (Savu & Raijua comps of x699245) -> DEI (NET)
  xFA100D  STATE_WEST_MICRONESIA  北马里亚纳群岛 (Saipan/Tinian/Rota comps of xA7F7E3) -> MCR (JAP)
  xFA100E  STATE_TAHITI           swap: 皮特凯恩群岛 keeps xA000B0 -> PTC (GBR), the Tahitian islands of xA000B0 -> TAH
  xFA100F  STATE_TRAVANCORE       马埃 (Mahe enclave from xB0934C) -> PND (FRA)
  xFA1010  STATE_CIRCARS          亚南 (Yanam, from x9070A0/x8B1F32) -> PND                        (map_pixels)
  xFA1011  STATE_WEST_BENGAL      金德讷格尔 (Chandernagore, moved to the coast of x0A2277) -> PND           (map_pixels)
  xFA1012  STATE_MADRAS           加里加尔 (Karaikal, from x99B424/x10B060) -> PND                  (map_pixels)
  xFA1013  STATE_EAST_MICRONESIA  吉尔伯特群岛 (the southern atolls of x808011) -> GEI              (map_pixels)
(xFA1004/1005 Ulster and xFA1009 Bangkok west bank are gone: both were cut in the wrong place;
xFA100A Dutch Sint Maarten is gone: half of a 37-px island was smaller than any province of the game.)
Who owns what is decided in state_assignments.py + data/ownership_overrides.py.
data/map_pixels.json (see make_map_pixels.py) adds the carves marked "map_pixels" and the pixel moves
that border_slicer.py applies afterwards.
"""
import os
import re
import glob
import shutil
import json
import numpy as np
from PIL import Image
from scipy.ndimage import label

import guafen_config as cfg

Image.MAX_IMAGE_PIXELS = None

V3_MAP = cfg.V3_MAP
MOD_DIR = cfg.MOD_DIR
OUT_MAP = os.path.join(MOD_DIR, "map_data")
OUT_SR = os.path.join(OUT_MAP, "state_regions")
META_JSON = os.path.join(cfg.WORK_DIR, "carved_provinces.json")


def hex_to_code(h):
    return int(h[1:], 16)


def largest_cc(mask):
    lbl, n = label(mask)
    if n <= 1:
        return mask
    counts = np.bincount(lbl.ravel())[1:]
    best = int(np.argmax(counts)) + 1
    return lbl == best


def carve_by_predicate(code, parent_hex, new_hex, pred_fn, keep_parent_min=20, min_new=10, allow_multi_rem=False):
    """Carve contiguous pixels matching pred_fn(ys, xs) from parent_hex into new_hex,
    ensuring both parent remainder and carved piece stay 4-connected (unless allow_multi_rem)."""
    pcode = hex_to_code(parent_hex)
    ncode = hex_to_code(new_hex)
    assert not np.any(code == ncode), f"Color {new_hex} already exists in provinces.png!"

    pmask = code == pcode
    ys, xs = np.where(pmask)
    assert len(xs) > 0, f"Parent {parent_hex} not found!"

    sel_idx = pred_fn(ys, xs)
    cand = np.zeros_like(pmask)
    cand[ys[sel_idx], xs[sel_idx]] = True
    new_mask = largest_cc(cand)
    rem_mask = pmask & ~new_mask
    if not allow_multi_rem:
        lbl_rem, n_rem = label(rem_mask)
        if n_rem > 1:
            counts = np.bincount(lbl_rem.ravel())[1:]
            big_id = int(np.argmax(counts)) + 1
            crumbs = rem_mask & (lbl_rem != big_id)
            if crumbs.sum() <= 20:
                new_mask = largest_cc(new_mask | crumbs)
                rem_mask = pmask & ~new_mask
            else:
                raise RuntimeError(f"Carving {new_hex} from {parent_hex} splits parent into large pieces: {counts}")

    n_new = int(new_mask.sum())
    n_rem_px = int(rem_mask.sum())
    assert n_new >= min_new, f"{new_hex} too small: {n_new}"
    assert n_rem_px >= keep_parent_min, f"{parent_hex} remainder too small: {n_rem_px}"
    code[new_mask] = ncode
    return n_new, n_rem_px


def carve_component(code, parent_hex, new_hex, comp_filter_fn, min_new=8, min_rem=8):
    """Carve disconnected connected-component(s) of parent_hex matching comp_filter_fn(ly, lx)."""
    pcode = hex_to_code(parent_hex)
    ncode = hex_to_code(new_hex)
    assert not np.any(code == ncode), f"Color {new_hex} already exists!"
    pmask = code == pcode
    # Bounding box slice for speed!
    ys, xs = np.where(pmask)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    sub = pmask[y0:y1, x0:x1]
    lbl, n = label(sub)
    assert n >= 2, f"{parent_hex} has only {n} components!"
    new_sub = np.zeros_like(sub)
    picked = 0
    for i in range(1, n + 1):
        cm = lbl == i
        ly, lx = np.where(cm)
        if comp_filter_fn(ly + y0, lx + x0):
            new_sub |= cm
            picked += 1
    assert picked >= 1, f"No component matched for {new_hex} from {parent_hex}"
    n_new = int(new_sub.sum())
    n_rem = int((sub & ~new_sub).sum())
    assert n_new >= min_new and n_rem >= min_rem, f"Bad sizes for {new_hex}: new={n_new}, rem={n_rem}"
    code_view = code[y0:y1, x0:x1]
    code_view[new_sub] = ncode
    return n_new, n_rem


def load_pixels():
    with open(os.path.join(cfg.DATA_DIR, "map_pixels.json"), encoding="utf-8") as f:
        return json.load(f)


def paint(code, entry_from, runs, to_hex):
    """set the pixels of `runs` ([y, x0, x1]) that still have the colour `entry_from` to `to_hex`.
    Returns (painted, mismatched): a mismatch means the data no longer fits the map underneath."""
    src, dst = hex_to_code(entry_from), hex_to_code(to_hex)
    done = bad = 0
    for y, x0, x1 in runs:
        row = code[y, x0:x1 + 1]
        hit = row == src
        row[hit] = dst
        done += int(hit.sum())
        bad += int((~hit).sum())
    return done, bad


def update_state_region_file(path, additions):
    """additions: list of (state_name, parent_hex, new_hex)."""
    txt = open(path, encoding="utf-8-sig").read()
    for st, parent_hex, new_hex in additions:
        m = re.search(rf"^({st}\s*=\s*\{{.*?provinces\s*=\s*\{{)([^}}]*)(\}})", txt, re.M | re.S)
        assert m, f"State {st} not found in {path}"
        provs_str = m.group(2)
        assert new_hex.lower() not in provs_str.lower(), f"{new_hex} already in {st}"
        new_token = f' "x{new_hex[1:].upper()}" '
        txt = txt[:m.end(2)] + new_token + txt[m.end(2):]
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(txt)


def retarget_keys(path, state, keys, old_hex, new_hex):
    """inside one state block, point the given keys (hubs, impassable) from old_hex to new_hex"""
    txt = open(path, encoding="utf-8-sig").read()
    m = re.search(rf"^{state}\s*=\s*\{{.*?^\}}", txt, re.M | re.S)
    assert m, f"State {state} not found in {path}"
    block = m.group(0)
    for key in keys:
        block, n = re.subn(rf'(\b{key}\s*=\s*(?:\{{[^}}]*?)?"){old_hex}(")', rf"\g<1>{new_hex}\g<2>", block, flags=re.I)
        assert n == 1, f"{state}: {key} does not name {old_hex}"
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(txt[:m.start()] + block + txt[m.end():])


def main():
    os.makedirs(OUT_SR, exist_ok=True)
    os.makedirs(cfg.WORK_DIR, exist_ok=True)
    # Remove old modified state_regions files first so we only copy cleanly modified ones
    for old_fp in glob.glob(os.path.join(OUT_SR, "*.txt")):
        os.remove(old_fp)

    # 1. Load vanilla provinces.png
    im = Image.open(os.path.join(V3_MAP, "provinces.png")).convert("RGB")
    arr = np.array(im)
    code = (arr[:, :, 0].astype(np.uint32) << 16) | (arr[:, :, 1].astype(np.uint32) << 8) | arr[:, :, 2].astype(np.uint32)

    # Check none of our reserved hexes exist
    for idx in range(1, 32):
        hx = f"xFA10{idx:02X}"
        assert not np.any(code == hex_to_code(hx)), f"Reserved {hx} already used!"

    # Load terrain lookup from vanilla province_terrains.txt
    terr_path = os.path.join(V3_MAP, "province_terrains.txt")
    terr_txt = open(terr_path, encoding="utf-8-sig").read()
    terr_map = {}
    for m in re.finditer(r'^(x[0-9A-Fa-f]{6})\s*=\s*"([^"]+)"', terr_txt, re.M):
        terr_map[m.group(1).upper()] = m.group(2)

    edits = []

    # Weihaiwei: the eastern half of the coast strip (the town, 37.5N 122.1E) keeps the colour xBAA1D3, the
    # western half becomes xFA1001. A slanted cut, so that both halves are compact (no box, no rim)
    pmask = code == hex_to_code("xBAA1D3")
    ys, xs = np.where(pmask)
    keep = np.zeros_like(pmask)
    sel = xs + 0.5 * (ys - 1209) >= 6875
    keep[ys[sel], xs[sel]] = True
    keep = largest_cc(keep)
    rest = pmask & ~keep
    assert keep.sum() >= 30 and rest.sum() >= 40 and label(rest)[1] == 1, (int(keep.sum()), int(rest.sum()))
    code[rest] = hex_to_code("xFA1001")
    edits.append(("11_east_asia.txt", "STATE_SHANDONG", "XBAA1D3", "xFA1001", "Weihaiwei_Rest"))
    print(f"Carved xFA1001 rest of xBAA1D3: {int(rest.sum())} px (Weihaiwei keeps {int(keep.sum())} px)")

    # St. Pierre & Miquelon keeps the colour x1FA5AC (its island comps); the Newfoundland shore becomes xFA1006
    n_new, n_rem = carve_component(
        code, "x1FA5AC", "xFA1006",
        lambda ly, lx: lx.mean() >= 2820
    )
    edits.append(("05_north_america.txt", "STATE_NEWFOUNDLAND", "X1FA5AC", "xFA1006", "St_Pierre_Miquelon_Rest"))
    print(f"Carved xFA1006 rest of x1FA5AC: {n_new} px (St. Pierre & Miquelon keep {n_rem} px)")

    # St. Martin, the whole island (comp 1 of x89337A in STATE_WEST_INDIES) -> GDL
    n_new, n_rem = carve_by_predicate(
        code, "x89337A", "xFA1007",
        lambda ys, xs: (ys <= 1690) & (xs <= 2661),
        keep_parent_min=30, min_new=30, allow_multi_rem=True
    )
    edits.append(("06_central_america.txt", "STATE_WEST_INDIES", "X89337A", "xFA1007", "St_Martin"))
    print(f"Carved xFA1007 St. Martin: {n_new} px (rem {n_rem})")

    # Midway + Johnston Atoll (all comps of x527F6C east of dateline x<500) -> USA (Wake stays in x527F6C -> MCR)
    n_new, n_rem = carve_component(
        code, "x527F6C", "xFA1008",
        lambda ly, lx: lx.mean() < 500
    )
    edits.append(("12_indonesia.txt", "STATE_EAST_MICRONESIA", "X527F6C", "xFA1008", "Midway_Johnston"))
    print(f"Carved xFA1008 Midway & Johnston: {n_new} px (rem {n_rem})")

    # Kythira island (offshore island comp of x0055D7 in STATE_PELOPONNESE, ly>1230) -> ION (GBR)
    n_new, n_rem = carve_component(
        code, "x0055D7", "xFA100B",
        lambda ly, lx: ly.mean() > 1230
    )
    edits.append(("01_south_europe.txt", "STATE_PELOPONNESE", "X0055D7", "xFA100B", "Kythira"))
    print(f"Carved xFA100B Kythira: {n_new} px (rem {n_rem})")

    # Savu & Raijua islands (western 2 island comps of x699245 in STATE_SUNDA_ISLANDS, lx<6885) -> DEI
    #     (leaves Roti in x699245 -> TMR!)
    n_new, n_rem = carve_component(
        code, "x699245", "xFA100C",
        lambda ly, lx: lx.mean() < 6885
    )
    edits.append(("12_indonesia.txt", "STATE_SUNDA_ISLANDS", "X699245", "xFA100C", "Savu"))
    print(f"Carved xFA100C Savu: {n_new} px (rem {n_rem})")

    # Northern Marianas (Saipan/Tinian/Rota: northern 4 island comps of xA7F7E3 in STATE_WEST_MICRONESIA, ly<1780) -> MCR
    #     (leaves ONLY Guam in xA7F7E3 -> GUM!)
    n_new, n_rem = carve_component(
        code, "xA7F7E3", "xFA100D",
        lambda ly, lx: ly.mean() < 1780
    )
    edits.append(("12_indonesia.txt", "STATE_WEST_MICRONESIA", "XA7F7E3", "xFA100D", "Northern_Marianas"))
    print(f"Carved xFA100D Northern Marianas: {n_new} px (rem {n_rem})")

    # Pitcairn Islands (Pitcairn/Henderson/Ducie/Oeno: eastern 4 island comps of xA000B0 in STATE_TAHITI, lx>1100)
    # keep the colour xA000B0 -> PTC, the Tahitian islands of xA000B0 become xFA100E -> TAH (swap, as above)
    n_new, n_rem = carve_component(
        code, "xA000B0", "xFA100E",
        lambda ly, lx: lx.mean() <= 1100
    )
    edits.append(("12_indonesia.txt", "STATE_TAHITI", "XA000B0", "xFA100E", "Tahiti_Rest"))
    print(f"Carved xFA100E Tahitian islands of xA000B0: {n_new} px (Pitcairn keeps {n_rem} px)")

    # Mahe (French India Malabar enclave, SE coastal tip of xB0934C in STATE_TRAVANCORE) -> PND
    n_new, n_rem = carve_by_predicate(
        code, "xB0934C", "xFA100F",
        lambda ys, xs: ys >= 1834,
        keep_parent_min=40, min_new=35
    )
    edits.append(("10_india.txt", "STATE_TRAVANCORE", "XB0934C", "xFA100F", "Mahe"))
    print(f"Carved xFA100F Mahe: {n_new} px (rem {n_rem})")

    # Carves shaped by the original map (data/map_pixels.json)
    pixels = load_pixels()
    for c in pixels["carves"]:
        assert not np.any(code == hex_to_code(c["hex"])), f"Color {c['hex']} already exists in provinces.png!"
        n_new = 0
        for part in c["take"]:
            done, bad = paint(code, part["from"], part["runs"], c["hex"])
            assert bad == 0, f"map_pixels.json: {c['name']} expects {part['from']} at {bad} pixels where it is not"
            assert np.any(code == hex_to_code(part["from"])), f"{c['name']} swallows {part['from']} whole"
            n_new += done
        edits.append((c["file"], c["state"], c["terrain_of"].upper(), c["hex"], c["name"]))
        print(f"Carved {c['hex']} {c['name']}: {n_new} px")
    for m in pixels["premoves"]:
        done, bad = paint(code, m["from"], m["runs"], m["to"])
        assert bad == 0, f"map_pixels.json premove {m['from']} -> {m['to']}: {bad} pixels no longer match"

    # Save provinces.png
    out_rgb = np.empty_like(arr)
    out_rgb[:, :, 0] = (code >> 16) & 0xFF
    out_rgb[:, :, 1] = (code >> 8) & 0xFF
    out_rgb[:, :, 2] = code & 0xFF
    out_png = os.path.join(OUT_MAP, "provinces.png")
    Image.fromarray(out_rgb, mode="RGB").save(out_png)
    print("Saved", out_png)

    # Write updated province_terrains.txt (copy parent terrain)
    extra_terr = []
    for _, _, parent_hex, new_hex, desc in edits:
        t = terr_map.get(parent_hex.upper(), "plains")
        extra_terr.append(f'x{new_hex[1:].upper()}="{t}" # {desc}')
    # no BOM: the vanilla file has none, and its first line is a comment
    with open(os.path.join(OUT_MAP, "province_terrains.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(terr_txt.rstrip() + "\n" + "\n".join(extra_terr) + "\n")
    print("Saved province_terrains.txt (+", len(extra_terr), "entries)")

    # Copy only modified state_regions files and patch provinces lists
    by_file = {}
    for sfile, st, parent_hex, new_hex, desc in edits:
        by_file.setdefault(sfile, []).append((st, parent_hex, new_hex))
    # 00_west_europe.txt is written even without additions: earlier versions of the mod listed Ulster
    # carves there, and an installed copy left behind would name colours that no longer exist
    by_file.setdefault("00_west_europe.txt", [])
    for sfile, adds in by_file.items():
        dst = os.path.join(OUT_SR, sfile)
        shutil.copy2(os.path.join(V3_MAP, "state_regions", sfile), dst)
        update_state_region_file(dst, adds)
        print("Patched state_region file:", sfile, len(adds), "additions")
    # xA000B0 was the impassable farm island of STATE_TAHITI: both stay with the Tahitian half of the swap
    retarget_keys(os.path.join(OUT_SR, "12_indonesia.txt"), "STATE_TAHITI", ("impassable", "farm"), "xA000B0", "xFA100E")
    # Chinkiang (the mine hub of Nanking) is on the south bank; vanilla's colour for it lies north of the river,
    # which is North China here, while its own spline node already stands in x11A5D0
    retarget_keys(os.path.join(OUT_SR, "11_east_asia.txt"), "STATE_NANJING", ("mine",), "x0A91BF", "x11A5D0")

    # Save metadata for downstream state assignment & validator
    meta = {
        desc: {"state_file": sfile, "state": st, "parent": parent_hex, "hex": f"x{new_hex[1:].upper()}"}
        for sfile, st, parent_hex, new_hex, desc in edits
    }
    with open(META_JSON, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    print("Saved", META_JSON)


if __name__ == "__main__":
    main()
