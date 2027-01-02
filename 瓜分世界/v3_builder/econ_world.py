"""The world model of gen_econ.py.

Regions (state, owner) receive buildings; a market is an overlord with its subjects. Everything is
estimated at base prices: it places levels so that supply covers demand, it does not simulate the game.
"""
import collections
import glob
import json
import math
import os
import re

import guafen_config as cfg
import genlib
import catalog
import gen_politics as politics
import econ_pops
import econ_state_regions as srmod
from genlib import words, get

# ---------------------------------------------------------------- tuning
ARMY_SCALE = 1.0           # battalions per 1000 men of the peacetime tables
ARMY_FLOOR_GREAT = 0.75    # never cut below this share of the table for budget reasons (15 powers)
ARMY_FLOOR_OTHER = 0.40    # the same for colonies, dominions and regional governments
SUBS_PER_LEVEL = 5000      # peasants per subsistence level
UC_JOBS = {"laborers": 3500, "clerks": 1100, "shopkeepers": 400, "clergymen": 100}
POP_DEMAND = 1.0           # vanilla 1836 check: demand at base prices is about 1.2 x value added
# bureaucracy per institution level and 100k incorporated people. Not in the defines: measure it in game
# (institution tooltip, cost per level) and correct here if the top bar shows a bureaucracy deficit
INSTITUTION_COST = 0.6
TINY_SHARE = 0.045         # see settle_land
SLIVER_CEILING = 700
ARABLE_SLACK = 1.5
MAX_JOB_SHARE = 0.82       # of a region's workforce may hold wage jobs (higher where the table says so)
BALANCE_ROUNDS = 70
GOVERNMENT_BUILDINGS = {"building_government_administration", "building_university",
                        "building_construction_sector", "building_barrack", "building_naval_administration",
                        "building_trade_center"}
SHARED_MARKET = {"colony", "dominion", "protectorate", "puppet", "personal_union", "vassal", "crown_land"}
MINES = ("coal", "iron", "lead", "copper", "sulfur", "commonores", "gold")
CAPPED = {f"building_{m}_mine" for m in MINES} | {"building_logging_camp", "building_fishing_wharf",
                                                   "building_oil_rig", "building_rubber_plantation"}
STAPLE_FARMS = ("building_rice_farm", "building_wheat_farm", "building_maize_farm", "building_rye_farm",
                "building_millet_farm")
MIX_OF = {
    "building_coal_mine": "coal", "building_iron_mine": "iron", "building_oil_rig": "oil",
    "building_steel_mill": "steel", "building_alloys_plant": "steel", "building_tooling_workshop": "tools",
    "building_textile_mill": "textiles", "building_food_industry": "food", "building_chemical_plant": "chemicals",
    "building_explosives_factory": "chemicals", "building_motor_industry": "engines_machinery",
    "building_electrics_industry": "engines_machinery", "building_electronics_industry": "engines_machinery",
    "building_telecommunications_industry": "engines_machinery", "building_battery_plant": "engines_machinery",
    "building_arms_industry": "arms", "building_munition_plant": "arms", "building_artillery_foundry": "arms",
    "building_shipyard": "shipyards", "building_power_plant": "electricity",
    "building_automotive_industry": "automobiles", "building_furniture_manufactory": "consumer_other",
    "building_glassworks": "consumer_other", "building_paper_mill": "consumer_other",
    "building_manzoni_publishing_industry": "consumer_other", "building_mendelejew_hydrogenation_plants": "oil",
    "building_pharmaceuticals_industry": "chemicals",
}
PRODUCERS = [
    ("automobiles", [("building_automotive_industry", "")]), ("tanks", [("building_automotive_industry", "tanks")]),
    ("radios", [("building_electrics_industry", "")]), ("telephones", [("building_electrics_industry", "")]),
    ("clothes", [("building_textile_mill", "")]), ("furniture", [("building_furniture_manufactory", "")]),
    ("glass", [("building_glassworks", "")]), ("manzoni_prints", [("building_manzoni_publishing_industry", "")]),
    ("paper", [("building_paper_mill", "")]), ("groceries", [("building_food_industry", "")]),
    ("liquor", [("building_food_industry", "distillery")]), ("grain", [("FARM", "")]),
    ("fish", [("building_fishing_wharf", "")]), ("meat", [("building_livestock_ranch", "")]),
    ("sugar", [("building_sugar_plantation", "")]), ("fruit", [("building_banana_plantation", "")]),
    ("tea", [("building_tea_plantation", "")]), ("coffee", [("building_coffee_plantation", "")]),
    ("tobacco", [("building_tobacco_plantation", "")]), ("wine", [("building_vineyard", "")]),
    ("silk", [("building_silk_plantation", "")]),
    ("dye", [("building_dye_plantation", ""), ("building_chemical_plant", "")]),
    ("fabric", [("building_cotton_plantation", ""), ("building_livestock_ranch", "")]),
    ("telecommunications", [("building_telecommunications_industry", "")]),
    # urban centres of countries with health insurance run pm_modern_healtcare, which needs these
    ("pharmaceuticals", [("building_pharmaceuticals_industry", "")]),
    ("merchant_marine", [("building_port", "")]), ("steamers", [("building_shipyard", "")]),
    ("clippers", [("building_shipyard", "wooden")]), ("small_arms", [("building_arms_industry", "")]),
    ("ammunition", [("building_munition_plant", "")]), ("artillery", [("building_artillery_foundry", "")]),
    ("explosives", [("building_explosives_factory", "")]), ("fertilizer", [("building_chemical_plant", "")]),
    ("engines", [("building_motor_industry", "")]), ("tools", [("building_tooling_workshop", "")]),
    ("steel", [("building_steel_mill", "")]), ("alloys", [("building_alloys_plant", "")]),
    ("copperwires", [("building_electronics_industry", "")]), ("batteries", [("building_battery_plant", "")]),
    ("light_fuel", [("building_mendelejew_hydrogenation_plants", "")]),
    ("copper", [("building_copper_mine", "")]), ("lead", [("building_lead_mine", "")]),
    ("commonores", [("building_commonores_mine", "")]), ("iron", [("building_iron_mine", "")]),
    ("coal", [("building_coal_mine", "")]), ("sulfur", [("building_sulfur_mine", "")]),
    ("oil", [("building_oil_rig", "")]), ("hardwood", [("building_logging_camp", "hardwood")]),
    ("wood", [("building_logging_camp", "")]), ("rubber", [("building_rubber_plantation", ""), ("building_mendelejew_synthetic_rubber_factory", "")]),
]
SYNTHETIC_RUBBER = {"GER", "RUS"}      # markets that make their own in 1938
CONSUMER = {"clothes", "furniture", "glass", "paper", "groceries", "liquor"}
LUXURY = {"automobiles", "radios", "telephones", "luxury_clothes", "luxury_furniture", "porcelain", "silk", "tea",
          "coffee", "tobacco", "fruit", "sugar", "meat", "wine", "fish"}
