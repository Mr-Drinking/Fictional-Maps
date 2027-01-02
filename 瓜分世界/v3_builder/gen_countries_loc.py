"""Generate metadata.json, defines, game_rules, subject_types, country_definitions, CoA, flags, dynamic country
names and localization (country names, adjectives, descriptions, state and hub names).
Tables: catalog.py, data/loc_names.py, data/loc_flags.py, data/loc_places.py, data/diplomacy.py (LOC_*)."""
import os
import re
import glob
import json
import math
import colorsys
import contextlib

import guafen_config as cfg
import genlib
import catalog

V3_DIR = cfg.V3_DIR
ZTR_DIR = cfg.ZTR_DIR
MOD_DIR = cfg.MOD_DIR


def load_existing_tags():
    tags = set()
    for base in (V3_DIR, ZTR_DIR):
        cd = os.path.join(base, "common", "country_definitions")
        if os.path.exists(cd):
            for fp in glob.glob(os.path.join(cd, "*.txt")):
                txt = open(fp, encoding="utf-8-sig").read()
                tags.update(re.findall(r"^([A-Z0-9_]{2,})\s*=\s*\{", txt, re.M))
    return tags


def ensure_dir(p):
    os.makedirs(p, exist_ok=True)
    return p


def write_utf8_bom(path, content):
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(content)


def write_metadata():
    meta = {
        "name": "瓜分世界 1938 (Guafen Shijie)",
        "id": "guafen.1938",
        "version": "1.0.0",
        "supported_game_version": "1.15.*",
        "short_description": "1938年6月24日《瓜分世界》剧本配套模组（基于 [1.15] Tech & Res）。",
        "tags": ["Alternative History", "Map", "1.15"],
        "relationships": [
            {
                "rel_type": "dependency",
                "id": "tech.res",
                "display_name": "[1.15] Tech & Res",
                "resource_type": "mod",
                "version": "*",
            }
        ],
        "game_custom_data": {
            "multiplayer_synchronized": True,
            "replace_paths": [
                "common/history/ai",
                "common/history/buildings",
                "common/history/characters",
                "common/history/conscription",
                "common/history/countries",
                "common/history/diplomacy",
                "common/history/diplomatic_plays",
                "common/history/government_setup",
                "common/history/governments",
                "common/history/lobbies",
                "common/history/military_deployments",
                "common/history/military_formations",
                "common/history/political_movements",
                "common/history/pops",
                "common/history/population",
                "common/history/power_blocs",
                "common/history/production_methods",
                "common/history/states",
                "common/history/trade",
                "common/history/treaties",
            ],
        },
    }
    p = os.path.join(MOD_DIR, ".metadata", "metadata.json")
    ensure_dir(os.path.dirname(p))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    # descriptor.mod for compatibility
    desc = (
        'version="1.0.0"\n'
        'name="瓜分世界 1938 (Guafen Shijie)"\n'
        'supported_version="1.15.*"\n'
    )
    write_utf8_bom(os.path.join(MOD_DIR, "descriptor.mod"), desc)
    print("Wrote metadata.json")


def write_defines():
    txt = """\
NGame = {
	START_DATE = "1938.6.24"
	END_DATE = "2036.1.1"
}
"""
    write_utf8_bom(os.path.join(MOD_DIR, "common", "defines", "zz_guafen_defines.txt"), txt)
    print("Wrote defines")


