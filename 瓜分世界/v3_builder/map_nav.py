"""Navigation data that has to follow the pixel work; run by border_slicer.py on the finished provinces.png.

common/travel_network/naval_network.txt
    A part of a state without the state's port hub reaches the sea through the "harbor" nodes of its own
    provinces. Vanilla has one for every passable coastal province; carved provinces (and Pitcairn, which is
    impassable ground in vanilla) have none, and the game then logs "no coastal state controlled by ... has a
    port travel position" and cannot move troops there by sea. Nodes are appended (indices of the vanilla
    nodes stay; remote islands get a chain of sea nodes, so no lane is longer than vanilla's), and vanilla
    harbours whose province the border work moved are put back on its shore.

gfx/map/map_object_data/generated_map_object_locators_port.txt
gfx/map/spline_network/spline_network.splnet
    STATE_SUZHOU's port stood at Nantong. The north bank is North China now and the port hub stays with
    Shanghai, so the port model, its travel node and the two roads into it move to Woosung. Only the float
    pairs of those nodes change in the spline network; its size and structure stay as shipped.
"""
import glob
import math
import os
import re
import struct

import numpy as np
from scipy import ndimage

import guafen_config as cfg

H = 3616
CROSS = ndimage.generate_binary_structure(2, 1)

# state -> where its port goes (pixel of provinces.png, on the shore of the port hub province) and the way
# of each road into it, by the hub number at the far end (0 city, 1 farm)
PORT_MOVES = {
    "STATE_SUZHOU": {
        "near": (6866, 1363),
        "roads": {1: [(6840, 1353), (6848, 1358), (6854, 1362), (6860, 1363)],
                  0: [(6858, 1368), (6860, 1364)]},
        "sea_lane": (6878, 1361),      # first point of the lane that leaves the port for the open sea
    },
}


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _defaults():
    dm = _read(os.path.join(cfg.V3_MAP, "default.map"))
    out = []
    for key in ("sea_starts", "lakes"):
        body = re.search(r"\b%s\s*=\s*\{([^}]*)\}" % key, dm).group(1)
        out.append([int(h, 16) for h in re.findall(r"x([0-9A-Fa-f]{6})", body)])
    return out


def _state_regions():
    """{state: dict(id, provs, port, impassable)}, the mod's files over vanilla's"""
    files = {}
    for base in (cfg.V3_DIR, cfg.MOD_DIR):
        for fp in glob.glob(os.path.join(base, "map_data", "state_regions", "*.txt")):
            files[os.path.basename(fp)] = fp
    out = {}
    for name, fp in sorted(files.items()):
        if name.startswith("99"):
            continue
        for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", _read(fp), re.M | re.S):
            body = m.group(2)

            def colours(key):
                got = re.search(rf"\b{key}\s*=\s*\{{([^}}]*)\}}", body)
                return [int(h, 16) for h in re.findall(r"x([0-9A-Fa-f]{6})", got.group(1))] if got else []
            port = re.search(r'\bport\s*=\s*"?x([0-9A-Fa-f]{6})', body)
            sid = re.search(r"\bid\s*=\s*(\d+)", body)
            out[m.group(1)] = dict(id=int(sid.group(1)), provs=colours("provinces"), impassable=colours("impassable"),
                                   port=int(port.group(1), 16) if port else None)
    return out


def _coastal(code, sea):
    """land colours that share a pixel edge with a sea pixel"""
    is_sea = np.isin(code, sea)
    near = ndimage.binary_dilation(is_sea, CROSS) & ~is_sea
    return set(np.unique(code[near]).tolist())


def _shore(code, sea, p, want):
    """(x, y) of a sea pixel edge to edge with province p, as near `want` as there is; None inland"""
    ys, xs = np.nonzero(code == p)
    if not len(ys):
        return None
    y0, y1, x0, x1 = max(0, ys.min() - 1), ys.max() + 2, max(0, xs.min() - 1), xs.max() + 2
    sub = code[y0:y1, x0:x1]
    edge = np.isin(sub, sea) & ndimage.binary_dilation(sub == p, CROSS)
    ey, ex = np.nonzero(edge)
    if not len(ey):
        return None
    k = int(np.lexsort((ex, ey, np.hypot(ex + x0 - want[0], ey + y0 - want[1])))[0])
    return int(ex[k]) + x0, int(ey[k]) + y0