# pop need -> goods (share of the money spent)
SPLIT = {
    "basic_food": {"grain": .60, "fish": .10, "meat": .10, "fruit": .05, "groceries": .15},
    "simple_clothing": {"fabric": .55, "clothes": .45}, "standard_clothing": {"clothes": 1},
    "crude_items": {"wood": .45, "furniture": .55}, "household_items": {"furniture": .55, "glass": .25, "paper": .20},
    "heating": {"wood": .58, "coal": .25, "fabric": .08, "electricity": .09}, "services": {"services": 1},
    "intoxicants": {"liquor": .68, "tobacco": .22, "wine": .10}, "stimulants": {"sugar": .5, "tea": .2, "coffee": .15, "tobacco": .15},
    "luxury_drinks": {"tea": .4, "coffee": .35, "wine": .25},
    "free_movement": {"transportation": .85, "automobiles": .15}, "communication": {"transportation": .7, "telephones": .3},
    "luxury_food": {"meat": .45, "fruit": .15, "groceries": .2, "sugar": .2},
    "luxury_items": {"luxury_clothes": .30, "luxury_furniture": .30, "porcelain": .10, "radios": .20, "silk": .10},
    "leisure": {"services": .7, "automobiles": .15, "radios": .15}, "entertainment": {"services": 1},
}
SUBSISTENCE_OUTPUT = {"grain": 1.0, "fabric": .5, "wood": .5, "services": .5, "clothes": .25, "furniture": .25, "liquor": .25}
# military goods per battalion are read from the unit types
TAX_RATE = {"law_graduated_taxation": 0.17, "law_proportional_taxation": 0.17, "law_per_capita_based_taxation": 0.15,
            "law_land_based_taxation": 0.12, "law_consumption_based_taxation": 0.11}
TAX_MULT = {"low": 0.78, "medium": 1.0, "high": 1.18, "very_high": 1.35}
WAGE_MULT = {"low": 0.75, "medium": 1.0, "high": 1.25}
WAGE_WEIGHT = {"laborers": 1.0, "peasants": 0.2, "clerks": 1.5, "machinists": 1.5, "engineers": 3.0, "soldiers": 1.5,
               "officers": 5.0, "bureaucrats": 4.0, "academics": 4.0, "clergymen": 3.0, "shopkeepers": 3.0,
               "farmers": 2.0, "aristocrats": 5.0, "capitalists": 5.0}


OVERSEAS_SUBJECTS = {"colony", "dominion", "protectorate", "personal_union"}


