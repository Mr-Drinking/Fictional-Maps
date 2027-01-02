"""Flags of all polities (owner: gen_countries_loc). One entry per catalog tag.

FLAGS[tag] = (coa_key, canton)
  coa_key  a vanilla / Tech & Res coat of arms, or a "gf_<tag>" design from DESIGNS below
  canton   True: the overlord's flag is drawn in the top left quarter (colonies ruled directly from the capital,
           and the dominions whose 1938 flag carried the Union Jack). States with a ruler or government of their
           own (kingdoms, sultanates, autonomous governments, crown lands) fly their own flag without it.

No post-independence or Soviet imagery: where the vanilla default of a tag is such a flag (Germany black-red-gold,
Italy without arms, every Latin American republic ...) another design is used. Colonial badges follow the ones in
use around 1938 where there was one; the Chinese autonomous governments fly the provincial flags of 1911 where
one is recorded (Hunan, Sichuan, Jiangsu, Shanxi), otherwise an arrangement of the five colours of the Republic.

ART[name](painter) draws the texture gf_<name>.png (gen_countries_loc.Painter): units are half the texture
height, origin in the middle, so a round badge has radius 1 and a whole flag spans x -1.5..1.5, y -1..1.
"""
import math

# ---------------------------------------------------------------- tiny coat-of-arms script writer
_BADGE = (0.75, 0.5)