def naval_network(code, vanilla, land, regions):
    path = os.path.join(cfg.V3_DIR, "common", "travel_network", "naval_network.txt")
    text = _read(path)
    head, tail = text.split("connections=", 1)
    nodes = [[int(m.group(1), 16), int(m.group(2)), int(m.group(3)), m.group(4)] for m in
             re.finditer(r"province=x([0-9A-Fa-f]{6})\s+x=(-?\d+)\s+y=(-?\d+)\s+type=(\w+)", head)]
    links = [(int(a), int(b)) for a, b in re.findall(r"from=(\d+)\s+to=(\d+)", tail)]
    if len(nodes) != head.count("province=") or len(links) != tail.count("from="):
        raise RuntimeError("map_nav: naval_network.txt has a layout this step does not understand")
    sea, _ = _defaults()
    impassable = {p for r in regions.values() for p in r["impassable"]}
    port_hubs = {r["port"] for r in regions.values() if r["port"]}
    van_impassable = set()
    for fp in glob.glob(os.path.join(cfg.V3_DIR, "map_data", "state_regions", "*.txt")):
        for body in re.findall(r"impassable\s*=\s*\{([^}]*)\}", _read(fp)):
            van_impassable |= {int(h, 16) for h in re.findall(r"x([0-9A-Fa-f]{6})", body)}
    coast, van_coast = _coastal(code, sea), _coastal(vanilla, sea)
    reshaped = set(np.unique(code[code != vanilla]).tolist()) | set(np.unique(vanilla[code != vanilla]).tolist())

    # vanilla harbours that the border work left off their province
    moved = []
    harbours = set()
    for n in nodes:
        p, x, y, kind = n
        if kind != "harbor":
            continue
        harbours.add(p)
        row = H - 1 - y
        if p not in reshaped or (code[row - 1:row + 2, x - 1:x + 2] == p).any() \
                or not (vanilla[row - 1:row + 2, x - 1:x + 2] == p).any():
            continue
        spot = _shore(code, sea, p, (x, row))
        if spot:
            n[1], n[2] = spot[0], H - 1 - spot[1]
            moved.append(p)
    seanodes = [(i, n[0], n[1], H - 1 - n[2]) for i, n in enumerate(nodes) if n[3] != "harbor"]
    sea_set = set(sea)
    added = []
    for p in sorted(land):
        if p in harbours or p in port_hubs or p in impassable or p not in coast:
            continue
        if p in van_coast and p not in van_impassable:
            continue                              # vanilla left it without a harbour on purpose
        ys, xs = np.nonzero(code == p)
        spot = _shore(code, sea, p, (xs.mean(), ys.mean()))
        water = int(code[spot[1], spot[0]])
        near = [s for s in seanodes if s[1] == water] or seanodes
        j, _, jx, jy = min(near, key=lambda s: (math.hypot(s[2] - spot[0], s[3] - spot[1]), s[0]))
        # remote islands: vanilla's lanes are at most ~60 px long, so lead the way out with further sea nodes
        legs = int(math.ceil(math.hypot(spot[0] - jx, spot[1] - jy) / 50.0))
        via = [(int(round(jx + (spot[0] - jx) * k / legs)), int(round(jy + (spot[1] - jy) * k / legs)))
               for k in range(1, legs)]
        if all(int(code[y, x]) in sea_set for x, y in via):
            for x, y in via:
                links.append((j, len(nodes)))
                j = len(nodes)
                nodes.append([int(code[y, x]), x, H - 1 - y, "sea"])
        links.append((j, len(nodes)))
        nodes.append([p, spot[0], H - 1 - spot[1], "harbor"])
        added.append(p)

    out = "nodes={ {\n" + "} {\n".join(f"province=x{p:06X} x={x} y={y} type={k}\t" for p, x, y, k in nodes)
    out += "} }\nconnections={ {\n" + "} {\n".join(f"from={a} to={b} \t" for a, b in links) + "} }\n"
    dst = os.path.join(cfg.MOD_DIR, "common", "travel_network", "naval_network.txt")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(out)
    print(f"naval_network.txt: {len(added)} harbours added {['x%06X' % p for p in added]}, {len(moved)} moved back ashore")


