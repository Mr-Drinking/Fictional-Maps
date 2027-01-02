"""Regenerate data/map_pixels.json, the pixel work that follows the original map where a written rule cannot.

NOT a build step: the build only reads the json. Run it again after changing province ownership or carves.

  python make_map_pixels.py carves  --maptool DIR
  python make_map_pixels.py borders --maptool DIR --stage DIR

--maptool  the map comparison tool (audit_maptool). It registers 瓜分世界.svg on provinces.png, so that
           for every V3 pixel the polity the ORIGINAL map shows there is known.
--stage    a stage_mod built with "moves" emptied (GUAFEN_NO_MOVES=1 python build.py ...)

"carves"  new provinces, applied by map_patcher.py on the vanilla png.
"moves"   pixels handed from one province to a neighbour, applied by border_slicer.py after the straight lines.
"""
import argparse
import json
import math
import os
import re
import glob
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

import guafen_config as cfg
import genlib

Image.MAX_IMAGE_PIXELS = None
OUT = os.path.join(cfg.DATA_DIR, "map_pixels.json")
H, W = 3616, 8192
CROSS = ndimage.generate_binary_structure(2, 1)


def load_png(path):
    a = np.array(Image.open(path).convert("RGB")).astype(np.int32)
    return (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]


def hx(c):
    return f"x{int(c):06X}"


def cd(h):
    return int(h[1:], 16)


# ------------------------------------------------------------------ what the original map shows
def original_tags(maptool, land_mask):
    """E[y,x] = index into `tags` of the polity the original map shows at a land pixel (0 = none / not a tag)."""
    sys.path.insert(0, maptool)
    import common as M
    polities = M.polities()
    ti = M.tag_info(M.catalog())
    zh2tag = {zh: t for t, (zh, _) in ti.items()}
    pol = np.load(M.L("orig_polity.npy"))
    h, w = pol.shape
    er = ndimage.binary_erosion(pol > 0, border_value=1)
    by, bx = np.nonzero((pol > 0) & ~er)
    coast = cKDTree(np.c_[(bx + .5) / M.S + M.X0, (by + .5) / M.S + M.Y0])
    bp = pol[by, bx]
    vy, vx = np.nonzero(land_mask)
    field = M.warp()
    X = np.empty(len(vy))
    Y = np.empty(len(vy))
    for a in range(0, len(vy), 2_000_000):
        X[a:a + 2_000_000], Y[a:a + 2_000_000] = M.v3px2svg(vx[a:a + 2_000_000] + .5, vy[a:a + 2_000_000] + .5, field)
    xi = np.floor((X - M.X0) * M.S).astype(np.int64)
    yi = np.floor((Y - M.Y0) * M.S).astype(np.int64)
    inside = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
    v = np.zeros(len(X), np.int16)
    v[inside] = pol[yi[inside], xi[inside]]
    off = np.nonzero(v == 0)[0]
    d, i = coast.query(np.c_[X[off], Y[off]], distance_upper_bound=3.0, workers=-1)
    near = np.isfinite(d)
    v[off[near]] = bp[i[near]]
    tags = [""] + sorted(ti)
    tid = {t: k for k, t in enumerate(tags)}
    lut = np.zeros(max(polities) + 1, np.int16)
    for pid, p in polities.items():
        t = zh2tag.get(p["zh"])
        lut[pid] = tid[t] if t else 0
    E = np.zeros((H, W), np.int16)
    E[vy, vx] = lut[v]
    snapped = np.zeros((H, W), bool)
    snapped[vy[off], vx[off]] = True
    return E, tags, snapped


def runs_of(mask, oy=0, ox=0):
    """boolean window -> [[y, x_first, x_last], ...] in png coordinates"""
    out = []
    for y in np.nonzero(mask.any(axis=1))[0]:
        xs = np.nonzero(mask[y])[0]
        start = prev = xs[0]
        for x in xs[1:]:
            if x != prev + 1:
                out.append([int(y + oy), int(start + ox), int(prev + ox)])
                start = x
            prev = x
        out.append([int(y + oy), int(start + ox), int(prev + ox)])
    return out


def largest(mask):
    lbl, n = ndimage.label(mask, CROSS)
    if n <= 1:
        return mask
    sizes = np.bincount(lbl.ravel())
    sizes[0] = 0
    return lbl == int(sizes.argmax())


