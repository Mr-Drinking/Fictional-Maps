"""Output of gen_econ.py: history/buildings (with owners), state_regions, history/population,
history/countries (taxes, wage levels), history/global (starting reserves), the military plan for gen_military.py and a report."""
import collections
import json
import os

import guafen_config as cfg
import genlib
import catalog
import econ_pops
import econ_world as W

PRIVATE_RAIL = {"GBR", "USA", "CAN", "ARG", "IRE"}
MILITARY_INDUSTRY = {"building_arms_industry", "building_munition_plant", "building_artillery_foundry",
                     "building_shipyard"}
MANOR_LAWS = {"law_tenant_farmers", "law_serfdom", "law_latifundias", "law_expanded_latifundias", "law_manorialism"}
FOREIGN_CAPITAL = 0.25     # share of colonial mines and plantations owned from the metropole


def capital_of(world, tag, fallback):
    cap = catalog.COUNTRIES[tag]["capital"]
    return cap if (cap, tag) in world.regions else fallback


def finance_centres(world, tag):
    """{state: weight}: the home states with enough townspeople to have bankers of their own."""
    regs = [x for x in world.by_tag[tag] if x.inc] or world.by_tag[tag]
    cap = capital_of(world, tag, None)
    w = {x.st: x.pop * (0.05 + x.urban) * (1.5 if x.st == cap else 1.0) for x in regs}
    total = sum(w.values())
    keep = {st: v for st, v in w.items() if v >= 0.02 * total or st == cap}
    return keep or w


def finance_seat(world, tag, home, levels):
    """The state whose financial district owns these levels: where the building stands (`home`) if that is a
    centre that is not yet over its share, else the centre furthest below its share. One seat per country
    (the capital) put thousands of owner levels in one state and cut Washington or Berlin off their market."""
    if not hasattr(world, "finance"):
        world.finance = {}
    centres = finance_centres(world, tag)
    held = world.finance.setdefault(tag, collections.Counter())
    total = sum(centres.values())
    after = sum(held.values()) + levels
    if home in centres and held[home] + levels <= 1.3 * after * centres[home] / total + 5:
        seat = home
    else:
        seat = min(sorted(centres), key=lambda st: (held[st] + levels) / centres[st])
    held[seat] += levels
    return seat


def owners(world, r, b, n, place=False):
    """[(ownership kind, country, region, levels)]. `place`: also choose the seats of the financial districts
    (only when writing the history: the budget estimate asks for the shares alone)."""
    tag = r.tag
    law = world.defs.country(tag)["law"]
    econ = law.get("economic_system", "law_traditionalism")
    land = law.get("land_reform", "law_tenant_farmers")
    s = world.defs.buildings[b]
    rural = world.defs.is_rural(b)
    if b in W.GOVERNMENT_BUILDINGS or genlib.get(s, "ownership_type") != "self":
        shares = {"country": 1}
    elif econ == "law_command_economy":
        shares = {"country": 1}
    elif rural:
        if land in MANOR_LAWS:
            shares = {"manor": .8, "self": .2}
        elif land in ("law_peasant_proprietorship", "law_homesteading"):
            shares = {"self": 1}
        elif land == "law_collectivized_agriculture":
            shares = {"country": 1}
        else:
            shares = {"finance": .45, "self": .3, "manor": .25}
    elif b == "building_railway":
        shares = {"finance": .9, "country": .1} if tag in PRIVATE_RAIL else {"country": .8, "finance": .2}
    elif b == "building_port":
        shares = {"finance": .6, "country": .4}
    elif econ == "law_cooperative_ownership":
        shares = {"self": 1}
    elif econ == "law_traditionalism":
        shares = {"country": .5, "manor": .5}
    elif b in MILITARY_INDUSTRY:
        shares = {"finance": .6, "country": .4}
    elif econ == "law_extraction_economy":
        shares = {"finance": .7, "manor": .3}
    elif econ == "law_agrarianism":
        shares = {"finance": .6, "manor": .2, "self": .2}
    elif econ == "law_laissez_faire":
        shares = {"finance": .85, "self": .15}
    else:
        shares = {"finance": .75, "self": .15, "country": .10}
    d = catalog.COUNTRIES[tag]
    extractive = rural or b in W.CAPPED
    if d["overlord"] and d["subject_type"] in ("colony", "protectorate") and extractive and "country" != max(shares, key=shares.get):
        shares = {k: v * (1 - FOREIGN_CAPITAL) for k, v in shares.items()}
        shares["foreign"] = FOREIGN_CAPITAL
    out = []
    for kind, levels in W.apportion(n, shares).items():
        if not levels:
            continue
        if kind == "country":
            out.append(("country", tag, None, levels))
        elif kind == "finance":
            out.append(("building_financial_district", tag, finance_seat(world, tag, r.st, levels) if place else r.st, levels))
        elif kind == "foreign":
            lord = d["overlord"]
            if capital_of(world, lord, None):
                out.append(("building_financial_district", lord, finance_seat(world, lord, None, levels) if place else r.st, levels))
            else:
                out.append(("building_financial_district", tag, finance_seat(world, tag, r.st, levels) if place else r.st, levels))
        elif kind == "manor":
            out.append(("building_manor_house", tag, r.st, levels))
        else:
            out.append((b, tag, r.st, levels))
    return sorted(out, key=str)


