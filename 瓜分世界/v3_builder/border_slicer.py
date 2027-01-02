"""Razor-flat straight-line border slicer for 《瓜分世界》 (1938-06-24) on Victoria 3.

Runs cleanly on top of vanilla V3 provinces.png + map_patcher.py's carved provinces. After the straight
lines it (1) rejoins any province the slicing left in pieces and (2) applies the "moves" of
data/map_pixels.json, which bring the remaining borders onto the original map (see make_map_pixels.py).
For every geometric straight-line border in the original map (geometry.json / tools/*.py),
slices V3 province pixels along the exact mathematical line using 4-connected multi-source
BFS reassignment strictly between adjacent land provinces of the two flanking polities:
  - NEVER touches water, oceans, lakes, or third-party countries
  - NEVER drops any province below 20 pixels or breaks any city/port/farm/mine/wood hub
  - Guarantees every touched single-component province remains 100% 4-connected
  - Requires ZERO extra provinces or state_regions edits!
"""
import os
import sys
import json
from collections import deque
import numpy as np
from PIL import Image
from scipy.ndimage import label, binary_dilation

Image.MAX_IMAGE_PIXELS = None
BUILDER_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BUILDER_DIR)

import guafen_config as cfg
import map_fixes
import map_nav
import map_patcher
import state_assignments as sa
import geom_exact as ge

MOD_DIR = cfg.MOD_DIR
PNG_PATH = os.path.join(MOD_DIR, "map_data", "provinces.png")
OWN_PATH = os.path.join(cfg.WORK_DIR, "ownership.json")


def ll_to_px_arr(lons, lats):
    px = 4096.0 + np.asarray(lons, dtype=np.float64) * (8192.0 / 360.0)
    m_deg = np.degrees(1.25 * np.log(np.tan(np.pi / 4.0 + 0.4 * np.radians(np.asarray(lats, dtype=np.float64)))))
    py = 2104.5 - m_deg * (8192.0 / 360.0)
    return px, py


def px_to_ll_grid(xs, ys):
    lons = (xs - 4096.0) * (360.0 / 8192.0)
    m_rad = np.radians((2104.5 - ys) * (360.0 / 8192.0))
    lats = np.degrees(2.5 * (np.arctan(np.exp(0.8 * m_rad)) - np.pi / 4.0))
    return lons, lats


def _bfs_assign(sub_code, seed_mask, domain_mask):
    """4-connected multi-source BFS assigning every pixel in domain_mask the code of its
    nearest 4-connected seed pixel in seed_mask. Returns (out_code, assigned_mask)."""
    h, w = sub_code.shape
    out = np.zeros_like(sub_code)
    visited = np.zeros((h, w), dtype=bool)
    ys, xs = np.where(seed_mask)
    q = deque()
    for y, x in zip(ys.tolist(), xs.tolist()):
        out[y, x] = sub_code[y, x]
        visited[y, x] = True
        q.append((y, x))
    while q:
        y, x = q.popleft()
        c = out[y, x]
        if y > 0 and domain_mask[y - 1, x] and not visited[y - 1, x]:
            visited[y - 1, x] = True
            out[y - 1, x] = c
            q.append((y - 1, x))
        if y + 1 < h and domain_mask[y + 1, x] and not visited[y + 1, x]:
            visited[y + 1, x] = True
            out[y + 1, x] = c
            q.append((y + 1, x))
        if x > 0 and domain_mask[y, x - 1] and not visited[y, x - 1]:
            visited[y, x - 1] = True
            out[y, x - 1] = c
            q.append((y, x - 1))
        if x + 1 < w and domain_mask[y, x + 1] and not visited[y, x + 1]:
            visited[y, x + 1] = True
            out[y, x + 1] = c
            q.append((y, x + 1))
    return out, visited