def write_game_rules():
    # Override Tech & Res game rules defaults: disable historical WW2/Soviet & decolonization
    txt = """\
ztr_decolonization_content = {
	default = no_ztr_decolonization_content

	allow_ztr_decolonization_content = {
	}

	no_ztr_decolonization_content = {
		flag = no_ztr_decolonization_content
	}
}

ztr_historical_content = {
	default = no_ztr_historical_content

	allow_ztr_historical_content = {
	}

	no_ztr_historical_content = {
		flag = no_ztr_historical_content
	}
}

ztr_pop_lag_fix = {
	default = no_ztr_pop_lag_fix

	allow_ztr_pop_lag_fix = {
	}

	mid_ztr_pop_lag_fix = {
		flag = mid_ztr_pop_lag_fix
	}

	low_ztr_pop_lag_fix = {
		flag = low_ztr_pop_lag_fix
	}

	no_ztr_pop_lag_fix = {
		flag = no_ztr_pop_lag_fix
	}
}

ztr_atom_bomb_content = {
	default = allow_ztr_atom_bomb_content

	allow_ztr_atom_bomb_content = {
	}

	no_ztr_atom_bomb_content = {
		flag = no_ztr_atom_bomb_content
	}
}

ztr_climate_disasters = {
	default = allow_ztr_climate_disasters

	allow_ztr_climate_disasters = {
	}

	no_ztr_climate_disasters = {
		flag = no_ztr_climate_disasters
	}
}
"""
    write_utf8_bom(os.path.join(MOD_DIR, "common", "game_rules", "ztr_game_rules.txt"), txt)
    print("Wrote game_rules override")


def write_subject_types():
    # Copy vanilla 00_subject_types.txt and patch:
    # - protectorate & tributary -> use_overlord_map_color = yes
    # - dominion & colony -> allow recognized subjects too
    src = os.path.join(V3_DIR, "common", "subject_types", "00_subject_types.txt")
    txt = open(src, encoding="utf-8-sig").read()

    def patch_block(text, block_name, replacements):
        m = re.search(rf"^({block_name}\s*=\s*\{{.*?^\}})", text, re.M | re.S)
        assert m, f"Subject block {block_name} not found"
        blk = m.group(1)
        for old, new in replacements:
            assert old in blk, f"'{old}' not in {block_name}"
            blk = blk.replace(old, new, 1)
        return text[:m.start(1)] + blk + text[m.end(1):]

    txt = patch_block(txt, "subject_type_protectorate", [
        ("use_overlord_map_color = no", "use_overlord_map_color = yes"),
        ("valid_subject_ranks = {\n\t\tminor_power", "valid_subject_ranks = {\n\t\tmajor_power\n\t\tminor_power"),
    ])
    txt = patch_block(txt, "subject_type_tributary", [
        ("use_overlord_map_color = no", "use_overlord_map_color = yes"),
    ])
    txt = patch_block(txt, "subject_type_dominion", [
        ("valid_subject_country_types = {\n\t\tcolonial\n\t}", "valid_subject_country_types = {\n\t\trecognized\n\t\tcolonial\n\t}"),
        ("valid_subject_ranks = {\n\t\tminor_power", "valid_subject_ranks = {\n\t\tmajor_power\n\t\tminor_power"),
    ])
    txt = patch_block(txt, "subject_type_colony", [
        ("valid_subject_country_types = {\n\t\tcolonial\n\t\tcompany\n\t}", "valid_subject_country_types = {\n\t\trecognized\n\t\tcolonial\n\t\tcompany\n\t}"),
        ("valid_subject_ranks = {\n\t\tminor_power", "valid_subject_ranks = {\n\t\tmajor_power\n\t\tminor_power"),
    ])
    txt = patch_block(txt, "subject_type_crown_land", [
        ("use_overlord_ruler = no", "use_overlord_ruler = yes"),
        ("valid_subject_ranks = {\n\t\tminor_power", "valid_subject_ranks = {\n\t\tmajor_power\n\t\tminor_power"),
    ])
    write_utf8_bom(os.path.join(MOD_DIR, "common", "subject_types", "00_subject_types.txt"), txt)
    print("Wrote patched subject_types")


