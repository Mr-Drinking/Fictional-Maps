"""Last pixel pass over provinces.png, run by border_slicer.py after the straight lines and the "moves".

1. RIVERS: where a frontier of the original map is a river that V3 draws (rivers.png), the frontier is laid on
   V3's river. The registration of the original is only good to several pixels, which left strips of one power
   on the far bank (Nantong, the Pearl, the Amu, the Uruguay ...). Pixels within `r` of the river go to the
   bank they are on; no province changes hands, only its shape.
2. The five-power corridor Peking - Tientsin - Shanhaiguan is widened by RAIL_GROW pixels.
3. RESHAPE: small holdings that came out as strips or boxes get a compact shape.
4. REGROW: provinces that the frontier work left as needles or crumbs are filled out again from neighbours of
   the SAME owner, so no frontier moves. Besides the listed ones, every one-piece province that fell under
   SMALL pixels and under 60 % of its shipped size is filled out to SMALL_TARGET.
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

import guafen_config as cfg

Image.MAX_IMAGE_PIXELS = None
CROSS = ndimage.generate_binary_structure(2, 1)
SQUARE = np.ones((3, 3), bool)
FOUR = ((-1, 0), (1, 0), (0, -1), (0, 1))

# name, (bank A owner, bank B owner), river courses as waypoints [(x, y), ...] on river pixels of rivers.png.
#   r      pixels further than this from the river are left alone
#   ext    straight pieces that carry a course on to the sea
#   clip   (x0, y0, x1, y1): only pixels in here may move
#   seeds  one or more points well inside each bank (needed where the majority near the river is ambiguous)
RIVERS = [
    # Lower Yangtze below Nanking, both mouths of the estuary: north bank is North China (Nantong, Haimen,
    # Chitung), Chungming between the mouths and the south bank stay with the Yangtze provinces
    dict(name="Yangtze", a="JNB", b="CJS", r=14, clip=(6806, 1300, 6890, 1390),
         paths=[[(6800, 1345), (6870, 1356)], [(6856, 1357), (6875, 1364)]],
         seeds_a=[(6825, 1335), (6857, 1347)], seeds_b=[(6815, 1357), (6840, 1357), (6862, 1360)]),
    dict(name="Nanpan", a="GUI", b="INC", r=10, paths=[[(6483, 1536), (6530, 1523)]],
         seeds_a=[(6495, 1520), (6515, 1515)], seeds_b=[(6495, 1545), (6515, 1540)]),
    dict(name="Hongshui_Xi", a="HKG", b="INC", r=14, paths=[[(6530, 1523), (6590, 1558), (6648, 1573)]],
         ext=[((6648, 1573), (6679, 1568))],                        # to the head of the Canton estuary
         seeds_a=[(6560, 1535), (6605, 1550), (6650, 1555)], seeds_b=[(6550, 1570), (6600, 1578), (6645, 1585)]),
    dict(name="Gila", a="USA", b="MEX", r=8, paths=[[(1493, 1329), (1598, 1330)]],
         seeds_a=[(1540, 1310)], seeds_b=[(1540, 1340)]),
    dict(name="Yalu_Tumen", a="DMZ", b="JAP", r=8,
         paths=[[(6926, 1143), (6975, 1105), (7010, 1102)], [(7018, 1087), (7062, 1062)]],
         ext=[((7010, 1102), (7018, 1087))],                        # rivers.png breaks off between the two
         seeds_a=[(6945, 1115), (6965, 1100), (7000, 1090), (7035, 1065)],
         seeds_b=[(6945, 1135), (6975, 1118), (7000, 1110), (7045, 1078)]),
    dict(name="Yellow_River_Shensi", a="SHG", b="SHX", r=6, paths=[[(6632, 1143), (6606, 1281)]],
         seeds_a=[(6602, 1200), (6595, 1260)], seeds_b=[(6632, 1200), (6625, 1250)]),
    dict(name="Yellow_River_Honan", a="SHX", b="JNB", r=8, paths=[[(6606, 1281), (6648, 1272)]],
         seeds_a=[(6625, 1265)], seeds_b=[(6628, 1288)]),
    dict(name="Kymi", a="SCA", b="RUS", r=14, paths=[[(4699, 507), (4709, 521)]], ext=[((4709, 521), (4710, 527))],
         seeds_a=[(4692, 515)], seeds_b=[(4715, 512)]),
    # Amu - Panj: from where the frontier reaches the river (Khamyab) to Wakhan
    dict(name="Amu_Panj", a="BKA", b="AFG", r=16,
         paths=[[(5590, 1204), (5640, 1214), (5690, 1200), (5712, 1178), (5712, 1219), (5760, 1221)]],
         seeds_a=[(5610, 1190), (5660, 1190), (5730, 1190)], seeds_b=[(5610, 1225), (5660, 1232), (5700, 1210)]),
    dict(name="Uruguay_River", a="ARG", b="BRZ", r=12, paths=[[(2806, 2791), (2766, 2899)]],
         seeds_a=[(2775, 2825), (2755, 2875)], seeds_b=[(2800, 2845), (2785, 2890)]),
    dict(name="Parana", a="ARG", b="BRZ", r=12, clip=(2830, 2660, 2900, 2700), paths=[[(2874, 2646), (2856, 2702)]],
         seeds_a=[(2848, 2680)], seeds_b=[(2876, 2680)]),
    dict(name="Orinoco", a="CLM", b="VNZ", r=12, clip=(2530, 1964, 2590, 2020), paths=[[(2569, 1951), (2554, 2007)]],
         seeds_a=[(2545, 1990)], seeds_b=[(2575, 1985)]),
    dict(name="Takutu_Essequibo", a="BRZ", b="BGU", r=10, paths=[[(2729, 1982), (2737, 2062)]],
         seeds_a=[(2722, 2000), (2722, 2040)], seeds_b=[(2748, 2000), (2748, 2040)]),
    dict(name="Rhine", a="GER", b="SWI", r=6, paths=[[(4264, 929), (4305, 929)]],
         seeds_a=[(4285, 922)], seeds_b=[(4285, 938)]),
    dict(name="Black_Volta", a="FWA", b="GDC", r=10, paths=[[(4030, 1850), (4036, 1895)]],
         seeds_a=[(4024, 1872)], seeds_b=[(4048, 1872)]),
    dict(name="Rio_Hondo", a="MEX", b="BLZ", r=8, paths=[[(2078, 1686), (2066, 1701)]],
         seeds_a=[(2066, 1685)], seeds_b=[(2080, 1700)]),
    dict(name="Jinsha", a="SCG", b="INC", r=10, paths=[[(6418, 1497), (6443, 1478)]],
         seeds_a=[(6428, 1480)], seeds_b=[(6432, 1503)]),
]

CORRIDOR_BOX = (6720, 1120, 6845, 1190)
RAIL_GROW = 3                    # pixels the five-power ground is widened by, inland
CORRIDOR_DONORS = ("JNB", "DMZ")
_CORRIDOR = {int(h, 16) for h in "9BB46B D09080 0FEECE E5DAD3 B00D9D F151F1 CDCDEE 58AFAC 6A5736".split()}

# province, size, (x, y) centre, provinces it may take ground from (same state), river it must not cross
RESHAPE = [
    ("XFA1003", 66, (3933, 1181), ("X679A01", "XEBA935", "X009020"), [[(3946, 1171), (3929, 1187)]]),  # Olivenza
    ("XC7DEC3", 68, (6877, 1422), ("XFA1002",), None),                                                  # Sanmen Bay
    ("XFA1012", 48, (5915, 1855), ("X99B424", "X10B060"), None),                                        # Karaikal
]

# province -> size it is filled out to, from neighbours of the same owner
REGROW = [
    ("X02733F", 90), ("X66C698", 80), ("X65C6A9", 70), ("XBF9F20", 65), ("X0141B0", 90), ("XAB9C44", 44),
    ("X3FDF4A", 75), ("X65165E", 70), ("X906121", 70), ("X9AC196", 70), ("XB080A0", 60), ("XD9F1D6", 100),
    ("X0A645C", 90), ("X838F91", 105), ("X9970A0", 95), ("XD36817", 110), ("XA3790C", 100), ("XC15DED", 100),
    # the corridor: after the widening, level out its members
    ("XF151F1", 85), ("XB00D9D", 85), ("X6A5736", 85), ("XE5DAD3", 85), ("X0FEECE", 90),
]
DONOR_FLOOR = 80                 # a donor is not taken below this many pixels
SMALL, SMALL_TARGET = 60, 78


def _c(h):
    return int(h[1:], 16)


def _h(c):
    return f"X{int(c):06X}"


_RIVERS = None


def river_mask():
    global _RIVERS
    if _RIVERS is None:
        _RIVERS = np.array(Image.open(os.path.join(cfg.V3_MAP, "rivers.png"))) < 254
    return _RIVERS


def _nearest_river(p, reach=8):
    riv = river_mask()
    x, y = p
    ys, xs = np.nonzero(riv[y - reach:y + reach + 1, x - reach:x + reach + 1])
    if not len(ys):
        raise RuntimeError(f"map_fixes: no river near {p}")
    k = int(np.argmin(np.abs(ys - reach) + np.abs(xs - reach)))
    return (int(xs[k]) + x - reach, int(ys[k]) + y - reach)


def river_course(points, pad=60):
    """shortest 4-connected run of river pixels through the waypoints"""
    riv = river_mask()
    out = []
    for a, b in zip(points, points[1:]):
        a, b = _nearest_river(a), _nearest_river(b)
        x0, x1 = min(a[0], b[0]) - pad, max(a[0], b[0]) + pad
        y0, y1 = min(a[1], b[1]) - pad, max(a[1], b[1]) + pad
        prev, queue = {a: None}, [a]
        for cur in queue:
            if cur == b:
                break
            for dx, dy in FOUR:
                n = (cur[0] + dx, cur[1] + dy)
                if n not in prev and x0 <= n[0] <= x1 and y0 <= n[1] <= y1 and riv[n[1], n[0]]:
                    prev[n] = cur
                    queue.append(n)
        if b not in prev:
            raise RuntimeError(f"map_fixes: the river does not run from {a} to {b}")
        leg, cur = [], b
        while cur is not None:
            leg.append(cur)
            cur = prev[cur]
        out += leg[::-1]
    return out


def _line4(a, b):
    """4-connected pixel line"""
    (x, y), (x1, y1) = a, b
    out = [(x, y)]
    dx, dy = abs(x1 - x), abs(y1 - y)
    sx, sy = 1 if x1 > x else -1, 1 if y1 > y else -1
    ix = iy = 0
    while ix < dx or iy < dy:
        if iy >= dy or (ix < dx and (ix + 0.5) / max(dx, 1) <= (iy + 0.5) / max(dy, 1)):
            x += sx
            ix += 1
        else:
            y += sy
            iy += 1
        out.append((x, y))
    return out


def _counts(code):
    return np.bincount(code.ravel(), minlength=1 << 24)


def _onward(course, length):
    """straight continuation beyond the last pixel of a course, in the direction of its last stretch"""
    (x, y), (px, py) = course[-1], course[max(0, len(course) - 12)]
    dx, dy = x - px, y - py
    n = max(1.0, float(np.hypot(dx, dy)))
    return _line4((x, y), (int(round(x + dx / n * length)), int(round(y + dy / n * length))))


def snap_river(code, own, spec, hubs, counts, water):
    from border_slicer import _bfs_assign
    legs = [river_course(p) for p in spec["paths"]]
    courses = legs + [_line4(a, b) for a, b in spec.get("ext", [])]
    r = spec["r"]
    big = r + 12
    pts = [p for c in courses for p in c]
    # the free ends of the frontier: ends of a course that no other course comes up to (both mouths of an
    # estuary are free ends; a waypoint junction or a bridged break in rivers.png is not)
    wall_pts, ends = list(pts), []
    for i, course in enumerate(courses):
        others = [p for j, c in enumerate(courses) if j != i for p in c]
        for run in (course, course[::-1]):
            x, y = run[-1]
            if all(abs(x - u) + abs(y - v) > 2 for u, v in others):
                ends += run[-5:]                    # ground next to the last few pixels stays as it is
                wall_pts += _onward(run, big + 6)      # the wall parting the banks runs on, so they cannot join

    xs, ys = [p[0] for p in wall_pts], [p[1] for p in wall_pts]
    x0, x1 = min(xs) - big, max(xs) + big + 1
    y0, y1 = min(ys) - big, max(ys) + big + 1
    sub = code[y0:y1, x0:x1]
    land = ~np.isin(sub, water)
    barrier = np.zeros(sub.shape, bool)
    wall = np.zeros(sub.shape, bool)
    stop = np.zeros(sub.shape, bool)
    for x, y in pts:
        barrier[y - y0, x - x0] = True
    for x, y in wall_pts:
        wall[y - y0, x - x0] = True
    for x, y in ends:
        stop[y - y0, x - x0] = True
    dist, (iy, ix) = ndimage.distance_transform_edt(~barrier, return_indices=True)
    band = (dist <= big) & ~wall & land          # the wall reaches past the band, so the banks cannot join round it
    labels, n = ndimage.label(band, CROSS)

    codes = np.unique(sub)
    tag_of = {int(c): own.get(int(c)) for c in codes}
    is_a = np.isin(sub, [c for c, t in tag_of.items() if t == spec["a"]])
    is_b = np.isin(sub, [c for c, t in tag_of.items() if t == spec["b"]])
    side = np.zeros(n + 1, np.int8)
    for key, val in (("seeds_a", 1), ("seeds_b", 2)):
        for x, y in spec.get(key, []):
            i = labels[y - y0, x - x0]
            if not i:
                print(f"  note map_fixes {spec['name']}: seed {(x, y)} is not in the band")
                continue
            if side[i] not in (0, val):
                raise RuntimeError(f"map_fixes: the two banks of {spec['name']} are joined at seed {(x, y)}")
            side[i] = val
    far = dist > 0.6 * r
    for i in range(1, n + 1):
        if side[i]:
            continue
        m = (labels == i) & far
        if not m.any():
            m = labels == i
        na, nb = int((is_a & m).sum()), int((is_b & m).sum())
        if na or nb:
            side[i] = 1 if na > nb else 2
    s = side[labels]
    # only ground abreast of the river moves, none beyond its two ends
    allowed = (dist <= r) & land & ~stop[iy, ix]
    if "clip" in spec:
        cx0, cy0, cx1, cy1 = spec["clip"]
        clip = np.zeros(sub.shape, bool)
        clip[max(0, cy0 - y0):max(0, cy1 - y0), max(0, cx0 - x0):max(0, cx1 - x0)] = True
        allowed &= clip
    to_a = allowed & (s == 1) & is_b
    to_b = allowed & (((s == 2) & is_a) | (barrier & is_a))       # the river pixels themselves: bank B

    # a province keeps at least 20 pixels (35 if it carries a hub)
    kept = []
    moving = to_a | to_b
    for c in np.unique(sub[moving]):
        c = int(c)
        lose = int(((sub == c) & moving).sum())
        if counts[c] - lose < (35 if c in hubs else 20):
            to_a &= sub != c
            to_b &= sub != c
            kept.append(f"{_h(c)}({counts[c] - lose})")
    moved = 0
    new = sub.copy()
    for want, todo in ((is_a, to_a), (is_b, to_b)):
        if not todo.any():
            continue
        seeds = want & ~to_a & ~to_b
        fill, got = _bfs_assign(sub, seeds, seeds | todo)
        take = todo & got
        new[take] = fill[take]
        moved += int(take.sum())
    changed = new != sub
    for c in np.unique(sub[changed]):
        counts[c] -= int(((sub == c) & changed).sum())
    for c in np.unique(new[changed]):
        counts[c] += int(((new == c) & changed).sum())
    sub[...] = new
    print(f"  river {spec['name']:22s}: {moved:4d} px to the right bank" + (f", left alone: {kept}" if kept else ""))
    return moved


def widen_corridor(code, own, counts):
    x0, y0, x1, y1 = CORRIDOR_BOX
    sub = code[y0:y1, x0:x1]
    tag = {int(c): own.get(int(c)) for c in np.unique(sub)}
    zone = np.isin(sub, [c for c, t in tag.items() if t == "GJJ"])
    donors = [c for c, t in tag.items() if t in CORRIDOR_DONORS]
    disk = np.hypot(*np.mgrid[-RAIL_GROW:RAIL_GROW + 1, -RAIL_GROW:RAIL_GROW + 1]) <= RAIL_GROW + 0.3
    cand = ndimage.binary_dilation(zone, disk) & np.isin(sub, donors)
    floor = {c: max(60, int(0.65 * counts[c])) for c in donors}
    dist = ndimage.distance_transform_edt(~zone)
    taken = 0
    order = sorted(zip(*np.nonzero(cand)), key=lambda p: (dist[p], p))
    for y, x in order:
        c = int(sub[y, x])
        if counts[c] <= floor[c]:
            continue
        near = [int(sub[y + dy, x + dx]) for dy, dx in FOUR if tag.get(int(sub[y + dy, x + dx])) == "GJJ"]
        if not near:
            continue
        to = min(near, key=lambda q: (counts[q], q))             # the smallest member first
        sub[y, x] = to
        counts[c] -= 1
        counts[to] += 1
        taken += 1
    print(f"  corridor widened by {taken} px")


def reshape(code, own, counts):
    for prov, size, (cx, cy), donors, river in RESHAPE:
        p = _c(prov)
        ds = [_c(d) for d in donors]
        pad = 40
        x0, y0 = cx - pad, cy - pad
        sub = code[y0:y0 + 2 * pad, x0:x0 + 2 * pad]
        old = sub == p
        open_ = old | np.isin(sub, ds)
        if river:
            wall = np.zeros(sub.shape, bool)
            for c in river:
                for x, y in river_course(c):
                    if 0 <= x - x0 < 2 * pad and 0 <= y - y0 < 2 * pad:
                        wall[y - y0, x - x0] = True
            lab, _ = ndimage.label(open_ & ~wall, CROSS)
            open_ = lab == lab[cy - y0, cx - x0]
        if not open_[cy - y0, cx - x0]:
            raise RuntimeError(f"map_fixes: centre of {prov} is not open ground")
        yy, xx = np.mgrid[0:2 * pad, 0:2 * pad]
        d = np.hypot(xx + x0 - cx, yy + y0 - cy)
        shape = np.zeros(sub.shape, bool)
        shape[cy - y0, cx - x0] = True
        while shape.sum() < size:
            ring = ndimage.binary_dilation(shape, CROSS) & open_ & ~shape
            if not ring.any():
                break
            ys, xs = np.nonzero(ring)
            k = int(np.lexsort((xs, ys, d[ys, xs]))[0])
            shape[ys[k], xs[k]] = True
        # ground given up goes to the neighbour next to it
        drop = old & ~shape
        before = sub.copy()
        sub[shape] = p
        todo = drop.copy()
        while todo.any():
            step = False
            for y, x in zip(*np.nonzero(todo)):
                nb = [int(sub[y + dy, x + dx]) for dy, dx in FOUR
                      if not todo[y + dy, x + dx] and int(sub[y + dy, x + dx]) in ds]
                if not nb:
                    nb = [int(sub[y + dy, x + dx]) for dy, dx in FOUR
                          if not todo[y + dy, x + dx] and int(sub[y + dy, x + dx]) != p and int(sub[y + dy, x + dx]) in own]
                if nb:
                    sub[y, x] = max(set(nb), key=lambda q: (nb.count(q), q))
                    todo[y, x] = False
                    step = True
            if not step:
                sub[todo] = before[todo]
                break
        for c in np.unique(np.r_[before[before != sub], sub[before != sub]]):
            counts[c] += int(((sub == c) & (before != sub)).sum()) - int(((before == c) & (before != sub)).sum())
        print(f"  reshaped {prov}: {int(old.sum())} -> {int((sub == p).sum())} px")


def crumbs(own, counts):
    """one-piece provinces of the shipped map that the frontier work cut down to a crumb"""
    a = np.array(Image.open(os.path.join(cfg.V3_MAP, "provinces.png")).convert("RGB")).astype(np.uint32)
    shipped = (a[:, :, 0] << 16) | (a[:, :, 1] << 8) | a[:, :, 2]
    was = _counts(shipped)
    out = []
    for p in sorted(own):
        if not 0 < counts[p] < SMALL or counts[p] >= 0.6 * was[p] or p in _CORRIDOR:
            continue
        ys, xs = np.nonzero(shipped == p)
        if ndimage.label(shipped[ys.min():ys.max() + 1, xs.min():xs.max() + 1] == p, CROSS)[1] == 1:
            out.append((_h(p), int(min(SMALL_TARGET, was[p]))))
    return out


def regrow(code, own, counts, hubs, pad=50):
    """grow each REGROW province into neighbours of its own owner, most enclosed pixel first"""
    listed = {p for p, _ in REGROW}
    for prov, size in REGROW + [c for c in crumbs(own, counts) if c[0] not in listed]:
        p = _c(prov)
        if counts[p] >= size:
            continue
        ys, xs = np.nonzero(code == p)
        view = code[ys.min() - pad:ys.max() + pad + 1, xs.min() - pad:xs.max() + pad + 1]
        before = int((view == p).sum())
        peers = [int(c) for c in np.unique(view) if int(c) != p and own.get(int(c)) == own[p]]
        pieces = {d: ndimage.label(view == d)[1] for d in peers}
        while counts[p] < size:
            mine = view == p
            cy, cx = (a.mean() for a in np.nonzero(mine))
            cand = []
            ring = ndimage.binary_dilation(mine, CROSS) & ~mine & np.isin(view, peers)
            ring[[0, -1], :] = False
            ring[:, [0, -1]] = False
            for y, x in zip(*np.nonzero(ring)):
                d = int(view[y, x])
                if counts[d] <= max(DONOR_FLOOR, 45 if d in hubs else 0):
                    continue
                n4 = sum(bool(mine[y + dy, x + dx]) for dy, dx in FOUR)
                n8 = int(mine[y - 1:y + 2, x - 1:x + 2].sum())
                cand.append((-n4, -n8, float((y - cy) ** 2 + (x - cx) ** 2), int(y), int(x)))
            for *_, y, x in sorted(cand):
                d = int(view[y, x])
                view[y, x] = p
                if ndimage.label(view == d)[1] <= pieces[d]:
                    counts[p] += 1
                    counts[d] -= 1
                    break
                view[y, x] = d
            else:
                print(f"  WARNING map_fixes: {prov} cannot grow past {counts[p]} px (no donor of {own[p]})")
                break
        print(f"  regrown {prov}: {before} -> {int((view == p).sum())} px")


def apply(code, code_to_tag, hub_codes, rejoin):
    """code: provinces.png as uint32 (changed in place); code_to_tag: owners; rejoin: border_slicer.rejoin_fragments"""
    seas = _sea_codes()
    counts = _counts(code)
    water = [int(c) for c in np.flatnonzero(counts) if int(c) not in code_to_tag or int(c) in seas]
    base = code.copy()
    total = sum(snap_river(code, code_to_tag, spec, hub_codes, counts, water) for spec in RIVERS)
    print(f"  rivers: {total} px; rejoined offcuts {rejoin(base, code, code_to_tag)} px")
    base = code.copy()
    counts = _counts(code)
    widen_corridor(code, code_to_tag, counts)
    reshape(code, code_to_tag, counts)
    regrow(code, code_to_tag, counts, hub_codes)
    print(f"  rejoined offcuts after corridor, reshapes and regrowth: {rejoin(base, code, code_to_tag)} px")


def _sea_codes():
    import re
    with open(os.path.join(cfg.V3_MAP, "default.map"), encoding="utf-8-sig") as f:
        dm = f.read()
    body = re.search(r"sea_starts\s*=\s*\{([^}]*)\}", dm).group(1)
    return {int(h[1:], 16) for h in re.findall(r"x[0-9A-Fa-f]{6}", body)}