def _make_side_mask(xs, ys, mode, pts_ll):
    """Return boolean mask `want_A` over 2D pixel coordinate grids (xs, ys) in exact pixel space.
    Modes:
      - 'west_of_x': A is west (px < line_x(py)) of polyline sorted by lat
      - 'north_of_y': A is north (py < line_y(px)) of polyline sorted by lon
    Uses exact linear interpolation in V3 pixel coordinates so straight segments are
    1-pixel-exact Euclidean lines on provinces.png!
    """
    pts_px = [ge.v3_ll_to_px(lo, la) for lo, la in pts_ll]
    if mode == "west_of_x":
        # Sort by ascending py (north to south)
        pts_px = sorted(pts_px, key=lambda p: p[1])
        py_k = np.array([p[1] for p in pts_px], dtype=np.float64)
        px_k = np.array([p[0] for p in pts_px], dtype=np.float64)
        cut_x = np.interp(ys, py_k, px_k)
        return xs < cut_x
    elif mode == "north_of_y":
        # Sort by ascending px (west to east)
        pts_px = sorted(pts_px, key=lambda p: p[0])
        px_k = np.array([p[0] for p in pts_px], dtype=np.float64)
        py_k = np.array([p[1] for p in pts_px], dtype=np.float64)
        cut_y = np.interp(xs, px_k, py_k)
        return ys < cut_y
    else:
        raise ValueError(f"Unknown mode: {mode}")