def market_of(tag):
    d = catalog.COUNTRIES[tag]
    if d["overlord"] and d["subject_type"] in SHARED_MARKET:
        return market_of(d["overlord"])
    return tag


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def admin_levels():
    """data/admin_levels.json: administration levels measured in game, used instead of the formula."""
    path = os.path.join(cfg.DATA_DIR, "admin_levels.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)["levels"]


def apportion(total, weights, caps=None):
    """Split the integer `total` proportionally to weights {key: w}, respecting integer caps."""
    out = collections.Counter()
    live = {k: w for k, w in weights.items() if w > 0 and (caps is None or caps.get(k, 0) > 0)}
    left = int(total)
    while left > 0 and live:
        s = sum(live.values())
        shares = {k: left * w / s for k, w in live.items()}
        given = 0
        for k, x in shares.items():
            n = int(x)
            if caps is not None:
                n = min(n, caps[k] - out[k])
            out[k] += n
            given += n
        left -= given
        if left > 0:
            for k in sorted(live, key=lambda k: (-(shares[k] - int(shares[k])), str(k))):
                if left <= 0:
                    break
                if caps is None or out[k] < caps[k]:
                    out[k] += 1
                    left -= 1
                    given += 1
        if caps is not None:
            live = {k: w for k, w in live.items() if out[k] < caps[k]}
        if given == 0:
            break
    return out


class Region:
    def __init__(self, st, tag, styp, provs, n_all, people, ratio, urban, info):
        self.key = (st, tag)
        self.st, self.tag = st, tag
        self.inc = styp != "unincorporated"
        self.n = len(provs)
        self.frac = len(provs) / n_all
        self.pop = people
        self.ratio = ratio
        self.wf = people * ratio
        self.urban = urban
        owned = {p.upper() for p in provs}
        self.provs = owned
        self.coastal = False              # set by World: the region owns a province on the sea
        self.land = self.frac             # set by World: share of the land (prime land weighs 5)
        self.port = bool(info["port"]) and info["port"] in owned and info["naval"]
        self.capital = catalog.COUNTRIES[tag]["capital"] == st


class World:
    def __init__(self, defs, own, states, countries, resources, pop):
        self.defs, self.own, self.C, self.table_states = defs, own, countries, states
        self.sr = srmod.StateRegions()
        self.sr.apply_table_resources(resources)
        self.regions = {}
        for st, entries in own.items():
            n_all = sum(len(p) for _, _, p in entries)
            for tag, styp, provs in entries:
                urban = float(states[st].get("urban_share", 0.2))
                urban = URBAN_OVERRIDE.get((st, tag), urban)
                self.regions[(st, tag)] = Region(st, tag, styp, provs, n_all, pop[(st, tag)],
                                                 defs.country(tag)["ratio"], urban, self.sr.info[st])
        for st in own:
            info = self.sr.info[st]
            weight = {t: sum(0.0 if x in info["impassable"] else 5.0 if x in info["prime"] else 1.0
                             for x in self.regions[(st, t)].provs) for t in (e[0] for e in own[st])}
            total = sum(weight.values())
            for t, w in weight.items():
                r = self.regions[(st, t)]
                r.land = w / total if total else r.frac
                r.coastal = bool(r.provs & self.sr.coastal)
        self.tags = sorted({t for _, t in self.regions})
        self.by_tag = collections.defaultdict(list)
        self.by_state = collections.defaultdict(list)
        for k, r in sorted(self.regions.items()):
            self.by_tag[r.tag].append(r)
            self.by_state[r.st].append(r)
        self.markets = collections.defaultdict(list)
        for t in self.tags:
            self.markets[market_of(t)].append(t)
        self.B = collections.defaultdict(collections.Counter)   # (st, tag) -> {(building, variant): levels}
        self.used_cap = collections.Counter()                    # (st, building) -> levels
        self._stats = {}
        self.wf_c = {t: sum(r.wf for r in self.by_tag[t]) for t in self.tags}
        self.pop_c = {t: sum(r.pop for r in self.by_tag[t]) for t in self.tags}
        self.target_jobs = {t: self.wf_c[t] * countries[t]["wage_job_share"] for t in self.tags}
        total_ms = sum(countries[t]["manufacturing_world_share_pct"] for t in self.tags)
        self.ms = {t: countries[t]["manufacturing_world_share_pct"] / total_ms for t in self.tags}
        self.sw = {}
        for t in self.tags:
            w = {r.key: r.pop * (0.08 + r.urban) ** 2 for r in self.by_tag[t]}
            s = sum(w.values())
            self.sw.update({k: v / s for k, v in w.items()})
        self.army = {}      # tag -> {state: {unit type: count}}
        self.navy = {}      # tag -> {ship type: count}
        self.naval_states = {}
        self.policy = {}
        self.jobs_cache = {}
        self.bump = collections.Counter()    # wealth points above the table target, see build_economy

    # ------------------------------------------------------------ building bookkeeping
    def stats(self, tag, b, v=""):
        key = (tag, b, v)
        if key not in self._stats:
            d = self.defs
            pms = d.pick(b, tag, v)
            jobs, inp, out, other = d.flows(b, pms)
            if b == "building_barrack":
                jobs = {"soldiers": 900, "officers": 100}
            urb = d.urbanization(b)
            n = sum(jobs.values())
            self._stats[key] = dict(pms=pms, jobs=dict(jobs), n=n, eff=n + urb * 49, inp=dict(inp), out=dict(out),
                                    other=dict(other), urb=urb, infra=d.infra_use(b), rural=d.is_rural(b))
        return self._stats[key]

    def add(self, key, b, n, v=""):
        if n == 0:
            return
        self.B[key][(b, v)] += n
        if b in CAPPED:
            self.used_cap[(key[0], b)] += n
        if self.B[key][(b, v)] <= 0:
            del self.B[key][(b, v)]
        self.jobs_cache.pop(key, None)

    def set_level(self, key, b, n, v=""):
        self.add(key, b, n - self.B[key].get((b, v), 0), v)

    def uc_levels(self, key):
        tag = key[1]
        return int(sum(lv * self.stats(tag, b, v)["urb"] for (b, v), lv in self.B[key].items()) // 100)

    def jobs(self, key):
        if key not in self.jobs_cache:
            tag = key[1]
            direct = sum(lv * self.stats(tag, b, v)["n"] for (b, v), lv in self.B[key].items())
            self.jobs_cache[key] = direct + self.uc_levels(key) * sum(UC_JOBS.values())
        return self.jobs_cache[key]

    def tag_jobs(self, tag):
        return sum(self.jobs(r.key) for r in self.by_tag[tag])

    def rural_levels(self, key):
        return sum(lv for (b, v), lv in self.B[key].items() if self.stats(key[1], b, v)["rural"])

    def levels(self, key, b):
        return sum(lv for (bb, _), lv in self.B[key].items() if bb == b)

    def job_limit(self, r):
        share = self.C[r.tag]["wage_job_share"]
        most = max(MAX_JOB_SHARE, min(0.94, share + 0.04))
        # A subject stays within reach of the job share of the table: without this, plantations for the world
        # market filled every worker of Liberia, German East Africa or Santo Domingo (82 % against 7-24 %
        # meant). The headroom is still wide: Germany's industry lives off its colonies' raw materials.
        if catalog.COUNTRIES[r.tag]["overlord"] is not None:
            most = min(most, max(share * 2, share + 0.18))
        return r.wf * most

    def capacity(self, r, b, v=""):
        """How many more levels of b fit into the region."""
        s = self.stats(r.tag, b, v)
        room = max(0.0, self.job_limit(r) - self.jobs(r.key))
        n = int(room // max(1.0, s["eff"]))
        if n <= 0:
            return 0
        if b in CAPPED:
            n = min(n, self.sr.cap(r.st, b) - self.used_cap[(r.st, b)])
            # a split state's deposits are divided by land: a sliver does not get all the mines
            n = min(n, int(math.ceil(self.sr.cap(r.st, b) * r.frac)) - self.levels(r.key, b))
        if s["rural"]:
            limit = max(3, int(self.sr.info[r.st]["arable"] * r.frac * 2 + r.wf / 60000))
            n = min(n, limit - self.rural_levels(r.key))
        else:
            n = min(n, 45 - self.levels(r.key, b))
        return max(0, n)

    def allowed(self, r, b, v=""):
        if not self.defs.can_build(b, r.tag):
            return False
        if not r.coastal and self.defs.needs_coast(b):
            return False
        if b in CAPPED:
            return self.sr.cap(r.st, b) > 0
        if self.defs.is_rural(b):
            return b in self.sr.info[r.st]["arable_res"]
        if b == "building_port":
            return r.port
        return True

    def farm_of(self, r):
        res = self.sr.info[r.st]["arable_res_list"]
        return next((x for x in res if x in STAPLE_FARMS), None)

    def weight(self, r, b, v=""):
        t = r.tag
        s = self.stats(t, b, v)
        room = max(0.0, self.job_limit(r) - self.jobs(r.key))
        if b in CAPPED:
            free = max(0, self.sr.cap(r.st, b) - self.used_cap[(r.st, b)])
            w = free ** 0.8 * math.sqrt(room) * (0.03 + math.sqrt(self.ms[t]) * (1 + self.C[t]["industry_mix"].get(MIX_OF.get(b, ""), 3) / 10))
        elif s["rural"]:
            free = max(0.0, self.sr.info[r.st]["arable"] * r.frac - self.rural_levels(r.key)) + 1
            w = free * math.sqrt(room) * (0.15 + self.C[t]["wage_job_share"])
        else:
            mix = self.C[t]["industry_mix"].get(MIX_OF.get(b, ""), 5)
            w = (self.ms[t] + 0.00005) * (0.2 + mix / 10) * self.sw[r.key]
        if self.tag_jobs_cached(t) > self.target_jobs[t] * 1.05 + 20000:
            w *= 0.08
        return w

    def tag_jobs_cached(self, t):
        return self._tag_jobs.get(t, 0)

    # ------------------------------------------------------------ military
    def plan_military(self):
        d = self.defs
        self._tag_jobs = {}
        for tag in self.tags:
            men = self.C[tag]["army_peacetime_personnel"]
            battalions = int(round(men * ARMY_SCALE / 1000.0))
            if men >= 500:
                battalions = max(1, battalions)
            self.set_army(tag, battalions)
            self.plan_navy(tag)

    def unit_mix(self, tag, battalions):
        d = self.defs
        tier = catalog.COUNTRIES[tag]["tech_tier"]

        def first(kind, *names):
            return next((n for n in names if d.unit_ok(kind, n, tag)), None)

        inf = first("unit", *(["combat_unit_type_squad_infantry"] if tier <= 2 else []),
                    *(["combat_unit_type_trench_infantry"] if tier <= 3 else []), "combat_unit_type_line_infantry")
        art = first("unit", *(["combat_unit_type_siege_artillery"] if tier <= 2 else []),
                    "combat_unit_type_shrapnel_artillery")
        tank = first("unit", "combat_unit_type_light_tanks") if tag in TANK_POWERS else None
        mix = collections.Counter()
        n_art = int(round(battalions * (0.16 if tier <= 2 else 0.10 if tier == 3 else 0.05))) if art else 0
        n_tank = int(round(battalions * TANK_POWERS.get(tag, 0))) if tank else 0
        if n_art:
            mix[art] = n_art
        if n_tank:
            mix[tank] = n_tank
        if battalions - n_art - n_tank > 0:
            mix[inf] = battalions - n_art - n_tank
        return mix

    def barracks_limit(self, tag):
        return int(sum(float(get(get(self.defs.laws[x], "modifier", []), "state_building_barrack_max_level_add", 0) or 0)
                       for x in self.defs.country(tag)["laws"]))

    def set_army(self, tag, battalions):
        """Barracks in the incorporated states (all states for a colony) by population."""
        regs = self.by_tag[tag]
        home = [r for r in regs if r.inc] or regs
        big = [r for r in home if r.pop > 0.02 * sum(x.pop for x in home)] or home
        w = {r.key: r.pop * (1.6 if r.capital else 1.0) for r in big}
        most = self.barracks_limit(tag)
        plan = apportion(battalions, w, caps={k: most for k in w})
        rest = battalions - sum(plan.values())
        if rest > 0:                       # the big states are full: use the small ones too
            others = {r.key: r.pop for r in regs if r.key not in w}
            plan.update(apportion(rest, others, caps={k: most for k in others}))
        battalions = sum(plan.values())
        for r in regs:
            self.set_level(r.key, "building_barrack", plan.get(r.key, 0))
        units = self.unit_mix(tag, battalions)
        # spread every unit type over the barracks in proportion to their size
        self.army[tag] = collections.defaultdict(collections.Counter)
        left = dict(plan)
        for utype, count in sorted(units.items(), key=lambda x: x[1]):
            share = apportion(count, {k: v for k, v in left.items() if v > 0}, caps=left)
            for k, n in share.items():
                if n:
                    self.army[tag][k[0]][utype] += n
                    left[k] -= n

    def plan_navy(self, tag):
        d = self.defs
        t = self.C[tag].get("navy") or {}
        ships = collections.Counter()

        def put(count, *names):
            name = next((n for n in names if d.unit_ok("ship", n, tag)), None)
            if name and count > 0:
                ships[name] += count

        put(t.get("battleship", 0), "ship_type_super_dreadnought", "ship_type_dreadnought",
            "ship_type_pre_dreadnought", "ship_type_coastal_defense_ship")
        put(t.get("carrier", 0), "ship_type_aircraft_carrier")
        cruisers = t.get("cruiser", 0)
        heavy = int(round(cruisers * 0.35))
        put(heavy, "ship_type_armored_cruiser", "ship_type_light_cruiser")
        put(cruisers - heavy, "ship_type_light_cruiser", "ship_type_armored_cruiser")
        put(t.get("destroyer", 0), "ship_type_destroyer", "ship_type_torpedo_boat_destroyer", "ship_type_torpedo_boat")
        put(t.get("submarine", 0), "ship_type_submarine")
        if t.get("destroyer", 0) >= 20:
            put(int(round(t["destroyer"] / 12)), "ship_type_troop_ship", "ship_type_early_troop_ship")
        regs = self.by_tag[tag]
        for r in regs:
            self.set_level(r.key, "building_naval_administration", 0)
        if not ships:
            self.navy.pop(tag, None)
            return
        bases = [r for r in regs if r.port and r.st in self.C[tag].get("naval_base_states", [])]
        bases = bases or [r for r in regs if r.port and r.capital] or sorted([r for r in regs if r.port], key=lambda r: -r.pop)[:2]
        if not bases or not d.can_build("building_naval_administration", tag):
            self.navy.pop(tag, None)
            return
        crew = sum(n * self.crew(s) for s, n in ships.items())
        levels = max(1, int(math.ceil(crew * 1.1 / 1000.0)))
        order = self.C[tag].get("naval_base_states", [])
        bases.sort(key=lambda r: order.index(r.st) if r.st in order else 99)
        # a base cannot man more levels than a fifth of its own people (Gibraltar): the rest goes elsewhere
        room = {r.key: max(1, int(r.wf * 0.2 / 1000)) for r in bases}
        plan = apportion(levels, {r.key: (2.0 if i == 0 else 1.0) for i, r in enumerate(bases)}, caps=room)
        rest = levels - sum(plan.values())
        if rest > 0:
            plan[max(bases, key=lambda r: r.pop).key] += rest
        for k, n in plan.items():
            self.set_level(k, "building_naval_administration", n)
        self.navy[tag] = ships
        self.naval_states[tag] = [r.st for r in bases]

    def crew(self, ship):
        block = self.defs.ships[ship]
        for k, _, v in block:
            if k == "modifier":
                return float(get(v, "ship_crew_max_add", 200))
        return 200.0

    def military_goods(self, tag):
        goods = collections.Counter()
        for st, units in self.army.get(tag, {}).items():
            for utype, n in units.items():
                for k, _, v in self.defs.units[utype]:
                    if k == "upkeep_modifier":
                        for m, _, val in v:
                            if m.startswith("goods_input_"):
                                goods[m[12:-4]] += float(val) * n
        for ship, n in self.navy.get(tag, {}).items():
            for k, _, v in self.defs.ships[ship]:
                if k == "materiel_goods":
                    for m, _, val in v:
                        goods[m[12:-4]] += float(val) * n
        return +goods

    # ------------------------------------------------------------ demand and supply
    def package(self, wealth):
        return self.defs.buy[int(clamp(round(wealth), 1, max(self.defs.buy)))]

    def sol(self, tag):
        """Wealth level of wage earners at the start: the table target plus what full employment needs."""
        return self.C[tag]["sol_target"] + self.bump[tag]

    def pop_demand(self, tag):
        sol = self.sol(tag)
        wage_units = peas_units = 0.0
        for r in self.by_tag[tag]:
            wage = r.wf * self.C[tag]["wage_job_share"]
            rest = r.wf - wage
            mult = 1 + 0.5 * (1.0 / r.ratio - 1)
            wage_units += wage * mult
            peas_units += rest * mult * 0.05
        out = collections.Counter()
        peasant_sol = self.C[tag]["sol_target"] - 3
        for units, strata in ((wage_units, ((sol - 1, .80), (sol + 5, .16), (sol + 14, .04))), (peas_units, ((peasant_sol, 1.0),))):
            for wealth, share in strata:
                for need, value in self.package(wealth).items():
                    money = value * units * share / 10000.0
                    for good, part in SPLIT.get(need, {}).items():
                        out[good] += money * part / self.defs.goods[good] * POP_DEMAND
        return out

    def flows_of(self, tag):
        """(supply, industrial demand) of one country from its buildings, urban centres and peasants."""
        sup, dem = collections.Counter(), collections.Counter()
        for r in self.by_tag[tag]:
            k = r.key
            for (b, v), lv in self.B[k].items():
                s = self.stats(tag, b, v)
                use = 0.4 if b == "building_construction_sector" else 1.0
                for g, x in s["inp"].items():
                    dem[g] += x * lv * use
                for g, x in s["out"].items():
                    sup[g] += x * lv
            uc = self.uc_levels(k)
            _, uc_in, uc_out, _ = self.defs.flows("building_urban_center", self.defs.default_pms("building_urban_center", tag))
            for g, x in uc_in.items():
                dem[g] += x * uc
            for g, x in uc_out.items():
                sup[g] += x * uc
            sub = max(0.0, r.wf - max(self.jobs(k), r.wf * self.C[tag]["wage_job_share"])) / SUBS_PER_LEVEL
            for g, x in SUBSISTENCE_OUTPUT.items():
                sup[g] += x * sub
        return sup, dem

    def market_state(self, m):
        sup, dem, pdem, mil = (collections.Counter() for _ in range(4))
        for tag in self.markets[m]:
            s, d = self.flows_of(tag)
            for g, x in s.items():
                sup[g] += x
            for g, x in d.items():
                dem[g] += x
            for g, x in self.pop_demand(tag).items():
                pdem[g] += x
            for g, x in self.military_goods(tag).items():
                mil[g] += x
        return sup, dem, pdem, mil

    def manufacture_factor(self, m):
        ms = sum(self.ms[t] for t in self.markets[m])
        value = {t: 0.0 for t in self.tags}
        for t in self.tags:
            sol = self.C[t]["sol_target"]
            jobs = self.target_jobs[t]
            value[t] = jobs * sum(self.package(sol - 1).values()) + (self.wf_c[t] - jobs) * 0.05 * sum(self.package(sol - 3).values())
        share = sum(value[t] for t in self.markets[m]) / sum(value.values())
        return clamp((ms / share) ** 0.5 if share else 1.0, 0.85, 1.25)

    def targets(self, m, dem, pdem, mil, mf):
        t = collections.Counter()
        for g in set(dem) | set(pdem) | set(mil):
            f = mf if g in CONSUMER else 0.8 if g in LUXURY else 1.0
            t[g] = dem[g] * 1.08 + pdem[g] * f + mil[g] * 1.15
        t["merchant_marine"] += self.overseas_shipping(m)
        return t

    def overseas_shipping(self, m):
        """Merchant marine used by the port connections of overseas possessions (a tenth of their
        infrastructure use)."""
        use = 0.0
        for tag in self.markets[m]:
            if tag != m and catalog.COUNTRIES[tag]["subject_type"] in OVERSEAS_SUBJECTS:
                for r in self.by_tag[tag]:
                    use += sum(lv * self.stats(tag, b, v)["infra"] for (b, v), lv in self.B[r.key].items())
        return 0.1 * use

    # ------------------------------------------------------------ balancing
    def candidates(self, m, b, v, good, adding=True):
        out = []
        for tag in self.markets[m]:
            if b != "FARM" and not self.defs.can_build(b, tag):
                continue
            if b == "building_mendelejew_synthetic_rubber_factory" and m not in SYNTHETIC_RUBBER:
                continue
            for r in self.by_tag[tag]:
                bb = self.farm_of(r) if b == "FARM" else b
                if bb is None:
                    continue
                if adding:
                    # one building per region: never a second entry of it with other production methods
                    if any(b2 == bb and n2 and self.stats(tag, bb, v2)["pms"] != self.stats(tag, bb, v)["pms"]
                           for (b2, v2), n2 in self.B[r.key].items()):
                        continue
                    if not self.allowed(r, bb, v):
                        continue
                    if self.stats(tag, bb, v)["out"].get(good, 0) <= 0:
                        continue
                    cap = self.capacity(r, bb, v)
                    if cap <= 0:
                        continue
                    out.append((r, bb, cap))
                else:
                    lv = self.B[r.key].get((bb, v), 0)
                    if lv > 0 and self.stats(tag, bb, v)["out"].get(good, 0) > 0:
                        out.append((r, bb, lv))
        return out

    def adjust(self, m, good, producers, gap, targets, sup):
        target = targets[good]
        if gap > 0:
            for b, v in producers:
                cands = self.candidates(m, b, v, good)
                if not cands:
                    continue
                weights = {i: self.weight(r, bb, v) for i, (r, bb, cap) in enumerate(cands)}
                tot = sum(weights.values())
                if tot <= 0:
                    continue
                out = sum(self.stats(r.tag, bb, v)["out"][good] * weights[i] for i, (r, bb, cap) in enumerate(cands)) / tot
                if gap <= max(0.2 * out, 0.05 * target):
                    return
                n = max(1, int(gap / out * 0.55))
                caps = {i: cap for i, (_, _, cap) in enumerate(cands)}
                # keep only the best places so that levels are not sprinkled one by one over the world
                best = dict(sorted(weights.items(), key=lambda x: -x[1])[:max(6, n // 2)])
                plan = apportion(n, best, caps=caps)
                added = 0
                for i, k in plan.items():
                    r, bb, _ = cands[i]
                    k = min(k, self.capacity(r, bb, v))
                    if k > 0:
                        self.add(r.key, bb, k, v)
                        added += k
                if added >= n * 0.8:
                    return
                gap -= added * out
        else:
            for b, v in producers[:1] if good not in ("dye", "fabric") else producers:
                if PRIMARY.get((b, v), good) != good:
                    continue
                cands = self.candidates(m, b, v, good, adding=False)
                cands = [c for c in cands if all(sup[o] >= targets[o] * 0.95 for o in self.stats(c[0].tag, c[1], v)["out"]
                                                  if o != good and self.stats(c[0].tag, c[1], v)["out"][o] > 0 and o in targets)]
                if not cands:
                    continue
                out = sum(self.stats(r.tag, bb, v)["out"][good] * lv for r, bb, lv in cands) / sum(lv for _, _, lv in cands)
                excess = -gap
                if excess <= max(0.6 * out, 0.2 * target):
                    return
                n = max(1, int(excess / out * 0.5))
                plan = apportion(n, {i: lv for i, (_, _, lv) in enumerate(cands)}, caps={i: lv for i, (_, _, lv) in enumerate(cands)})
                for i, k in plan.items():
                    r, bb, _ = cands[i]
                    self.add(r.key, bb, -k, v)
                return

    def balance(self, rounds):
        factors = {m: self.manufacture_factor(m) for m in self.markets}
        for it in range(rounds):
            if it % 3 == 0:
                self.local_buildings()
            self._tag_jobs = {t: self.tag_jobs(t) for t in self.tags}
            for m in sorted(self.markets):
                sup, dem, pdem, mil = self.market_state(m)
                target = self.targets(m, dem, pdem, mil, factors[m])
                for good, producers in PRODUCERS:
                    gap = target[good] - sup[good]
                    if abs(gap) < 0.01:
                        continue
                    self.adjust(m, good, producers, gap, target, sup)

    # ------------------------------------------------------------ infrastructure, ports, power
    def pop_infra(self, r):
        techs = self.defs.country(r.tag)["techs"]
        add = cap = 0.0
        for t in techs:
            for k, _, v in self.defs.techs.get(t, []):
                if k == "modifier":
                    add += float(get(v, "state_infrastructure_from_population_add", 0) or 0)
                    cap += float(get(v, "state_infrastructure_from_population_max_add", 0) or 0)
        mult = 1.0
        if self.sr.info[r.st]["naval"]:
            cap += 10
            mult += 0.05
        if r.capital:
            cap += 20
            mult += 0.1
        return min(r.pop / 100000.0 * add * mult, cap) if add else 0.0

    def local_demand(self, r, good):
        """Units of a local good (electricity, transportation) used in one region."""
        tag, k = r.tag, r.key
        need = sum(lv * self.stats(tag, b, v)["inp"].get(good, 0) for (b, v), lv in self.B[k].items())
        sol = self.sol(tag)
        wage = r.wf * self.C[tag]["wage_job_share"]
        units = wage * (1 + 0.5 * (1.0 / r.ratio - 1))
        for name, value in self.package(sol - 1).items():
            part = SPLIT.get(name, {}).get(good, 0)
            need += value * units / 10000.0 * part / self.defs.goods[good] * POP_DEMAND
        return need

    def local_buildings(self):
        d = self.defs
        for r in self.regions.values():
            k, tag = r.key, r.tag
            jobs = self.jobs(k)
            tier = catalog.COUNTRIES[tag]["tech_tier"]
            # ports
            port = self.levels(k, "building_port")
            if r.port and d.can_build("building_port", tag) and (r.capital or (jobs > 300000 and r.pop > 5_000_000)):
                port = max(port, 1)
            self.set_level(k, "building_port", port)
            # power: what the region's own factories consume
            power = 0
            if d.can_build("building_power_plant", tag):
                need = self.local_demand(r, "electricity")
                heavy = sum(lv for (b, v), lv in self.B[k].items() if b in MIX_OF and MIX_OF[b] not in ("coal", "iron", "oil", "electricity"))
                out = self.stats(tag, "building_power_plant")["out"].get("electricity", 0)
                if out > 0:
                    power = int(math.ceil(need / out - 0.2))
                if tier <= 2 and heavy >= 20:
                    power = max(power, int(round(heavy / 40)))
                power = min(power, 30, int(r.wf * 0.15 / 1000))
            self.set_level(k, "building_power_plant", power)
            # railway: infrastructure for what is built here
            rail = 0
            if d.can_build("building_railway", tag):
                usage = sum(lv * self.stats(tag, b, v)["infra"] for (b, v), lv in self.B[k].items()
                            if b != "building_railway") + 2 * self.uc_levels(k)
                s = self.stats(tag, "building_railway")
                per = s["other"].get("state_infrastructure_add", 20)
                have = 3 + self.pop_infra(r) + port * self.stats(tag, "building_port")["other"].get("state_infrastructure_add", 3) if port else 3 + self.pop_infra(r)
                rail = int(math.ceil(max(0.0, usage * 1.1 - have) / per))
                out = s["out"].get("transportation", 0)
                if out > 0:
                    need = self.local_demand(r, "transportation") - 2 * self.uc_levels(k)
                    rail = max(rail, int(math.ceil(need / out - 0.25)))
                rail = min(rail, 60, int(r.wf * 0.12 / 1000))
            self.set_level(k, "building_railway", rail)

    # ------------------------------------------------------------ government and services
    def government_fixed(self):
        d = self.defs
        for tag in self.tags:
            regs = self.by_tag[tag]
            c = self.C[tag]
            home = [r for r in regs if r.inc] or regs
            pop_m = sum(r.pop for r in home) / 1e6
            weights = {r.key: r.pop * (0.05 + r.urban) * (2.5 if r.capital else 1) for r in home}
            jobs_m = self.target_jobs[tag] / 1e6
            if d.can_build("building_university", tag):
                n = int(round(pop_m * c["literacy"] ** 2 / 3.0))
                if pop_m >= 1.5:
                    n = max(1, n)
                n = min(n, 35)
                for k, x in apportion(n, weights, caps={r.key: min(8, int(r.wf * 0.1 / 1000)) for r in home}).items():
                    self.set_level(k, "building_university", x)
            if d.can_build("building_construction_sector", tag):
                n = int(round(jobs_m * 1.2))
                if jobs_m >= 0.3:
                    n = max(1, n)
                n = min(n, 45)
                for k, x in apportion(n, weights, caps={r.key: min(10, int(r.wf * 0.15 / 1000)) for r in home}).items():
                    self.set_level(k, "building_construction_sector", x)
            # trade centres
            n = int(clamp(round(jobs_m / 0.6), 1 if jobs_m > 0.2 else 0, 40))
            ports = [r for r in regs if r.port]
            if n and ports and d.can_build("building_trade_center", tag):
                w = {r.key: r.pop * (0.05 + r.urban) ** 2 * (3 if r.capital else 1) for r in ports}
                w = dict(sorted(w.items(), key=lambda x: -x[1])[:10])
                for k, x in apportion(n, w, caps={k: min(8, int(self.regions[k].wf * 0.1 / 1000)) for k in w}).items():
                    self.set_level(k, "building_trade_center", x)

    def institution_levels(self, tag):
        return politics.institution_levels().get(tag, {})

    def bureaucracy_need(self, tag):
        inc = [r for r in self.by_tag[tag] if r.inc]
        if not inc:
            return 0.0
        pop_cost = 4 * sum(r.pop for r in inc) / 100000.0
        mult = 1.0
        for law in self.defs.country(tag)["laws"]:
            mod = get(self.defs.laws[law], "modifier", [])
            mult += float(get(mod, "state_bureaucracy_population_base_cost_factor_mult", 0) or 0)
        inst = sum(self.institution_levels(tag).values()) * pop_cost / 4.0
        owned = sum(lv for r in self.by_tag[tag] for (b, v), lv in self.B[r.key].items() if b in GOVERNMENT_BUILDINGS)
        return 10 * len(inc) + pop_cost * mult + inst * INSTITUTION_COST + owned

    def administration(self):
        d = self.defs
        b = "building_government_administration"
        calibrated = admin_levels()
        for tag in self.tags:
            if not d.can_build(b, tag):
                continue
            regs = self.by_tag[tag]
            inc = [r for r in regs if r.inc]
            s = self.stats(tag, b)
            out = s["other"].get("country_bureaucracy_add", 50)
            tax_out = s["other"].get("state_tax_capacity_add", 10) or 10
            need = self.bureaucracy_need(tag)
            # a poor administration costs more than the taxes it would bring in: leave a deficit there
            cover_need = {1: 1.08, 2: 1.0, 3: 0.75}.get(catalog.COUNTRIES[tag]["tech_tier"], 0.6)
            if catalog.COUNTRIES[tag]["subject_type"] in ("colony", "protectorate"):
                cover_need *= 0.85
            total = max(0, int(math.ceil((need * cover_need - 100) / out)))
            if tag in calibrated:
                total = calibrated[tag]
            if not inc:
                cap = next((r for r in regs if r.capital), max(regs, key=lambda r: r.pop))
                total = max(total, 1) if self.pop_c[tag] > 300000 else total
                self.set_level(cap.key, b, min(total, int(cap.wf * 0.1 / 1000)))
                continue
            plan = apportion(total, {r.key: r.pop for r in inc})
            cover = 0.4 if catalog.COUNTRIES[tag]["tech_tier"] <= 2 else 0.25   # some tax waste, as in vanilla
            base = 100 + 25 * sum(1 for t in d.country(tag)["techs"]
                                  for k, _, v in d.techs.get(t, []) if k == "modifier" and get(v, "state_tax_capacity_add"))
            for r in inc:
                by_tax = int(math.ceil(max(0.0, r.pop / 10000.0 * cover - base) / tax_out))
                if tag in calibrated:
                    by_tax = 0       # the measured level already covers the taxes
                n = max(plan.get(r.key, 0), by_tax)
                n = min(n, 100, int(r.wf * 0.08 / 1000))
                if r.capital:
                    n = max(n, 1 if r.wf > 30000 else 0)
                self.set_level(r.key, b, n)

    # ------------------------------------------------------------ main loop
    def build_economy(self):
        self.government_fixed()
        self.administration()
        for (st, tag, b), n in FIXED_INDUSTRY.items():
            if (st, tag) not in self.regions or not self.defs.can_build(b, tag):
                raise SystemExit(f"FIXED_INDUSTRY: {b} cannot be built by {tag} in {st}")
            self.add((st, tag), b, n, "export")
        self.balance(BALANCE_ROUNDS)
        # Where the jobs of the table are not reached, demand is what limits them: wage earners then start
        # richer (the production they stand for pays for it), within a few points of the table target.
        for _ in range(6):
            for tag in self.tags:
                ratio = self.tag_jobs(tag) / max(1.0, self.target_jobs[tag])
                share = self.C[tag]["wage_job_share"]
                limit = 5 if share >= 0.4 or catalog.COUNTRIES[tag]["overlord"] is None else 3
                if ratio < 0.86:
                    self.bump[tag] = min(limit, self.bump[tag] + max(1, int(round((0.9 - ratio) * 5))))
            self.balance(8)
        for _ in range(2):
            self.export_industry()
            self.balance(10)
        self.dockyards()
        self.world_shortfalls()
        self.balance(6)
        self.administration()
        self.balance(12)
        self.local_buildings()

    def export_industry(self):
        """Manufacturers whose market does not occupy their workers produce for the world market. These
        levels carry the variant "export": same methods, but the balance never takes them away."""
        # no shipyards or car works here: steamers and automobiles have next to no buyers beyond what the
        # balance already builds, and a glut would only make those factories shed their workers
        goods = ("building_textile_mill", "building_tooling_workshop", "building_steel_mill",
                 "building_motor_industry", "building_chemical_plant", "building_food_industry",
                 "building_furniture_manufactory", "building_paper_mill", "building_glassworks",
                 "building_arms_industry")
        for tag in self.tags:
            c = self.C[tag]
            sovereign = catalog.COUNTRIES[tag]["overlord"] is None and not catalog.COUNTRIES[tag].get("condominium")
            if not sovereign and (c["wage_job_share"] < 0.3 or c["manufacturing_world_share_pct"] < 0.5):
                continue
            gap = self.target_jobs[tag] * 0.9 - self.tag_jobs(tag)
            if gap <= 0:
                continue
            weights = {b: c["industry_mix"].get(MIX_OF[b], 3) for b in goods if self.defs.can_build(b, tag)}
            if not weights:
                continue
            # roughly half of the gap: the inputs these factories need bring the rest
            total = int(gap * 0.65 / 6000)
            for b, n in sorted(apportion(total, weights).items()):
                cands = []
                for r in self.by_tag[tag]:
                    if any(b2 == b and k2 and self.stats(tag, b, v2)["pms"] != self.stats(tag, b, "export")["pms"]
                           for (b2, v2), k2 in self.B[r.key].items()):
                        continue
                    cap = self.capacity(r, b, "export")
                    if cap > 0:
                        cands.append((r, cap))
                w = {i: self.sw[r.key] for i, (r, _) in enumerate(cands)}
                for i, k in apportion(n, w, caps={i: cap for i, (_, cap) in enumerate(cands)}).items():
                    r = cands[i][0]
                    k = min(k, self.capacity(r, b, "export"))
                    if k > 0:
                        self.add(r.key, b, k, "export")

    def dockyards(self):
        """Every navy gets shipyards at home (one level per 40 ships) to keep its ships in repair."""
        for tag, ships in sorted(self.navy.items()):
            b = "building_shipyard"
            if not self.defs.can_build(b, tag):
                continue
            want = max(1, int(round(sum(ships.values()) / 40.0))) - sum(self.levels(r.key, b) for r in self.by_tag[tag])
            if want <= 0:
                continue
            cands = [(r, self.capacity(r, b, "export")) for r in self.by_tag[tag] if r.coastal and r.inc
                     and not any(bb == b and n and self.stats(tag, b, v)["pms"] != self.stats(tag, b, "export")["pms"]
                                 for (bb, v), n in self.B[r.key].items())]
            cands = [(r, c) for r, c in cands if c > 0]
            cands.sort(key=lambda x: (not x[0].port, -self.sw[x[0].key]))
            for r, cap in cands:
                n = min(want, cap, 4)
                self.add(r.key, b, n, "export")
                want -= n
                if want <= 0:
                    break

    def world_shortfalls(self):
        """Raw materials some markets cannot produce themselves have to come from the others: add the
        world's shortfall where there are deposits or land (variant "export", kept by the balance)."""
        goods = ("oil", "rubber", "coal", "iron", "sulfur", "lead", "copper", "commonores", "fabric", "hardwood", "wood")
        for good in goods:
            short = spare = 0.0
            factors = {m: self.manufacture_factor(m) for m in self.markets}
            for m in self.markets:
                sup, dem, pdem, mil = self.market_state(m)
                gap = self.targets(m, dem, pdem, mil, factors[m])[good] - sup[good]
                if gap > 0:
                    short += gap
                else:
                    spare -= gap
            gap = short - 0.6 * spare
            if gap <= 0:
                continue
            producers = dict(PRODUCERS)[good]
            for b, v in producers:
                if b == "building_mendelejew_synthetic_rubber_factory":
                    continue
                variant = "hardwood" if v == "hardwood" else "export"
                cands = []
                for r in self.regions.values():
                    if not self.defs.can_build(b, r.tag) or not self.allowed(r, b, variant):
                        continue
                    if self.stats(r.tag, b, variant)["out"].get(good, 0) <= 0:
                        continue
                    if any(b2 == b and k and self.stats(r.tag, b, v2)["pms"] != self.stats(r.tag, b, variant)["pms"]
                           for (b2, v2), k in self.B[r.key].items()):
                        continue
                    cap = self.capacity(r, b, variant)
                    if cap > 0:
                        cands.append((r, cap))
                if not cands:
                    continue
                w = {i: self.weight(r, b, variant) for i, (r, _) in enumerate(cands)}
                out = sum(self.stats(r.tag, b, variant)["out"][good] for r, _ in cands) / len(cands)
                plan = apportion(int(gap / out), dict(sorted(w.items(), key=lambda x: -x[1])[:60]),
                                 caps={i: cap for i, (_, cap) in enumerate(cands)})
                for i, k in plan.items():
                    r = cands[i][0]
                    k = min(k, self.capacity(r, b, variant))
                    if k > 0:
                        self.add(r.key, b, k, variant)
                        gap -= k * self.stats(r.tag, b, variant)["out"][good]
                if gap <= 0:
                    break

    # ------------------------------------------------------------ budget
    def tax_coverage(self, r):
        """Share of a state's taxes that its capacity (base, technology, administration) can collect."""
        if not r.inc:
            return 0.6
        techs = sum(float(get(v, "state_tax_capacity_add", 0) or 0) for t in self.defs.country(r.tag)["techs"]
                    for k, _, v in self.defs.techs.get(t, []) if k == "modifier")
        admin = self.levels(r.key, "building_government_administration")
        cap = 100 + techs
        if admin:
            cap += admin * self.stats(r.tag, "building_government_administration")["other"].get("state_tax_capacity_add", 10)
        if r.capital:
            cap *= 1.25
        return clamp(cap / max(1.0, r.pop / 10000.0), 0.05, 1.0)

    def budget(self, tag, tax=None, gov="medium", mil="medium"):
        import econ_write
        d = self.defs
        price = d.goods
        tax = tax or "medium"
        value_private = value_sub = goods_gov = state_profit = 0.0
        covered = covered_all = 0.0
        weighted = weighted_gov = weighted_mil = 0.0
        sailors = 0
        for r in self.by_tag[tag]:
            k = r.key
            cov = self.tax_coverage(r)
            covered += cov * r.pop
            covered_all += r.pop
            for (b, v), lv in self.B[k].items():
                s = self.stats(tag, b, v)
                inp = sum(price[g] * x for g, x in s["inp"].items()) * lv
                out = sum(price[g] * x for g, x in s["out"].items()) * lv
                jw = sum(WAGE_WEIGHT.get(p, 1) * n for p, n in s["jobs"].items()) * lv
                if b in ("building_barrack", "building_naval_administration"):
                    weighted_mil += jw
                elif b in GOVERNMENT_BUILDINGS:
                    weighted_gov += jw
                    goods_gov += inp * (0.4 if b == "building_construction_sector" else 1.0)
                else:
                    value_private += out - inp
                    weighted += jw
                    parts = econ_write.owners(self, r, b, lv)
                    state = sum(x[3] for x in parts if x[0] == "country") / float(lv)
                    state_profit += state * max(0.0, out - inp) * 0.4
            uc = self.uc_levels(k)
            value_private += uc * (15 * price["services"] + 2 * price["transportation"])
            weighted += uc * sum(WAGE_WEIGHT[p] * n for p, n in UC_JOBS.items())
            peasants = max(0.0, r.wf - self.jobs(k))
            sub = peasants / SUBS_PER_LEVEL
            value_sub += sub * sum(price[g] * x for g, x in SUBSISTENCE_OUTPUT.items())
        value_private = max(value_private, 0.0)
        # weekly wage of one weighted worker: wages take about half of the value added
        wage = 0.5 * value_private / weighted if weighted else 0.05
        wage = clamp(wage, 0.04, 0.4)
        gov_exp = wage * weighted_gov * WAGE_MULT[gov] + goods_gov
        goods = self.military_goods(tag)
        mil_goods = sum(price[g] * x for g, x in goods.items())
        mil_exp = wage * weighted_mil * WAGE_MULT[mil] + mil_goods
        social = self.institution_levels(tag).get("institution_social_security", 0)
        welfare = social * 0.006 * value_private
        gdp = 52 * (value_private + value_sub)
        pct = self.C[tag]["treasury_pct_gdp"]
        interest = max(0.0, -pct / 100.0) * gdp * 0.05 / 52
        expense = gov_exp + mil_exp + welfare + interest
        law = d.country(tag)["law"].get("taxation", "law_per_capita_based_taxation")
        rate = TAX_RATE[law] * TAX_MULT[tax]
        head_tax = law in ("law_per_capita_based_taxation", "law_land_based_taxation")
        taxable = value_private + (0.7 if head_tax else 0.35) * value_sub
        coverage = covered / covered_all if covered_all else 1.0
        income = rate * taxable * coverage + 0.035 * value_private + state_profit   # plus tariffs, state dividends
        return dict(income=income, expense=expense, gdp=gdp, gov=gov_exp, gov_goods=goods_gov, mil=mil_exp, mil_goods=mil_goods, welfare=welfare,
                    interest=interest, wage=wage, value=value_private, sub=value_sub, coverage=coverage)

    def subject_transfers(self):
        """Overlords receive part of their subjects' income."""
        share = {"colony": 0.15, "puppet": 0.1, "protectorate": 0.08, "dominion": 0.05, "crown_land": 0.05,
                 "vassal": 0.1, "personal_union": 0.05, "tributary": 0.05}
        out = collections.Counter()
        for tag in self.tags:
            d = catalog.COUNTRIES[tag]
            if d["overlord"]:
                b = self.budget(tag)
                out[d["overlord"]] += share.get(d["subject_type"], 0) * b["income"]
                out[tag] -= share.get(d["subject_type"], 0) * b["income"]
        return out

    def settle_budgets(self):
        self.cut = {}
        for _ in range(3):
            transfers = self.subject_transfers()
            changed = False
            for tag in self.tags:
                choice = None
                for tax, gov, mil in (("medium", "medium", "medium"), ("high", "medium", "medium"),
                                      ("high", "medium", "low"), ("very_high", "medium", "low"),
                                      ("very_high", "low", "low")):
                    b = self.budget(tag, tax, gov, mil)
                    b["income"] += transfers[tag]
                    choice = (tax, gov, mil, b)
                    if b["income"] >= b["expense"] * (1.05 if tax in ("medium", "high") else 0.97):
                        break
                tax, gov, mil, b = choice
                self.policy[tag] = choice
                battalions = sum(self.levels(r.key, "building_barrack") for r in self.by_tag[tag])
                if b["expense"] > b["income"] * 1.05 and battalions > 1:
                    per = b["mil"] / max(1.0, battalions)
                    drop = int(math.ceil((b["expense"] - b["income"] * 1.02) / max(per, 1.0)))
                    floor = ARMY_FLOOR_GREAT if catalog.COUNTRIES[tag]["overlord"] is None and tag != "GJJ" else ARMY_FLOOR_OTHER
                    table = int(round(self.C[tag]["army_peacetime_personnel"] * ARMY_SCALE / 1000.0))
                    new = max(1, int(round(table * floor)), battalions - drop)
                    if new < battalions:
                        self.cut.setdefault(tag, battalions)
                        self.set_army(tag, new)
                        changed = True
            if not changed:
                break
            self.administration()
            self.balance(8)
            self.local_buildings()

    # ------------------------------------------------------------ land
    def settle_land(self):
        """arable_land high enough to hold every worker without a wage job as a peasant."""
        self.arable = {}
        self.unemployed = {}
        for st, regs in self.by_state.items():
            info = self.sr.info[st]
            need = []
            for r in regs:
                reserve = 0.0
                if r.inc:
                    for law in self.defs.country(r.tag)["laws"]:
                        mod = get(self.defs.laws[law], "modifier", [])
                        reserve = max(reserve, float(get(mod, "state_minimum_incorporated_subsistence_arable_land_add", 0) or 0))
                rural = self.rural_levels(r.key)
                peasants = max(0.0, r.wf - self.jobs(r.key))
                lv = rural + math.ceil(peasants * 1.02 / SUBS_PER_LEVEL)
                if reserve and reserve < 1:
                    lv = max(lv, int(math.ceil(rural / (1 - reserve))))
                need.append((r, lv))
            # A split state's land is divided by passable provinces, prime land counting five times (r.land;
            # checked against the per-part arable_land the game reports). Enough for every part, but a holder
            # with few provinces and many people may not multiply the state's land without end (Northern
            # Manchuria 2856, Peking 3707): a sliver decides only up to SLIVER_CEILING, above that the state
            # gets ARABLE_SLACK times what all holders need together. Below the ceiling it does decide, else
            # its few thousand people show 30 % unemployment.
            wanted = [(int(math.ceil(lv / (r.land or r.frac))), r) for r, lv in need]
            total = sum(lv for _, lv in need)
            decide = [w for w, r in wanted
                      if r.land >= TINY_SHARE or w <= SLIVER_CEILING or len(self.by_tag[r.tag]) == 1]
            value = max([info["arable"], min(max(w for w, _ in wanted), int(total * ARABLE_SLACK) + 10)] + decide)
            self.arable[st] = value
            for r, lv in need:
                share = value * (r.land or r.frac)
                rural = self.rural_levels(r.key)
                hold = max(0.0, share - rural) * SUBS_PER_LEVEL
                self.unemployed[r.key] = max(0.0, r.wf - self.jobs(r.key) - hold)

    # ------------------------------------------------------------ output
    def write(self):
        import econ_write
        econ_write.write_all(self)

    def report(self):
        import econ_write
        econ_write.report(self)


URBAN_OVERRIDE = {("STATE_BEIJING", "GJJ"): 0.65, ("STATE_ZHILI", "GJJ"): 0.65, ("STATE_SHANDONG", "GBR"): 0.35,
                  ("STATE_SINAI", "EGY"): 0.65, ("STATE_ZHEJIANG", "IEA"): 0.3, ("STATE_UPPER_ANDALUSIA", "GBR"): 0.95,
                  ("STATE_NEW_YORK", "USA"): 0.84}
# Levels that are there whatever the balance computes (variant "export": never taken away).
# Maracaibo: Venezuela was the third oil producer of 1938; with one rig it was the poorest colony of Spain.
FIXED_INDUSTRY = {("STATE_ZULIA", "VNZ", "building_oil_rig"): 8}
# share of tank battalions in the great powers' armies
TANK_POWERS = {"GBR": 0.05, "GER": 0.05, "FRA": 0.05, "USA": 0.05, "RUS": 0.03, "JAP": 0.02, "ITA": 0.03}
PRIMARY = {("building_chemical_plant", ""): "fertilizer", ("building_food_industry", ""): "groceries",
           ("building_electrics_industry", ""): "radios", ("building_automotive_industry", ""): "automobiles",
           ("building_livestock_ranch", ""): "meat", ("building_logging_camp", ""): "wood"}