# ================================================================== phase 1: new provinces
def make_carves(maptool):
    code = load_png(os.path.join(cfg.V3_MAP, "provinces.png"))
    dm = genlib.read_text(os.path.join(cfg.V3_MAP, "default.map"))
    water = [cd(p) for p in re.findall(r"x[0-9A-Fa-f]{6}", dm)]
    E, tags, _ = original_tags(maptool, ~np.isin(code, water))
    T = {t: k for k, t in enumerate(tags)}
    yy, xx = np.mgrid[0:H, 0:W]
    carves, premoves = [], []

    def parents(*hexes):
        return np.isin(code, [cd(h) for h in hexes])

    def box(x0, x1, y0, y1):
        m = np.zeros((H, W), bool)
        m[y0:y1 + 1, x0:x1 + 1] = True
        return m

    def emit(new, state, sfile, name, sources, mask):
        taken = []
        for p in sources:
            m = mask & (code == cd(p))
            if m.any():
                ys, xs = np.nonzero(m)
                taken.append({"from": p, "runs": runs_of(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ys.min(), xs.min())})
        assert taken, f"{name}: nothing selected"
        carves.append({"hex": new, "state": state, "file": sfile, "name": name, "terrain_of": sources[0], "take": taken})
        code[mask & parents(*sources)] = cd(new)
        print(f"  {new} {name}: {int((code == cd(new)).sum())} px from {[t['from'] for t in taken]}")

    # Sanmen Bay. The Italian part keeps the vanilla colour xC7DEC3 (so that the engine's own province data
    # goes with it); what is left of xC7DEC3 becomes the new province, and the bay's share of xB09000 moves over.
    rest = parents("xC7DEC3") & (E != T["IEA"])
    emit("xFA1002", "STATE_ZHEJIANG", "11_east_asia.txt", "Sanmen_Rest", ["xC7DEC3"], largest(rest))
    m = parents("xB09000") & (E == T["IEA"])
    ys, xs = np.nonzero(m)
    premoves.append({"from": "xB09000", "to": "xC7DEC3", "runs": runs_of(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ys.min(), xs.min())})
    code[m] = cd("xC7DEC3")
    rest_zgs = parents("xB09000") & (E == T["ZGS"]) & box(6866, 6880, 1410, 1424)
    if rest_zgs.any():
        ys, xs = np.nonzero(rest_zgs)
        premoves.append({"from": "xB09000", "to": "xFA1002", "runs": runs_of(rest_zgs[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ys.min(), xs.min())})
        code[rest_zgs] = cd("xFA1002")

    # Olivenza: the Portuguese ground round the town (38.7N 7.1W), which V3 counts into xE47DCF's neighbour x679A01
    m = parents("x679A01") & (E == T["POR"]) & box(3925, 3940, 1167, 1184)
    emit("xFA1003", "STATE_EXTREMADURA", "01_south_europe.txt", "Olivenza", ["x679A01"], largest(m))

    # French India: the three settlements the audit found misplaced, shaped as the original draws them
    m = parents("x9070A0", "x8B1F32") & (E == T["PND"]) & box(5950, 5985, 1705, 1730)
    emit("xFA1010", "STATE_CIRCARS", "10_india.txt", "Yanam", ["x9070A0", "x8B1F32"], largest(m))
    # Chandernagore: no landlocked enclave in this world (user), so it sits on the Hooghly estuary, not at its
    # true place upriver. The pixels in data/map_pixels.json were set by hand; this keeps a regeneration there.
    m = parents("x0A2277") & box(6095, 6109, 1592, 1605)
    emit("xFA1011", "STATE_WEST_BENGAL", "10_india.txt", "Chandernagore", ["x0A2277"], largest(m))
    m = parents("x99B424", "x10B060") & (E == T["PND"]) & box(5905, 5922, 1845, 1865)
    emit("xFA1012", "STATE_MADRAS", "10_india.txt", "Karaikal", ["x99B424", "x10B060"], largest(m))

    # Gilbert Islands: the southern atolls of the one province that holds them and the Marshalls
    m = parents("x808011") & (yy >= 2010) & (xx > 7900)
    emit("xFA1013", "STATE_EAST_MICRONESIA", "12_indonesia.txt", "Gilbert_Islands", ["x808011"], m)

    # a carve must not leave its parents in more pieces than they were: offcuts go to the carve (or a neighbour)
    vanilla = load_png(os.path.join(cfg.V3_MAP, "provinces.png"))
    new_codes = {cd(c["hex"]) for c in carves}
    for p in sorted({t["from"] for c in carves for t in c["take"]} | {"xB09000"}):
        v = cd(p)
        ys, xs = np.nonzero(vanilla == v)
        sl = (slice(ys.min() - 1, ys.max() + 2), slice(xs.min() - 1, xs.max() + 2))
        was, view = vanilla[sl] == v, code[sl]
        wl, wn = ndimage.label(was, CROSS)
        nl, nn = ndimage.label(view == v, CROSS)
        keep = set()
        for i in range(1, wn + 1):
            hit = nl[(wl == i) & (view == v)]
            if len(hit):
                keep.add(int(np.bincount(hit).argmax()))
        for j in range(1, nn + 1):
            if j in keep:
                continue
            frag = nl == j
            nb = view[ndimage.binary_dilation(frag, CROSS) & ~frag]
            nb = nb[(nb != v) & ~np.isin(nb, water)]
            if not len(nb):
                continue                                       # an island of the vanilla province
            vals, cnt = np.unique(nb, return_counts=True)
            to = max(zip(vals.tolist(), cnt.tolist()), key=lambda vc: (vc[0] in new_codes, vc[1]))[0]
            full = np.zeros((H, W), bool)
            full[sl] = frag
            fy, fx = np.nonzero(full)
            premoves.append({"from": p, "to": hx(to), "runs": runs_of(full[fy.min():fy.max() + 1, fx.min():fx.max() + 1], fy.min(), fx.min())})
            view[frag] = to
            print(f"  offcut of {p} ({int(frag.sum())} px) -> {hx(to)}")
    return carves, premoves


# ================================================================== phase 2: borders
# provinces whose shape must stay as it is
FIXED = [
    "xBC6ED3",                                   # Gibraltar (a dot on the original)
    "x51F0A0", "xF01160", "x0C6CB1",             # Goa, Daman, Diu (drawn enlarged or as dots)
    "xFA100F", "xB031E0",                        # Mahe, Macao (dots)
    "xBAA1D3",                                   # Weihaiwei (a marker only)
    "xD0EF40",                                   # Panama canal zone
    "xFA1010", "xFA1011", "xFA1012",             # French India carves, already exact
    "xC7DEC3",                                   # Sanmen Bay, already exact
    "xFA1007",                                   # St Martin
    "xB78E54", "x800111", "x72C072",             # Channel Islands, Iwo Jima, Inagua: false alarms of the comparison
    "x66BBD4",                                   # Kamerun's strip south of Spanish Guinea would be cut
]
# single blobs the thresholds would skip although they matter: x0, x1, y0, y1
FORCE_BOXES = [
    (3906, 3922, 714, 727),                      # Donegal neck: joins it to the rest of Ireland
]
# whole islands to hand over however far the next province of that power lies (other islands move only
# if such a province is within 40 px and the original clearly shows them as that power's)
FAR_ISLANDS = [                                  # (province, power, y from, y to): its island parts in that band
    ("x75A377", "SLM", 0, 2400),                 # Santa Cruz Islands
    ("x904090", "AST", 2325, 3616),              # Torres Strait (Thursday Island)
    ("xACFFA7", "GRE", 1150, 1175),              # northern Sporades (Pelion, the mainland part, stays)
]
# Peking - Tientsin - the sea - Shanhaiguan: the ground of the five powers is narrower than V3's provinces,
# so it is cut out whole and shared among them, each growing from a point on the line of the railway
CORRIDOR_TAG = "GJJ"
CORRIDOR_BOX = (6725, 6835, 1128, 1182)          # x0, x1, y0, y1
CORRIDOR_SEEDS = [
    ("x9BB46B", 6745, 1145), ("xD09080", 6753, 1156), ("x0FEECE", 6761, 1166), ("xE5DAD3", 6769, 1172),
    ("xB00D9D", 6777, 1164), ("xF151F1", 6785, 1160), ("xCDCDEE", 6796, 1161), ("x58AFAC", 6809, 1155),
    ("x6A5736", 6820, 1142),
]
CORRIDOR_EXTRA = [(6746, 1141, 4)]               # the Peking city graphic (x, y, radius) belongs to the zone
# V3's coast leaves the painted strip in pieces: these points of the railway tie it together
CORRIDOR_LINE = [(6745, 1143), (6744, 1147), (6753, 1156), (6761, 1166), (6769, 1172), (6777, 1164), (6785, 1160),
                 (6796, 1160), (6809, 1155), (6813, 1148), (6818, 1143), (6822, 1141)]
CORRIDOR_HALF = 2.2
# where the original departs from the straight line the slicer drew: x0, x1, y0, y1
OFF_THE_LINE = [
    (4845, 4878, 1590, 1608),                    # Bir Tawil, south of 22N, is Egypt's on the 1902 boundary
]
NEVER_TAGS = {"SAF"}                             # the river frontiers of South Africa stay (decided)


def read_stage(stage):
    code = load_png(os.path.join(stage, "map_data", "provinces.png"))
    own = {}
    state_of = {}
    t = genlib.read_text(os.path.join(stage, "common", "history", "states", "00_states.txt"))
    for sm in re.finditer(r"s:(STATE_\w+)\s*=\s*\{(.*?)^\t\}", t, re.M | re.S):
        for c in re.finditer(r"country = c:(\w+).*?owned_provinces = \{([^}]*)\}", sm.group(2), re.S):
            for p in c.group(2).split():
                own[cd(p)] = c.group(1)
                state_of[cd(p)] = sm.group(1)
    hubs = {}
    for base in (cfg.V3_DIR, stage):
        for f in glob.glob(os.path.join(base, "map_data", "state_regions", "*.txt")):
            if "99_seas" in f:
                continue
            for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", genlib.read_text(f), re.M | re.S):
                for k in ("city", "port", "farm", "mine", "wood"):
                    hm = re.search(rf'\b{k}\s*=\s*"?(x[0-9A-Fa-f]{{6}})', m.group(2))
                    if hm:
                        hubs[(m.group(1), k)] = cd(hm.group(1))
    return code, own, state_of, hubs


def anchors(hubs):
    """[(x, y, radius, province)]: strait crossings and port locators that must stay on their province"""
    out = []
    rows = genlib.read_text(os.path.join(cfg.V3_MAP, "adjacencies.csv")).splitlines()
    for line in rows[1:]:
        f = line.split(";")
        if len(f) < 8:
            continue
        for end, (a, b) in enumerate(((4, 5), (6, 7))):
            x, y = int(f[a]), int(f[b])
            if x >= 0 and y >= 0:
                out.append((x, H - 1 - y, 1, cd(f[end])))        # the file counts from the bottom
    t = genlib.read_text(os.path.join(cfg.V3_DIR, "gfx", "map", "map_object_data", "generated_map_object_locators_port.txt"))
    loc = {int(m.group(1)): (int(float(m.group(2))), int(H - float(m.group(3))))
           for m in re.finditer(r"id=(\d+)\s*position=\{\s*([\d.]+)\s+[\d.-]+\s+([\d.]+)", t)}
    for f in glob.glob(os.path.join(cfg.V3_MAP, "state_regions", "*.txt")):
        for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", genlib.read_text(f), re.M | re.S):
            i = re.search(r"\bid\s*=\s*(\d+)", m.group(2))
            if i and int(i.group(1)) in loc and (m.group(1), "port") in hubs:
                x, y = loc[int(i.group(1))]
                out.append((x, y, 3, hubs[(m.group(1), "port")]))
    return out


def around(a, x, y, r):
    return a[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]


def straight_lines(O, E, T, reach=3.5):
    """border_slicer.py draws exact parallels, meridians and treaty lines. The registration of the original
    is only good to a pixel or two there, so leave the ground along those lines as the slicer cut it."""
    import border_slicer
    import geom_exact
    mask = np.zeros((H, W), bool)
    for sp in border_slicer.build_specs():
        pts = [geom_exact.v3_ll_to_px(lo, la) for lo, la in sp["pts"]]
        lon0, lon1, lat0, lat1 = sp["roi"]
        xa, yb = geom_exact.v3_ll_to_px(lon0, lat0)
        xb, ya = geom_exact.v3_ll_to_px(lon1, lat1)
        x0, x1 = int(min(xa, xb)) - 2, int(max(xa, xb)) + 3
        y0, y1 = int(min(ya, yb)) - 2, int(max(ya, yb)) + 3
        yy, xx = np.mgrid[y0:y1, x0:x1]
        near = np.zeros(yy.shape, bool)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((xx + .5 - ax) * dx + (yy + .5 - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            near |= np.hypot(xx + .5 - ax - t * dx, yy + .5 - ay - t * dy) <= reach
        pair = [T[t] for t in sp["tags_A"] + sp["tags_B"]]
        mask[y0:y1, x0:x1] |= near & np.isin(O[y0:y1, x0:x1], pair) & np.isin(E[y0:y1, x0:x1], pair)
    return mask


def smooth_tags(E, land, ntags):
    """3x3 majority over land pixels, ties keep the pixel's own value"""
    best = np.zeros(E.shape, np.float32)
    out = E.copy()
    for k in range(1, ntags):
        m = E == k
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        sl = (slice(max(0, ys.min() - 1), min(H, ys.max() + 2)), slice(max(0, xs.min() - 1), min(W, xs.max() + 2)))
        n = ndimage.uniform_filter(m[sl].astype(np.float32), 3, mode="constant") + m[sl] * 0.01
        upd = (n > best[sl]) & land[sl]
        best[sl][upd] = n[upd]
        out[sl][upd] = k
    return out


def flood(fill, todo):
    """grow the non-zero labels of `fill` through the boolean `todo`, one ring at a time (4-connected)"""
    todo = todo.copy()
    while todo.any():
        grown = np.zeros_like(fill)
        for shift, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            r = np.roll(fill, shift, axis)
            take = todo & (grown == 0) & (r > 0)
            grown[take] = r[take]
        step = todo & (grown > 0)
        if not step.any():
            break
        fill[step] = grown[step]
        todo &= ~step
    return fill


def cut_corridor(new, E, T, ptag, idx):
    """returns the mask of the five-power zone after rebuilding it in `new`"""
    x0, x1, y0, y1 = CORRIDOR_BOX
    win = new[y0:y1, x0:x1]
    tag = T[CORRIDOR_TAG]
    members = [int(idx[cd(h)]) for h, _, _ in CORRIDOR_SEEDS]
    zone = (E[y0:y1, x0:x1] == tag) & (win > 0)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    for cx, cy, r in CORRIDOR_EXTRA:
        zone |= ((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r) & (win > 0)
    for (ax, ay), (bx, by) in zip(CORRIDOR_LINE, CORRIDOR_LINE[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((xx - ax) * dx + (yy - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        zone |= (np.hypot(xx - ax - t * dx, yy - ay - t * dy) <= CORRIDOR_HALF) & (win > 0)
    fill = np.zeros_like(win)
    for (h, sx, sy), p in zip(CORRIDOR_SEEDS, members):
        assert zone[sy - y0, sx - x0], f"corridor seed {h} lies outside the zone"
        fill[sy - y0, sx - x0] = p
    zone = largest(zone)
    fill = flood(fill, zone & (fill == 0))
    leftover = np.isin(win, members) & ~zone                   # the members' ground outside the zone
    win[fill > 0] = fill[fill > 0]
    # ... goes to the neighbouring provinces, each pixel to the power the original shows there
    for want in np.unique(E[y0:y1, x0:x1][leftover]):
        part = leftover & (E[y0:y1, x0:x1] == want)
        seeds = np.where((ptag[win] == want) & ~np.isin(win, members) & ~leftover, win, 0)
        got = flood(seeds, part)
        ok = part & (got > 0)
        win[ok] = got[ok]
        leftover &= ~ok
    rest = np.where(~np.isin(win, members) & (win > 0), win, 0)
    got = flood(rest, leftover)
    ok = leftover & (got > 0)
    win[ok] = got[ok]
    sizes = {h: int((win == p).sum()) for (h, _, _), p in zip(CORRIDOR_SEEDS, members)}
    print("corridor:", int((fill > 0).sum()), "px", sizes)
    out = np.zeros((H, W), bool)
    out[y0:y1, x0:x1] = fill > 0
    return out


def move_islands(new, E, snapped, ptag, codes, state_of, fixed, land, pins):
    """an island belongs to one power as a whole: small land masses the original gives to someone else"""
    lbl, n = ndimage.label(land, CROSS)
    sizes = np.bincount(lbl.ravel(), minlength=n + 1)
    objs = ndimage.find_objects(lbl)
    handled = np.zeros((H, W), bool)
    N = len(codes) + 1
    by_tag = defaultdict(list)
    for p in range(1, N):
        by_tag[int(ptag[p])].append(p)
    pobj = ndimage.find_objects(new, max_label=N - 1)
    moved, lost = 0, []
    far = {int(np.searchsorted(codes, cd(h))) + 1: (want_index[t], a, b) for h, t, a, b in FAR_ISLANDS}
    for i in range(1, n + 1):
        if sizes[i] > 300:
            continue
        sl = objs[i - 1]
        M = lbl[sl] == i
        provs = np.unique(new[sl][M])
        if len(provs) != 1:
            continue
        p = int(provs[0])
        handled[sl][M] = True
        if any(sl[0].start - r <= y < sl[0].stop + r and sl[1].start - r <= x < sl[1].stop + r and cd_of == int(codes[p - 1])
               and (around(lbl, x, y, r) == i).any() for x, y, r, cd_of in pins):
            continue                                           # a strait or a port hangs on this island
        known = E[sl][M]
        solid = known[(known > 0) & ~snapped[sl][M]]
        explicit = p in far and sl[0].start >= far[p][1] and sl[0].stop <= far[p][2]
        if explicit:
            want = far[p][0]
        else:
            if fixed[p] or p in far or sizes[i] < 6 or len(solid) < 0.5 * sizes[i]:
                continue
            h = np.bincount(solid)
            if h.argmax() == ptag[p] or h.max() < 0.6 * sizes[i]:
                continue
            want = int(h.argmax())
        cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
        if (new == p).sum() - sizes[i] < 20:
            continue                                           # it is (nearly) all the province has
        best = None
        for q in by_tag[int(want)]:
            if fixed[q] or pobj[q - 1] is None:
                continue
            qs = pobj[q - 1]
            dy = max(qs[0].start - cy, cy - qs[0].stop, 0)
            dx = max(qs[1].start - cx, cx - qs[1].stop, 0)
            d = math.hypot(dx, dy) + (0 if state_of.get(int(codes[q - 1])) == state_of.get(int(codes[p - 1])) else 12)
            if best is None or d < best[0]:
                best = (d, q)
        if best is None or (not explicit and best[0] > 40):
            lost.append((int(cx), int(cy), int(sizes[i])))
            continue
        new[sl][M] = best[1]
        moved += 1
    print(f"islands moved: {moved}; no province of their power near: {len(lost)} {lost[:12]}")
    return handled


want_index = {}


def make_borders(maptool, stage):
    force_extra = []
    code, own, state_of, hubs = read_stage(stage)
    land = np.isin(code, list(own))
    E, tags, snapped = original_tags(maptool, land)
    T = {t: k for k, t in enumerate(tags)}
    want_index.update(T)
    raw_E = E
    E = smooth_tags(E, land, len(tags))
    codes = np.array(sorted(own), np.int32)
    idx = np.zeros(1 << 24, np.int32)
    idx[codes] = np.arange(1, len(codes) + 1)
    P = idx[code]                                              # 0 = water
    N = len(codes) + 1
    ptag = np.zeros(N, np.int16)
    for i, c in enumerate(codes, 1):
        ptag[i] = T[own[int(c)]]
    O = ptag[P]

    fixed = np.zeros(N, bool)
    for h in FIXED:
        if idx[cd(h)]:
            fixed[idx[cd(h)]] = True
    pins = anchors(hubs)
    pinned = np.zeros((H, W), bool)
    for x, y, r, _ in pins:
        around(pinned, x, y, r)[:] = True
    frozen = pinned | fixed[P]
    # southern Africa: the base drawing is distorted there and V3's rivers are right
    lat_17s = int(2104.5 - math.degrees(1.25 * math.log(math.tan(math.pi / 4 + 0.4 * math.radians(-17.0)))) * (W / 360.0))
    frozen[lat_17s:2800, int(4096 + 10 * W / 360):int(4096 + 41 * W / 360)] = True
    lines = straight_lines(O, E, T)
    for x0, x1, y0, y1 in OFF_THE_LINE:
        lines[y0:y1 + 1, x0:x1 + 1] = False
        force_extra.append((x0, x1, y0, y1))
    frozen |= lines
    never = [T[t] for t in NEVER_TAGS]
    frozen |= np.isin(O, never) | np.isin(E, never)

    wrong = land & (E != O) & (E > 0) & ~frozen
    force = np.zeros((H, W), bool)
    for x0, x1, y0, y1 in FORCE_BOXES + force_extra:
        force[y0:y1 + 1, x0:x1 + 1] = True

    new = P.copy()
    zone = cut_corridor(new, raw_E, T, ptag, idx)
    members = [int(idx[cd(h)]) for h, _, _ in CORRIDOR_SEEDS]
    fixed[members] = True
    islands = move_islands(new, E, snapped, ptag, codes, state_of, fixed, land, pins)
    wrong &= ~zone & ~islands & ~np.isin(new, members)
    moved_blobs = 0
    for y_tag in range(1, len(tags)):
        wm = wrong & (E == y_tag)
        if not wm.any():
            continue
        lbl, n = ndimage.label(wm, CROSS)
        for bi, sl in enumerate(ndimage.find_objects(lbl), 1):
            pad = 40
            y0, y1 = max(0, sl[0].start - pad), min(H, sl[0].stop + pad)
            x0, x1 = max(0, sl[1].start - pad), min(W, sl[1].stop + pad)
            B = lbl[y0:y1, x0:x1] == bi
            area = int(B.sum())
            win_new = new[y0:y1, x0:x1]
            target = (ptag[win_new] == y_tag) & ~fixed[win_new] & (win_new > 0)
            forced = bool((B & force[y0:y1, x0:x1]).any())
            adjacent = (ndimage.binary_dilation(B, CROSS) & target & ~B).any()
            inrad = float(ndimage.distance_transform_edt(np.pad(B, 1)).max())
            if adjacent:
                depth = float(ndimage.distance_transform_edt(~target)[B].max())
                if not forced and not (area >= 10 and (depth >= 3.0 or inrad >= 2.0)):
                    continue
                # grow the neighbours that already belong to y_tag into the blob, nearest first
                fill = flood(np.where(target, win_new, 0), B)
                got = B & (fill > 0)
                win_new[got] = fill[got]
                moved_blobs += 1
    print(f"border blobs moved: {moved_blobs}")

    new = tidy(P, new, E, ptag, codes, hubs, idx, members, pins)

    moves = []
    diff = (new != P) & land
    pairs = np.unique(np.stack([P[diff], new[diff]], 1), axis=0) if diff.any() else []
    for a, b in pairs:
        m = diff & (P == a) & (new == b)
        ys, xs = np.nonzero(m)
        moves.append({"from": hx(codes[a - 1]), "to": hx(codes[b - 1]),
                      "runs": runs_of(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ys.min(), xs.min())})
    print(f"moves: {len(moves)} province pairs, {int(diff.sum())} px")
    return moves


def tidy(P, new, E, ptag, codes, hubs, idx, members, pins):
    """no new fragments, no province emptied or starved, no province losing its coast"""
    N = len(codes) + 1
    land = P > 0
    sea_codes = sea_mask()
    coast_px = land & ndimage.binary_dilation(sea_codes, CROSS)
    hubset = {int(idx[c]) for c in hubs.values() if idx[c]}
    port_hubs = {int(idx[c]) for (s, k), c in hubs.items() if k == "port" and idx[c]}
    before = np.bincount(P.ravel(), minlength=N)
    objs = ndimage.find_objects(P, max_label=N - 1)
    grown_objs = lambda a: ndimage.find_objects(a, max_label=N - 1)

    for _ in range(8):
        changed = False
        # 1. fragments: each original piece of a province stays one piece
        after_objs = grown_objs(new)
        touched = np.unique(np.concatenate([P[new != P], new[new != P]]))
        for p in touched:
            p = int(p)
            if p == 0:
                continue
            a, b = objs[p - 1], after_objs[p - 1]
            if a is None or b is None:
                continue
            y0, y1 = max(0, min(a[0].start, b[0].start) - 1), min(H, max(a[0].stop, b[0].stop) + 1)
            x0, x1 = max(0, min(a[1].start, b[1].start) - 1), min(W, max(a[1].stop, b[1].stop) + 1)
            was = P[y0:y1, x0:x1] == p
            now = new[y0:y1, x0:x1] == p
            wl, wn = ndimage.label(was, CROSS)
            nl, nn = ndimage.label(now, CROSS)
            if nn <= 1:
                continue
            keep = set()
            for i in range(1, wn + 1):                         # the largest new piece of every old piece
                hit = nl[(wl == i) & now]
                if len(hit):
                    keep.add(int(np.bincount(hit).argmax()))
            for j in range(1, nn + 1):
                if j in keep:
                    continue
                frag = nl == j
                view = new[y0:y1, x0:x1]
                ring = ndimage.binary_dilation(frag, CROSS) & ~frag
                nb = view[ring]
                nb = nb[(nb > 0) & (nb != p)]
                if not len(nb):
                    continue
                want = np.bincount(E[y0:y1, x0:x1][frag]).argmax()
                cnt = np.bincount(nb)
                cand = np.nonzero(cnt)[0]
                score = [(int(ptag[c] == want), int(ptag[c] == ptag[p]), int(cnt[c]), int(c)) for c in cand]
                view[frag] = max(score)[3]
                changed = True
        # 2. size and coast: provinces that would suffer get their pixels back
        after = np.bincount(new.ravel(), minlength=N)
        coast_before = np.bincount(P[coast_px], minlength=N)
        coast_after = np.bincount(new[coast_px], minlength=N)
        bad = set()
        for p in range(1, N):
            floor = min(before[p], 35 if p in hubset else 20)
            if p in members:
                floor = 12                                     # the corridor is narrow by design
            if after[p] < floor:
                bad.add(p)
            if coast_before[p] > 0 and coast_after[p] == 0:
                bad.add(p)
            if p in port_hubs and p not in members and coast_after[p] < min(coast_before[p], 4):
                bad.add(p)
        for x, y, r, c in pins:
            p = int(idx[c])
            if p and (around(P, x, y, r) == p).any() and not (around(new, x, y, r) == p).any():
                bad.add(p)
        if bad:
            lost = np.isin(P, list(bad)) & (new != P)
            if lost.any():
                new[lost] = P[lost]
                changed = True
        if not changed:
            break
    # specks of one power inside another's ground (1-3 px pieces of a province): to the surrounding province
    final_objs = grown_objs(new)
    for p in np.unique(np.concatenate([P[new != P], new[new != P]])):
        p = int(p)
        if p == 0 or final_objs[p - 1] is None:
            continue
        sl = final_objs[p - 1]
        s2 = (slice(max(0, sl[0].start - 1), sl[0].stop + 1), slice(max(0, sl[1].start - 1), sl[1].stop + 1))
        view = new[s2]
        lbl, n = ndimage.label(view == p, CROSS)
        for j in range(1, n + 1):
            frag = lbl == j
            if n == 1 or frag.sum() > 3:
                continue
            nb = view[ndimage.binary_dilation(frag, CROSS) & ~frag]
            nb = nb[(nb > 0) & (nb != p)]
            if len(nb) and not (ptag[nb] == ptag[p]).any():
                view[frag] = int(np.bincount(nb).argmax())
    return new


def sea_mask():
    code = load_png(os.path.join(cfg.V3_MAP, "provinces.png"))
    dm = genlib.read_text(os.path.join(cfg.V3_MAP, "default.map"))
    seas = re.search(r"sea_starts\s*=\s*\{([^}]*)\}", dm).group(1)
    return np.isin(code, [cd(p) for p in re.findall(r"x[0-9A-Fa-f]{6}", seas)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("phase", choices=["carves", "borders"])
    ap.add_argument("--maptool", required=True)
    ap.add_argument("--stage")
    a = ap.parse_args()
    data = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    if a.phase == "carves":
        data["carves"], data["premoves"] = make_carves(os.path.abspath(a.maptool))
        data.setdefault("moves", [])
    else:
        data["moves"] = make_borders(os.path.abspath(a.maptool), os.path.abspath(a.stage))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(
            f' "{k}": [\n' + ",\n".join("  " + json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in data[k]) + "\n ]"
            for k in ("carves", "premoves", "moves")) + "\n}\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