def entry(b, parts, pms):
    lines = ["\t\t\tcreate_building = {", f'\t\t\t\tbuilding = "{b}"', "\t\t\t\tadd_ownership = {"]
    for kind, tag, region, levels in parts:
        if kind == "country":
            lines.append(f'\t\t\t\t\tcountry = {{ country = "c:{tag}" levels = {levels} }}')
        else:
            lines.append(f'\t\t\t\t\tbuilding = {{ type = "{kind}" country = "c:{tag}" levels = {levels} region = "{region}" }}')
    lines += ["\t\t\t\t}", "\t\t\t\treserves = 1"]
    if pms:
        lines.append("\t\t\t\tactivate_production_methods = { " + " ".join(f'"{p}"' for p in pms) + " }")
    lines.append("\t\t\t}")
    return lines


# Extra port levels, added as the history is written (the balance would take them out again: by its estimate
# the Portuguese market has three times the shipping it needs, in game Brazil's 41M sit at 50 % market access)
EXTRA_PORTS = {("STATE_ESTREMADURA", "POR"): 5, ("STATE_RIO_DE_JANEIRO", "BRZ"): 5, ("STATE_BAHIA", "BRZ"): 3}


def write_buildings(world):
    lines = ["BUILDINGS = {"]
    count = levels = 0
    for st in sorted(world.own):
        lines.append(f"\ts:{st} = {{")
        for tag, _, _ in world.own[st]:
            r = world.regions[(st, tag)]
            lines.append(f"\t\tregion_state:{tag} = {{")
            # both canals exist from the start: a strait is only open while its canal building exists
            if (st, tag) == ("STATE_SINAI", "EGY"):
                lines += entry("building_suez_canal", [("country", "GBR", None, 1)], ["pm_canal"])
            if (st, tag) == ("STATE_PANAMA", "USA"):
                lines += entry("building_panama_canal", [("country", "USA", None, 1)], ["pm_canal"])
            merged = {}
            for (b, v), n in sorted(world.B[(st, tag)].items()):
                # No barracks in history: the engine creates them from the combat units of the military
                # formations (vanilla never gives a country both). Writing them too doubled the army
                # (old build: 64 barrack levels + 64 units showed as 128 battalions in game).
                if n <= 0 or b == "building_barrack":
                    continue
                have, variant = merged.get(b, (0, v))
                if have and world.stats(tag, b, variant)["pms"] != world.stats(tag, b, v)["pms"]:
                    raise SystemExit(f"{st} {tag} {b}: two sets of production methods")
                merged[b] = (have + n, variant)
            if (st, tag) in EXTRA_PORTS:
                have, variant = merged.get("building_port", (0, ""))
                merged["building_port"] = (have + EXTRA_PORTS[(st, tag)], variant)
            for b, (n, v) in sorted(merged.items()):
                lines += entry(b, owners(world, r, b, n, place=True), world.stats(tag, b, v)["pms"])
                count += 1
                levels += n
            lines.append("\t\t}")
        lines.append("\t}")
    lines.append("}\n")
    genlib.write_utf8_bom(os.path.join(cfg.MOD_DIR, "common", "history", "buildings", "00_guafen_buildings.txt"),
                          "\n".join(lines))
    print(f"Wrote 00_guafen_buildings.txt ({count} buildings, {levels} levels)")


