"""Generate 1938 states, populations, and Tech & Res industrial buildings for 《瓜分世界》."""
import os
import re
import glob
import json
import sys
from collections import defaultdict

import guafen_config as cfg
import catalog
import state_assignments as sa

V3_DIR = cfg.V3_DIR
ZTR_DIR = cfg.ZTR_DIR
MOD_DIR = cfg.MOD_DIR
OWN_JSON = os.path.join(cfg.WORK_DIR, "ownership.json")


def write_utf8_bom(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(content)


def load_valid_cultures_religions():
    cultures = set()
    for base in (V3_DIR, ZTR_DIR):
        d = os.path.join(base, "common", "cultures")
        if os.path.exists(d):
            for fp in glob.glob(os.path.join(d, "*.txt")):
                cultures.update(re.findall(r"^([a-z0-9_]+)\s*=\s*\{", open(fp, encoding="utf-8-sig").read(), re.M))
    religions = set()
    for fp in glob.glob(os.path.join(V3_DIR, "common", "religions", "*.txt")):
        religions.update(re.findall(r"^([a-z0-9_]+)\s*=\s*\{", open(fp, encoding="utf-8-sig").read(), re.M))
    return cultures, religions


def load_state_resources(sr):
    """Parse capped_resources and discoverable resources & naval_exit_id per state_region."""
    res = {}
    for st, info in sr.items():
        body = info["raw"]
        capped = {}
        cm = re.search(r"capped_resources\s*=\s*\{([^}]*)\}", body, re.S)
        if cm:
            for b, v in re.findall(r"(building_[a-z0-9_]+)\s*=\s*(\d+)", cm.group(1)):
                capped[b] = int(v)
        for rm in re.finditer(r"resource\s*=\s*\{([^}]*)\}", body, re.S):
            rb = rm.group(1)
            tm = re.search(r'type\s*=\s*"?(building_[a-z0-9_]+)"?', rb)
            dm = re.search(r"(?:discovered_amount|undiscovered_amount)\s*=\s*(\d+)", rb)
            if tm:
                capped[tm.group(1)] = max(capped.get(tm.group(1), 0), int(dm.group(1)) if dm else 10)
        has_port = "port" in info["hubs"] and "naval_exit_id" in body
        arable = re.search(r"arable_land\s*=\s*(\d+)", body)
        arable_res = []
        am = re.search(r"arable_resources\s*=\s*\{([^}]*)\}", body)
        if am:
            arable_res = re.findall(r"building_[a-z0-9_]+", am.group(1))
        res[st] = {
            "capped": capped,
            "has_port": has_port,
            "arable_land": int(arable.group(1)) if arable else 20,
            "arable_resources": arable_res,
        }
    return res


def load_vanilla_pops():
    """Extract state -> list[(culture, religion_or_None, size)] from vanilla 1836 pops."""
    pops = defaultdict(list)
    pop_dir = os.path.join(V3_DIR, "common", "history", "pops")
    for fp in sorted(glob.glob(os.path.join(pop_dir, "*.txt"))):
        txt = open(fp, encoding="utf-8-sig").read()
        for sm in re.finditer(r"s:(STATE_[A-Z0-9_]+)\s*=\s*\{(.*?)^\t\}", txt, re.M | re.S):
            st = sm.group(1)
            for pm in re.finditer(r"create_pop\s*=\s*\{([^}]*)\}", sm.group(2), re.S):
                pb = pm.group(1)
                cm = re.search(r"culture\s*=\s*([a-z0-9_]+)", pb)
                rm = re.search(r"religion\s*=\s*([a-z0-9_]+)", pb)
                sz = re.search(r"size\s*=\s*(\d+)", pb)
                if cm and sz:
                    pops[st].append((cm.group(1), rm.group(1) if rm else None, int(sz.group(1))))
    # Merge duplicates (culture, religion) within each state
    merged = {}
    for st, lst in pops.items():
        d = defaultdict(int)
        for c, r, s in lst:
            d[(c, r)] += s
        merged[st] = sorted(d.items(), key=lambda kv: -kv[1])
    return merged


def write_states(own, sr):
    hl = sa.load_vanilla_homelands()
    # Extra historical claims reflecting the 8 divergences
    claims = {
        "STATE_VENETIA": ["ITA"],
        "STATE_SOUTH_TYROL": ["ITA"],
        "STATE_GALICIA": ["SPA"],
        "STATE_UPPER_ANDALUSIA": ["SPA"],
        "STATE_WESTERN_CUBA": ["SPA"],
        "STATE_CENTRAL_CUBA": ["SPA"],
        "STATE_EASTERN_CUBA": ["SPA"],
        "STATE_CRIMEA": ["RUS"],
        "STATE_BESSARABIA": ["RUS"],
        "STATE_UUSIMAA": ["RUS"],
        "STATE_KUOPIO": ["RUS"],
        "STATE_OSTROBOTHNIA": ["RUS"],
        "STATE_OULU": ["RUS"],
        "STATE_WEST_KARELIA": ["RUS", "SCA"],
        "STATE_SHANDONG": ["JNB"],
    }
    lines = ["STATES = {"]
    for st in sorted(own.keys()):
        lines.append(f"\ts:{st} = {{")
        for tag, styp, provs in own[st]:
            pstr = " ".join(p.lower() for p in provs)
            lines.append("\t\tcreate_state = {")
            lines.append(f"\t\t\tcountry = c:{tag}")
            if styp == "unincorporated":
                lines.append("\t\t\tstate_type = unincorporated")
            lines.append(f"\t\t\towned_provinces = {{ {pstr} }}")
            lines.append("\t\t}")
        for cu in hl.get(st, []):
            lines.append(f"\t\tadd_homeland = cu:{cu}")
        # Extra realistic homelands
        if st in ("STATE_OUTER_MANCHURIA", "STATE_NORTHERN_MANCHURIA"):
            if "russian" not in hl.get(st, []):
                lines.append("\t\tadd_homeland = cu:russian")
        if st == "STATE_SAKHALIN" and "japanese" not in hl.get(st, []):
            lines.append("\t\tadd_homeland = cu:japanese")
        for cl in claims.get(st, []):
            lines.append(f"\t\tadd_claim = c:{cl}")
        lines.append("\t}")
    lines.append("}\n")
    write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "states", "00_states.txt"), "\n".join(lines))
    print(f"Wrote 00_states.txt ({len(own)} states)")