def slice_border(code, code_to_tag, hub_codes, spec, min_keep_px=22):
    """Slice a single straight-line border spec cleanly in-place on `code`."""
    name = spec["name"]
    tags_A = set(spec["tags_A"])
    tags_B = set(spec["tags_B"])
    lon0, lon1, lat0, lat1 = spec["roi"]
    mode = spec["mode"]
    pts_ll = spec["pts"]

    # Compute pixel ROI (padded slightly)
    x0f, y1f = ge.v3_ll_to_px(lon0, lat0)
    x1f, y0f = ge.v3_ll_to_px(lon1, lat1)
    H, W = code.shape
    x0 = max(0, int(np.floor(min(x0f, x1f))) - 2)
    x1 = min(W, int(np.ceil(max(x0f, x1f))) + 3)
    y0 = max(0, int(np.floor(min(y0f, y1f))) - 2)
    y1 = min(H, int(np.ceil(max(y0f, y1f))) + 3)

    sub = code[y0:y1, x0:x1].copy()
    sh, sw = sub.shape
    yy, xx = np.mgrid[y0:y1, x0:x1]

    # Identify pixels in ROI belonging to tags_A or tags_B
    uniq = np.unique(sub)
    codes_A = {int(u) for u in uniq if code_to_tag.get(int(u)) in tags_A}
    codes_B = {int(u) for u in uniq if code_to_tag.get(int(u)) in tags_B}
    if not codes_A or not codes_B:
        print(f"  [SKIP] {name}: missing side A({len(codes_A)}) or B({len(codes_B)})")
        return 0, 0

    is_A = np.isin(sub, list(codes_A))
    is_B = np.isin(sub, list(codes_B))
    is_AB = is_A | is_B

    # Restrict strictly to the band around the line (optional max_dist_px guard so we never cross unrelated areas)
    want_A = _make_side_mask(xx.astype(np.float64), yy.astype(np.float64), mode, pts_ll)
    if "extra_mask" in spec:
        lons, lats = px_to_ll_grid(xx.astype(np.float64), yy.astype(np.float64))
        active = spec["extra_mask"](lons, lats)
    else:
        active = np.ones((sh, sw), dtype=bool)

    work_AB = is_AB & active

    # Pre-check: protect any province whose remaining pixels on its OWN side (across the WHOLE map!) would drop < min_keep_px!
    # Also check global pixel count for any province that would lose pixels.
    to_B = work_AB & is_A & (~want_A)   # A pixels currently on B side
    to_A = work_AB & is_B & want_A      # B pixels currently on A side

    protected = set()
    for p_code in np.unique(sub[to_B | to_A]).tolist():
        p_code = int(p_code)
        # Count total pixels of p_code globally vs pixels it would lose in ROI
        total_global = int(np.count_nonzero(code == p_code))
        lose_mask = (sub == p_code) & (to_B if p_code in codes_A else to_A)
        lose_cnt = int(np.count_nonzero(lose_mask))
        rem = total_global - lose_cnt
        floor = 35 if p_code in hub_codes else min_keep_px
        if rem < floor:
            protected.add(p_code)

    if protected:
        # Don't strip pixels from protected provinces (prevents extinction/hub loss!)
        prot_mask = np.isin(sub, list(protected))
        # Print diagnostic so we know if any province sits entirely on the opposite side!
        prot_info = [(f"X{c:06X}", code_to_tag[c], int(np.count_nonzero(code == c)), c in hub_codes) for c in sorted(protected)]
        print(f"  [GUARD] {name}: protected {len(protected)} provs from extinction: {prot_info}")
        to_B = to_B & (~prot_mask)
        to_A = to_A & (~prot_mask)

    # Multi-source 4-connected BFS:
    # Side A: seeds = correctly-sided A pixels (inside full ROI is_A & want_A, plus protected A), domain = (is_A & want_A) | to_A
    seed_A = is_A & (want_A | ~active)
    dom_A = seed_A | to_A
    fill_A, vis_A = _bfs_assign(sub, seed_A, dom_A)

    seed_B = is_B & ((~want_A) | ~active)
    dom_B = seed_B | to_B
    fill_B, vis_B = _bfs_assign(sub, seed_B, dom_B)

    new_sub = sub.copy()
    apply_A = to_A & vis_A
    apply_B = to_B & vis_B
    new_sub[apply_A] = fill_A[apply_A]
    new_sub[apply_B] = fill_B[apply_B]

    moved_B2A = int(np.count_nonzero(apply_A))
    moved_A2B = int(np.count_nonzero(apply_B))

    # Connectivity repair: check every shrunk province (lost pixels) so it NEVER splits into 2 pieces!
    touched_shrunk = set(np.unique(sub[apply_A | apply_B]).tolist())
    repaired = 0
    for p_code in touched_shrunk:
        p_code = int(p_code)
        # Check on slightly padded global slice around this province's pixels in ROI
        pm = new_sub == p_code
        if not pm.any():
            continue
        lbl, ncc = label(pm)  # 4-connected by default!
        if ncc > 1:
            # Check if it was already multi-component before slicing
            _, orig_ncc = label(sub == p_code)
            if orig_ncc == 1:
                # Keep the largest component; reassign smaller detached fragments to nearest same-side same-tag neighbor!
                counts = np.bincount(lbl.ravel())
                counts[0] = 0
                keep_id = int(np.argmax(counts))
                frag = pm & (lbl != keep_id)
                same_side_mask = (is_A if p_code in codes_A else is_B)
                # Build same-tag seeds excluding the fragment itself
                same_tag_codes = codes_A if p_code in codes_A else codes_B
                same_seeds = np.isin(new_sub, list(same_tag_codes)) & (~frag)
                f_fill, f_vis = _bfs_assign(new_sub, same_seeds, same_seeds | frag)
                ok = frag & f_vis
                new_sub[ok] = f_fill[ok]
                repaired += int(np.count_nonzero(ok))

    code[y0:y1, x0:x1] = new_sub
    print(f"  [OK] {name:38s}: B->A={moved_B2A:5d} px, A->B={moved_A2B:5d} px" + (f", repaired={repaired} px" if repaired else ""))
    return moved_B2A, moved_A2B