def pop_types(world, tag):
    """Estimated working adults of each pop type."""
    types = collections.Counter()
    for r in world.by_tag[tag]:
        jobs = 0.0
        for (b, v), n in world.B[r.key].items():
            for t, x in world.stats(tag, b, v)["jobs"].items():
                types[t] += x * n
                jobs += x * n
        uc = world.uc_levels(r.key)
        for t, x in W.UC_JOBS.items():
            types[t] += x * uc
            jobs += x * uc
        types["capitalists"] += jobs * 0.008
        types["aristocrats"] += r.wf * 0.002
        unemployed = world.unemployed.get(r.key, 0.0)
        types["laborers"] += unemployed
        types["peasants"] += max(0.0, r.wf - jobs - unemployed)
    return types


def write_population(world):
    plan, extra = {}, {}
    for tag in world.tags:
        c = world.C[tag]
        literacy = c["literacy"]
        if tag == "JAP":
            korean = [r for r in world.by_tag[tag] if r.st in KOREA]
            share = sum(r.pop for r in korean) / max(1.0, world.pop_c[tag])
            literacy = min(0.98, (literacy - share * 0.40) / (1 - share))
            extra[tag] = ("korean", 0.40)
        # the table target is an average: wage earners start at world.sol(), peasants below it
        types = pop_types(world, tag)
        peasants = types["peasants"] / max(1.0, sum(types.values()))
        plan[tag] = (literacy, c["sol_target"] + 0.5 * world.bump[tag] - 2.0 * peasants, types)
    text = econ_pops.population_history(plan)
    for tag, (culture, literacy) in extra.items():
        block = (f"\tc:{tag} ?= {{\n\t\tevery_scope_pop = {{\n\t\t\tlimit = {{ culture = cu:{culture} }}\n"
                 f"\t\t\tset_pop_literacy = {{ literacy_rate = {{ value = {literacy} }} }}\n\t\t}}\n\t}}\n")
        end = text.rstrip().rfind("}")
        text = text[:end] + block + "}\n"
    genlib.write_utf8_bom(os.path.join(cfg.MOD_DIR, "common", "history", "population", "00_guafen_population.txt"), text)
    print(f"Wrote 00_guafen_population.txt ({len(plan)} countries)")


KOREA = {"STATE_SEOUL", "STATE_BUSAN", "STATE_PYONGYANG", "STATE_SARIWON", "STATE_YANGHO"}


# ---------------------------------------------------------------- the treasury at game start
# The engine fills every treasury with a quarter of its gold reserve limit AFTER history/countries
# (NCountry GOLD_RESERVE_RATIO_AT_START), so money set there is lost: it has to be given in global history,
# where vanilla puts its starting debts. No debts are written: the AI already runs short.
STRAINED = {"RUS", "KUK", "BEL", "ITA", "SCA", "POR"}     # drain their reserves in hands-off runs and then disband


def reserves(world, tag):
    """The add_treasury of one country at game start, or None."""
    if tag in STRAINED or tag in world.cut:        # could not even afford its table army
        return "{ value = gold_reserves_limit multiply = 0.5 }"
    return None


def write_countries(world):
    lines = ["# taxes and wage levels", "COUNTRIES = {"]
    money = ["# starting reserves on top of the engine's own (econ_write.reserves)", "GLOBAL = {"]
    for tag in sorted(world.tags):
        tax, gov, mil, _ = world.policy[tag]
        lines.append(f"\tc:{tag} ?= {{")
        lines.append(f"\t\tset_tax_level = {tax}")
        lines.append(f"\t\tset_government_wage_level = {gov}")
        lines.append(f"\t\tset_military_wage_level = {mil}")
        lines.append("\t}")
        amount = reserves(world, tag)
        if amount:
            money.append(f"\tc:{tag} ?= {{ add_treasury = {amount} }}")
    lines.append("}\n")
    money.append("}\n")
    genlib.write_utf8_bom(os.path.join(cfg.MOD_DIR, "common", "history", "countries", "01_guafen_economy.txt"),
                          "\n".join(lines))
    genlib.write_utf8_bom(os.path.join(cfg.MOD_DIR, "common", "history", "global", "zz_guafen_reserves.txt"),
                          "\n".join(money))
    print(f"Wrote 01_guafen_economy.txt and zz_guafen_reserves.txt ({len(money) - 3} countries get reserves)")