def move_ports(code, regions):
    sea, _ = _defaults()
    loc_path = os.path.join(cfg.V3_DIR, "gfx", "map", "map_object_data", "generated_map_object_locators_port.txt")
    loc = _read(loc_path)
    spl_path = os.path.join(cfg.V3_DIR, "gfx", "map", "spline_network", "spline_network.splnet")
    with open(spl_path, "rb") as f:
        spl = bytearray(f.read())

    def node_at(nid):
        """offset of the x float of a spline node, and its position (x, y from the bottom)"""
        key = struct.pack("<HHHI", 0x0B, 0x01, 0x14, nid) + struct.pack("<HHHH", 0x4C, 0x01, 0x03, 0x0D)
        i = spl.find(key)
        if i < 0 or spl.find(key, i + 1) >= 0:
            raise RuntimeError(f"map_nav: spline node {nid} not found exactly once")
        i += len(key)
        return i, (struct.unpack_from("<f", spl, i)[0], struct.unpack_from("<f", spl, i + 6)[0])

    def put(nid, x, row):
        i, _ = node_at(nid)
        struct.pack_into("<f", spl, i, x)
        struct.pack_into("<f", spl, i + 6, H - row)

    def segments():
        """node id lists of the spline segments"""
        marker = struct.pack("<HHHQ", 0x0B, 0x01, 0x029C, 0)[:6]
        i = 0
        while True:
            i = spl.find(marker, i)
            if i < 0:
                return
            j = i + len(marker) + 8
            if spl[j:j + 6] == struct.pack("<HHH", 0x05F7, 0x01, 0x03):
                k, ids = j + 6, []
                while struct.unpack_from("<H", spl, k)[0] == 0x14:
                    ids.append(struct.unpack_from("<I", spl, k + 2)[0])
                    k += 6
                yield ids
            i += 1

    for state, move in PORT_MOVES.items():
        r = regions[state]
        spot = _shore(code, sea, r["port"], move["near"])
        if spot is None:
            raise RuntimeError(f"map_nav: the port hub of {state} has no shore")
        sx, sy = spot
        # the locator stands on the land pixel at the shore and faces the water
        shore = [(sx + dx, sy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if code[sy + dy, sx + dx] == r["port"]]
        lx, ly = min(shore, key=lambda p: math.hypot(p[0] - move["near"][0], p[1] - move["near"][1]))
        wy, wx = np.nonzero(np.isin(code[ly - 4:ly + 5, lx - 4:lx + 5], sea))
        bearing = math.atan2(wx.mean() - 4, -(wy.mean() - 4))
        theta = math.pi - bearing
        pos = (lx + 0.5, ly + 0.5)
        loc, n = re.subn(
            rf"(\bid={r['id']}\s+position=\{{\s*)[\d.]+(\s+[\d.-]+\s+)[\d.]+(\s*\}}\s*rotation=\{{)[^}}]*\}}",
            lambda m: f"{m.group(1)}{pos[0]:.6f}{m.group(2)}{H - pos[1]:.6f}{m.group(3)} 0.000000 "
                      f"{math.sin(theta / 2):.6f} 0.000000 {math.cos(theta / 2):.6f} }}", loc)
        if n != 1:
            raise RuntimeError(f"map_nav: port locator of {state} (id {r['id']}) not found")
        port_node = r["id"] * 100 + 3
        old_x, old_y = node_at(port_node)[1]
        put(port_node, *pos)
        # the sea lanes start from a second node on the same spot
        lanes = 0
        for ids in list(segments()):
            for run in (ids, ids[::-1]):
                if run[0] == port_node:
                    continue
                x, y = node_at(run[0])[1]
                if abs(x - old_x) < 0.5 and abs(y - old_y) < 0.5:
                    put(run[0], *pos)
                    put(run[1], *move["sea_lane"])
                    lanes += 1
        if not lanes:
            raise RuntimeError(f"map_nav: no sea lane found at the old port of {state}")
        relaid = 0
        for ids in segments():
            if port_node not in (ids[0], ids[-1]):
                continue
            if ids[0] == port_node:
                ids = ids[::-1]
            far = ids[0] - r["id"] * 100
            if far not in move["roads"]:
                continue
            fx, fy = node_at(ids[0])[1]
            way = np.array([(fx, H - fy)] + move["roads"][far] + [pos], float)
            step = np.r_[0, np.cumsum(np.hypot(*np.diff(way, axis=0).T))]
            for k, nid in enumerate(ids[1:-1], 1):
                at = step[-1] * k / (len(ids) - 1)
                put(nid, float(np.interp(at, step, way[:, 0])), float(np.interp(at, step, way[:, 1])))
            relaid += 1
        if relaid != len(move["roads"]):
            raise RuntimeError(f"map_nav: {relaid} of {len(move['roads'])} roads into the port of {state} relaid")
        print(f"port of {state} moved to ({lx}, {ly}) on the shore of x{r['port']:06X}, {relaid} roads and {lanes} sea lanes relaid")

    for rel, data in ((("gfx", "map", "map_object_data", "generated_map_object_locators_port.txt"), ("﻿" + loc).encode("utf-8")),
                      (("gfx", "map", "spline_network", "spline_network.splnet"), bytes(spl))):
        dst = os.path.join(cfg.MOD_DIR, *rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(data)


def main(code, vanilla, land):
    """code, vanilla: the finished and the shipped provinces.png as uint32; land: owned colours"""
    regions = _state_regions()
    naval_network(code, vanilla, land, regions)
    move_ports(code, regions)