def _n(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def E(tex, c1=None, c2=None, c3=None, at=(0.5, 0.5), size=(1.0, 1.0), rot=0, textured=False, many=None):
    """One colored (or textured) emblem; `many` = list of (at, size) for several instances."""
    if isinstance(size, (int, float)):
        size = (size, size)
    lines = [f"\t{'textured_emblem' if textured else 'colored_emblem'} = {{", f'\t\ttexture = "{tex}"']
    if not textured:
        c1 = c1 or "white"
        # all three are written out: what the engine takes for a colour channel left unset is not documented
        for i, c in enumerate((c1, c2 or c1, c3 or c1), 1):
            lines.append(f'\t\tcolor{i} = "{c}"')
    for a, s in many or [(at, size)]:
        if isinstance(s, (int, float)):
            s = (s, s)
        extra = f" rotation = {rot}" if rot else ""
        lines.append(f"\t\tinstance = {{ position = {{ {_n(a[0])} {_n(a[1])} }} scale = {{ {_n(s[0])} {_n(s[1])} }}{extra} }}")
    lines.append("\t}")
    return "\n".join(lines)


def CE(name, *a, **k):
    return E(f"ce_{name}.dds", *a, **k)


def ZE(name, *a, **k):
    """Colored emblem shipped by Tech & Res."""
    return E(f"ce_cmp_{name}.png", *a, **k)


def TE(tex, at=(0.5, 0.5), size=1.0):
    return E(tex, at=at, size=size, textured=True)


def painted(name, at=(0.5, 0.5), size=1.0):
    """A texture of our own (ART); by default it covers the whole flag."""
    return TE(f"gf_{name}.png", at=at, size=size)


def R(color, x0, y0, x1, y1):
    """Solid rectangle, coordinates as fractions of the flag."""
    return E("ce_solid.dds", color, at=((x0 + x1) / 2, (y0 + y1) / 2), size=(x1 - x0, y1 - y0))


def SUB(parent, x=0.0, y=0.0, w=1.0, h=1.0):
    return f'\tsub = {{ parent = "{parent}" instance = {{ offset = {{ {_n(x)} {_n(y)} }} scale = {{ {_n(w)} {_n(h)} }} }} }}'


def flag(color1, *layers):
    return "\n".join([f'\tpattern = "pattern_solid.tga"', f'\tcolor1 = "{color1}"', *layers])


def disc(color="white", at=_BADGE, size=0.56):
    return CE("frame_circle", color, at=at, size=size)


def ensign(*layers, field="blue", disc_color="white"):
    """British-style ensign: plain field, badge on a disc in the fly; the canton is drawn by the game."""
    return flag(field, *([disc(disc_color)] if disc_color else []), *layers)


def scene(name):
    """British ensign whose badge is one painted roundel."""
    return flag("blue", painted(name, at=_BADGE, size=0.58))


def badge(tex, c1, c2=None, size=0.40, at=_BADGE):
    return CE(tex, c1, c2, at=at, size=size)


def zbadge(tex, c1, c2=None, size=0.44, at=_BADGE):
    return ZE(tex, c1, c2, at=at, size=size)


def burgundy(ground, *layers):
    """Spanish viceroyalties: the Cross of Burgundy on white, each with its own roundel in the middle."""
    return flag("white", CE("cross_burgundy", "red"), CE("frame_circle", "yellow", size=0.76),
                CE("frame_circle", ground, size=0.69), *layers)


def german(*badge_layers):
    """German colonies: black-white-red with the colony's badge on a white disc."""
    return flag("black", R("white", 0, 1 / 3, 1, 2 / 3), R("red", 0, 2 / 3, 1, 1),
                CE("frame_circle", "black", at=(0.5, 0.5), size=0.66),
                CE("frame_circle", "white", at=(0.5, 0.5), size=0.61), *badge_layers)


def stripes(*colors, vertical=False, box=(0.0, 0.0, 1.0, 1.0)):
    """Equal stripes. Each runs on to the far edge and the next one covers it, so no seam can show between them."""
    x0, y0, x1, y1 = box
    n = len(colors)
    if vertical:
        return "\n".join(R(c, x0 + (x1 - x0) * i / n, y0, x1, y1) for i, c in enumerate(colors))
    return "\n".join(R(c, x0, y0 + (y1 - y0) * i / n, x1, y1) for i, c in enumerate(colors))


FIVE = ("red", "yellow", "medium_blue", "white", "black")   # the five colours of the Republic (1912)


def _mini(x, y, *bars, vertical=False):
    """A small striped flag (a fifth of the width) with a dark hairline round it; x, y = top left corner."""
    w = h = 0.20
    return "\n".join([R("black", x - 0.005, y - 0.007, x + w + 0.005, y + h + 0.007),
                      stripes(*bars, vertical=vertical, box=(x, y, x + w, y + h))])


# top left corners of the five small flags of the condominium, clockwise from the top
_PLACES = ((0.40, 0.10), (0.6093, 0.328), (0.529, 0.697), (0.2707, 0.697), (0.1907, 0.328))


def _ring_of(tex, color, n, at, rx, size, start=-90):
    pos = []
    for i in range(n):
        a = math.radians(start + 360 * i / n)
        pos.append(((at[0] + rx * math.cos(a), at[1] + rx * 1.5 * math.sin(a)), size))
    return CE(tex, color, many=pos)


# ---------------------------------------------------------------- painted artwork: shared pieces
def _star_pts(cx, cy, r, turn=-90, points=5, inner=0.4):
    out = []
    for i in range(points * 2):
        a = math.radians(turn + 180 * i / points)
        rr = r if i % 2 == 0 else r * inner
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return out


def _shield(p, cx=0.0, cy=0.0, w=1.3, h=1.62):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    mid = y0 + h * 0.52
    return p.curve([(x0, y0), ("L", x1, y0), ("L", x1, mid), ("C", x1, mid + h * 0.28, cx + w * 0.22, y1 - h * 0.05, cx, y1),
                    ("C", cx - w * 0.22, y1 - h * 0.05, x0, mid + h * 0.28, x0, mid), ("L", x0, y0)])


def _edge(p, pts, color="gold"):
    p.stroke(color, pts + [pts[0]], 0.085)
    p.stroke("ink", pts + [pts[0]], 0.018)


def _rim(p, color="gold"):
    p.ring(color, 0, 0, 0.995, 0.89)
    p.ring("ink", 0, 0, 1.0, 0.975)
    p.ring("ink", 0, 0, 0.905, 0.88)


def _roundel(p):
    """The picture inside the rim."""
    return p.clip(p.ellipse_pts(0, 0, 0.9, 0.9))


def _sea(p, y, waves=3, color="sea"):
    p.rect(color, -1.5, y, 1.5, 1.0)
    for i in range(waves):
        yy = y + 0.1 + i * 0.17
        p.stroke("foam", [(x / 40, yy + 0.026 * math.sin(x / 40 * 15 + i * 2.2)) for x in range(-60, 61)], 0.026)


def _ship(p, at, h, hull="brown", sail="cream"):
    p.emblem("ship_manchester", hull, sail, "red", at=at, h=h)


def _dhow(p, x, y, s):
    p.stroke("ink", [(x - 0.02 * s, y), (x + 0.02 * s, y - 0.78 * s)], 0.055 * s)
    p.path("cream", [(x - 0.52 * s, y - 0.2 * s), ("L", x + 0.34 * s, y - 0.98 * s),
                     ("Q", x + 0.46 * s, y - 0.4 * s, x + 0.28 * s, y - 0.12 * s),
                     ("Q", x - 0.1 * s, y - 0.24 * s, x - 0.52 * s, y - 0.2 * s)])
    p.stroke("ink", [(x - 0.55 * s, y - 0.18 * s), (x + 0.37 * s, y - 1.0 * s)], 0.04 * s)
    p.path("brown", [(x - 0.62 * s, y - 0.02 * s), ("L", x + 0.4 * s, y - 0.02 * s), ("L", x + 0.62 * s, y - 0.2 * s),
                     ("Q", x + 0.48 * s, y + 0.24 * s, x + 0.1 * s, y + 0.24 * s), ("L", x - 0.3 * s, y + 0.22 * s),
                     ("Q", x - 0.52 * s, y + 0.16 * s, x - 0.62 * s, y - 0.02 * s)])
    p.stroke("gold", [(x - 0.5 * s, y + 0.07 * s), (x + 0.44 * s, y + 0.06 * s)], 0.035 * s)


def _junk(p, x, y, s):
    def sail(pts, battens):
        p.poly("red_dark", pts)
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = pts
        for i in range(1, battens):
            t = i / battens
            p.stroke("ink", [(ax + (bx - ax) * t, ay + (by - ay) * t), (dx + (cx - dx) * t, dy + (cy - dy) * t)], 0.022 * s)
        p.stroke("ink", pts + [pts[0]], 0.025 * s)

    p.stroke("ink", [(x + 0.04 * s, y), (x + 0.03 * s, y - 0.98 * s)], 0.05 * s)
    p.stroke("ink", [(x - 0.36 * s, y), (x - 0.36 * s, y - 0.66 * s)], 0.04 * s)
    sail([(x - 0.08 * s, y - 0.18 * s), (x - 0.16 * s, y - 0.86 * s), (x + 0.26 * s, y - 0.96 * s), (x + 0.34 * s, y - 0.22 * s)], 5)
    sail([(x - 0.52 * s, y - 0.18 * s), (x - 0.52 * s, y - 0.56 * s), (x - 0.24 * s, y - 0.62 * s), (x - 0.18 * s, y - 0.2 * s)], 4)
    p.path("brown", [(x - 0.66 * s, y - 0.14 * s), ("L", x - 0.5 * s, y - 0.06 * s), ("L", x + 0.34 * s, y - 0.06 * s),
                     ("L", x + 0.4 * s, y - 0.28 * s), ("L", x + 0.62 * s, y - 0.3 * s),
                     ("Q", x + 0.5 * s, y + 0.2 * s, x + 0.2 * s, y + 0.2 * s), ("L", x - 0.38 * s, y + 0.18 * s),
                     ("Q", x - 0.58 * s, y + 0.1 * s, x - 0.66 * s, y - 0.14 * s)])
    p.stroke("gold", [(x - 0.52 * s, y + 0.04 * s), (x + 0.46 * s, y + 0.03 * s)], 0.035 * s)


def _only_turtle(a):
    """te_cmp_turtle_island without its tree and sun."""
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    a[..., 3][:232] = 0
    a[..., 3][(r > 190) & (g > 80) & (g < 185) & (b < 90)] = 0
    trunk = (r < 80) & (g < 45) & (r > g + 8)
    trunk[:232] = trunk[278:] = False
    trunk[:, :380] = trunk[:, 436:] = False
    a[..., 0][trunk], a[..., 1][trunk], a[..., 2][trunk] = 50, 106, 76


def _only_ram(a):
    """ce_cmp_sheep_gotland without the banner it carries."""
    a[:200, 340:620, 3] = 0
    a[200:234, 366:388, 3] = 0
    for y0, y1 in ((352, 380), (418, 458)):
        pole = a[y0:y1, 366:388]
        pole[..., 3][pole[..., 1] > 110] = 0


def _spots(a):
    """Round spots on the trunk of a lion emblem, painted into its green (color2) channel."""
    for j, y in enumerate(range(246, 300, 19)):
        for x in range(330 + (13 if j % 2 else 0), 560, 27):
            if a[y - 9:y + 10, x - 9:x + 10, 3].min() < 250:
                continue                       # keep clear of the outline of the animal
            for dy in range(-6, 7):
                for dx in range(-6, 7):
                    if dx * dx + dy * dy <= 34:
                        a[y + dy, x + dx, 1] = 255


# ---------------------------------------------------------------- painted artwork: colonial badges
def art_trinidad(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        p.path("hill_far", [(-1, 0.1), ("C", -0.75, -0.1, -0.62, -0.52, -0.4, -0.46), ("C", -0.22, -0.4, -0.12, -0.08, 0.06, -0.14),
                            ("C", 0.28, -0.24, 0.36, -0.66, 0.54, -0.62), ("C", 0.74, -0.58, 0.8, -0.2, 1, -0.22), ("L", 1, 0.4), ("L", -1, 0.4)])
        p.path("hill", [(-1, 0.22), ("C", -0.62, -0.06, -0.34, 0.02, 0, 0.2), ("C", 0.32, 0.02, 0.68, -0.06, 1, 0.12), ("L", 1, 0.5), ("L", -1, 0.5)])
        _sea(p, 0.32)
        _ship(p, (-0.14, 0.12), 0.88)
    _rim(p)


def art_guiana(p):
    p.circle("white", 0, 0, 1)
    with _roundel(p):
        p.rect("white", -1, -1, 1, 1)
        _sea(p, 0.42)
        _ship(p, (0.0, -0.04), 1.24, sail="sand")
    _rim(p)


def art_barbados(p):
    # the seal of the colony: the sovereign as ruler of the waves in a car drawn by sea horses
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        _sea(p, 0.16, waves=0)
        centre = (0.34, 0.42)
        rays = [math.radians(a) for a in range(12, 170, 22)]
        shell = [centre]
        for a, b in zip(rays, rays[1:]):
            m = (a + b) / 2
            shell += p.curve([(centre[0] + 0.56 * math.cos(a), centre[1] - 0.56 * math.sin(a)),
                              ("Q", centre[0] + 0.7 * math.cos(m), centre[1] - 0.7 * math.sin(m),
                               centre[0] + 0.56 * math.cos(b), centre[1] - 0.56 * math.sin(b))])
        p.poly("gold", shell)
        for a in rays:
            p.stroke("brown", [centre, (centre[0] + 0.53 * math.cos(a), centre[1] - 0.53 * math.sin(a))], 0.022)
        p.stroke("gold", [(0.57, 0.34), (0.57, -0.52)], 0.05)
        p.emblem("trident", "gold", at=(0.57, -0.58), h=0.34)
        p.path("red", [(0.16, 0.38), ("Q", 0.24, 0.02, 0.27, -0.12), ("L", 0.44, -0.12), ("Q", 0.5, 0.1, 0.56, 0.38)])
        p.stroke("skin", [(0.4, -0.02), (0.56, -0.06)], 0.07)
        p.circle("skin", 0.355, -0.24, 0.11)
        p.emblem("crown_st_edward", "gold", "red", at=(0.355, -0.41), h=0.2)
        p.emblem("horse", "white", "grey", at=(-0.5, 0.06), h=0.86, outline=("ink", 0.012))
        p.emblem("horse", "white", "grey", at=(-0.2, 0.14), h=0.86, outline=("ink", 0.012))
        p.stroke("gold", [(-0.34, -0.04), (0.02, 0.0), (0.26, 0.08)], 0.028)
        p.path("sea", [(-1, 0.34), ("Q", -0.75, 0.22, -0.5, 0.36), ("Q", -0.25, 0.24, 0, 0.38), ("Q", 0.25, 0.28, 0.5, 0.4),
                       ("Q", 0.75, 0.28, 1, 0.38), ("L", 1, 1), ("L", -1, 1)])
        for i in range(3):
            yy = 0.42 + i * 0.16
            p.stroke("foam", [(x / 40, yy + 0.05 * math.sin(x / 40 * 12.5 + i * 1.7)) for x in range(-40, 41)], 0.03)
    _rim(p)


def art_falklands(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        p.path("hill", [(-1, 0.4), ("C", -0.5, 0.18, 0.5, 0.18, 1, 0.4), ("L", 1, 0.52), ("L", -1, 0.52)])
        for x in range(-7, 8):
            bx = x * 0.12
            by = 0.33 - 0.07 * math.cos(bx * 1.6)
            for dx in (-0.06, 0.0, 0.06):
                p.stroke("hill", [(bx, by + 0.08), (bx + dx, by - 0.07)], 0.028, 0.006)
        _sea(p, 0.46)
        p.emblem("sheep_gotland", "white", "wood", "white", at=(-0.02, -0.18), h=0.98,
                 hide=_only_ram, outline=("ink", 0.014))
        _ship(p, (0.02, 0.6), 0.52, sail="white")
    _rim(p)


def art_saint_helena(p):
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.32, 1.66)
    with p.clip(sh):
        p.rect("sky", -1, -1, 1, 1)
        _sea(p, 0.3)
        p.poly("rock", [(-0.72, -0.58), (-0.46, -0.5), (-0.36, -0.28), (-0.38, -0.12), (-0.2, 0.0), (-0.12, 0.22),
                        (-0.04, 0.34), (-0.02, 0.46), (-0.72, 0.46)])
        p.stroke("ink", [(-0.46, -0.5), (-0.52, -0.14), (-0.44, 0.1), (-0.5, 0.42)], 0.025)
        p.stroke("ink", [(-0.36, -0.28), (-0.3, 0.04), (-0.18, 0.2), (-0.16, 0.42)], 0.02)
        _ship(p, (0.16, 0.18), 0.66, sail="white")
    _edge(p, sh)


def art_malta(p):
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.16, 1.5)
    with p.clip(sh):
        p.rect("white", -1, -1, 0, 1)
        p.rect("red", 0, -1, 1, 1)
    _edge(p, sh)


def art_sierra_leone(p):
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.32, 1.66)
    with p.clip(sh):
        p.rect("sky", -1, -1, 1, 1)
        p.poly("hill_far", [(-0.72, 0.28), (-0.36, -0.12), (-0.12, 0.1), (0.24, -0.2), (0.72, 0.28)])
        p.poly("hill", [(-0.72, 0.46), (-0.46, 0.12), (-0.2, 0.3), (0.06, 0.02), (0.4, 0.3), (0.56, 0.2), (0.72, 0.34), (0.72, 0.46)])
        _sea(p, 0.4, waves=2)
        p.rect("red", -1, -1, 1, -0.28)
        p.emblem("lion_passant_guardant", "gold", "ink", "gold", at=(0, -0.53), h=0.42)
    _edge(p, sh)