def write_pops(own, sr):
    valid_c, valid_r = load_valid_cultures_religions()
    vpops = load_vanilla_pops()

    # Special absolute populations for tiny treaty ports / split micro-states (in people)
    micro_override = {
        ("STATE_SHANDONG", "GBR"): 215000,   # Weihaiwei
        ("STATE_ZHEJIANG", "IEA"): 320000,   # Sanmen Bay
        ("STATE_SINAI", "EGY"): 125000,      # Suez west bank
        ("STATE_ZHILI", "GJJ"): 1400000,     # Tientsin, part of the Jingjin condominium
        ("STATE_PANAMA", "USA"): 58000,      # Panama Canal Zone
        ("STATE_BEIJING", "GJJ"): 5800000,   # Jingjin 5-power corridor
        ("STATE_UPPER_ANDALUSIA", "GBR"): 22000, # Gibraltar
        ("STATE_EXTREMADURA", "POR"): 14000, # Olivenza
        ("STATE_NEWFOUNDLAND", "SPM"): 4500, # St. Pierre & Miquelon
        ("STATE_WEST_INDIES", "DWI"): 28000, # St. Thomas + St. Barts
        ("STATE_EAST_MICRONESIA", "USA"): 1200, # Midway
        ("STATE_SOUTH_MADAGASCAR", "FRA"): 135000, # Comoros
    }

    # 1. Calculate raw vanilla pop shares per (state, tag)
    raw_by_tag = defaultdict(list)  # tag -> list[(state, raw_size, prov_frac)]
    for st, entries in own.items():
        tot_provs = max(1, sum(len(ps) for _, _, ps in entries))
        st_tot = sum(s for _, s in vpops.get(st, []))
        if st_tot <= 0:
            st_tot = max(1000, tot_provs * 500)
        for tag, styp, ps in entries:
            frac = len(ps) / tot_provs
            raw = st_tot * frac
            if (st, tag) in micro_override:
                raw = micro_override[(st, tag)]
            raw_by_tag[tag].append((st, raw, frac))

    # 2. Compute per-country scaling factor to match realistic 1938 pop_1938 targets
    scale_by_state_tag = {}
    world_total = 0
    for tag, items in raw_by_tag.items():
        d = catalog.COUNTRIES[tag]
        target_m = d.get("pop_1938")
        fixed_sum = sum(raw for st, raw, _ in items if (st, tag) in micro_override)
        flex_sum = sum(raw for st, raw, _ in items if (st, tag) not in micro_override)
        if target_m is not None and flex_sum > 0:
            target = max(1000.0, target_m * 1_000_000 - fixed_sum)
            sf = max(0.05, min(20.0, target / flex_sum))
        else:
            sf = 1.65  # default 1836 -> 1938 global growth factor
        for st, raw, frac in items:
            if (st, tag) in micro_override:
                scale_by_state_tag[(st, tag)] = float(micro_override[(st, tag)])
                world_total += micro_override[(st, tag)]
            else:
                val = max(1000.0, raw * sf)
                scale_by_state_tag[(st, tag)] = val
                world_total += val

    # 3. Emit pops grouped by state
    # Small colonial administrator/settler minority cultured after overlord
    admin_cul = {
        "GBR": ("british", "protestant"), "FRA": ("french", "catholic"),
        "GER": ("north_german", "protestant"), "RUS": ("russian", "orthodox"),
        "JAP": ("japanese", "shinto"), "USA": ("yankee", "protestant"),
        "ITA": ("south_italian", "catholic"), "SPA": ("spanish", "catholic"),
        "POR": ("portuguese", "catholic"), "NET": ("dutch", "protestant"),
        "BEL": ("flemish", "catholic"), "SCA": ("danish", "protestant"),
        "TUR": ("turkish", "sunni"),
    }

    lines = ["POPS = {"]
    pop_blocks = 0
    for st in sorted(own.keys()):
        lines.append(f"\ts:{st} = {{")
        comp = vpops.get(st, [])
        comp_sum = sum(s for _, s in comp)
        for tag, styp, ps in own[st]:
            d = catalog.COUNTRIES[tag]
            target_sz = int(round(scale_by_state_tag[(st, tag)]))
            lines.append(f"\t\tregion_state:{tag} = {{")
            emitted = 0
            if comp and comp_sum > 0:
                # Keep top 6 cultural/religious slices >= 0.4% so pop count stays fast & crisp!
                slices = []
                rem = target_sz
                for (c, r), sz in comp[:6]:
                    if c not in valid_c:
                        continue
                    if r is not None and r not in valid_r:
                        r = None
                    amt = int(round(target_sz * (sz / comp_sum)))
                    if amt >= 200:
                        slices.append((c, r, amt))
                        rem -= amt
                if slices:
                    slices[0] = (slices[0][0], slices[0][1], max(200, slices[0][2] + rem))
                    for c, r, amt in slices:
                        lines.append("\t\t\tcreate_pop = {")
                        lines.append(f"\t\t\t\tculture = {c}")
                        if r:
                            lines.append(f"\t\t\t\treligion = {r}")
                        lines.append(f"\t\t\t\tsize = {amt}")
                        lines.append("\t\t\t}")
                        emitted += 1
                        pop_blocks += 1
            if emitted == 0:
                c = d["cultures"][0]
                r = d["religion"]
                lines.append("\t\t\tcreate_pop = {")
                lines.append(f"\t\t\t\tculture = {c}")
                lines.append(f"\t\t\t\treligion = {r}")
                lines.append(f"\t\t\t\tsize = {max(500, target_sz)}")
                lines.append("\t\t\t}")
                pop_blocks += 1

            # Add small garrison/official pop for foreign colonies / treaty ports / condominiums
            ov = d["overlord"]
            if tag == "GJJ":
                for c, r, sz in [("british", "protestant", 8000), ("french", "catholic", 6000), ("north_german", "protestant", 6000), ("russian", "orthodox", 9000), ("japanese", "shinto", 12000)]:
                    lines.append(f"\t\t\tcreate_pop = {{ culture = {c} religion = {r} size = {sz} }}")
                    pop_blocks += 1
            elif (st, tag) == ("STATE_SHANDONG", "GBR"):
                lines.append("\t\t\tcreate_pop = { culture = british religion = protestant size = 4500 }")
                pop_blocks += 1
            elif (st, tag) == ("STATE_SINAI", "EGY"):   # British canal staff and garrison
                lines.append("\t\t\tcreate_pop = { culture = british religion = protestant size = 7000 }")
                pop_blocks += 1
            elif (st, tag) == ("STATE_PANAMA", "USA"):
                lines.append("\t\t\tcreate_pop = { culture = yankee religion = protestant size = 14000 }")
                pop_blocks += 1
            elif ov in admin_cul and st == d["capital"] and target_sz > 20000:
                ac, ar = admin_cul[ov]
                sz = max(800, min(40000, int(target_sz * 0.015)))
                if not comp or comp[0][0][0] != ac:
                    lines.append(f"\t\t\tcreate_pop = {{ culture = {ac} religion = {ar} size = {sz} }}")
                    pop_blocks += 1

            lines.append("\t\t}")
        lines.append("\t}")
    lines.append("}\n")
    write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "pops", "00_guafen_pops.txt"), "\n".join(lines))
    print(f"Wrote 00_guafen_pops.txt ({pop_blocks} pop groups, total world pop ≈ {world_total/1e9:.3f}B)")
    return scale_by_state_tag


