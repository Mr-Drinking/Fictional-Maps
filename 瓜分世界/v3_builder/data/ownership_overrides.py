"""Explicit province -> owner table, checked against the original map (瓜分世界.svg).

state_assignments.build_ownership() applies PROVINCES LAST, after WHOLE, the split heuristics and
exact_splits.json, so none of them can silently override an entry here. The build fails if a listed
province exists in no state region, is listed twice, or names a tag that catalog.py does not have.
Pixel-level borders inside a province are a separate matter: data/map_pixels.json (map_patcher / border_slicer).

River frontiers (map_fixes.RIVERS) decide which bank a province belongs to: a province that V3 draws wholly
across a river frontier is NOT listed here, whatever the registration of the original says (south of the Amu is
Afghan, east of the Uruguay Brazilian, west of the Orinoco New Granadan, south of the Yellow River Honanese).

Keys are province colours as in state_regions; the xFA1xxx colours are provinces carved by map_patcher.
"""

_TABLE = {
    # ------------------------------------------------------------------ Europe, Mediterranean
    "europe": {
        # Russo-Scandinavian frontier: Kymi river line and the northern stretch (original: Russian)
        "RUS": "x3EFDA0 x1E964A x934610 x4A6463 x76BD66 x917130 xC15DED xBCEB2E xA40B1E",
        "MOL": "x00A7F4 xFFCCDA x067DF0",                 # southern Bukovina belongs to Moldavia
        "GAL": "x57A53D xD0A0E0",                         # north of Cracow is Austrian Galicia
        "TUR": "x01D0E0 xACFFA7 x1E1DEF",                 # Arta, Pelion; north Budjak
        "BEL": "x486F6A",                                 # Eupen-Malmedy follows the original map
        "POR": "xFA1003",                                 # Olivenza
    },
    # ------------------------------------------------------------------ Africa and its islands
    "africa": {
        "GAM": "xB07040 x7B561C",                         # the Gambia river itself
        "PGU": "xD633FE xF8E5E2",                         # Casamance
        "SIL": "x3070C0 x7EFED6",
        "MOZ": "x1CC6C2 x7C3CE7 xB88D2A xB013D9 x49E71A", # east shore of Lake Nyasa
        "NYS": "xEFAC92",
        "ITS": "x0C544E x42DA4F x560238 xD0FF66 x6E8CCA x0E0BF3 x3286BD",
        "SSH": "x88C527 xF414B2 x53C5EF x8ACEDE x9E582E", # Cape Juby strip up to 28.6N
        "ADE": "x37058F",                                 # Socotra
        "EGY": "xC01060",                                 # west bank of the Suez canal
        "LBY": "x5AA1D2 x831768 x15D608 x286D12 xED9379 xF11999",  # Ghat - Tummo
        "MOR": "xCD571A xAF2A9E x7671DB",
        "CAB": "x0CD600",
        "MAD": "x606CE0",                                 # Comoros are administered from Madagascar
        "ERI": "x007E00 x7011A0",
        "FWA": "x2935A4",
    },
    # ------------------------------------------------------------------ West Asia, Central and South Asia
    "westasia_india": {
        "AFG": "xECCEE2 x4D7261 x43A01E x5A406F x81D144 xB10A2F x412B8E x0BD446 x4DC5DC x83B3F5 x349C39 "
               "x21F614 x4D421F x38045F xC0EF60 x8D8DC9 x60A1CC x2E12A4 x1D8E81 x40F0E0 x41F4EB x3FE8A6",
        "NEJ": "xE2A4DE xCD06B6 xE78A14 x7E1168 x60CD79 x034F87 xD128E6 x5A8CB9 xB2A43B xADF397 x24FBED "
               "x12C743 x9D05B5 xEEB4B7 xE4A66C xA81C83 x075453 x02F9FF xFE5027 xEF2E43 x84FA60 "
               "xA8EF8C x05AA56 xCF6C49 x16AA3B",
        "JBS": "xDD0665 x28DBD5 xE0B808 x8241B7 xA04148 x328E22",
        "ABU": "x0DC972",                                 # Musandam, as drawn on the original
        "TUR": "x780DBA x2281CB xA0251B",
        "RPE": "x95D808",
        "BKA": "x44F40B",
        "RUS": "x11B523 x330DE3 x3F45B6 x82F9A2 x78C076 xD386AD x5F0A6B xDAA8C5 xFF1B6D",
        "KHI": "x521ED8",
        "BIC": "x272245 x10B060",                         # x10B060 is not Karaikal (see xFA1012)
        "TIB": "x41E3BC x585488 x6C3887 x853015 x4A7852 xE3A5A5 xB637A4 xA1341A",
        "SHG": "xB5C560 x9101A7 x677428 x118595 x351164 x092323 xF813D9",
        "BUR": "xF979F9 x006A4F x673438",
        "PND": "xFA1010 xFA1011 xFA1012",                 # Yanam, Chandernagore, Karaikal
    },
    # ------------------------------------------------------------------ East and South-East Asia
    "eastasia": {
        "HNA": "x244859 x6EB824 xF4850E xDDB27C xFF1286 x135B0F x0359FB x12B2EF x9E70F2 x368CDE xB0B0E0 "
               "x505080 x432FE3 xD8799B",                 # southern Hunan (vanilla counts it into Guangxi)
        # Peking - Tientsin - Shanhaiguan corridor of the five powers; pixel work narrows it to the railway
        "GJJ": "x9BB46B xD09080 x0FEECE xE5DAD3 xB00D9D xF151F1 xCDCDEE x58AFAC x6A5736",
        "JNB": "xB6039C xD4E0E8 xA0662C x86FF7E xD0D0C0 x3B0DA8",
        "DMZ": "xF1EF03",
        "NBO": "x9C0372",                                 # Ningbo city
        "BUR": "x10AFE0 x20DFD0 x2C4B2F xCE49D1 x9E6CEE",
        "GUI": "x053F4B",
        "SCG": "xF38277",
        "RUS": "x123862",
        "GEA": "xF7D611 xF5F230 xFA1001",                 # xFA1001: Shandong coast next to Weihaiwei
        # carved with the parts swapped (see map_patcher): the small holding keeps the vanilla colour
        "GBR": "xBAA1D3",                                 # Weihaiwei
        "IEA": "xC7DEC3",                                 # Sanmen Bay
        "ZGS": "xFA1002",
    },
    # ------------------------------------------------------------------ Americas, Pacific
    "americas": {
        "PEU": "x071415 x3C5C5E x6D9C0C xB37B33 xB8908A xBCA8C3 xC48C3C xC734B8 xCC826C xDAEE9F xE9C0F3 "
               "xF36B5E xF5B8CC xBC2EA9 xDE43F7",
        "CLM": "x2521E8 x2A7F60 x6675F2 x8170A2 x9110AC xAD65A3 x8A1A0D xE709F8 x87A7C2 xC53B26 x910E14",
        "VNZ": "x13EF21 x184708 x41EF25 x5F834B x761C4A x8893CF xA287D5 xE2A23C x109595 x446753 "
               "x6BE64A xBD9F17",
        "CAN": "x8A9C85 xF2A65E x5C1B94",
        "BGU": "xA8E4E8 xEA326C x489532",
        "ARG": "x94DFAD x304688 x9E95B8 xAE5924 x8D8F6C",
        "CHL": "x2000F0",
        "NEW": "x4AA93D xFA1006",                         # xFA1006: swapped carve, as above
        "MEX": "x52AD57 x10B0C0",
        "JAM": "x7A6FA3",
        "BRZ": "xD059AD",
        "GEI": "xFA1013",                                 # Gilbert Islands
        "SPM": "x1FA5AC",                                 # swapped carve, as above
    },
}


def _build():
    out = {}
    for region, table in _TABLE.items():
        for tag, provs in table.items():
            for p in provs.split():
                key = "X" + p[1:].upper()
                if key in out:
                    raise ValueError(f"province {p} is listed twice in ownership_overrides ({out[key]} and {tag})")
                out[key] = tag
    return out


PROVINCES = _build()