def art_gambia(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        p.path("hill_far", [(-1, 0.2), ("C", -0.7, -0.24, -0.4, -0.3, -0.14, 0.1), ("C", 0.2, -0.18, 0.6, -0.34, 1, 0.16),
                            ("L", 1, 0.5), ("L", -1, 0.5)])
        p.rect("hill", -1, 0.38, 1, 1)
        p.emblem("palm_tree", "brown", "leaf", at=(0.3, -0.1), h=1.14)
        p.emblem("elephant_african", "grey", "white", at=(-0.18, 0.2), h=0.7, outline=("ink", 0.012))
        p.emblem("letter_g", "white", at=(0, 0.66), h=0.34)
    _rim(p)


def art_gold_coast(p):
    with _roundel(p):
        p.rect("yellow_light", -1, -1, 1, 1)
        p.rect("sand", -1, 0.42, 1, 1)
        p.stroke("brown", [(-1, 0.42), (1, 0.42)], 0.03)
        p.emblem("palm_tree", "brown", "leaf", at=(0.14, -0.14), h=1.18)
        p.emblem("elephant_african", "grey", "white", at=(-0.1, 0.18), h=0.68, outline=("ink", 0.012))
        p.emblem("letter_g", "ink", at=(-0.17, 0.66), h=0.3)
        p.emblem("letter_c", "ink", at=(0.17, 0.66), h=0.3)
    _rim(p, "brown")


def art_kudu(p):
    p.circle("white", 0, 0, 1)
    for s in (-1, 1):
        pts = [(s * (0.11 + 0.4 * t + 0.105 * math.sin(t * math.pi * 3)), -0.06 - 0.82 * t) for t in (i / 60 for i in range(61))]
        p.stroke("ink", pts, 0.15, 0.035)
        p.stroke("wood", pts, 0.11, 0.015)
    p.path("tawny", [(-0.15, 0.4), ("L", -0.25, 0.92), ("L", 0.25, 0.92), ("L", 0.15, 0.4)])
    for s in (-1, 1):
        ear = p.curve([(s * 0.14, 0.02), ("C", s * 0.38, -0.16, s * 0.62, -0.08, s * 0.78, -0.16),
                       ("C", s * 0.7, 0.1, s * 0.42, 0.2, s * 0.18, 0.18)])
        p.poly("tawny", ear)
        p.stroke("ink", ear, 0.018)
        p.path("cream", [(s * 0.24, 0.05), ("Q", s * 0.5, -0.07, s * 0.68, -0.1), ("Q", s * 0.5, 0.1, s * 0.24, 0.11)])
    head = p.curve([(-0.24, -0.08), ("C", -0.1, -0.2, 0.1, -0.2, 0.24, -0.08), ("C", 0.27, 0.12, 0.2, 0.28, 0.15, 0.42),
                    ("C", 0.13, 0.56, 0.15, 0.68, 0.08, 0.74), ("C", 0.03, 0.79, -0.03, 0.79, -0.08, 0.74),
                    ("C", -0.15, 0.68, -0.13, 0.56, -0.15, 0.42), ("C", -0.2, 0.28, -0.27, 0.12, -0.24, -0.08)])
    p.poly("tawny", head)
    p.stroke("ink", head, 0.02)
    p.stroke("white", [(-0.15, 0.13), (0.0, 0.25), (0.15, 0.13)], 0.05)
    for s in (-1, 1):
        p.ellipse("ink", s * 0.14, 0.085, 0.05, 0.034, s * 20)
        p.ellipse("ink", s * 0.045, 0.69, 0.022, 0.03)
    p.stroke("ink", [(-0.06, 0.75), (0.06, 0.75)], 0.02)


def art_crane(p):
    p.circle("white", 0, 0, 1)
    p.stroke("hill", [(-0.52, 0.78), (0.52, 0.78)], 0.07)
    for x0, x1, x2 in ((0.0, -0.06, 0.0), (0.18, 0.24, 0.17)):
        p.stroke("ink", [(x0, 0.28), (x1, 0.54), (x2, 0.75)], 0.052, 0.038)
        p.stroke("ink", [(x2 - 0.14, 0.76), (x2, 0.74), (x2 + 0.07, 0.76)], 0.028)
    p.path("ink", [(0.36, 0.0), ("C", 0.62, 0.04, 0.76, 0.22, 0.8, 0.46), ("C", 0.62, 0.34, 0.46, 0.34, 0.28, 0.26)])
    p.path("crane_grey", [(-0.34, 0.02), ("C", -0.1, -0.24, 0.32, -0.2, 0.52, 0.08), ("C", 0.42, 0.36, 0.04, 0.44, -0.18, 0.32),
                          ("C", -0.32, 0.24, -0.38, 0.12, -0.34, 0.02)])
    wing = p.curve([(-0.1, -0.04), ("C", 0.16, -0.12, 0.38, 0.0, 0.56, 0.2), ("C", 0.34, 0.26, 0.08, 0.22, -0.1, -0.04)])
    p.poly("cream", wing)
    p.stroke("ink", wing, 0.018)
    p.path("gold", [(0.2, 0.09), ("Q", 0.4, 0.1, 0.56, 0.2), ("Q", 0.36, 0.24, 0.2, 0.17)])
    neck = p.curve([(-0.22, 0.08), ("C", -0.48, -0.06, -0.44, -0.28, -0.32, -0.4), ("C", -0.24, -0.46, -0.23, -0.5, -0.26, -0.55)])
    p.stroke("crane_grey", neck, 0.18, 0.1)
    for a in range(-150, -20, 13):
        tip = (-0.2 + 0.3 * math.cos(math.radians(a)), -0.66 + 0.3 * math.sin(math.radians(a)))
        p.stroke("gold", [(-0.22, -0.66), tip], 0.022)
        p.circle("gold", tip[0], tip[1], 0.022)
    p.circle("ink", -0.27, -0.6, 0.135)
    p.ellipse("white", -0.24, -0.57, 0.08, 0.06)
    p.circle("ink", -0.3, -0.63, 0.022)
    p.poly("ink", [(-0.37, -0.65), (-0.63, -0.53), (-0.37, -0.53)])
    p.ellipse("red", -0.33, -0.42, 0.038, 0.1, 10)


def _thistle(p, x, y):
    p.stroke("leaf", [(x, y + 0.2), (x, y - 0.02)], 0.035)
    for s in (-1, 1):
        p.poly("leaf", [(x, y + 0.14), (x + s * 0.17, y + 0.05), (x + s * 0.1, y + 0.1), (x + s * 0.15, y + 0.17)])
    p.ellipse("leaf", x, y - 0.01, 0.065, 0.07)
    for a in range(-140, -39, 14):
        p.stroke("gold", [(x, y - 0.05), (x + 0.16 * math.cos(math.radians(a)), y - 0.05 + 0.16 * math.sin(math.radians(a)))], 0.03, 0.01)


def art_rhodesia(p):
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.34, 1.68)
    with p.clip(sh):
        p.rect("green", -1, -1, 1, 1)
        p.rect("red", -1, -1, 1, -0.24)
        p.emblem("lion_passant_guardant", "gold", "ink", "gold", at=(0, -0.53), h=0.38)
        _thistle(p, -0.5, -0.52)
        _thistle(p, 0.5, -0.52)
        p.stroke("ink", [(-0.33, 0.66), (0.2, 0.08)], 0.14)
        p.stroke("gold", [(-0.33, 0.66), (0.2, 0.08)], 0.095)
        for tip, ctrl in (((-0.14, -0.14), (0.06, -0.04)), ((0.48, 0.44), (0.4, 0.2))):
            arm = p.curve([(0.24, 0.04), ("Q", ctrl[0], ctrl[1], tip[0], tip[1])])
            p.stroke("ink", arm, 0.17, 0.035)
            p.stroke("gold", arm, 0.125, 0.012)
    _edge(p, sh)


def art_nyasaland(p):
    with _roundel(p):
        p.rect((238, 172, 78), -1, -1, 1, 1)
        p.emblem("rising_sun", "yellow_light", at=(0, -0.14), w=1.7)
        p.path("rock", [(-1, 0.56), ("L", -0.56, 0.32), ("L", -0.22, 0.4), ("L", 0.1, 0.28), ("L", 0.48, 0.36),
                        ("L", 0.68, 0.3), ("L", 1, 0.5), ("L", 1, 1), ("L", -1, 1)])
        p.stroke("ink", [(-0.56, 0.32), (-0.36, 0.56), (-0.4, 0.82)], 0.028)
        p.stroke("ink", [(0.48, 0.36), (0.36, 0.58), (0.44, 0.84)], 0.028)
        p.emblem("leopard_passant_guardant", "yellow", "ink", "ink", at=(0.0, 0.05), w=1.48, hide=_spots,
                 outline=("ink", 0.018))
    _rim(p)