def rejoin_fragments(base, code, code_to_tag):
    """The per-line repair only looks inside the line's window. Here every connected piece a province had
    before slicing must stay one piece: smaller offcuts go to the neighbouring province they touch most,
    one of the same owner if there is one. Returns the number of pixels reassigned."""
    changed = np.unique(np.concatenate([base[base != code], code[base != code]]))
    total = 0
    cross = [[0, 1, 0], [1, 1, 1], [0, 1, 0]]
    for _ in range(4):
        moved = 0
        for p in changed.tolist():
            if p not in code_to_tag:
                continue
            ys, xs = np.where((base == p) | (code == p))
            sl = (slice(max(0, ys.min() - 1), ys.max() + 2), slice(max(0, xs.min() - 1), xs.max() + 2))
            was, view = base[sl] == p, code[sl]
            wl, wn = label(was, cross)
            nl, nn = label(view == p, cross)
            if nn <= wn:
                continue
            keep = set()
            for i in range(1, wn + 1):
                hit = nl[(wl == i) & (view == p)]
                if len(hit):
                    keep.add(int(np.bincount(hit).argmax()))
            for j in range(1, nn + 1):
                if j in keep:
                    continue
                frag = nl == j
                ring = binary_dilation(frag, cross) & ~frag
                nb = view[ring]
                nb = nb[(nb != p) & np.isin(nb, list(code_to_tag))]
                if not len(nb):
                    continue
                vals, cnt = np.unique(nb, return_counts=True)
                best = max(zip(vals.tolist(), cnt.tolist()), key=lambda vc: (code_to_tag[vc[0]] == code_to_tag[p], vc[1], vc[0]))
                view[frag] = best[0]
                moved += int(frag.sum())
        total += moved
        if not moved:
            break
    return total


def apply_moves(code):
    """data/map_pixels.json "moves": pixels handed from one province to a neighbour, following the original map"""
    moves = map_patcher.load_pixels()["moves"]
    done = bad = 0
    for m in moves:
        d, b = map_patcher.paint(code, m["from"], m["runs"], m["to"])
        done += d
        bad += b
    print(f"  {len(moves)} moves from map_pixels.json: {done} px")
    if bad > done * 0.01:
        raise RuntimeError(f"map_pixels.json moves are stale: {bad} pixels are not what they expect; "
                           "regenerate with make_map_pixels.py borders")
    if bad:
        print(f"  WARNING map_pixels.json: {bad} pixels skipped (their province changed); consider regenerating")


# Provinces that the moves leave as slivers of a few pixels' width, because the frontier runs along them:
# they are filled out again from neighbours of the SAME owner, so no frontier changes. (province, donors, size)
REGROW = [
    ("XC8CEB1", ("X6CD43B",), 125),                           # Hunan shore of the lake at Jiujiang
    ("X838F91", ("XC8CEB1",), 70),                            # its neighbour, fed from the one above
    ("X9EE58F", ("X34694E",), 105),                           # Manchurian frontier on the Tao'er
    ("X82F9A2", ("XE03060", "X20B9B8", "XD4F3DE"), 115),      # Russian Gansu against Shaan-Gan
]


def regrow_slivers(code, code_to_tag, pad=40):
    """grow each REGROW province into its donors, pixel by pixel, most enclosed first; donors stay in one piece"""
    four = ((-1, 0), (1, 0), (0, -1), (0, 1))
    for prov, donors, size in REGROW:
        p = int(prov[1:], 16)
        ds = [int(d[1:], 16) for d in donors]
        assert all(code_to_tag[d] == code_to_tag[p] for d in ds), f"REGROW {prov}: donor of another owner"
        ys, xs = np.where(code == p)
        view = code[ys.min() - pad:ys.max() + pad + 1, xs.min() - pad:xs.max() + pad + 1]
        pieces = {d: label(view == d)[1] for d in ds}
        before = int((view == p).sum())
        while int((view == p).sum()) < size:
            own = view == p
            cy, cx = (a.mean() for a in np.where(own))
            cand = []
            for y, x in zip(*np.where(binary_dilation(own) & np.isin(view, ds))):
                n4 = sum(bool(own[y + dy, x + dx]) for dy, dx in four)
                n8 = int(own[y - 1:y + 2, x - 1:x + 2].sum())
                cand.append((-n4, -n8, float((y - cy) ** 2 + (x - cx) ** 2), int(y), int(x)))
            for *_, y, x in sorted(cand):
                d = int(view[y, x])
                view[y, x] = p
                if label(view == d)[1] <= pieces[d]:
                    break
                view[y, x] = d
            else:
                raise RuntimeError(f"REGROW {prov}: no pixel left to take at {int((view == p).sum())} px")
        print(f"  regrown {prov}: {before} -> {int((view == p).sum())} px")