def write_country_definitions():
    existing = load_existing_tags()
    lines = ["# 《瓜分世界》 1938 country definitions\n"]
    for tag, d in sorted(catalog.COUNTRIES.items()):
        r, g, b = d["color"]
        prefix = "REPLACE:" if tag in existing else ""
        culs = " ".join(d["cultures"])
        lines.append(f"{prefix}{tag} = {{")
        lines.append(f"\tcolor = {{ {r} {g} {b} }}")
        lines.append(f"\tcountry_type = {d['ctype']}")
        lines.append(f"\ttier = {d['tier']}")
        lines.append(f"\tcultures = {{ {culs} }}")
        lines.append(f"\treligion = {d['religion']}")
        lines.append(f"\tcapital = {d['capital']}")
        lines.append("}\n")
    write_utf8_bom(os.path.join(MOD_DIR, "common", "country_definitions", "zz_guafen_countries.txt"), "\n".join(lines))
    new_cnt = sum(1 for t in catalog.COUNTRIES if t not in existing)
    rep_cnt = sum(1 for t in catalog.COUNTRIES if t in existing)
    print(f"Wrote country_definitions ({new_cnt} new, {rep_cnt} REPLACE)")


# ---------------------------------------------------------------- our own emblem textures (gf_*.png)
def _palette():
    """The game's named colours (hsv), plus a few that only the painted badges use."""
    hsv = {"black": (0, 0, 5), "white": (20, 0, 90), "blue": (230, 80, 30), "green": (154, 90, 35), "red": (1, 95, 55),
           "orange": (23, 100, 70), "yellow": (44, 83, 85), "yellow_light": (44, 75, 95), "yellow_dark": (40, 85, 75),
           "brown": (26, 70, 25), "brown_light": (26, 65, 50), "grey": (0, 0, 45), "saffron": (34, 95, 80),
           "blue_light": (200, 50, 60), "medium_blue": (215, 70, 55), "teal": (177, 97, 41), "red_dark": (1, 95, 35),
           "green_dark": (154, 90, 25), "green_light": (154, 90, 50)}
    out = {k: tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(h / 360, s / 100, v / 100))
           for k, (h, s, v) in hsv.items()}
    out.update(sky=(164, 200, 228), sea=(38, 98, 150), sand=(214, 184, 128), gold=(222, 172, 40), ink=(40, 30, 25),
               hill=(52, 110, 66), hill_far=(104, 140, 112), rock=(96, 70, 52), foam=(232, 238, 240), cream=(236, 226, 196),
               skin=(228, 184, 150), leaf=(40, 128, 56), wood=(112, 74, 40), crane_grey=(126, 132, 142), tawny=(166, 118, 70))
    return out