def art_seychelles(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        p.path("hill_far", [(-0.1, 0.22), ("Q", 0.28, -0.34, 0.56, -0.08), ("Q", 0.76, -0.24, 1, 0.22)])
        _sea(p, 0.18)
        p.emblem("lymphad", "brown", "cream", "red", at=(0.48, 0.16), h=0.36)
        p.path("sand", [(-1, 0.48), ("C", -0.4, 0.3, 0.3, 0.36, 1, 0.54), ("L", 1, 1), ("L", -1, 1)])
        p.emblem("palm_tree", "brown", "leaf", at=(-0.4, -0.08), h=1.24)
        p.artwork("te_cmp_turtle_island.png", at=(0.16, 0.54), w=1.08, hide=_only_turtle)
    _rim(p)


def art_mauritius(p):
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.36, 1.68)
    with p.clip(sh):
        p.rect("medium_blue", -1, -1, 0, 0.02)
        p.rect("yellow_light", 0, -1, 1, 0.02)
        p.rect("red", -1, 0.02, 0, 1)
        p.rect("sky", 0, 0.02, 1, 1)
        p.emblem("lymphad", "gold", "white", "red", at=(-0.33, -0.38), h=0.56)
        for x, y, h in ((0.17, -0.34, 0.5), (0.34, -0.42, 0.62), (0.52, -0.34, 0.5)):
            p.emblem("palm_tree", "brown", "leaf", at=(x, y), h=h)
        p.emblem("key_bremen", "gold", at=(-0.31, 0.36), h=0.56)
        p.poly("hill", [(0.0, 0.66), (0.22, 0.34), (0.36, 0.5), (0.5, 0.28), (0.72, 0.66)])
        p.rect("sea", 0.0, 0.62, 1, 1)
        p.poly("white", _star_pts(0.28, 0.18, 0.13))
        p.stroke("gold", [(0, -0.9), (0, 0.9)], 0.04)
        p.stroke("gold", [(-0.8, 0.02), (0.8, 0.02)], 0.04)
    _edge(p, sh)