def write_buildings(own, sr, pop_map):
    res_info = load_state_resources(sr)
    valid_pms = json.load(open(os.path.join(cfg.WORK_DIR, "valid_pms_era5.json"), encoding="utf-8"))

    # Industrial heartland bonus states for authentic 1938 GDP distribution!
    heartland = {
        "STATE_LANCASHIRE", "STATE_YORKSHIRE", "STATE_MIDLANDS", "STATE_HOME_COUNTIES", "STATE_LOWLANDS", "STATE_WALES",
        "STATE_RUHR", "STATE_NORTH_RHINE", "STATE_RHINELAND", "STATE_WESTPHALIA", "STATE_SAXONY", "STATE_BRANDENBURG", "STATE_UPPER_SILESIA", "STATE_ALSACE_LORRAINE", "STATE_BAVARIA", "STATE_ELBE",
        "STATE_ILE_DE_FRANCE", "STATE_FRENCH_LOW_COUNTRIES", "STATE_RHONE", "STATE_LORRAINE", "STATE_NORMANDY", "STATE_PROVENCE",
        "STATE_NEW_YORK", "STATE_PENNSYLVANIA", "STATE_OHIO", "STATE_MICHIGAN", "STATE_ILLINOIS", "STATE_MASSACHUSETTS", "STATE_CALIFORNIA", "STATE_NEW_JERSEY", "STATE_TEXAS", "STATE_INDIANA", "STATE_WASHINGTON",
        "STATE_HOLLAND", "STATE_WALLONIA", "STATE_FLANDERS", "STATE_WEST_SWITZERLAND", "STATE_EAST_SWITZERLAND",
        "STATE_SVEALAND", "STATE_GOTALAND", "STATE_ZEALAND", "STATE_EASTERN_NORWAY", "STATE_UUSIMAA",
        "STATE_MOSCOW", "STATE_INGRIA", "STATE_KHARKOV", "STATE_CHERSON", "STATE_URAL", "STATE_PERM", "STATE_ROSTOV", "STATE_AZERBAIJAN",
        "STATE_AUSTRIA", "STATE_BOHEMIA", "STATE_MORAVIA", "STATE_CENTRAL_HUNGARY", "STATE_VENETIA", "STATE_STYRIA",
        "STATE_LOMBARDY", "STATE_PIEDMONT", "STATE_LAZIO", "STATE_CAMPANIA", "STATE_TUSCANY",
        "STATE_KANTO", "STATE_KANSAI", "STATE_KYOTO", "STATE_KYUSHU", "STATE_TOKAI", "STATE_SEOUL", "STATE_BUSAN",
        "STATE_ONTARIO", "STATE_QUEBEC", "STATE_NEW_SOUTH_WALES", "STATE_VICTORIA", "STATE_TRANSVAAL",
        "STATE_CATALONIA", "STATE_BASQUE_COUNTRY", "STATE_ESTREMADURA", "STATE_SHANDONG", "STATE_NANJING", "STATE_SUZHOU",
        "STATE_SOUTHERN_MANCHURIA", "STATE_SHENGJING", "STATE_WEST_BENGAL", "STATE_BOMBAY", "STATE_EASTERN_THRACE", "STATE_HUDAVENDIGAR",
        "STATE_BUENOS_AIRES", "STATE_SAO_PAULO", "STATE_RIO_DE_JANEIRO", "STATE_MEXICO", "STATE_SANTIAGO", "STATE_WESTERN_CUBA",
    }

    # Key 1938 oil centers
    oil_states = {
        "STATE_TEXAS", "STATE_CALIFORNIA", "STATE_OKLAHOMA", "STATE_LOUISIANA", "STATE_AZERBAIJAN",
        "STATE_KHUZESTAN", "STATE_MOSUL", "STATE_BASRA", "STATE_ZULIA", "STATE_VERACRUZ",
        "STATE_SOUTH_SUMATRA", "STATE_EAST_BORNEO", "STATE_FARS", "STATE_WALLACHIA", "STATE_EAST_GALICIA",
        "STATE_MANDALAY", "STATE_ABU_DHABI", "STATE_TRINIDAD", "STATE_WEST_INDIES", "STATE_NORTH_CAUCASUS",
    }

    # Valid PM picks (verified against valid_pms_era5.json — always safe!)
    def safe_pms(bname, tier):
        groups = valid_pms.get(bname, {})
        if not groups:
            return []
        picks = []
        for g, opts in groups.items():
            # This index-based picker was tuned on a table that only held plain "pm_..." names; keep that
            # candidate set (the table itself also lists hyphenated and non-"pm_" methods).
            opts = [o for o in opts if re.fullmatch(r"pm_[A-Za-z0-9_]+", o)]
            if not opts:
                continue
            # Filter out weird principle/communist PMs
            clean = [o for o in opts if "principle_" not in o and "communal_" not in o and "worker_coop" not in o and "no_desalinated" not in o or o == "pm_no_desalinated_water"]
            if not clean:
                clean = opts
            # Also avoid nuclear / fusion / hydrogen / algorithmic PMs (double safety!)
            clean = [o for o in clean if not any(x in o for x in ("nuclear", "hydrogen", "internet", "digital", "robotic", "iot", "hybrid", "smart", "electric_vehicles", "expressway", "computerized", "big_science", "network_centric", "co2_enhanced", "midrex", "hyl", "advanced_desalinated", "prefabricated", "highways", "logistics_hubs", "delivering_"))]
            if not clean:
                continue
            if tier <= 1:
                pick = clean[-1]
            elif tier == 2:
                pick = clean[max(0, len(clean) - 2)]
            elif tier == 3:
                pick = clean[len(clean) // 2]
            elif tier == 4:
                pick = clean[min(1, len(clean) - 1)]
            else:
                pick = clean[0]
            picks.append(pick)
        return picks

    # Track barracks built per (state, tag) so military_formations aligns 1:1!
    barracks_plan = {}  # (st, tag) -> level
    lines = ["BUILDINGS = {"]
    bld_count = 0

    def emit_bld(tag, bname, lvl, pms=None, owner_tag=None):
        nonlocal bld_count
        if lvl <= 0:
            return
        ot = owner_tag or tag
        lines.append("\t\t\tcreate_building = {")
        lines.append(f'\t\t\t\tbuilding = "{bname}"')
        lines.append("\t\t\t\tadd_ownership = {")
        lines.append(f'\t\t\t\t\tcountry = {{ country = "c:{ot}" levels = {int(lvl)} }}')
        lines.append("\t\t\t\t}")
        lines.append("\t\t\t\treserves = 1")
        if pms:
            pm_s = " ".join(f'"{p}"' for p in pms)
            lines.append(f"\t\t\t\tactivate_production_methods = {{ {pm_s} }}")
        lines.append("\t\t\t}")
        bld_count += 1

    # Also keep track of which (st, tag) already got special buildings
    for st in sorted(own.keys()):
        ri = res_info[st]
        cap_res = ri["capped"]
        is_hl = st in heartland
        lines.append(f"\ts:{st} = {{")
        for tag, styp, provs in own[st]:
            d = catalog.COUNTRIES[tag]
            tier = d["tech_tier"]
            pop = pop_map.get((st, tag), 50000)
            is_cap = (st == d["capital"])
            is_sov = (d["overlord"] is None and not d.get("condominium"))
            lines.append(f"\t\tregion_state:{tag} = {{")

            # Special canals! (Suez west bank is Egyptian land with a British-owned canal; Panama -> USA)
            if (st, tag) == ("STATE_SINAI", "EGY"):
                emit_bld(tag, "building_suez_canal", 1, ["pm_canal"], owner_tag="GBR")
                emit_bld(tag, "building_port", 3, safe_pms("building_port", tier))
                lines.append("\t\t}")
                continue
            if (st, tag) == ("STATE_PANAMA", "USA"):
                emit_bld(tag, "building_panama_canal", 1, ["pm_canal"], owner_tag="USA")
                emit_bld(tag, "building_port", 3, safe_pms("building_port", 1))
                emit_bld(tag, "building_barrack", 3, safe_pms("building_barrack", 1))
                barracks_plan[(st, tag)] = 3
                lines.append("\t\t}")
                continue

            # Scale factor from pop & tier
            m_pop = pop / 1_000_000.0
            ind_mult = {1: 1.0, 2: 0.65, 3: 0.35, 4: 0.14, 5: 0.05}[tier]
            if is_hl:
                ind_mult *= 1.65

            # Urban center / Govt admin / Construction / Trade / University / Research Center
            if is_cap or m_pop >= 0.4 or is_hl:
                ga = max(1 if is_cap else 0, int(round(m_pop * (0.9 if tier <= 2 else 0.4))))
                if is_cap and is_sov:
                    ga = max(ga, 6 if tier <= 2 else 3)
                emit_bld(tag, "building_government_administration", min(ga, 28), safe_pms("building_government_administration", tier))

            if is_cap and is_sov:
                cs = {1: 6, 2: 4, 3: 2}.get(tier, 1)
                if tag in ("USA", "GBR", "GER"):
                    cs = 8
                emit_bld(tag, "building_construction_sector", cs, safe_pms("building_construction_sector", tier))
                uni = {1: 6, 2: 4, 3: 2}.get(tier, 1)
                if tag in ("USA", "GBR", "GER", "FRA"):
                    uni = 8
                emit_bld(tag, "building_university", uni, safe_pms("building_university", tier))
                if tier <= 2:
                    emit_bld(tag, "building_research_center", 1, safe_pms("building_research_center", tier))
            elif is_cap:
                emit_bld(tag, "building_construction_sector", 1 if tier <= 3 else 0, safe_pms("building_construction_sector", tier))
                if tier <= 3 and m_pop >= 1.5:
                    emit_bld(tag, "building_university", 2, safe_pms("building_university", tier))
            elif is_hl and tier <= 2:
                emit_bld(tag, "building_construction_sector", 2, safe_pms("building_construction_sector", tier))
                emit_bld(tag, "building_university", 2, safe_pms("building_university", tier))

            # Port & Trade center
            if ri["has_port"] and (is_cap or is_hl or m_pop >= 0.5):
                pl = max(1, min(12, int(round((1.5 if is_cap else 1.0) + m_pop * ind_mult * 0.8))))
                if tag in ("GBR", "USA", "GER", "FRA", "JAP", "NET") and (is_cap or is_hl):
                    pl = max(pl, 3)
                emit_bld(tag, "building_port", pl, safe_pms("building_port", tier))
                if is_cap or (is_hl and tier <= 2):
                    emit_bld(tag, "building_trade_center", max(1, min(10, pl)), safe_pms("building_trade_center", tier))
                    if tier <= 3 and pl >= 2:
                        emit_bld(tag, "building_shipyard", max(1, min(6, pl // 2)), safe_pms("building_shipyard", tier))

            # Railway, Power, Grid, Water
            if (is_cap or is_hl or m_pop >= 1.0) and tier <= 4:
                rl = max(1, min(16, int(round((1.2 + m_pop * 0.9) * ind_mult))))
                if rl >= 1:
                    emit_bld(tag, "building_railway", rl, safe_pms("building_railway", tier))
            if (is_cap or is_hl) and tier <= 3:
                pp = max(1, min(10, int(round((1.0 + m_pop * 0.5) * ind_mult))))
                emit_bld(tag, "building_power_plant", pp, safe_pms("building_power_plant", tier))
                if tier <= 2 and is_cap:
                    emit_bld(tag, "building_power_grid_station", 1, safe_pms("building_power_grid_station", tier))
                    emit_bld(tag, "building_water_plant", max(1, min(5, int(round(m_pop * 0.3)))), safe_pms("building_water_plant", tier))

            # Heavy & Light Industry (in industrial heartlands & tier 1-3 capitals!)
            if (is_hl and tier <= 3) or (is_cap and tier <= 2):
                base_ind = max(1, min(18, int(round(m_pop * ind_mult * 1.1))))
                emit_bld(tag, "building_steel_mill", max(1, base_ind // 2), safe_pms("building_steel_mill", tier))
                emit_bld(tag, "building_tooling_workshop", max(1, base_ind // 2), safe_pms("building_tooling_workshop", tier))
                emit_bld(tag, "building_textile_mill", max(1, base_ind // 2), safe_pms("building_textile_mill", tier))
                emit_bld(tag, "building_food_industry", max(1, base_ind // 3), safe_pms("building_food_industry", tier))
                emit_bld(tag, "building_paper_mill", max(1, base_ind // 4), safe_pms("building_paper_mill", tier))
                emit_bld(tag, "building_glassworks", max(1, base_ind // 4), safe_pms("building_glassworks", tier))
                emit_bld(tag, "building_chemical_plant", max(1, base_ind // 3), safe_pms("building_chemical_plant", tier))
                emit_bld(tag, "building_motor_industry", max(1, base_ind // 3), safe_pms("building_motor_industry", tier))
                if tier <= 2:
                    emit_bld(tag, "building_automotive_industry", max(1, base_ind // 4), safe_pms("building_automotive_industry", tier))
                    emit_bld(tag, "building_electrics_industry", max(1, base_ind // 4), safe_pms("building_electrics_industry", tier))
                    emit_bld(tag, "building_arms_industry", max(1, base_ind // 4), safe_pms("building_arms_industry", tier))
                    emit_bld(tag, "building_munition_plant", max(1, base_ind // 4), safe_pms("building_munition_plant", tier))
                    emit_bld(tag, "building_artillery_foundry", max(1, base_ind // 5), safe_pms("building_artillery_foundry", tier))
                    # Tech & Res modern Era 4-5 industries!
                    if is_cap:
                        emit_bld(tag, "building_alloys_plant", max(1, min(6, base_ind // 3)), safe_pms("building_alloys_plant", tier))
                        emit_bld(tag, "building_aircraft_industry", max(1, min(4, base_ind // 4)), safe_pms("building_aircraft_industry", tier))
                        emit_bld(tag, "building_pharmaceuticals_industry", max(1, min(4, base_ind // 4)), safe_pms("building_pharmaceuticals_industry", tier))
                        emit_bld(tag, "building_electronics_industry", max(1, min(4, base_ind // 4)), safe_pms("building_electronics_industry", tier))
                        emit_bld(tag, "building_telecommunications_industry", max(1, min(3, base_ind // 5)), safe_pms("building_telecommunications_industry", tier))
            elif is_cap and tier == 3:
                emit_bld(tag, "building_tooling_workshop", 2, safe_pms("building_tooling_workshop", tier))
                emit_bld(tag, "building_textile_mill", 2, safe_pms("building_textile_mill", tier))
                emit_bld(tag, "building_food_industry", 2, safe_pms("building_food_industry", tier))

            # Capped Resource Extraction (coal, iron, oil, rubber, logging)
            if "building_coal_mine" in cap_res and (is_hl or tier <= 3 or m_pop >= 3.0):
                lv = max(1, min(cap_res["building_coal_mine"], int(round(max(2, m_pop * ind_mult * 1.4)))))
                emit_bld(tag, "building_coal_mine", lv, safe_pms("building_coal_mine", tier))
            if "building_iron_mine" in cap_res and (is_hl or tier <= 3 or m_pop >= 3.0):
                lv = max(1, min(cap_res["building_iron_mine"], int(round(max(1, m_pop * ind_mult * 1.1)))))
                emit_bld(tag, "building_iron_mine", lv, safe_pms("building_iron_mine", tier))
            if "building_oil_rig" in cap_res and (st in oil_states or is_hl):
                lv = max(2, min(cap_res["building_oil_rig"], 10 if st in ("STATE_TEXAS","STATE_CALIFORNIA","STATE_AZERBAIJAN","STATE_KHUZESTAN","STATE_ZULIA") else 5))
                # Abadan/Khuzestan British oil concession!
                ow = "GBR" if (st == "STATE_KHUZESTAN" and tag == "TUR") else tag
                emit_bld(tag, "building_oil_rig", lv, safe_pms("building_oil_rig", tier), owner_tag=ow)
            if "building_rubber_plantation" in cap_res and tag in ("MLY", "DEI", "INC", "LIB", "COG", "BRZ", "CEY"):
                lv = max(2, min(cap_res["building_rubber_plantation"], 10 if tag in ("MLY", "DEI") else 4))
                emit_bld(tag, "building_rubber_plantation", lv, safe_pms("building_rubber_plantation", tier))
            if "building_logging_camp" in cap_res and (is_cap or m_pop >= 2.0):
                lv = max(1, min(cap_res["building_logging_camp"], int(round(max(1, m_pop * 0.4)))))
                emit_bld(tag, "building_logging_camp", lv, safe_pms("building_logging_camp", tier))

            # Staple farms (small base for realistic food supply)
            if m_pop >= 2.0 and ri["arable_land"] >= 20:
                fb = "building_rice_farm" if "building_rice_farm" in ri["arable_resources"] else ("building_wheat_farm" if "building_wheat_farm" in ri["arable_resources"] else None)
                if fb:
                    lv = max(1, min(14, int(round(m_pop * 0.35))))
                    emit_bld(tag, fb, lv, safe_pms(fb, tier))

            # Barracks (proportional to sovereign power / major subject) + Naval Admin
            br = 0
            if is_sov:
                if tag in ("RUS", "GER", "FRA", "GBR", "USA", "JAP", "KUK", "TUR", "ITA"):
                    if is_cap:
                        br = 15 if tag in ("RUS", "GER", "FRA", "USA") else 12
                    elif is_hl:
                        br = 8 if tag in ("RUS", "GER", "FRA") else 6
                    elif m_pop >= 2.5:
                        br = 4
                else:
                    br = 8 if is_cap else (3 if is_hl else 0)
            elif is_cap:
                if tag in ("BIC", "CJS", "JNB", "SCG", "ZGS", "HNA", "DMZ", "INC", "SHG", "HUN"):
                    br = 10
                elif tag in ("CAN", "AST", "SAF", "BRZ", "MEX", "ARG", "DEI", "EGY", "BUR", "HKG", "GEA", "PHI", "GJJ", "BOH", "GAL", "VEN"):
                    br = 5
                elif tag == "CRO":
                    br = 4
                elif m_pop >= 0.5:
                    br = 2
            if br > 0:
                emit_bld(tag, "building_barrack", br, safe_pms("building_barrack", tier))
                barracks_plan[(st, tag)] = br
            if ri["has_port"] and is_sov and tag != "SWI" and (is_cap or (tag == "KUK" and st == "STATE_ISTRIA")):
                na = 6 if tag in ("GBR", "USA", "JAP", "GER", "FRA") else 3
                emit_bld(tag, "building_naval_administration", na, safe_pms("building_naval_administration", tier))

            lines.append("\t\t}")
        lines.append("\t}")
    lines.append("}\n")
    write_utf8_bom(os.path.join(MOD_DIR, "common", "history", "buildings", "00_guafen_buildings.txt"), "\n".join(lines))
    with open(os.path.join(cfg.WORK_DIR, "barracks_plan.json"), "w", encoding="utf-8") as f:
        json.dump({f"{st}|{t}": lvl for (st, t), lvl in barracks_plan.items()}, f, indent=1)
    print(f"Wrote 00_guafen_buildings.txt ({bld_count} building entries, {len(barracks_plan)} barracks states)")


def main():
    own = json.load(open(OWN_JSON, encoding="utf-8"))
    sr = sa.load_mod_state_regions()
    write_states(own, sr)
    pop_map = write_pops(own, sr)
    write_buildings(own, sr, pop_map)


if __name__ == "__main__":
    main()