class Painter:
    """Draws one emblem texture. Units: origin = centre of the texture, 1 = half its height, y downwards, so a
    768x512 texture spans x -1.5..1.5, y -1..1 and a round badge has radius 1. Drawn at twice the size."""
    W, H, SS = 768, 512, 2

    def __init__(self):
        from PIL import Image
        self.Image = Image
        self.pal = _palette()
        self.layers = [Image.new("RGBA", (self.W * self.SS, self.H * self.SS), (0, 0, 0, 0))]
        self.k = self.H * self.SS / 2

    # -------------------------------------------- basics
    def rgb(self, c):
        return tuple(self.pal[c]) if isinstance(c, str) else tuple(c)

    def xy(self, p):
        return (self.W * self.SS / 2 + p[0] * self.k, self.H * self.SS / 2 + p[1] * self.k)

    def _blank(self):
        return self.Image.new("RGBA", self.layers[0].size, (0, 0, 0, 0))

    def _put(self, layer):
        self.layers[-1].alpha_composite(layer)

    def _fill(self, mask, color):
        layer = self.Image.new("RGBA", mask.size, self.rgb(color) + (255,))
        layer.putalpha(mask)
        self._put(layer)

    def mask(self, *polys):
        from PIL import ImageDraw
        m = self.Image.new("L", self.layers[0].size, 0)
        d = ImageDraw.Draw(m)
        for pts in polys:
            d.polygon([self.xy(p) for p in pts], fill=255)
        return m

    @contextlib.contextmanager
    def clip(self, pts):
        """Everything drawn inside the block is cut to the polygon `pts`."""
        from PIL import ImageChops
        m = self.mask(pts)
        self.layers.append(self._blank())
        yield
        top = self.layers.pop()
        top.putalpha(ImageChops.multiply(top.getchannel("A"), m))
        self._put(top)

    def cut(self, pts):
        """Make the polygon `pts` transparent again."""
        from PIL import ImageChops
        top = self.layers[-1]
        top.putalpha(ImageChops.subtract(top.getchannel("A"), self.mask(pts)))

    # -------------------------------------------- shapes
    @staticmethod
    def ellipse_pts(cx, cy, rx, ry, rot=0, n=180):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        out = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = rx * math.cos(t), ry * math.sin(t)
            out.append((cx + x * c - y * s, cy + x * s + y * c))
        return out

    @staticmethod
    def curve(segments, n=40):
        """[(x, y), ("L", x, y), ("Q", cx, cy, x, y), ("C", ax, ay, bx, by, x, y)] -> points."""
        pts = [segments[0]]
        for seg in segments[1:]:
            kind, v = seg[0], seg[1:]
            p0 = pts[-1]
            ctrl = [p0] + [(v[i], v[i + 1]) for i in range(0, len(v), 2)]
            steps = 1 if kind == "L" else n
            for i in range(1, steps + 1):
                t = i / steps
                q = ctrl
                while len(q) > 1:
                    q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(q, q[1:])]
                pts.append(q[0])
        return pts

    def poly(self, color, pts):
        self._fill(self.mask(pts), color)

    def path(self, color, segments):
        self.poly(color, self.curve(segments))

    def rect(self, color, x0, y0, x1, y1):
        self.poly(color, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def ellipse(self, color, cx, cy, rx, ry, rot=0):
        self.poly(color, self.ellipse_pts(cx, cy, rx, ry, rot))

    def circle(self, color, cx, cy, r):
        self.ellipse(color, cx, cy, r, r)

    def ring(self, color, cx, cy, r_out, r_in):
        from PIL import ImageChops
        self._fill(ImageChops.subtract(self.mask(self.ellipse_pts(cx, cy, r_out, r_out)),
                                       self.mask(self.ellipse_pts(cx, cy, r_in, r_in))), color)

    def stroke(self, color, pts, w0, w1=None):
        """A line through `pts` with round ends whose width goes from w0 to w1."""
        from PIL import ImageDraw
        w1 = w0 if w1 is None else w1
        m = self.Image.new("L", self.layers[0].size, 0)
        d = ImageDraw.Draw(m)
        length = [0.0]
        for a, b in zip(pts, pts[1:]):
            length.append(length[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        total = length[-1] or 1.0
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) * self.k / 2))
            for j in range(steps + 1):
                t = j / steps
                r = (w0 + (w1 - w0) * (length[i] + t * (length[i + 1] - length[i])) / total) * self.k / 2
                x, y = self.xy((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        self._fill(m, color)

    def text(self, color, s, at, h):
        from PIL import ImageDraw, ImageFont
        fonts = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", n)
                 for n in ("STZHONGS.TTF", "msyhbd.ttc", "simkai.ttf")]
        font = ImageFont.truetype(next(f for f in fonts if os.path.exists(f)), int(h * self.k))
        m = self.Image.new("L", self.layers[0].size, 0)
        d = ImageDraw.Draw(m)
        l, t, r, b = d.textbbox((0, 0), s, font=font)
        x, y = self.xy(at)
        d.text((x - (l + r) / 2, y - (t + b) / 2), s, font=font, fill=255)
        self._fill(m, color)

    # -------------------------------------------- artwork of the game
    def _load(self, kind, name):
        for base in (ZTR_DIR, V3_DIR):
            p = os.path.join(base, "gfx", "coat_of_arms", kind, name)
            if os.path.exists(p):
                return self.Image.open(p).convert("RGBA")
        raise FileNotFoundError(f"{kind}/{name} is neither in the game nor in Tech & Res")

    def _colored(self, tex, c1, c2, c3):
        """The colored-emblem shader: color1, then color2 by green, color3 by red, overlaid with blue."""
        import numpy as np
        a = np.asarray(tex, dtype=np.float32) / 255.0
        r, g, b, al = a[..., 0:1], a[..., 1:2], a[..., 2:3], a[..., 3:4]
        c1, c2, c3 = (np.array(self.rgb(c), np.float32) / 255.0 for c in (c1, c2, c3))
        col = c1 + (c2 - c1) * g
        col = col + (c3 - col) * r
        col = np.where(b < 0.5, 2 * b * col, 1 - 2 * (1 - b) * (1 - col))
        out = np.concatenate([col, al], axis=2)
        return self.Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype("uint8"), "RGBA")

    def _paste(self, im, at, h=None, w=None, flip=False, rot=0, outline=None):
        from PIL import ImageFilter
        box = im.getchannel("A").getbbox()
        im = im.crop(box)
        if h is not None:
            size = (im.width * h * self.k / im.height, h * self.k)
        else:
            size = (w * self.k, im.height * w * self.k / im.width)
        im = im.resize((max(1, round(size[0])), max(1, round(size[1]))), self.Image.LANCZOS)
        if flip:
            im = im.transpose(self.Image.FLIP_LEFT_RIGHT)
        if rot:
            im = im.rotate(-rot, expand=True, resample=self.Image.BICUBIC)
        layer = self._blank()
        x, y = self.xy(at)
        layer.paste(im, (round(x - im.width / 2), round(y - im.height / 2)))
        if outline:
            color, width = outline
            grown = layer.getchannel("A").filter(ImageFilter.MaxFilter(2 * max(1, round(width * self.k)) + 1))
            self._fill(grown, color)
        self._put(layer)

    def emblem(self, name, c1, c2=None, c3=None, at=(0, 0), h=None, w=None, flip=False, rot=0, outline=None, hide=None):
        """A colored emblem ce_<name> (game) or ce_cmp_<name> (Tech & Res), trimmed and scaled to height h
        (or width w). hide(rgba array) may blank parts of the source first."""
        tex = None
        for fn, kind in ((f"ce_{name}.dds", "colored_emblems"), (f"ce_cmp_{name}.png", "colored_emblems")):
            try:
                tex = self._load(kind, fn)
                break
            except FileNotFoundError:
                pass
        assert tex is not None, f"no colored emblem {name}"
        if hide:
            import numpy as np
            a = np.array(tex)
            hide(a)
            tex = self.Image.fromarray(a, "RGBA")
        self._paste(self._colored(tex, c1, c2 or c1, c3 or c1), at, h, w, flip, rot, outline)

    def artwork(self, fn, at=(0, 0), h=None, w=None, crop=None, hide=None, flip=False, outline=None):
        """A full-colour textured emblem; crop = (x0, y0, x1, y1) in pixels of the 768x512 source."""
        tex = self._load("textured_emblems", fn)
        if hide:
            import numpy as np
            a = np.array(tex)
            hide(a)
            tex = self.Image.fromarray(a, "RGBA")
        if crop:
            tex = tex.crop(crop)
        self._paste(tex, at, h, w, flip, 0, outline)

    # -------------------------------------------- output
    def save(self, path):
        import numpy as np
        from PIL import ImageFilter
        assert len(self.layers) == 1
        im = self.layers[0].convert("RGBa").resize((self.W, self.H), self.Image.LANCZOS)
        # give the fully transparent pixels the colour of their neighbours, so that filtering leaves no dark fringe
        soft = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32)
        out = np.array(im.convert("RGBA"))
        empty = (out[..., 3] == 0) & (soft[..., 3] > 0)
        out[..., :3][empty] = np.clip(soft[..., :3][empty] * 255.0 / soft[..., 3:4][empty], 0, 255).astype("uint8")
        self.Image.fromarray(out, "RGBA").save(path)