def build_specs():
    """All geometric straight-line borders worldwide from geometry.json & tools/*.py."""
    return [
        # =====================================================================
        # 1. ARABIA (arabia.py: 1913 Blue, 1914 Violet, Trucial, Dhofar)
        # =====================================================================
        {
            "name": "Arabia_1913_Blue_Line",
            "tags_A": ["NEJ"],
            "tags_B": ["ABU", "OMA"],
            "roi": (49.2, 51.6, 19.6, 25.8),
            "mode": "west_of_x",
            "pts": [(50.75, 25.75), (50.37, 25.45), (50.37, 20.00), (50.37, 19.50)],
        },
        {
            "name": "Arabia_1914_Violet_Line",
            "tags_A": ["NEJ", "YEM"],
            "tags_B": ["ADE"],
            "roi": (45.2, 51.2, 14.4, 20.4),
            "mode": "north_of_y",
            "pts": [(45.30, 14.44), (45.75, 14.93), (50.37, 20.00), (51.00, 20.69)],
        },
        {
            "name": "Arabia_Trucial_Oman",
            "tags_A": ["ABU"],
            "tags_B": ["OMA"],
            "roi": (50.0, 56.0, 21.0, 23.6),
            "mode": "north_of_y",
            "pts": [(50.00, 21.62), (50.37, 21.62), (52.38, 21.74), (54.04, 22.07), (55.28, 22.63), (55.61, 23.57)],
        },
        {
            "name": "Arabia_Dhofar_Oman_Aden",
            "tags_A": ["OMA"],
            "tags_B": ["ADE"],
            "roi": (49.8, 53.8, 16.2, 20.4),
            "mode": "north_of_y",
            "pts": [(49.80, 20.34), (50.37, 20.00), (51.22, 19.57), (52.07, 18.92), (53.14, 16.67), (53.40, 16.10)],
        },

        # =====================================================================
        # 2. NORTH AFRICA (Libya/Egypt 24E, Sarra 22N, 1899 Chad, Tarfaya, Algeria V)
        # =====================================================================
        {
            "name": "Libya_Egypt_24E_Jaghbub",
            "tags_A": ["LBY"],
            "tags_B": ["EGY"],
            "roi": (22.8, 26.0, 21.5, 32.5),
            "mode": "west_of_x",
            "pts": [(23.97, 21.50), (23.97, 30.00), (24.84, 31.37), (25.25, 32.00)],
        },
        {
            "name": "Libya_Sudan_22N_Sarra",
            "tags_A": ["LBY"],
            "tags_B": ["SUD"],
            "roi": (18.0, 24.6, 21.0, 23.0),
            "mode": "north_of_y",
            "pts": [(17.50, 22.00), (25.00, 22.00)],
        },
        {
            "name": "Egypt_Sudan_22N",
            "tags_A": ["EGY"],
            "tags_B": ["SUD"],
            "roi": (23.5, 34.5, 21.3, 22.7),
            "mode": "north_of_y",
            "pts": [(23.50, 22.00), (35.00, 22.00)],
        },
        {
            "name": "Chad_1899_AngloFrench_Line",
            "tags_A": ["LBY", "SUD"],
            "tags_B": ["FEA"],
            "roi": (14.5, 24.5, 18.8, 24.2),
            "mode": "north_of_y",
            "pts": [(14.50, 22.82), (15.00, 23.00), (16.00, 23.45), (23.97, 19.50), (24.60, 19.19)],
        },
        {
            "name": "Chad_Sudan_24E",
            "tags_A": ["FEA"],
            "tags_B": ["SUD"],
            "roi": (23.0, 25.0, 16.0, 19.50),
            "mode": "west_of_x",
            "pts": [(23.97, 16.00), (23.97, 19.50)],
        },
        {
            "name": "Algeria_FWA_Sahara_V",
            "tags_A": ["ALD"],
            "tags_B": ["FWA"],
            "roi": (-9.0, 12.4, 18.4, 27.8),
            "mode": "north_of_y",
            # east of -1.59 sampled from the drawing, which bows north of the straight run to the corner
            "pts": [
                (-8.61, 27.45), (-1.59, 22.93), (-0.09, 21.87), (0.91, 21.11), (1.41, 20.65), (1.91, 20.23),
                (2.91, 19.85), (3.05, 19.45), (3.33, 18.96),
                (3.91, 18.96), (4.91, 19.21), (5.91, 19.47), (6.41, 19.89), (7.91, 20.99), (8.91, 21.53),
                (10.91, 22.75), (11.91, 23.20), (12.50, 23.55),
            ],
        },
        {
            "name": "SpanishSahara_Tarfaya_East_8.61W",
            "tags_A": ["SSH"],
            "tags_B": ["MOR", "ALD", "FWA"],
            "roi": (-9.5, -7.8, 25.98, 28.0),
            "mode": "west_of_x",
            "pts": [(-8.61, 25.98), (-8.61, 28.00)],
            "extra_mask": lambda lo, la: la >= 25.98,
        },
        # no line along the north of the Cape Juby strip: the original draws it up to 28.6N, following no
        # straight line, so data/map_pixels.json does that stretch

        # =====================================================================
        # 3. SUB-SAHARAN AFRICA (Neukamerun straight borders & Caprivi Strip)
        # =====================================================================
        {
            "name": "Neukamerun_South_Gabon_Congo",
            "tags_A": ["CMR"],
            "tags_B": ["FEA"],
            "roi": (9.0, 16.0, 0.2, 2.2),
            "mode": "north_of_y",
            "pts": [(9.00, 0.55), (10.50, 0.72), (12.00, 0.90), (14.00, 1.25), (15.95, 1.55)],
        },
        {
            "name": "Neukamerun_NE_Ubangi_Waddai",
            "tags_A": ["CMR"],
            "tags_B": ["FEA"],
            "roi": (15.6, 19.4, 3.6, 10.0),
            "mode": "west_of_x",
            "pts": [(18.95, 3.60), (18.95, 3.80), (17.35, 5.40), (16.70, 7.20), (16.75, 8.70), (16.25, 9.45), (15.80, 10.00)],
        },
        {
            "name": "Neukamerun_Congo_Prong_West",
            "tags_A": ["FEA"],
            "tags_B": ["CMR"],
            "roi": (15.3, 17.2, -1.8, 1.6),
            "mode": "west_of_x",
            "pts": [(15.95, 1.60), (16.02, 0.30), (16.30, -0.45), (16.65, -1.25), (16.95, -1.80)],
        },
        {
            "name": "Neukamerun_Congo_Prong_East",
            "tags_A": ["CMR"],
            "tags_B": ["FEA"],
            "roi": (16.7, 18.2, -1.7, 3.7),
            "mode": "west_of_x",
            "pts": [(17.15, -1.70), (17.15, -0.30), (17.35, 1.00), (17.50, 2.50), (17.65, 3.70)],
        },
        {
            "name": "Caprivi_Strip_South",
            "tags_A": ["GSA"],
            "tags_B": ["BEC"],
            "roi": (20.8, 25.4, -18.9, -17.4),
            "mode": "north_of_y",
            # sampled from the drawing, including the Linyanti bend at 23.7E
            "pts": [(20.80, -18.64), (21.50, -18.57), (22.30, -18.45), (23.10, -18.32), (23.30, -18.36),
                    (23.50, -18.66), (23.70, -18.74), (23.90, -18.49), (24.10, -18.32), (24.50, -18.23),
                    (24.90, -17.98), (25.40, -17.90)],
        },

        # =====================================================================
        # 4. AMERICAS (1777 San Ildefonso, Peru/La Plata Acre, 1848 NM 32.37N, Belize, Miskito)
        # =====================================================================
        {
            "name": "Amazonas_1777_San_Ildefonso",
            "tags_A": ["BRZ"],
            "tags_B": ["PEU", "ARG"],
            "roi": (-73.92, -62.9, -8.1, -6.7),
            "mode": "north_of_y",
            "pts": [(-73.95, -7.40), (-62.94, -7.60), (-62.50, -7.61)],
            "extra_mask": lambda lo, la: (lo >= -73.92) & (lo < (-62.94 + (la + 7.60) * (63.96 - 62.94) / (8.77 - 7.60))),
        },
        {
            "name": "Acre_Peru_LaPlata_Meridian",
            "tags_A": ["PEU"],
            "tags_B": ["ARG"],
            "roi": (-70.4, -68.2, -11.4, -7.3),
            "mode": "west_of_x",
            "pts": [(-69.25, -7.30), (-69.35, -9.00), (-69.55, -11.00), (-69.20, -11.50)],
        },
        {
            "name": "NewMexico_1848_32.37N",
            "tags_A": ["USA"],
            "tags_B": ["MEX"],
            "roi": (-109.4, -106.9, 31.8, 32.9),
            "mode": "north_of_y",
            "pts": [(-109.50, 32.37), (-106.85, 32.37)],   # ends on the Rio Grande
        },
        {
            "name": "Miskito_West_Meridian",
            "tags_A": ["UCA"],
            "tags_B": ["MIS"],
            "roi": (-85.0, -83.6, 12.1, 14.8),   # the original ends the kingdom short of Cape Gracias
            "mode": "west_of_x",
            "pts": [(-84.25, 11.80), (-84.25, 15.00)],
        },
        # no line along the south: 12.1N ran through Bluefields, the seat of the kingdom and the port of its
        # state, and gave both to Spanish Central America; the foot of the V3 province is the frontier instead

        # =====================================================================
        # 5. ASIA (Sakhalin 50N, Manchuria 116.45E & 1907-12, Persia 1907/1915)
        # =====================================================================
        {
            "name": "Sakhalin_50N_Portsmouth",
            "tags_A": ["RUS"],
            "tags_B": ["JAP"],
            "roi": (141.5, 145.0, 49.0, 51.0),
            "mode": "north_of_y",
            "pts": [(141.50, 50.00), (145.00, 50.00)],
        },
        {
            "name": "Manchuria_116.45E_Beijing_Meridian",
            "tags_A": ["RUS"],
            "tags_B": ["DMZ"],
            "roi": (115.6, 117.6, 40.5, 42.5),
            "mode": "west_of_x",
            "pts": [(116.45, 40.40), (116.45, 42.30), (116.65, 42.60)],
        },
        # no line for the 1907/1912 frontier: the original runs it along the Tao'er and the Sungari, which
        # straight segments miss by up to 30 km; data/map_pixels.json follows the drawing instead
        {
            "name": "Persia_1907_1915_NE_Diagonal",
            "tags_A": ["RPE"],
            "tags_B": ["BPE"],
            "roi": (54.4, 61.4, 30.6, 35.0),
            "mode": "north_of_y",
            # the eastern end is sampled from the drawing: flat at 34.15N, then down to 33.9N before the Afghan line
            "pts": [(54.40, 31.00), (55.35, 31.10), (56.75, 32.10), (58.56, 34.08), (59.40, 34.16), (60.20, 33.92),
                    (60.55, 34.05), (61.40, 34.60)],
        },
    ]