def write_military_plan(world):
    import gen_military
    region_of = gen_military.state_to_strategic_region()
    armies, fleets = {}, {}
    for tag, by_state in world.army.items():
        groups = collections.defaultdict(list)
        for st, units in sorted(by_state.items()):
            for utype, n in sorted(units.items()):
                if n:
                    groups[region_of.get(st, "")].append([st, utype, n])
        if not groups:
            continue
        home = region_of.get(catalog.COUNTRIES[tag]["capital"], "")
        size = {k: sum(u[2] for u in v) for k, v in groups.items()}
        if home not in groups:
            home = max(size, key=size.get)
        if sum(size.values()) >= 100:
            for k in [k for k in groups if k != home and size[k] < 20]:
                groups[home] += groups.pop(k)
        else:
            for k in [k for k in groups if k != home]:
                groups[home] += groups.pop(k)
        order = [home] + sorted((k for k in groups if k != home), key=lambda k: (-size[k], k))
        armies[tag] = [[k, groups[k]] for k in order]
    for tag, ships in world.navy.items():
        # one fleet per strategic region that holds naval bases, ships split like the base capacity
        cap = collections.Counter()
        for r in world.by_tag[tag]:
            n = world.levels(r.key, "building_naval_administration")
            if n and r.st in region_of:
                cap[region_of[r.st]] += n
        total = sum(ships.values())
        if total < 60:
            cap = collections.Counter({cap.most_common(1)[0][0]: 1}) if cap else cap
        else:
            cap = collections.Counter(dict(cap.most_common(4)))
        split = collections.defaultdict(dict)
        for ship, n in sorted(ships.items()):
            for k, x in W.apportion(n, cap).items():
                if x:
                    split[k][ship] = x
        fleets[tag] = [[k, sorted(split[k].items())] for k, _ in cap.most_common() if split[k]]
    with open(os.path.join(cfg.WORK_DIR, "econ_military.json"), "w", encoding="utf-8") as f:
        json.dump({"armies": armies, "fleets": fleets}, f, indent=1)
    plan = {f"{r.st}|{r.tag}": world.levels(r.key, "building_barrack") for r in world.regions.values()
            if world.levels(r.key, "building_barrack")}
    with open(os.path.join(cfg.WORK_DIR, "barracks_plan.json"), "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=1)


def write_all(world):
    write_buildings(world)
    n = world.sr.write(world.arable, world.used_cap)
    print(f"Edited {n} state regions (arable land / resources)")
    write_population(world)
    write_countries(world)
    write_military_plan(world)


# ---------------------------------------------------------------- report
KEY_GOODS = ("grain", "fabric", "wood", "coal", "iron", "steel", "tools", "engines", "oil", "electricity",
             "transportation", "paper", "fertilizer", "explosives", "small_arms", "ammunition", "artillery",
             "clothes", "furniture", "groceries", "liquor", "sulfur", "lead", "glass", "merchant_marine")


def country_row(world, tag):
    regs = world.by_tag[tag]
    pop = world.pop_c[tag]
    wf = world.wf_c[tag]
    jobs = sum(world.jobs(r.key) for r in regs)
    unemployed = sum(world.unemployed.get(r.key, 0.0) for r in regs)
    tax, gov, mil, b = world.policy[tag]
    battalions = sum(world.levels(r.key, "building_barrack") for r in regs)
    men = world.C[tag]["army_peacetime_personnel"]
    return dict(
        tag=tag, pop=pop, literacy=world.C[tag]["literacy"], sol=world.C[tag]["sol_target"], sol_start=world.C[tag]["sol_target"] + 0.5 * world.bump[tag], sol_demand=world.sol(tag), workforce=wf,
        jobs=jobs, jobs_target=world.target_jobs[tag], peasants=wf - jobs - unemployed, unemployed=unemployed,
        # barracks are left out: the engine makes them from the army units
        levels=sum(n for r in regs for (bb, _), n in world.B[r.key].items() if bb != "building_barrack"),
        income=b["income"], expense=b["expense"],
        gdp=b["gdp"], gdp_table=world.C[tag]["gdp_gbp_million_1938"], tax=tax, gov_wage=gov, mil_wage=mil,
        reserves=reserves(world, tag), battalions=battalions, battalions_table=round(men / 1000),
        ships=sum(world.navy.get(tag, {}).values()),
        admin=sum(world.levels(r.key, "building_government_administration") for r in regs),
        bureaucracy_need=world.bureaucracy_need(tag),
        parts={k: b[k] for k in ("gov", "gov_goods", "mil", "mil_goods", "welfare", "interest", "wage", "value", "sub", "coverage")})


def market_ratios(world, m):
    sup, dem, pdem, mil = world.market_state(m)
    out = {}
    for g in KEY_GOODS:
        d = dem[g] + pdem[g] + mil[g]
        if d > 0.5:
            out[g] = round(sup[g] / d, 2)
    return out


def report(world):
    rows = {t: country_row(world, t) for t in world.tags}
    markets = {m: market_ratios(world, m) for m in sorted(world.markets)}
    sup_w, dem_w = collections.Counter(), collections.Counter()
    for m in world.markets:
        sup, dem, pdem, mil = world.market_state(m)
        sup_w.update(sup)
        for g in sup.keys() | dem.keys() | pdem.keys() | mil.keys():
            dem_w[g] += dem[g] + pdem[g] + mil[g]
    globe = {g: round(sup_w[g] / dem_w[g], 2) for g in KEY_GOODS if dem_w[g] > 0.5}
    regions = [dict(state=r.st, tag=r.tag, wf=r.wf, jobs=world.jobs(r.key),
                    unemployed=world.unemployed.get(r.key, 0.0)) for r in world.regions.values()]
    data = dict(countries=rows, markets=markets, world=globe, regions=regions,
                army_cut={t: [n, rows[t]["battalions"]] for t, n in world.cut.items()})
    with open(os.path.join(cfg.WORK_DIR, "econ_report.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    wf = sum(r["wf"] for r in regions)
    un = sum(r["unemployed"] for r in regions)
    print(f"estimate: wage jobs {sum(r['jobs'] for r in regions) / 1e6:.0f}M of {wf / 1e6:.0f}M workers, "
          f"unemployment {100 * un / wf:.2f}%, regions above 10%: {sum(1 for r in regions if r['unemployed'] > 0.1 * r['wf'])}")
    print("tag   pop(M) jobs/target(M) levels  GDP(k) income expense tax        bn  ships")
    for t in GREAT_POWERS:
        if t in rows:
            r = rows[t]
            print(f"{t:4s} {r['pop'] / 1e6:7.1f} {r['jobs'] / 1e6:5.1f}/{r['jobs_target'] / 1e6:<5.1f} {r['levels']:6d} "
                  f"{r['gdp'] / 1e3:7.0f} {r['income'] / 1e3:6.0f} {r['expense'] / 1e3:6.0f} {r['tax']:9s} {r['battalions']:4d} {r['ships']:4d}")
    for m in GREAT_POWERS:
        if m in markets:
            low = {g: x for g, x in markets[m].items() if x < 0.8}
            high = {g: x for g, x in markets[m].items() if x > 2}
            print(f"market {m}: short {low} | surplus {high}")
    print("world supply/demand:", globe)
    short = [r for r in regions if r["unemployed"] > 0.03 * r["wf"] and r["unemployed"] > 5000]
    for r in sorted(short, key=lambda r: -r["unemployed"]):
        print(f"short of land: {r['state']} {r['tag']} {r['unemployed'] / 1e3:.0f}k of {r['wf'] / 1e3:.0f}k workers")
    if world.cut:
        print("armies cut for affordability:", {t: f"{n}->{rows[t]['battalions']}" for t, n in sorted(world.cut.items())})


GREAT_POWERS = ["GBR", "USA", "GER", "RUS", "FRA", "JAP", "ITA", "KUK", "TUR", "SPA", "SCA", "NET", "BEL", "POR", "SWI"]