def write_art(names):
    """Paint the textures gf_<name>.png that the designs in data/loc_flags.py ask for."""
    F = genlib.load_data("loc_flags")
    out_dir = ensure_dir(os.path.join(MOD_DIR, "gfx", "coat_of_arms", "textured_emblems"))
    for name in sorted(names):
        p = Painter()
        F.ART[name](p)
        p.save(os.path.join(out_dir, f"gf_{name}.png"))


def write_coa_and_flags():
    """One coat of arms and one flag definition per polity. Every tag gets REPLACE_OR_CREATE, so that no vanilla
    flag list (republics, revolutions, independence flags) survives for a tag that the base game also has."""
    F = genlib.load_data("loc_flags")
    missing = sorted(set(catalog.COUNTRIES) - set(F.FLAGS))
    extra = sorted(set(F.FLAGS) - set(catalog.COUNTRIES))
    assert not missing and not extra, f"loc_flags.FLAGS out of step with catalog: missing {missing}, extra {extra}"

    base_coa = set(genlib.load_db(os.path.join("coat_of_arms", "coat_of_arms")))
    coa_lines = ["# 《瓜分世界》 coats of arms\n"]
    flag_lines = ["# 《瓜分世界》 flag definitions: one flag per polity\n"]
    art, textures, own = set(), set(), 0
    for tag, d in sorted(catalog.COUNTRIES.items()):
        coa, canton = F.resolve(tag)
        if coa == f"gf_{tag}":
            body = F.DESIGNS[tag]
            coa_lines.append(f"{coa} = {{\n{body}\n}}\n")
            textures.update(re.findall(r'texture = "([^"]+)"', body))
            art.update(re.findall(r'texture = "gf_(\w+)\.png"', body))
            own += 1
        else:
            assert coa in base_coa, f"{tag}: coat of arms {coa} exists neither in the game nor in Tech & Res"
        assert not canton or d["overlord"], f"{tag}: overlord canton without an overlord"
        lines = [f"REPLACE_OR_CREATE:{tag} = {{", "\tflag_definition = {", f"\t\tcoa = {coa}", f"\t\tsubject_canton = {coa}"]
        if canton:
            lines += ["\t\tallow_overlord_canton = yes", "\t\toverlord_canton_scale = { 0.5 0.5 }"]
        # 500: above the colonial flags the base game hands out through its always-included DEFAULT list (100),
        # below revolutions, which may still change a flag (1000 and more)
        lines += ["\t\tpriority = 500", "\t}", "}\n"]
        flag_lines.append("\n".join(lines))

    unused = sorted(set(F.DESIGNS) - {t for t in catalog.COUNTRIES if F.resolve(t)[0] == f"gf_{t}"})
    assert not unused, f"designs nobody flies: {unused}"
    for tex in sorted(textures):
        if tex.startswith("gf_"):
            continue
        kind = "textured_emblems" if tex.startswith("te_") else "colored_emblems"
        assert any(os.path.exists(os.path.join(b, "gfx", "coat_of_arms", kind, tex)) for b in (V3_DIR, ZTR_DIR)), f"texture {tex} not found"

    assert art == set(F.ART), f"artwork nobody uses or nobody paints: {sorted(art ^ set(F.ART))}"
    write_art(art)
    write_utf8_bom(os.path.join(MOD_DIR, "common", "coat_of_arms", "coat_of_arms", "zz_guafen_coa.txt"), "\n".join(coa_lines))
    write_utf8_bom(os.path.join(MOD_DIR, "common", "flag_definitions", "zz_guafen_flags.txt"), "\n".join(flag_lines))
    print(f"Wrote flags for {len(catalog.COUNTRIES)} polities ({own} own designs, {len(art)} painted emblems)")