def art_aden(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        p.path("rock", [(0.05, 0.34), ("L", 0.38, -0.12), ("L", 0.52, 0.0), ("L", 0.68, -0.28), ("L", 1, 0.34)])
        _sea(p, 0.32)
        _dhow(p, 0.48, 0.28, 0.5)
        _dhow(p, -0.14, 0.52, 0.92)
    _rim(p)


def art_hong_kong(p):
    with _roundel(p):
        p.rect((190, 214, 234), -1, -1, 1, 1)
        p.path("hill_far", [(-1, 0.2), ("C", -0.6, 0.0, -0.3, -0.18, -0.02, -0.5), ("C", 0.16, -0.62, 0.3, -0.4, 0.5, -0.32),
                            ("C", 0.7, -0.24, 0.84, -0.02, 1, 0.04), ("L", 1, 0.4), ("L", -1, 0.4)])
        p.path("hill", [(-1, 0.18), ("Q", -0.5, 0.06, -0.2, 0.34), ("L", -1, 0.4)])
        _sea(p, 0.3)
        _ship(p, (0.52, 0.22), 0.5, sail="white")
        _junk(p, -0.22, 0.46, 0.92)
    _rim(p)


def art_ningbo(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        p.path("hill_far", [(-1, 0.3), ("Q", -0.6, -0.16, -0.2, 0.18), ("Q", 0.3, -0.22, 1, 0.24), ("L", 1, 0.4), ("L", -1, 0.4)])
        _sea(p, 0.46, waves=2)
        p.rect("sand", -1, 0.34, 1, 0.48)
        p.stroke("brown", [(-1, 0.48), (1, 0.48)], 0.035)
        x = -0.14
        for i in range(7):   # the Tianfeng pagoda
            w = 0.5 - i * 0.037
            y = 0.36 - (i + 1) * 0.145
            p.rect("cream", x - w * 0.32, y, x + w * 0.32, y + 0.15)
            p.rect("red_dark", x - w * 0.09, y + 0.055, x + w * 0.09, y + 0.15)
            p.path("red_dark", [(x - w * 0.58, y + 0.035), ("Q", x - w * 0.34, y + 0.04, x - w * 0.24, y - 0.025),
                                ("L", x + w * 0.24, y - 0.025), ("Q", x + w * 0.34, y + 0.04, x + w * 0.58, y + 0.035),
                                ("Q", x, y + 0.075, x - w * 0.58, y + 0.035)])
        p.stroke("gold", [(x, -0.67), (x, -0.84)], 0.032, 0.015)
        for yy, r in ((-0.69, 0.05), (-0.755, 0.036), (-0.815, 0.024)):
            p.circle("gold", x, yy, r)
        _junk(p, 0.38, 0.62, 0.46)
    _rim(p)


def art_leeward(p):
    p.circle("white", 0, 0, 1)
    p.ellipse("hill", 0, 0.7, 0.66, 0.09)
    p.emblem("pineapple", "saffron", "leaf", at=(0, -0.04), h=1.46, outline=("brown", 0.014))
    for x in (-0.54, 0.54):
        p.emblem("pineapple", "saffron", "leaf", at=(x, 0.36), h=0.66, outline=("brown", 0.012))


def art_windward(p):
    p.circle("medium_blue", 0, 0.1, 0.82)
    p.ring("gold", 0, 0.1, 0.9, 0.68)
    p.ring("ink", 0, 0.1, 0.9, 0.875)
    p.ring("ink", 0, 0.1, 0.7, 0.68)
    p.ring("brown", 0, 0.1, 0.8, 0.775)
    p.rect("gold", -0.14, 0.74, 0.14, 1.0)
    p.rect("ink", -0.065, 0.82, 0.065, 0.93)
    p.stroke("ink", [(-0.14, 0.87), (0.02, 0.87)], 0.03)
    sh = _shield(p, 0, 0.14, 0.78, 0.96)
    with p.clip(sh):
        p.rect("red", -1, -1, 0, 0.14)
        p.rect("gold", 0, -1, 1, 0.14)
        p.rect("green", -1, 0.14, 0, 1)
        p.rect("black", 0, 0.14, 1, 1)
    p.stroke("gold", sh, 0.045)
    p.emblem("crown_st_edward", "gold", "red", at=(0, -0.74), h=0.5, outline=("ink", 0.012))


def art_solomons(p):
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.36, 1.68)
    with p.clip(sh):
        p.rect("red", -1, -1, 1, 1)
        p.rect("white", -1, -1, 1, -0.34)
        for i in range(-3, 4):
            p.poly("black", [(i * 0.22 - 0.11, -1), (i * 0.22 + 0.11, -1), (i * 0.22, -0.36)])
        p.artwork("te_cmp_turtle_island.png", at=(0.0, 0.16), w=1.16, hide=_only_turtle, outline=("cream", 0.018))
    _edge(p, sh)


def art_samoa(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        _sea(p, 0.3)
        p.path("sand", [(-1, 0.62), ("C", -0.5, 0.36, 0.5, 0.36, 1, 0.62), ("L", 1, 1), ("L", -1, 1)])
        p.emblem("palm_tree", "brown", "leaf", at=(-0.42, -0.05), h=1.08)
        p.emblem("palm_tree", "brown", "leaf", at=(0.46, 0.0), h=1.0)
        p.emblem("palm_tree", "brown", "leaf", at=(0.02, -0.14), h=1.3)
    _rim(p)


def art_gilbert(p):
    # gules a frigate bird over the sun rising from a sea barry wavy
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.36, 1.68)
    with p.clip(sh):
        p.rect("red", -1, -1, 1, 1)
        p.emblem("rising_sun", "gold", at=(0, 0.01), w=1.12)
        p.rect("white", -1, 0.2, 1, 1)
        for i in range(3):
            yy = 0.32 + i * 0.22
            top = [(x / 40, yy + 0.05 * math.sin(x / 40 * 13)) for x in range(-40, 41)]
            p.poly("medium_blue", top + [(x, y + 0.11) for x, y in reversed(top)])
        p.emblem("bird_kiribati", "gold", "ink", at=(0, -0.42), w=1.1)
    _edge(p, sh)


def art_manila(p):
    # the arms of Manila: a castle over a sea lion
    p.circle("white", 0, 0, 1)
    sh = _shield(p, 0, 0.02, 1.36, 1.68)
    with p.clip(sh):
        p.rect("red", -1, -1, 1, 0.0)
        p.rect("medium_blue", -1, 0.0, 1, 1)
        p.emblem("castle", "gold", "red_dark", at=(0, -0.42), h=0.66)
        tail = p.curve([(-0.08, 0.5), ("C", 0.2, 0.72, 0.52, 0.52, 0.34, 0.3), ("Q", 0.24, 0.18, 0.34, 0.12)])
        p.stroke("gold", tail, 0.17, 0.05)
        p.poly("gold", [(0.34, 0.14), (0.2, 0.04), (0.38, 0.07), (0.52, 0.03), (0.46, 0.2)])

        def upper(a):
            a[330:, :, 3] = 0

        p.emblem("lion_rampant", "gold", "ink", "gold", at=(-0.14, 0.32), h=0.52, hide=upper)
        p.stroke("foam", [(x / 40, 0.6 + 0.035 * math.sin(x / 40 * 15)) for x in range(-40, 41)], 0.04)
    _edge(p, sh)


def art_lion_sun(p, ground="white"):
    if ground:
        p.circle(ground, 0, 0, 1)
    p.emblem("sun_face", "yellow_light", "orange", at=(0.02, -0.22), h=1.16, outline=("yellow_dark", 0.018))
    p.emblem("lion_persia", "yellow_dark", "ink", "gold", at=(0.0, 0.2), w=1.56, outline=("ink", 0.018))
    p.stroke("hill", [(-0.6, 0.72), (0.6, 0.72)], 0.07)


def art_lion_sun_open(p):
    art_lion_sun(p, ground=None)


def art_guam(p):
    with _roundel(p):
        p.rect("sky", -1, -1, 1, 1)
        _sea(p, 0.16)
        p.path("sand", [(0.0, 1.0), ("C", 0.08, 0.5, 0.5, 0.34, 1, 0.42), ("L", 1, 1)])
        p.emblem("palm_tree", "brown", "leaf", at=(0.46, -0.08), h=1.18)
        # the flying proa with its lateen sail and outrigger
        p.stroke("ink", [(-0.36, 0.44), (-0.34, -0.5)], 0.04)
        sail = p.curve([(-0.34, 0.34), ("L", -0.68, -0.52), ("Q", -0.24, -0.36, 0.14, -0.6), ("Q", -0.02, -0.04, -0.34, 0.34)])
        p.poly("cream", sail)
        p.stroke("red_dark", sail + [sail[0]], 0.04)
        p.path("brown", [(-0.8, 0.28), ("Q", -0.4, 0.62, 0.14, 0.28), ("Q", -0.34, 0.46, -0.8, 0.28)])
        p.path("brown", [(-0.76, 0.3), ("L", 0.1, 0.3), ("Q", -0.34, 0.66, -0.76, 0.3)])
        p.stroke("ink", [(-0.5, 0.42), (-0.22, 0.62)], 0.035)
        p.stroke("brown", [(-0.46, 0.64), (0.02, 0.64)], 0.06)
    _rim(p, "red")


def art_banyan(p):
    p.circle("white", 0, 0, 1)
    p.ellipse("hill", 0, 0.7, 0.72, 0.07)
    for x0, x1, w in ((-0.52, -0.56, 0.035), (-0.34, -0.3, 0.05), (0.38, 0.34, 0.05), (0.56, 0.6, 0.035), (-0.18, -0.22, 0.028),
                      (0.22, 0.25, 0.028)):
        p.stroke("wood", [(x0, -0.16), ((x0 + x1) / 2 + 0.02, 0.26), (x1, 0.69)], w * 0.7, w)
    p.path("wood", [(-0.22, 0.7), ("Q", -0.08, 0.56, -0.1, 0.3), ("Q", -0.12, 0.08, -0.36, -0.14), ("L", -0.12, -0.08),
                    ("L", 0.0, -0.3), ("L", 0.1, -0.06), ("L", 0.38, -0.16), ("Q", 0.14, 0.08, 0.12, 0.3),
                    ("Q", 0.1, 0.56, 0.24, 0.7)])
    crown = ((-0.52, -0.2, 0.26), (-0.28, -0.4, 0.3), (0.04, -0.52, 0.32), (0.34, -0.4, 0.29), (0.56, -0.18, 0.24),
             (-0.14, -0.22, 0.28), (0.24, -0.2, 0.27), (-0.66, -0.06, 0.16), (0.7, -0.04, 0.15))
    for x, y, r in crown:
        p.circle("green", x, y, r)
    for x, y, r in crown[:7]:
        p.circle("leaf", x - 0.03, y - 0.05, r * 0.74)


# ---------------------------------------------------------------- painted artwork: Portuguese colonies
def art_sable(p):
    """Head of the giant sable antelope of Angola."""
    for s in (-1, 1):
        horn = p.curve([(s * 0.1, -0.02), ("C", s * 0.16, -0.72, s * 0.44, -0.98, s * 0.76, -0.76),
                        ("C", s * 0.94, -0.62, s * 0.98, -0.42, s * 0.92, -0.26)])
        p.stroke("ink", horn, 0.15, 0.02)
        for i in range(8, 62, 7):
            x, y = horn[i]
            p.stroke("wood", [(x - 0.04, y - 0.025), (x + 0.04, y + 0.025)], 0.02)
        p.path("ink", [(s * 0.16, 0.06), ("Q", s * 0.46, -0.14, s * 0.62, -0.1), ("Q", s * 0.5, 0.16, s * 0.2, 0.18)])
    p.path("ink", [(-0.22, 0.4), ("L", -0.34, 0.96), ("L", 0.34, 0.96), ("L", 0.22, 0.4)])
    p.path("ink", [(-0.25, -0.04), ("C", -0.1, -0.16, 0.1, -0.16, 0.25, -0.04), ("C", 0.28, 0.16, 0.2, 0.34, 0.15, 0.5),
                   ("C", 0.14, 0.66, 0.15, 0.76, 0.07, 0.8), ("L", -0.07, 0.8), ("C", -0.15, 0.76, -0.14, 0.66, -0.15, 0.5),
                   ("C", -0.2, 0.34, -0.28, 0.16, -0.25, -0.04)])
    for s in (-1, 1):
        p.path("white", [(s * 0.17, 0.1), ("Q", s * 0.2, 0.34, s * 0.1, 0.62), ("Q", s * 0.07, 0.36, s * 0.09, 0.14)])
        p.circle("white", s * 0.17, 0.1, 0.045)
        p.circle("ink", s * 0.17, 0.1, 0.022)
    p.ellipse("white", 0, 0.74, 0.1, 0.055)
    for s in (-1, 1):
        p.circle("ink", s * 0.045, 0.74, 0.02)


def art_cocoa(p):
    """Two cocoa pods of Sao Tome."""
    for s in (-1, 1):
        p.path("leaf", [(0, -0.6), ("Q", s * 0.62, -0.98, s * 1.0, -0.56), ("Q", s * 0.5, -0.4, 0, -0.6)])
        p.stroke("ink", [(0, -0.6), (s * 0.82, -0.64)], 0.022)
    for s in (-1, 1):
        cx, cy, rot = s * 0.36, 0.14, -s * 24
        p.stroke("wood", [(0, -0.62), (s * 0.12, -0.5)], 0.08)
        pod = p.ellipse_pts(cx, cy, 0.29, 0.72, rot)
        p.poly("saffron", pod)
        c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for k in (-0.62, -0.24, 0.24, 0.62):
            rib = []
            for i in range(-16, 17):
                v = i / 17
                x, y = 0.29 * k * math.sqrt(1 - v * v), 0.72 * v
                rib.append((cx + x * c - y * sn, cy + x * sn + y * c))
            p.stroke("brown", rib, 0.028)
        p.stroke("brown", pod + [pod[0]], 0.03)


def art_tusks(p):
    """Crossed elephant tusks."""
    for s in (-1, 1):
        tusk = p.curve([(s * -0.52, 0.74), ("C", s * 0.16, 0.56, s * 0.62, 0.04, s * 0.6, -0.84)])
        p.stroke("ink", tusk, 0.29, 0.03)
        p.stroke("cream", tusk, 0.245, 0.005)
        for t in (7, 14):
            x, y = tusk[t]
            dx, dy = tusk[t + 1][0] - tusk[t - 1][0], tusk[t + 1][1] - tusk[t - 1][1]
            n = math.hypot(dx, dy)
            p.stroke("gold", [(x - dy / n * 0.13, y + dx / n * 0.13), (x + dy / n * 0.13, y - dx / n * 0.13)], 0.085)


# ---------------------------------------------------------------- painted artwork: whole flags or parts of them
def art_ceiba(p):
    """The silk-cotton tree of Spanish Guinea (cut out of the arms Tech & Res ships)."""
    def no_white(a):
        a[..., 3][(a[..., 0] > 225) & (a[..., 1] > 225) & (a[..., 2] > 225)] = 0

    p.ellipse("hill", 0.66, 0.74, 0.56, 0.07)
    p.artwork("te_cmp_coa_eqg.png", at=(0.66, 0.1), h=1.3, crop=(287, 126, 489, 384), hide=no_white)


def art_djibouti(p):
    for i in range(3):
        yy = 0.2 + i * 0.27
        top = [(x / 40, yy + 0.06 * math.sin(x / 40 * 9)) for x in range(-62, 63)]
        p.poly("white", top + [(x, y + 0.12) for x, y in reversed(top)])
    _dhow(p, 0.74, -0.02, 0.86)


def art_reunion(p):
    """The Piton de la Fournaise under the sun."""
    p.emblem("sun", "gold", at=(0.74, -0.52), h=0.62)
    p.path("rock", [(0.02, 0.86), ("C", 0.34, 0.6, 0.5, 0.18, 0.6, -0.02), ("L", 0.68, 0.06), ("L", 0.76, -0.02),
                    ("L", 0.84, 0.05), ("L", 0.9, -0.02), ("C", 1.0, 0.2, 1.14, 0.6, 1.46, 0.86)])
    for x0, x1, x2 in ((0.66, 0.56, 0.62), (0.76, 0.84, 0.72), (0.86, 0.98, 1.02)):
        p.stroke("orange", [(x0, 0.06), (x1, 0.36), (x2, 0.66)], 0.07, 0.012)
    p.path("orange", [(0.6, -0.02), ("Q", 0.74, -0.2, 0.9, -0.02), ("L", 0.84, 0.05), ("L", 0.76, -0.02), ("L", 0.68, 0.06)])


def art_three_gates(p):
    """Sanmen, 'three gates': a memorial archway with three openings."""
    def roof(cx, y, w):
        p.path("gold", [(cx - w / 2 - 0.08, y - 0.06), ("Q", cx - w / 2 + 0.03, y + 0.0, cx - w / 2 + 0.07, y - 0.13),
                        ("L", cx + w / 2 - 0.07, y - 0.13), ("Q", cx + w / 2 - 0.03, y + 0.0, cx + w / 2 + 0.08, y - 0.06),
                        ("Q", cx + w / 2, y + 0.07, cx + w / 2 - 0.08, y + 0.06), ("L", cx - w / 2 + 0.08, y + 0.06),
                        ("Q", cx - w / 2, y + 0.07, cx - w / 2 - 0.08, y - 0.06)])
        p.stroke("gold", [(cx - w / 2 + 0.07, y - 0.13), (cx + w / 2 - 0.07, y - 0.13)], 0.05)

    left, right, c = 0.06, 1.34, 0.7
    for x, top in ((left + 0.08, 0.08), (c - 0.24, -0.34), (c + 0.24, -0.34), (right - 0.08, 0.08)):
        p.rect("gold", x - 0.045, top, x + 0.045, 0.78)
        p.rect("gold", x - 0.08, 0.72, x + 0.08, 0.82)
    for x0, x1, y in ((left + 0.08, c - 0.24, 0.16), (c + 0.24, right - 0.08, 0.16), (c - 0.24, c + 0.24, -0.08)):
        p.rect("gold", x0, y, x1, y + 0.07)
        p.rect("gold", x0, y + 0.12, x1, y + 0.16)
    p.rect("gold", c - 0.24, -0.28, c + 0.24, -0.22)
    roof((left + c - 0.24) / 2 + 0.02, 0.06, c - 0.24 - left - 0.08)
    roof((right + c + 0.24) / 2 - 0.02, 0.06, right - c - 0.24 - 0.08)
    roof(c, -0.34, 0.62)
    p.circle("gold", c, -0.54, 0.05)


def art_niitaka(p):
    """Niitakayama (Jade Mountain), the highest mountain of Formosa."""
    p.poly("sea", [(-0.16, 1.0), (0.42, 0.2), (0.56, 0.36), (0.86, -0.14), (1.02, 0.1), (1.12, 0.02), (1.5, 0.66), (1.5, 1.0)])
    p.poly("white", [(0.86, -0.14), (1.02, 0.1), (1.12, 0.02), (1.26, 0.26), (1.1, 0.2), (1.0, 0.3), (0.9, 0.18),
                     (0.8, 0.3), (0.72, 0.2), (0.653, 0.205)])
    p.poly("white", [(0.42, 0.2), (0.56, 0.36), (0.47, 0.33), (0.4, 0.41), (0.316, 0.344)])


def art_nine_stars(p):
    """Jiangsu 1911: nine stars turned towards the sun."""
    p.circle("red", 0, 0, 0.4)
    for i in range(9):
        a = -90 + 40 * i
        cx, cy = 0.7 * math.cos(math.radians(a)), 0.7 * math.sin(math.radians(a))
        p.poly("yellow", _star_pts(cx, cy, 0.15, turn=a + 180))


def art_han18(p):
    """Great Han Military Government of Sichuan, 1911: the character Han within eighteen stars."""
    p.ring("red", 0, 0, 0.51, 0.455)
    p.text("red", "漢", (0, 0.0), 0.62)
    for i in range(18):
        a = math.radians(-90 + 20 * i)
        p.poly("black", _star_pts(0.72 * math.cos(a), 0.72 * math.sin(a), 0.105))


def art_bagua(p):
    """The eight trigrams round the taiji: the flag of the Shanxi military government of 1911."""
    p.circle("white", 0, 0, 0.4)
    half = [(0.4 * math.sin(math.radians(a)), -0.4 * math.cos(math.radians(a))) for a in range(0, 181, 3)]
    p.poly("black", half)
    p.circle("black", 0, 0.2, 0.2)
    p.circle("white", 0, -0.2, 0.2)
    p.circle("white", 0, 0.2, 0.06)
    p.circle("black", 0, -0.2, 0.06)
    p.ring("black", 0, 0, 0.43, 0.39)
    # Fu Xi order, clockwise from the top; lines listed from the inside out, 1 = unbroken
    for i, lines in enumerate(("111", "011", "010", "001", "000", "100", "101", "110")):
        a = math.radians(-90 + 45 * i)
        ux, uy = math.cos(a), math.sin(a)
        tx, ty = -uy, ux
        for k, yang in enumerate(lines):
            r = 0.57 + k * 0.125
            spans = ((-0.2, 0.2),) if yang == "1" else ((-0.2, -0.035), (0.035, 0.2))
            for s0, s1 in spans:
                p.poly("black", [(ux * (r - 0.04) + tx * s0, uy * (r - 0.04) + ty * s0), (ux * (r - 0.04) + tx * s1, uy * (r - 0.04) + ty * s1),
                                 (ux * (r + 0.04) + tx * s1, uy * (r + 0.04) + ty * s1), (ux * (r + 0.04) + tx * s0, uy * (r + 0.04) + ty * s0)])


def art_five_bend(p):
    """The five colours as diagonal stripes."""
    cuts = (-2.0, -1.06, -0.36, 0.36, 1.06, 2.0)
    for color, d0, d1 in zip(("red", "yellow", "medium_blue", "white", "black"), cuts, cuts[1:]):
        p.poly(color, [(-3.0, -2.0 + d0), (3.0, 2.0 + d0), (3.0, 2.0 + d1), (-3.0, -2.0 + d1)])


def art_serrated(p):
    """Bahrain from 1932: white hoist with twenty-eight points."""
    pts = [(-1.5, -1.0)]
    for i in range(28):
        y = -1.0 + i * 2.0 / 28
        pts += [(-0.86, y), (-0.66, y + 1.0 / 28)]
    pts += [(-0.86, 1.0), (-1.5, 1.0)]
    p.poly("white", pts)


def art_condominium(p):
    """A gold ring joining the five flags, and in the middle the Temple of Heaven of Peking."""
    p.ring("gold", 0, 0.06, 0.685, 0.635)
    for fx, fy in _PLACES:
        p.cut([((fx + dx) * 3 - 1.5, (fy + dy) * 2 - 1) for dx, dy in
               ((-0.005, -0.007), (0.205, -0.007), (0.205, 0.207), (-0.005, 0.207))])
    for y, w in ((0.3, 0.6), (0.255, 0.48), (0.21, 0.37)):
        p.rect("grey", -w / 2, y - 0.004, w / 2, y + 0.045)
    p.rect("red_dark", -0.115, 0.07, 0.115, 0.215)
    p.stroke("gold", [(-0.115, 0.095), (0.115, 0.095)], 0.016)
    for x in (-0.04, 0.04):
        p.stroke("gold", [(x, 0.11), (x, 0.205)], 0.014)
    for y, half, top, ink in ((0.075, 0.25, 0.12, 0.03), (-0.05, 0.195, 0.09, 0.025), (-0.17, 0.15, 0.015, 0.02)):
        p.path("medium_blue", [(-half, y), ("Q", -half * 0.62, y - 0.02, -top, y - 0.105), ("L", top, y - 0.105),
                               ("Q", half * 0.62, y - 0.02, half, y), ("Q", 0, y + 0.035, -half, y)])
        p.stroke("gold", [(-half, y), (-half / 2, y + 0.016), (0, y + 0.022), (half / 2, y + 0.016), (half, y)], 0.018)
        if top > 0.05:
            p.rect("red_dark", -top * 0.72, y - 0.125, top * 0.72, y - 0.103)
    p.circle("gold", 0, -0.3, 0.035)


ART = {
    "b_trinidad": art_trinidad, "b_guiana": art_guiana, "b_barbados": art_barbados, "b_falklands": art_falklands,
    "b_saint_helena": art_saint_helena, "b_malta": art_malta, "b_sierra_leone": art_sierra_leone, "b_gambia": art_gambia,
    "b_gold_coast": art_gold_coast, "b_kudu": art_kudu, "b_crane": art_crane, "b_rhodesia": art_rhodesia,
    "b_nyasaland": art_nyasaland, "b_seychelles": art_seychelles, "b_mauritius": art_mauritius, "b_aden": art_aden,
    "b_hong_kong": art_hong_kong, "b_ningbo": art_ningbo, "b_leeward": art_leeward, "b_windward": art_windward,
    "b_solomons": art_solomons, "b_samoa": art_samoa, "b_gilbert": art_gilbert, "b_manila": art_manila,
    "b_lion_sun": art_lion_sun, "b_lion_sun_open": art_lion_sun_open, "b_guam": art_guam, "b_banyan": art_banyan,
    "b_sable": art_sable, "b_cocoa": art_cocoa, "b_tusks": art_tusks,
    "f_ceiba": art_ceiba, "f_djibouti": art_djibouti, "f_reunion": art_reunion, "f_three_gates": art_three_gates,
    "f_niitaka": art_niitaka, "f_nine_stars": art_nine_stars, "f_han18": art_han18, "f_bagua": art_bagua,
    "f_five_bend": art_five_bend, "f_serrated": art_serrated, "f_condominium": art_condominium,
}

# ---------------------------------------------------------------- designs of our own
DESIGNS = {
    # the condominium: the five powers in a ring (clockwise from the top Britain, France, Japan, Russia, Germany)
    # round the Temple of Heaven. The painted ring leaves room for the flags, so the drawing order cannot matter.
    "GJJ": flag("white",
                painted("f_condominium"),
                R("black", 0.395, 0.093, 0.605, 0.307), SUB("sub_GBR_uk", 0.40, 0.10, 0.20, 0.20),
                _mini(*_PLACES[1], "blue", "white", "red", vertical=True),
                R("black", _PLACES[2][0] - 0.005, _PLACES[2][1] - 0.007, _PLACES[2][0] + 0.205, _PLACES[2][1] + 0.207),
                R("white", _PLACES[2][0], _PLACES[2][1], _PLACES[2][0] + 0.2, _PLACES[2][1] + 0.2),
                CE("frame_circle", "red", at=(_PLACES[2][0] + 0.1, _PLACES[2][1] + 0.1), size=0.12),
                _mini(*_PLACES[3], "white", "blue", "red"),
                _mini(*_PLACES[4], "black", "white", "red")),

    # ------------------------------------------------------------ Britain
    # the Ionian lion, moved into the fly so that the canton does not cover it
    "ION": "\n".join(['\tpattern = "pattern_border_of_4.dds"', '\tcolor1 = "blue"', '\tcolor2 = "red"',
                      CE("lion_corfu", "yellow", "white", at=(0.70, 0.62), size=0.56)]),
    # Red Ensign with the arms of 1910 straight on the cloth
    "BMU": flag("red", TE("te_cmp_coa_bermuda.png", at=_BADGE, size=0.62)),
    "TTB": scene("b_trinidad"),
    "BGU": scene("b_guiana"),
    "BLZ": ensign(TE("te_cmp_coa_belize.png", at=_BADGE, size=0.52), disc_color="white"),
    "MIS": flag("white", *[R("blue", 0, i / 9, 1, (i + 1) / 9) for i in (1, 3, 5, 7)]),
    "LWI": scene("b_leeward"),
    "WWI": scene("b_windward"),
    "BRB": scene("b_barbados"),
    "FLK": scene("b_falklands"),
    "SHL": scene("b_saint_helena"),
    "IOM": flag("red", TE("te_cmp_manx_legs.png", size=0.94)),
    "MLT": scene("b_malta"),
    "GAM": scene("b_gambia"),
    "SIL": scene("b_sierra_leone"),
    "GDC": scene("b_gold_coast"),
    "BSL": scene("b_kudu"),
    "BUG": scene("b_crane"),
    "RHO": scene("b_rhodesia"),
    "NYS": scene("b_nyasaland"),
    "SEY": scene("b_seychelles"),
    "MAU": scene("b_mauritius"),
    "ADE": scene("b_aden"),
    "QTR": flag("red_dark", CE("bicolor_left_third_indented", "white")),      # serrated hoist, maroon fly
    "BHN": flag("red", painted("f_serrated")),
    "BPE": scene("b_lion_sun"),
    "MLY": ensign(badge("tiger_passant", "orange", "black", size=0.50), disc_color="yellow_light"),
    # the cross of the Brookes, black on the hoist side and red on the fly side, with the crown
    "SRW": flag("yellow",
                R("black", 0.41, 0.0, 0.50, 1.0), R("red", 0.50, 0.0, 0.59, 1.0),
                R("black", 0.0, 0.37, 0.50, 0.63), R("red", 0.50, 0.37, 1.0, 0.63),
                CE("crown_simple", "yellow", "white", at=(0.50, 0.50), size=0.34)),
    "HKG": scene("b_hong_kong"),
    "NBO": scene("b_ningbo"),
    "NGB": ensign(zbadge("bird_raggiana", "red", "yellow", size=0.52)),
    "SLM": scene("b_solomons"),
    "FJI": ensign(TE("te_cmp_coa_fiji.png", at=_BADGE, size=0.58)),
    "GEI": scene("b_gilbert"),
    "SAM": scene("b_samoa"),
    "PTC": ensign(badge("ship_wheel", "brown", "yellow", size=0.54)),

    # ------------------------------------------------------------ China under Britain, Russia and Japan
    "GUI": flag("green", stripes(*FIVE, box=(0.0, 0.0, 0.5, 0.5))),
    "SCG": flag("white", painted("f_han18")),
    "HNA": flag("red", R("orange", 0, 1 / 3, 1, 2 / 3)),
    "CJS": flag("medium_blue", painted("f_nine_stars")),
    "SHG": flag("black", stripes(*FIVE, vertical=True)),
    "JNB": flag("red", stripes(*FIVE)),
    "SHX": flag("yellow", painted("f_bagua")),
    "ZGS": flag("white", painted("f_five_bend")),

    # ------------------------------------------------------------ France
    "SPM": flag("medium_blue", CE("galley", "white", "yellow", at=(0.72, 0.55), size=0.64)),
    "HAI": flag("white", CE("palm_tree", "brown", "green", at=(0.73, 0.54), size=0.82)),
    "GDL": flag("black", CE("sun_long_rays", "yellow", at=(0.72, 0.55), size=0.70)),
    "MTQ": flag("blue", ZE("detail_martinique", "white")),
    "MOR": flag("red", CE("star_05_morocco", "green", at=(0.72, 0.58), size=0.62)),
    "GUF": flag("green_dark", CE("crocodile", "yellow", at=(0.72, 0.62), size=0.70)),
    "ALD": flag("red", CE("lion_rampant", "yellow", "white", at=(0.73, 0.55), size=0.70)),
    "FWA": flag("orange", CE("elephant_african", "black", "white", at=(0.71, 0.62), size=0.68)),
    "FEA": flag("green", CE("leopard_passant_guardant", "white", "yellow", at=(0.70, 0.66), size=0.70)),
    "DJI": flag("blue_light", painted("f_djibouti")),
    "MAD": flag("brown", CE("bull_head_african", "white", "yellow", at=(0.72, 0.58), size=0.68)),
    "REU": flag("medium_blue", painted("f_reunion")),
    "PND": flag("saffron", CE("umbrella", "white", "red_dark", at=(0.72, 0.56), size=0.80)),
    "INC": flag("yellow"),
    "NCL": flag("red_dark", CE("totem_kanak", "white", "yellow", at=(0.72, 0.52), size=0.90)),
    "TAH": flag("white", R("red", 0, 0, 1, 0.25), R("red", 0, 0.75, 1, 1)),

    # ------------------------------------------------------------ Spain
    "MEX": flag("white", CE("cross_burgundy", "red"), CE("frame_circle", "white", size=0.74),
                TE("te_eagle_mexico.dds", at=(0.5, 0.54), size=0.70), CE("crown_st_edward", "yellow", "red", at=(0.5, 0.17), size=0.24)),
    "UCA": burgundy("blue_light", CE("sun", "yellow", at=(0.5, 0.37), size=0.27),
                    CE("triangle", "green_dark", many=[((0.40, 0.62), 0.23), ((0.60, 0.62), 0.23), ((0.5, 0.58), 0.30)])),
    "CLM": burgundy("yellow_light", CE("pomegranate", "red", "green", size=0.58)),
    "VNZ": burgundy("red", CE("lion_rampant", "yellow", "white", size=0.54)),
    "PEU": burgundy("medium_blue", CE("crown_simple", "yellow", "red", many=[((0.41, 0.40), 0.28), ((0.59, 0.40), 0.28), ((0.5, 0.64), 0.28)])),
    "CHL": burgundy("white", CE("cross_santiago", "red", size=0.62)),
    "ARG": burgundy("blue_steel", CE("galley", "white", "yellow", size=0.54)),
    "SMR": flag("green_dark", CE("frame_square", "white", at=(0.70, 0.55), size=0.52), CE("star_05_morocco", "red", at=(0.70, 0.55), size=0.40)),
    "SSH": flag("yellow_dark", CE("star_08", "blue", at=(0.70, 0.62), size=0.52)),
    "SGN": flag("white", painted("f_ceiba")),

    # ------------------------------------------------------------ United States
    "DOM": flag("white", CE("frame_circle", "blue", at=(0.72, 0.55), size=0.58), CE("cross_pommee", "white", at=(0.72, 0.55), size=0.40)),
    "PTR": flag("green", CE("castle", "white", "yellow", at=(0.70, 0.57), size=0.70)),
    "PHI": flag("blue", painted("b_manila", at=(0.73, 0.56), size=0.68)),
    "LIB": flag("red_dark", disc(), badge("ship_manchester", "blue", "white", size=0.48)),

    # ------------------------------------------------------------ Japan
    "FJZ": flag("teal", painted("b_banyan", at=(0.72, 0.58), size=0.66)),
    "TAI": flag("green_dark", painted("f_niitaka")),
    "MCR": flag("medium_blue", _ring_of("star_05", "white", 8, (0.70, 0.58), 0.17, 0.17),
                CE("frame_circle", "yellow", at=(0.70, 0.58), size=0.16)),
    "GUM": flag("blue", painted("b_guam", at=(0.735, 0.57), size=0.66)),
    "NRU": flag("yellow_light", ZE("bird_kiribati", "black", "red_dark", at=(0.68, 0.62), size=0.86)),

    # ------------------------------------------------------------ Netherlands
    "SRM": flag("green", disc(at=(0.72, 0.58)), badge("galley", "brown", "red", size=0.44, at=(0.72, 0.58))),
    "CUR": flag("blue", CE("castle", "yellow", "orange", at=(0.70, 0.57), size=0.70)),
    "DEI": flag("teal", CE("crossed_kris_daggers", "yellow", "white", at=(0.70, 0.58), size=0.68)),

    # ------------------------------------------------------------ Portugal
    "BRZ": flag("blue", CE("armillary_sphere", "yellow", at=(0.5, 0.56), size=0.84),
                CE("crown_simple", "yellow", "red", at=(0.5, 0.115), size=0.26)),
    "CVB": flag("white", CE("waves", "blue", "white"), CE("star_05", "blue", at=(0.70, 0.30), size=0.34)),
    "PGU": flag("red", CE("elephant_african", "white", "yellow", at=(0.70, 0.62), size=0.68)),
    "STP": flag("yellow", painted("b_cocoa", at=(0.735, 0.57), size=0.66)),
    "ANG": flag("white", painted("b_sable", at=(0.74, 0.55), size=0.72)),
    "CAB": flag("green_dark", painted("b_tusks", at=(0.71, 0.56), size=0.68)),
    "MOZ": flag("white", CE("lymphad", "blue", "red", at=(0.70, 0.56), size=0.68)),
    "GOA": flag("white", CE("cross_order_christ", "red", "white", at=(0.70, 0.56), size=0.74)),
    "TMR": flag("orange", CE("crocodile", "black", "white", at=(0.68, 0.70), size=0.64)),

    # ------------------------------------------------------------ Germany
    "TOG": german(CE("palm_tree", "brown", "green", size=0.58)),
    "CMR": german(CE("elephant_african", "grey", "white", size=0.58)),
    "GDA": german(CE("lion_passant_guardant", "red", "yellow", size=0.62)),
    "GSA": german(CE("bull_head_african", "brown", "yellow", size=0.56)),
    "GEA": german(CE("dragon_china_circle", "blue", "red", size=0.56)),

    # ------------------------------------------------------------ Italy
    "TUN": flag("red", CE("frame_circle", "white", size=0.62), CE("crescent", "red", at=(0.495, 0.5), size=0.50),
                CE("star_05", "red", at=(0.545, 0.5), size=0.21)),
    "LBY": flag("yellow_dark", CE("palm_tree", "brown", "green_dark", at=(0.72, 0.54), size=0.80)),
    "ERI": flag("blue", CE("waves", "red_dark", "white"), CE("star_08", "white", at=(0.70, 0.30), size=0.36)),
    "AOI": flag("green_dark", CE("eagle_napoleonian", "yellow", "white", at=(0.72, 0.55), size=0.80)),
    "ITS": flag("blue_light", CE("leopard_passant_guardant", "yellow", "black", at=(0.68, 0.70), size=0.64)),
    "DOD": flag("blue", CE("deer_supporter", "yellow", "white", at=(0.70, 0.57), size=0.74)),
    "IEA": flag("red_dark", painted("f_three_gates")),

    # ------------------------------------------------------------ Scandinavia
    "GRN": flag("medium_blue", CE("bear_california", "white", at=(0.70, 0.64), size=0.70)),
    "DWI": flag("white", CE("pineapple", "saffron", "green", at=(0.72, 0.55), size=0.78)),

    # ------------------------------------------------------------ Russia, Ottoman Empire
    "RPE": flag("green_dark", painted("b_lion_sun_open", at=(0.72, 0.57), size=0.64)),
    "KWT": flag("red", CE("shahada", "white", size=0.86)),                    # the flag of 1921-1940
    "JBS": flag("white", R("red_dark", 0.05, 0.07, 0.95, 0.93), CE("crossed_scimitars", "white", size=0.74)),
}

# ---------------------------------------------------------------- which coat of arms each tag flies
_OWN = "own"      # gf_<tag>, no canton
_ENS = "canton"   # gf_<tag>, overlord canton

FLAGS = {
    # sovereign powers (vanilla art)
    "GBR": ("GBR_uk", False), "FRA": ("FRA", False), "GER": ("GER", False), "RUS": ("RUS", False),
    "TUR": ("TUR_republic", False),          # art of the late Ottoman flag (five-pointed star)
    "KUK": ("KUK_monarchy", False), "ITA": ("ITA", False), "SPA": ("SPA", False), "POR": ("POR_uk", False),
    "NET": ("NET", False), "BEL": ("BEL", False), "SWI": ("SWI", False), "SCA": ("SCA", False),
    "USA": ("USA_49", False),                # 48 states of 1938 plus Cuba
    "JAP": ("JAP", False), "GJJ": _OWN,

    # Britain: dominions
    "CAN": ("CAN_subject", True), "AST": ("AST_subject", True), "NZL": ("NZL_canton", True),
    "SAF": ("SAF", False), "IRE": ("IRE", False),
    # Britain: colonies and protectorates
    "NEW": ("NEW_subject", True), "BMU": _ENS, "BAH": ("BAH_subject", True), "JAM": ("JAM_subject", True),
    "TTB": _ENS, "BGU": _ENS, "BLZ": _ENS, "MIS": _ENS, "LWI": _ENS, "WWI": _ENS, "BRB": _ENS, "FLK": _ENS,
    "SHL": _ENS, "IOM": _OWN, "MLT": _ENS, "ION": _ENS, "ZAN": ("ZAN", False), "GAM": _ENS,
    "SIL": _ENS, "GDC": _ENS, "NIG": ("colonial_niger", True),
    "EGY": ("EGY_absolute_monarchy", False), "SUD": ("EGY_subject_GBR", True), "BSL": _ENS, "BUG": _ENS,
    "BEA": ("colonial_zanj", True), "RHO": _ENS, "NYS": _ENS, "BEC": ("colonial_southern_africa", True),
    "SEY": _ENS, "MAU": _ENS, "ADE": _ENS, "OMA": ("OMA", False), "ABU": ("ABU", False), "QTR": _OWN,
    "BHN": _OWN, "BPE": _ENS, "KAL": ("KAL", False), "AFG": ("AFG", False),
    "TIB": ("TIB_monarchy", False),          # yellow snow-lion banner; not the sun-ray flag of later independence
    "BIC": ("BIC_subject", True), "NEP": ("NEP", False), "SIK": ("SIK", False), "BHU": ("BHU", False),
    "BUR": ("BUR_subject", True), "CEY": ("CEY_subject_GBR", True), "MLD": ("MLD", False), "MLY": _ENS,
    "SRW": _OWN, "HKG": _ENS, "NBO": _ENS, "GUI": _OWN, "SCG": _OWN, "HNA": _OWN, "CJS": _OWN, "NGB": _ENS,
    "SLM": _ENS,
    "NHB": ("VNT_subject_GBR", True),        # the badge of the New Hebrides: the crown and the name
    "FJI": _ENS, "GEI": _ENS, "SAM": _ENS, "PTC": _ENS,

    # France
    "SPM": _ENS, "HAI": _ENS, "GDL": _ENS, "MTQ": _OWN, "GUF": _ENS, "MOR": _ENS, "ALD": _ENS,
    "FWA": _ENS, "FEA": _ENS, "DJI": _ENS, "MAD": _ENS, "REU": _ENS, "PND": _ENS, "INC": _ENS, "NCL": _ENS,
    "TAH": _ENS,

    # Spain
    "MEX": _OWN, "UCA": _OWN, "CLM": _OWN, "VNZ": _OWN, "PEU": _OWN, "CHL": _OWN, "ARG": _OWN,
    "SMR": _ENS, "SSH": _ENS, "SGN": _ENS,

    # United States
    "DOM": _ENS, "PTR": _ENS, "PHI": _ENS, "LIB": _ENS,

    # Japan
    "DMZ": ("MCH", False), "JNB": _OWN, "SHX": _OWN, "ZGS": _OWN, "FJZ": _ENS, "TAI": _ENS, "MCR": _ENS,
    "GUM": _ENS, "NRU": _ENS,

    # Netherlands, Belgium
    # not vanilla colonial_congo: that one pushes the star into the fly to make room for a canton this flag has none of
    "SRM": _ENS, "CUR": _ENS, "DEI": _ENS, "COG": ("CNG", False),

    # Portugal
    "BRZ": _OWN, "CVB": _ENS, "PGU": _ENS, "STP": _ENS, "ANG": _ENS, "CAB": _ENS, "MOZ": _ENS, "GOA": _ENS,
    "TMR": _ENS,

    # Germany (colonial flags carry no canton: the tricolour is already the ground)
    "TOG": _OWN, "CMR": _OWN, "GDA": _OWN, "GSA": _OWN, "GEA": _OWN,

    # Italy
    "TUN": _OWN, "LBY": _ENS, "ERI": _ENS, "AOI": _ENS, "ITS": _ENS, "DOD": _ENS, "IEA": _ENS,

    # Scandinavia
    "GRN": _ENS, "DWI": _ENS,

    # Russia
    "RPE": _ENS, "KHI": ("KHI", False), "BKA": ("BUK", False), "SHG": _OWN,

    # Ottoman Empire
    "KWT": _OWN, "JBS": _OWN, "NEJ": ("NEJ", False), "YEM": ("YEM", False),
    "GRE": ("GRE_absolute_monarchy", False), "SER": ("SER_subject_TUR", False), "WAL": ("WAL_subject", False),
    "MOL": ("MOL_subject_TUR", False),

    # crown lands of Greater Austria
    "HUN": ("HUN_monarchy", False), "BOH": ("BOH_absolute_monarchy", False), "GAL": ("GAL", False),
    "CRO": ("CRO", False), "VEN": ("VEN", False),
}


def resolve(tag):
    """(coat of arms key, overlord canton?) for a tag."""
    v = FLAGS[tag]
    if v == _OWN:
        return f"gf_{tag}", False
    if v == _ENS:
        return f"gf_{tag}", True
    return v