def main():
    # Step 1: Always start from pristine vanilla + carved provinces!
    print("=== Step 1: Running map_patcher.py for clean carved base ===")
    map_patcher.main()

    print("\n=== Step 2: Loading provinces.png, ownership.json, state_regions ===")
    img = Image.open(PNG_PATH).convert("RGB")
    arr = np.array(img)
    code = (arr[:, :, 0].astype(np.uint32) << 16) | (arr[:, :, 1].astype(np.uint32) << 8) | arr[:, :, 2].astype(np.uint32)

    sr = sa.load_mod_state_regions()
    own = json.load(open(OWN_PATH, encoding="utf-8"))

    code_to_tag = {}
    for st, entries in own.items():
        for tag, _, ps in entries:
            for p in ps:
                code_to_tag[int(p[1:], 16)] = tag

    hub_codes = set()
    for st, info in sr.items():
        for k, h in info["hubs"].items():
            hub_codes.add(int(h[1:], 16))

    land_codes = set(code_to_tag.keys())
    orig_water_mask = ~np.isin(code, list(land_codes))
    orig_land_uniq = set(np.unique(code[~orig_water_mask]).tolist())
    print(f"Loaded {len(land_codes)} land provinces, {len(hub_codes)} hub provinces.")

    base = code.copy()
    print("\n=== Step 3: Slicing straight-line borders ===")
    specs = build_specs()
    tot_a, tot_b = 0, 0
    for sp in specs:
        m1, m2 = slice_border(code, code_to_tag, hub_codes, sp)
        tot_a += m1
        tot_b += m2
    print(f"\nTotal pixels cleanly sliced: {tot_a + tot_b} px (B->A={tot_a}, A->B={tot_b})")
    print(f"Rejoined offcuts: {rejoin_fragments(base, code, code_to_tag)} px")

    if os.environ.get("GUAFEN_NO_MOVES") != "1":   # =1 only while make_map_pixels.py regenerates them
        apply_moves(code)
        regrow_slivers(code, code_to_tag)
        print("\n=== Step 3b: River frontiers, corridor, small holdings (map_fixes) ===")
        map_fixes.apply(code, code_to_tag, hub_codes, rejoin_fragments)

    # Step 4: Global Integrity Verification
    print("\n=== Step 4: Global Integrity Verification ===")
    new_water_mask = ~np.isin(code, list(land_codes))
    assert np.array_equal(orig_water_mask, new_water_mask), "ERROR: Water/unmapped mask altered!"

    # Check every single land province still exists and >= 15 px
    flat = code.ravel()
    uniq, counts = np.unique(flat, return_counts=True)
    cnt_map = dict(zip(uniq.tolist(), counts.tolist()))
    missing = [f"X{c:06X}" for c in orig_land_uniq if cnt_map.get(c, 0) == 0]
    tiny = [(f"X{c:06X}", cnt_map.get(c, 0)) for c in orig_land_uniq if 0 < cnt_map.get(c, 0) < 15]
    assert not missing, f"ERROR: Vanished provinces: {missing}"
    print(f"  All {len(orig_land_uniq)} land provinces intact (0 vanished, {len(tiny)} < 15 px: {tiny[:10]})")

    # Step 5: Save provinces.png
    out_arr = np.empty_like(arr)
    out_arr[:, :, 0] = (code >> 16) & 0xFF
    out_arr[:, :, 1] = (code >> 8) & 0xFF
    out_arr[:, :, 2] = code & 0xFF
    Image.fromarray(out_arr, mode="RGB").save(PNG_PATH, optimize=False)
    print(f"Saved sliced provinces.png -> {PNG_PATH}")

    # Step 6: harbours and the moved port
    if os.environ.get("GUAFEN_NO_MOVES") != "1":
        shipped = np.array(Image.open(os.path.join(cfg.V3_MAP, "provinces.png")).convert("RGB")).astype(np.uint32)
        map_nav.main(code, (shipped[:, :, 0] << 16) | (shipped[:, :, 1] << 8) | shipped[:, :, 2], land_codes)


if __name__ == "__main__":
    main()