def write_dynamic_names():
    """Vanilla renames many of these tags at start (加拿大联邦, 东印度, 墨西哥帝国 ...): replace each such list
    by the single name of this world."""
    dyn = genlib.load_db("dynamic_country_names")
    lines = ["# 《瓜分世界》: no vanilla renaming of the polities of this world\n"]
    tags = [t for t in sorted(catalog.COUNTRIES) if t in dyn]
    for tag in tags:
        lines.append(f"""REPLACE_OR_CREATE:{tag} = {{
\tdynamic_country_name = {{
\t\tname = {tag}
\t\tadjective = {tag}_ADJ
\t\tpriority = 0
\t\ttrigger = {{ always = yes }}
\t}}
}}
""")
    write_utf8_bom(os.path.join(MOD_DIR, "common", "dynamic_country_names", "zz_guafen_dynamic_names.txt"), "\n".join(lines))
    print(f"Neutralised vanilla dynamic names of {len(tags)} tags")


def base_loc_keys(lang):
    """Every STATE_* / HUB_NAME_* key of the game, Tech & Res and the translation mod."""
    keys = set()
    for base in (V3_DIR, ZTR_DIR, cfg.HANHUA_DIR):
        for fp in glob.glob(os.path.join(base, "localization", "**", f"*_l_{lang}.yml"), recursive=True):
            keys.update(re.findall(r"^\s*((?:HUB_NAME_)?STATE_[A-Za-z0-9_]+):", genlib.read_text(fp), re.M))
    return keys


