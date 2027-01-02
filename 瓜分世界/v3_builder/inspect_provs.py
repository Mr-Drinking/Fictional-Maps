"""Inspect Victoria 3 provinces.png and state_regions for split/enclave planning."""
import os
import re
import glob
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import guafen_config as cfg

Image.MAX_IMAGE_PIXELS = None

V3_MAP = cfg.V3_MAP
V3_HIST_STATES = os.path.join(cfg.V3_DIR, "common", "history", "states", "00_states.txt")
OUT_DIR = os.path.join(cfg.WORK_DIR, "map_inspect")


def load_state_regions():
    states = {}
    for fp in sorted(glob.glob(os.path.join(V3_MAP, "state_regions", "*.txt"))):
        bn = os.path.basename(fp)
        if bn == "99_seas.txt":
            continue
        txt = open(fp, encoding="utf-8-sig").read()
        for m in re.finditer(r"^(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\}", txt, re.M | re.S):
            st, body = m.group(1), m.group(2)
            pm = re.search(r"provinces\s*=\s*\{([^}]*)\}", body)
            provs = [p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", pm.group(1))] if pm else []
            hubs = {}
            for k in ("city", "port", "farm", "mine", "wood"):
                hm = re.search(rf'\b{k}\s*=\s*"?(x[0-9A-Fa-f]{{6}})"?', body)
                if hm:
                    hubs[k] = hm.group(1).upper()
            nm = re.search(r"naval_exit_id\s*=\s*(\d+)", body)
            states[st] = {
                "file": bn,
                "provinces": provs,
                "hubs": hubs,
                "naval_exit_id": int(nm.group(1)) if nm else None,
            }
    return states


def load_default_map():
    txt = open(os.path.join(V3_MAP, "default.map"), encoding="utf-8-sig").read()
    seas = set(p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", re.search(r"sea_starts\s*=\s*\{([^}]*)\}", txt, re.S).group(1)))
    lakes = set(p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", re.search(r"lakes\s*=\s*\{([^}]*)\}", txt, re.S).group(1)))
    return seas, lakes


def load_vanilla_owners():
    txt = open(V3_HIST_STATES, encoding="utf-8-sig").read()
    owners = {}  # state -> list of (country, set(provs), state_type)
    for m in re.finditer(r"s:(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\t\}", txt, re.M | re.S):
        st, body = m.group(1), m.group(2)
        entries = []
        for cm in re.finditer(r"create_state\s*=\s*\{(.*?)\}", body, re.S):
            cb = cm.group(1)
            c = re.search(r"country\s*=\s*c:([A-Z0-9_]+)", cb)
            ps = [p.upper() for p in re.findall(r"x[0-9A-Fa-f]{6}", cb)]
            styp = re.search(r"state_type\s*=\s*(\w+)", cb)
            if c:
                entries.append((c.group(1), ps, styp.group(1) if styp else "incorporated"))
        owners[st] = entries
    return owners


def render_region_crop(img, code, states, owners, name, target_states, pad=20, scale=4):
    prov_to_info = {}
    all_vals = []
    for st in target_states:
        if st not in states:
            continue
        info = states[st]
        owner_map = {}
        for c, ps, styp in owners.get(st, []):
            for p in ps:
                owner_map[p] = c
        for p in info["provinces"]:
            val = int(p[1:], 16)
            all_vals.append(val)
            prov_to_info[val] = (st, p, owner_map.get(p, "???"), [k for k, v in info["hubs"].items() if v == p])
    if not all_vals:
        return
    mask = np.isin(code, all_vals)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return
    y0 = max(0, ys.min() - pad)
    y1 = min(code.shape[0], ys.max() + pad + 1)
    x0 = max(0, xs.min() - pad)
    x1 = min(code.shape[1], xs.max() + pad + 1)

    sub_img = img[y0:y1, x0:x1].copy()
    sub_code = code[y0:y1, x0:x1]
    sub_mask = mask[y0:y1, x0:x1]
    # Dim non-target land/sea slightly
    out = (sub_img.astype(np.float32) * np.where(sub_mask[:,:,None], 0.9, 0.35)).astype(np.uint8)
    # Draw crisp province borders
    edge = np.zeros(sub_code.shape, dtype=bool)
    edge[:-1, :] |= sub_code[:-1, :] != sub_code[1:, :]
    edge[:, :-1] |= sub_code[:, :-1] != sub_code[:, 1:]
    out[edge] = [20, 20, 20]

    pil = Image.fromarray(out).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    draw = ImageDraw.Draw(pil)
    lines = [f"=== {name} (bbox x={x0}..{x1}, y={y0}..{y1}, scale={scale}) ==="]
    for val, (st, phex, own, hubs) in sorted(prov_to_info.items(), key=lambda kv: (kv[1][0], kv[1][1])):
        pys, pxs = np.where(sub_code == val)
        if len(pxs) == 0:
            lines.append(f"  {st} {phex} ({own}) EMPTY!")
            continue
        cx, cy = int(pxs.mean() * scale), int(pys.mean() * scale)
        tag = phex[1:]
        if hubs:
            tag += "[" + ",".join(h[0] for h in hubs) + "]"
        draw.text((cx - 18, cy - 5), tag, fill=(255, 255, 0))
        lines.append(f"  {st:26s} {phex} own={own:3s} px={len(pxs):5d} center=({x0+pxs.mean():6.1f},{y0+pys.mean():6.1f}) hubs={hubs}")

    pil.save(os.path.join(OUT_DIR, f"{name}.png"))
    with open(os.path.join(OUT_DIR, f"{name}.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Saved {name}: {len(prov_to_info)} provs, size={pil.size}")


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    states = load_state_regions()
    owners = load_vanilla_owners()
    img = np.array(Image.open(os.path.join(V3_MAP, "provinces.png")))
    code = (img[:, :, 0].astype(np.uint32) << 16) | (img[:, :, 1].astype(np.uint32) << 8) | img[:, :, 2].astype(np.uint32)

    crops = {
        "weihai_shandong": (["STATE_SHANDONG"], 12, 5),
        "jingjin_beijing_zhili": (["STATE_BEIJING", "STATE_ZHILI"], 8, 4),
        "shanghai_ningbo_sanmen": (["STATE_SUZHOU", "STATE_ZHEJIANG", "STATE_NANJING"], 8, 5),
        "guangdong_hk_macao": (["STATE_GUANGDONG", "STATE_SHAOZHOU"], 10, 5),
        "panama": (["STATE_PANAMA"], 15, 6),
        "suez_sinai": (["STATE_SINAI"], 15, 6),
        "bangkok_siam": (["STATE_BANGKOK"], 10, 5),
        "ulster_ireland": (["STATE_ULSTER"], 15, 6),
        "west_indies": (["STATE_WEST_INDIES", "STATE_PUERTO_RICO", "STATE_HAITI", "STATE_SANTO_DOMINGO"], 15, 4),
        "sunda_timor": (["STATE_SUNDA_ISLANDS"], 15, 5),
        "iot_reunion_mauritius": (["STATE_INDIAN_OCEAN_TERRITORY"], 20, 6),
        "pacific_micro": (["STATE_WEST_MICRONESIA", "STATE_EAST_MICRONESIA", "STATE_NAURU", "STATE_FIJI", "STATE_TONGA"], 15, 4),
        "west_karelia": (["STATE_WEST_KARELIA"], 10, 4),
        "bessarabia": (["STATE_BESSARABIA"], 10, 5),
        "east_aegean_dodecanese": (["STATE_EAST_AEGEAN_ISLANDS", "STATE_IONIAN_ISLANDS"], 15, 5),
        "galicia_extremadura": (["STATE_GALICIA", "STATE_ALENTEJO", "STATE_BEIRA", "STATE_EXTREMADURA"], 10, 3),
        "north_angola_cabinda": (["STATE_NORTH_ANGOLA", "STATE_BAS_CONGO"], 10, 3),
        "chiapas": (["STATE_CHIAPAS"], 15, 5),
        "baluchistan_gwadar": (["STATE_BALUCHISTAN", "STATE_NORTHERN_BALUCHISTAN"], 10, 3),
        "persia_south_west": (["STATE_KHUZESTAN", "STATE_LURISTAN", "STATE_PERSIAN_KURDISTAN", "STATE_FARS", "STATE_ISFAHAN"], 8, 3),
        "gambia_senegal_casamance": (["STATE_SENEGAL", "STATE_GUINEA"], 10, 3),
        "home_counties_lancashire": (["STATE_HOME_COUNTIES", "STATE_LANCASHIRE", "STATE_HIGHLANDS", "STATE_LOWLANDS"], 10, 4),
    }
    for name, (sts, pad, scale) in crops.items():
        render_region_crop(img, code, states, owners, name, sts, pad, scale)