def place_entries(lang):
    P = genlib.load_data("loc_places")
    i = 0 if lang == "simp_chinese" else 1
    known = base_loc_keys("english") | base_loc_keys("simp_chinese")
    regions = genlib.parse("\n".join(genlib.read_text(fp) for fp in glob.glob(os.path.join(V3_DIR, "map_data", "state_regions", "*.txt"))))
    regions = {k: v for k, _, v in regions if k}
    out = {}
    for state, hub, zh, en, variants in P.HUBS:
        key = f"HUB_NAME_{state}_{hub}"
        assert genlib.get(regions.get(state, []), hub), f"{state} has no {hub} hub"
        found = [k for k in known if k == key or k.startswith(key + "_")]
        if variants is None:
            keys = sorted(set(found) | {key})
        else:
            keys = [f"{key}_{v}" for v in variants]
        for k in keys:
            out[k] = (zh, en)[i]
    for state, zh, en in P.STATES:
        for k in sorted({k for k in known if k == state or (k.startswith(state + "_") and k[len(state) + 1:].islower())} | {state}):
            out[k] = (zh, en)[i]
    return out


def write_localization():
    N = genlib.load_data("loc_names")
    missing = sorted(set(catalog.COUNTRIES) - set(N.TEXT))
    extra = sorted(set(N.TEXT) - set(catalog.COUNTRIES))
    assert not missing and not extra, f"loc_names.TEXT out of step with catalog: missing {missing}, extra {extra}"

    # Power bloc names & treaty names come from data/diplomacy.py
    diplomacy = genlib.load_data("diplomacy")
    extra_text = {"simp_chinese": diplomacy.LOC_ZH, "english": diplomacy.LOC_EN}
    for lang, i in (("simp_chinese", 0), ("english", 1)):
        table = {}
        for tag, d in sorted(catalog.COUNTRIES.items()):
            name = N.DISPLAY_NAMES[tag][i] if tag in N.DISPLAY_NAMES else d["zh" if i == 0 else "en"]
            adj_zh, adj_en, desc_zh, desc_en = N.TEXT[tag]
            table[tag] = name
            table[f"{tag}_ADJ"] = (adj_zh, adj_en)[i]
            table[f"{tag}_DEF"] = N.DEF_NAMES[tag][i] if tag in N.DEF_NAMES else name
            table[f"{tag}_FLAVOR_TEXT"] = (desc_zh, desc_en)[i]
        table.update(place_entries(lang))
        table.update(extra_text[lang])
        lines = [f"l_{lang}:"]
        for k, v in table.items():
            assert '"' not in v, f"straight quote in {k}"
            lines.append(f' {k}: "{v}"')
        old_p = os.path.join(MOD_DIR, "localization", lang, f"guafen_l_{lang}.yml")
        if os.path.exists(old_p):
            os.remove(old_p)
        # localization/<lang>/replace/ so that vanilla keys (tag names, hub names) are overridden without duplicate-key errors
        write_utf8_bom(os.path.join(MOD_DIR, "localization", lang, "replace", f"guafen_l_{lang}.yml"), "\n".join(lines) + "\n")
    print(f"Wrote replace localization ({len(catalog.COUNTRIES)} countries, {len(table)} keys)")


def main():
    write_metadata()
    write_defines()
    write_game_rules()
    write_subject_types()
    write_country_definitions()
    write_coa_and_flags()
    write_dynamic_names()
    write_localization()


if __name__ == "__main__":
    main()
