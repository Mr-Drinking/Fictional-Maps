"""Game + Tech & Res definitions used by gen_econ.py, and the production-method picker.

A production method is chosen per (country, building) from an explicit preference list for the
country's industrial level (A = tech tier 1 ... E = tech tier 5). A preference is only taken when the
country's technologies, laws and the other chosen methods allow it; otherwise the next one is tried and
finally the first permitted method of the group.
"""
import collections

import genlib
import catalog
import gen_politics as politics
from genlib import words, get

BUCKET = {1: "A", 2: "B", 3: "C", 4: "D", 5: "E"}
URBAN_PER_LEVEL = 100          # static modifier state_urbanization_per_level_add


def _flat(block, sections=("building_modifiers", "state_modifiers", "country_modifiers")):
    out = collections.defaultdict(float)
    for k, _, v in block:
        if k not in sections or not isinstance(v, list):
            continue
        for _, _, items in v:
            if not isinstance(items, list):
                continue
            for m, _, val in items:
                try:
                    out[m] += float(val)
                except (TypeError, ValueError):
                    pass
    return out


class Defs:
    def __init__(self):
        db = genlib.load_db
        self.buildings = db("buildings")
        self.bgroups = db("building_groups")
        self.pmgs = db("production_method_groups")
        self.pms = db("production_methods")
        self.goods = {k: float(get(v, "cost", 0)) for k, v in db("goods").items()}
        self.units = db("combat_unit_types")
        self.ships = db("ship_types")
        self.laws = db("laws")
        self.techs = db("technology/technologies")
        self.cultures = {k: get(v, "religion") for k, v in db("cultures").items()}
        self.religions = set(db("religions"))
        self.buy = {}
        for name, block in db("buy_packages").items():
            if not name.startswith("wealth_"):
                continue
            need = {}
            for k, _, v in block:
                if k == "goods":
                    for nk, _, nv in v:
                        need[nk.replace("popneed_", "")] = float(nv)
            self.buy[int(name[7:])] = need
        self._pm = {}
        self._valid_laws = politics.valid_laws()
        self._country = {}
        self._picks = {}

    # ------------------------------------------------------------ countries
    def country(self, tag):
        if tag not in self._country:
            d = catalog.COUNTRIES[tag]
            techs = set(politics.country_techs(tag, d["tech_tier"]))
            laws = politics.laws_for(tag, d, self._valid_laws)
            ratio = 0.25
            for law in laws:
                mod = get(self.laws[law], "modifier", [])
                ratio += float(get(mod, "state_working_adult_ratio_add", 0) or 0)
            groups = {get(self.laws[x], "group").replace("lawgroup_", ""): x for x in laws}
            self._country[tag] = dict(techs=techs, laws=set(laws), ratio=ratio, law=groups,
                                      bucket=BUCKET[d["tech_tier"]], tier=d["tech_tier"])
        return self._country[tag]

    def unit_ok(self, kind, name, tag):
        block = (self.units if kind == "unit" else self.ships).get(name)
        return block is not None and set(words(block, "unlocking_technologies")) <= self.country(tag)["techs"]

    # ------------------------------------------------------------ buildings
    def chain(self, bname):
        g = get(self.buildings[bname], "building_group")
        out = []
        while g and g not in out:
            out.append(g)
            g = get(self.bgroups.get(g, []), "parent_group")
        return out

    def bg_attr(self, bname, key, default=None):
        for g in self.chain(bname):
            v = get(self.bgroups.get(g, []), key)
            if v is not None:
                return v
        return default

    def is_rural(self, bname):
        return self.bg_attr(bname, "land_usage") == "rural"

    def infra_use(self, bname):
        return float(self.bg_attr(bname, "infrastructure_usage_per_level", 0) or 0)

    def urbanization(self, bname):
        return float(self.bg_attr(bname, "urbanization", 0) or 0)

    def banned_by(self, bname):
        """Laws under which `possible = { owner = { NOT/NOR = { has_law_or_variant } } }` forbids the building."""
        out = set()

        def laws_in(block):
            for k, _, v in block:
                if isinstance(v, list):
                    laws_in(v)
                elif k in ("has_law_or_variant", "has_law"):
                    out.add(v.split(":")[-1])

        for k, _, owner in get(self.buildings[bname], "possible", []):
            if k == "owner":
                for kk, _, v in owner:
                    if kk in ("NOT", "NOR") and isinstance(v, list):
                        laws_in(v)
        return out

    def needs_coast(self, bname):
        """`potential = { is_coastal = yes }` (shipyards, ports, fishing wharves): refused inland."""
        return any(k == "potential" and any(kk in ("is_coastal", "is_sea_adjacent") and vv == "yes" for kk, _, vv in v)
                   for k, _, v in self.buildings[bname] if isinstance(v, list))

    def can_build(self, bname, tag):
        c = self.country(tag)
        block = self.buildings.get(bname)
        if block is None:
            return False
        if not set(words(block, "unlocking_technologies")) <= c["techs"]:
            return False
        if self.banned_by(bname) & c["laws"]:
            return False
        laws = words(block, "unlocking_laws")
        return not laws or bool(set(laws) & c["laws"])

    # ------------------------------------------------------------ production methods
    def pm(self, name):
        if name not in self._pm:
            block = self.pms[name]
            mods = _flat(block)
            jobs, inp, out, other = {}, {}, {}, {}
            for k, v in mods.items():
                if k.startswith("building_employment_"):
                    jobs[k[20:-4]] = v
                elif k.startswith("goods_input_"):
                    inp[k[12:-4]] = v
                elif k.startswith("goods_output_"):
                    out[k[13:-4]] = v
                else:
                    other[k] = v
            self._pm[name] = (jobs, inp, out, other)
        return self._pm[name]

    def pm_ok(self, name, tag, used=None):
        c = self.country(tag)
        p = self.pms.get(name)
        if p is None:
            return False
        if not set(words(p, "unlocking_technologies")) <= c["techs"]:
            return False
        laws = words(p, "unlocking_laws")
        if laws and not set(laws) & c["laws"]:
            return False
        if set(words(p, "disallowing_laws")) & c["laws"]:
            return False
        if words(p, "unlocking_principles") or words(p, "unlocking_global_technologies") or words(p, "unlocking_religions"):
            return False
        need = words(p, "unlocking_production_methods")
        if need and used is not None and not set(need) & set(used):
            return False
        return True

    def pick(self, bname, tag, variant=""):
        """One permitted production method for every group of the building."""
        key = (bname, tag, variant)
        if key in self._picks:
            return self._picks[key]
        bucket = self.country(tag)["bucket"]
        chosen = []
        for group in words(self.buildings[bname], "production_method_groups"):
            if "data_optimization" in group or "principle" in group:
                continue
            opts = words(self.pmgs.get(group, []), "production_methods")
            table = VARIANTS.get(variant, {}).get(group) or PREF.get(group, {})
            prefs = table.get(bucket, []) if isinstance(table, dict) else table
            pick = None
            for want in prefs:
                if want in opts and self.pm_ok(want, tag, chosen):
                    pick = want
                    break
            if pick is None:
                pick = next((o for o in opts if self.pm_ok(o, tag, chosen)), None)
            if pick is not None:
                chosen.append(pick)
        self._picks[key] = chosen
        return chosen

    def default_pms(self, bname, tag):
        """What the engine gives a building it creates itself: the first permitted method of each group."""
        key = (bname, tag, "*default*")
        if key not in self._picks:
            out = []
            for group in words(self.buildings[bname], "production_method_groups"):
                opts = words(self.pmgs.get(group, []), "production_methods")
                pick = next((o for o in opts if self.pm_ok(o, tag, out)), None)
                if pick is not None:
                    out.append(pick)
            self._picks[key] = out
        return self._picks[key]

    def flows(self, bname, pms):
        """(jobs by pop type, inputs, outputs, other modifiers) of one level."""
        jobs, inp, out, other = (collections.defaultdict(float) for _ in range(4))
        for p in pms:
            j, i, o, x = self.pm(p)
            for src, dst in ((j, jobs), (i, inp), (o, out), (x, other)):
                for k, v in src.items():
                    dst[k] += v
        return jobs, inp, out, other


def _by(a=(), b=None, c=None, d=None, e=None):
    """Preference lists per level; a missing level repeats the one above it."""
    b = a if b is None else b
    c = b if c is None else c
    d = c if d is None else d
    e = d if e is None else e
    return {"A": list(a), "B": list(b), "C": list(c), "D": list(d), "E": list(e)}


def _mine(res):
    return {
        f"pmg_mining_equipment_building_{res}_mine": _by(
            [f"pm_condensing_engine_pump_building_{res}_mine"], None, None,
            [f"pm_atmospheric_engine_pump_building_{res}_mine"], [f"pm_picks_and_shovels_building_{res}_mine"]),
        f"pmg_explosives_building_{res}_mine": _by(
            [f"pm_dynamite_building_{res}_mine"], None, None,
            [f"pm_nitroglycerin_building_{res}_mine"], ["pm_no_explosives"]),
        f"pmg_steam_automation_building_{res}_mine": _by(["pm_no_steam_automation"]),
        f"pmg_train_automation_building_{res}_mine": _by(["pm_rail_transport_mine"], None, ["pm_road_carts"]),
        f"pmg_byproduct_extraction_{res}_mine": _by(["pm_no_byproduct_extraction"]),
    }


def _farm(grain):
    suffix = "_building_rice_farm" if grain == "rice" else ""
    return {
        f"pmg_base_building_{grain}_farm": _by(
            [f"pm_chemical_fertilizer{suffix}"], [f"pm_fertilization{suffix}"], [f"pm_fertilization{suffix}"],
            [f"pm_simple_farming{suffix}", f"pm_simple_farming_building_{grain}_farm"]),
        f"pmg_secondary_building_{grain}_farm": _by(["pm_no_secondary", f"pm_no_secondary_building_{grain}_farm"]),
        f"pmg_harvesting_process_building_{grain}_farm": _by(
            [f"pm_tools{suffix}", "pm_tools"], None, ["pm_tools_disabled", f"pm_tools_disabled{suffix}"]),
    }


def _automation(group, *_):
    """No labour-saving automation at the start: the tables' wage jobs need the labour; the game may upgrade."""
    off = "pm_automation_disabled"
    return {group: _by([off, "pm_traditional_looms", "pm_manual_dough_processing"])}


PREF = {
    # ---------------- government and military
    "pmg_base_building_government_administration": _by(
        ["pm_vertical_filing_cabinets", "pm_horizontal_drawer_cabinets"],
        ["pm_horizontal_drawer_cabinets"]),
    "pmg_government_administration_bureaucrat_professionalism": _by(
        ["pm_professional_bureaucrats", "pm_hereditary_bureaucrats", "pm_military_bureaucrats",
         "pm_communal_representatives"]),
    "pmg_government_administration_religious_administration": _by(
        ["pm_secular_bureaucrats", "pm_religious_bureaucrats", "pm_communal_administration"]),
    "pmg_base_building_university": _by(
        ["pm_philosophy_department"], None, ["pm_scholastic_education"]),
    "pmg_base_building_construction_sector": _by(
        ["pm_iron_frame_buildings"], None, None, ["pm_wooden_buildings"], None),
    "pmg_training": _by(
        ["pm_nco_incorporation", "pm_training_streamlining", "pm_advanced_tactics_training",
         "pm_general_training", "pm_no_organization"], None,
        ["pm_advanced_tactics_training", "pm_general_training", "pm_no_organization"]),
    # ---------------- infrastructure
    "pmg_base_building_port": _by(["pm_industrial_port", "pm_basic_port"], None, None,
                                  ["pm_basic_port", "pm_anchorage"]),
    "pmg_base_building_water_desalination": _by(["pm_no_desalinated_water"]),
    "pmg_base_building_railway": _by(["pm_steam_trains", "pm_early_trains"], None, None, ["pm_early_trains"]),
    "pmg_passenger_trains": _by(["pm_steel_passenger_carriages", "pm_wooden_passenger_carriages"],
                                None, ["pm_wooden_passenger_carriages"], ["pm_no_passenger_trains"]),
    "pmg_transport_infrastructure_building_railway": _by(["pm_basic_roads_building_railway"]),
    "pmg_base_building_trade_center": _by(["pm_trade_center"]),
    "pmg_trade_quantity_trade_center": _by(["pm_trade_center_trade_quantity_normal"]),
    "pmg_aerial_trade_trade_center": _by(["pm_no_aerial_trade"]),
    "pmg_base_building_power_plant": _by(
        ["pm_coal-fired_plant_2", "pm_coal-fired_plant", "pm_early_power_plant_2", "pm_early_power_plant"],
        None, ["pm_early_power_plant", "pm_early_power_plant_2"]),
    "pmg_refining_building_power_plant": _by(["no_refining_power_plant"]),
    "pmg_automation_building_power_plant": _by(["pm_automation_disabled_power_plant"]),
    "pmg_power_transmission": _by(["pm_half_current", "pm_direct_current"]),
    "pmg_grid_download": _by(["pm_basic_grid_download"]),
    # ---------------- industry
    "pmg_steelmaking_process": _by(["pm_open_hearth_process", "pm_bessemer_process"], None, None,
                                   ["pm_bessemer_process"], ["pm_blister_steel_process"]),
    **_automation("pmg_automation_building_steel_mill",
                  ["pm_rotary_valve_engine_building_steel_mill"], ["pm_watertube_boiler_building_steel_mill"]),
    "pmg_direct_reduced_iron_steelmaking": _by(["pm_disabled_direct_reduced_iron"]),
    "pmg_base_building_tooling_workshop": _by(["pm_steel", "pm_pig_iron"], None, ["pm_pig_iron"],
                                              ["pm_pig_iron"], ["pm_crude_tools"]),
    **_automation("pmg_automation_building_tooling_workshop",
                  ["pm_rotary_valve_engine_building_tooling_workshop"],
                  ["pm_watertube_boiler_building_tooling_workshop"]),
    "pmg_base_building_textile_mill": _by(["pm_sewing_machines", "pm_dye_workshops"], None,
                                          ["pm_dye_workshops"], ["pm_dye_workshops"], ["pm_handsewn_clothes"]),
    "pmg_luxury_building_textile_mill": _by(["pm_no_luxury_clothes"]),
    **_automation("pmg_automation_building_textile_mill",
                  ["pm_mechanized_looms", "pm_traditional_looms"], ["pm_mechanized_looms", "pm_traditional_looms"],
                  ["pm_traditional_looms"]),
    "pmg_base_building_food_industry": _by(["pm_baking_powder", "pm_sweeteners"], ["pm_sweeteners"],
                                           ["pm_bakery"]),
    "pmg_canning": _by(["pm_disabled_canning"]),
    "pmg_distillery": _by(["pm_pot_stills", "pm_disabled_distillery"]),
    "pmg_automation_building_food_industry": _by(["pm_manual_dough_processing"]),
    "pmg_delivery_building_food_industry": _by(["pm_delivering_disabled"]),
    "pmg_base_building_furniture_manufactory": _by(["pm_lathe"], None, None, ["pm_handcrafted_furniture"], None),
    "pmg_luxury_building_furniture_manufactory": _by(["pm_no_luxuries"]),
    **_automation("pmg_automation_building_furniture_manufactory",
                  ["pm_rotary_valve_engine_building_furniture_manufactory"],
                  ["pm_watertube_boiler_building_furniture_manufactory"]),
    "pmg_base_building_glassworks": _by(["pm_leaded_glass", "pm_forest_glass"], None, ["pm_forest_glass"]),
    "pmg_luxury_building_glassworks": _by(["pm_disabled_ceramics"]),
    "pmg_glassblowing": _by(["pm_manual_glassblowing"]),
    "pmg_base_building_paper_mill": _by(["pm_sulfite_pulping", "pm_pulp_pressing"], None, None,
                                        ["pm_pulp_pressing"], None),
    **_automation("pmg_automation_building_paper_mill",
                  ["pm_rotary_valve_engine_building_paper_mill"], ["pm_watertube_boiler_building_paper_mill"]),
    "pmg_fertilizer_production": _by(["pm_improved_fertilizer", "pm_artificial_fertilizers"], None, None,
                                     ["pm_artificial_fertilizers"], None),
    "pmg_synthetic_dyes": _by(["pm_dye_production", "pm_no_dye_production"]),
    "pmg_synthetic_silk": _by(["pm_no_artificial_fibers"]),
    "pmg_chemical_plant_automation": _by(["pm_automation_disabled"]),
    "pmg_explosives_building_chemical_plant": _by(["pm_ammonia-soda_process", "pm_leblanc_process"], None, None,
                                                  ["pm_leblanc_process"], None),
    "pmg_explosives_factory_automation": _by(["pm_automation_disabled"]),
    "pmg_base_building_motor_industry": _by(["pm_steam_engines"]),
    **_automation("pmg_automation_building_motor_industry",
                  ["pm_rotary_valve_engine_building_motor_industry"],
                  ["pm_watertube_boiler_building_motor_industry"]),
    "pmg_firearms_manufacturing": _by(["pm_bolt_action_rifles", "pm_repeaters"], None, ["pm_repeaters", "pm_rifles"],
                                      ["pm_rifles"], ["pm_rifles", "pm_muskets"]),
    **_automation("pmg_automation_building_arms_industry",
                  ["pm_rotary_valve_engine_building_arms_industry"]),
    "pmg_base_building_munition_plant": _by(["pm_explosive_shells", "pm_percussion_caps"], None, None,
                                            ["pm_percussion_caps"], None),
    **_automation("pmg_automation_building_munition_plant", ["pm_automation_disabled"]),
    "pmg_missiles_building_munition_plant": _by(["pm_no_missiles_building_munition_plant"]),
    "pmg_foundries": _by(["pm_breech_loaders", "pm_smoothbores", "pm_cannons"]),
    "pmg_automobile_production": _by(["pm_automobile_production"]),
    "pmg_tanks": _by(["pm_no_tank_production"]),
    **_automation("pmg_automation_building_automotive_industry", ["pm_automation_disabled"]),
    "pmg_telephones_category": _by(["pm_telephones"]),
    "pmg_radios_category": _by(["pm_radios", "pm_no_radios"]),
    **_automation("pmg_automation_building_electrics_industry", ["pm_automation_disabled"]),
    "pmg_base_building_copperwires": _by(["pm_cabled_copperwires", "pm_basic_copperwires"], None,
                                         ["pm_basic_copperwires"]),
    "pmg_base_building_electroniccomponents": _by(["pm_no_electroniccomponents_production"]),
    **_automation("pmg_automation_building_electronics_plant", ["pm_automation_disabled"]),
    "pmg_base_building_telecommunications": _by(["pm_manual_operators_network_building_telecommunications"]),
    "pmg_mobile_network_building_telecommunications": _by(["pm_no_mobile_network"]),
    "pmg_base_building_batteries": _by(["pm_voltaic_pile"]),
    "pmg_base_building_fuel_cell": _by(["pm_no_fuel_cell"]),
    **_automation("pmg_automation_building_battery_plant", ["pm_automation_disabled"]),
    "pmg_alloys_process": _by(["pm_basic_smelting_process"]),
    "pmg_aluminiummaking_process": _by(["pm_no_aluminium_production"]),
    **_automation("pmg_automation_building_commonalloys_plant", ["pm_automation_disabled"]),
    "pmg_fuel_production": _by(["pm_fractional_distillation"]),
    "pmg_base_building_shipyard": _by(["pm_metal_shipbuilding", "pm_complex_shipbuilding", "pm_basic_shipbuilding"],
                                      None, None, ["pm_complex_shipbuilding", "pm_basic_shipbuilding"],
                                      ["pm_basic_shipbuilding"]),
    "pmg_base_building_pharmaceuticals": _by(["pm_rudimental_chemical_pharmaceuticals",
                                             "pm_handcraft_natural_medicinals"]),
    "pmg_opioid_refinement": _by(["pm_no_opioid_refinement"]),
    "pmg_plastics_production": _by(["pm_bakelite_molding", "pm_celluloid_processing"]),
    "pmg_mendelejew_isoprene": _by(["pm_mendelejev_butadiene", "pm_mendelejew_isoprene"]),
    # ---------------- extraction
    **_mine("coal"), **_mine("iron"), **_mine("lead"), **_mine("copper"), **_mine("sulfur"), **_mine("commonores"),
    **_mine("gold"),
    "pmg_base_building_oil_rig": _by(["pm_steam_derricks"]),
    "pmg_transportation_building_oil_rig": _by(["pm_rail_transport_building_oil_rig"], None, ["pm_road_carts"]),
    "pmg_carbon_capture_building_oil_rig": _by(["pm_no_carbon_capture"]),
    "pmg_base_building_logging_camp": _by(["pm_saw_mills", "pm_simple_forestry"], None, None,
                                          ["pm_simple_forestry"], None),
    "pmg_hardwood": _by(["pm_no_hardwood"]),
    "pmg_equipment": _by(["pm_no_equipment"]),
    "pmg_transportation_building_logging_camp": _by(["pm_road_carts"]),
    "pmg_base_building_fishing_wharf": _by(["pm_fishing_trawlers", "pm_simple_fishing"], None, None,
                                           ["pm_simple_fishing"], None),
    "pmg_refrigeration_building_fishing_wharf": _by(["pm_unrefrigerated"]),
    "pmg_base_building_whaling_station": _by(["pm_steam_whaling_ships", "pm_wooden_whaling_ships"]),
    "pmg_refrigeration_building_whaling_station": _by(["pm_unrefrigerated"]),
    "pmg_automation_building_general": _by(["pm_automation_disabled"]),
    "pmg_transport_automation_building_general": _by(["pm_road_carts"]),
    # ---------------- agriculture
    **_farm("wheat"), **_farm("rice"), **_farm("maize"), **_farm("rye"), **_farm("millet"),
    "pmg_base_building_livestock_ranch": _by(["pm_slaughterhouses", "pm_butchering_tools"],
                                             ["pm_butchering_tools"], ["pm_butchering_tools"],
                                             ["pm_open_air_stockyards"]),
    "pmg_sheep_ranch": _by(["pm_sheep_farms", "pm_simple_ranch"], None, ["pm_simple_ranch"]),
    "pmg_fencing": _by(["pm_standard_fences"]),
    "pmg_refrigeration_building_livestock_ranch": _by(["pm_unrefrigerated"]),
    "pmg_breeding_livestock_ranch": _by(["pm_no_selective_breeding"]),
}

for _crop in ("cotton", "dye", "silk", "tea", "coffee", "tobacco", "sugar", "banana", "opium", "rubber"):
    PREF[f"pmg_base_building_{_crop}_plantation"] = _by(
        [f"automatic_irrigation_building_{_crop}_plantation"], None, None,
        [f"default_building_{_crop}_plantation"], None)
    PREF[f"pmg_train_automation_building_{_crop}_plantation"] = _by(["pm_road_carts"])
PREF["pmg_base_building_vineyard"] = _by(["automatic_irrigation_building_vineyard"], None, None,
                                         ["default_building_vineyard"], None)
PREF["pmg_train_automation_building_vineyard"] = _by(["pm_road_carts"])
PREF["pmg_base_building_coffee_plantation"] = _by(["coffee_plantation_wet_process_manual", "coffee_plantation_dry_process"])
PREF["pmg_drying_coffee_plantation"] = _by(["coffee_plantation_patio_drying"])
PREF["pmg_manufacture_tobacco"] = _by(["molds", "hand_rolled"])
PREF["pmg_working_conditions_tobacco"] = _by(["default_labour_tobacco"])
for _crop in ("cotton", "dye", "coffee", "tea", "banana", "sugar", "rubber"):
    PREF.setdefault(f"pmg_{_crop}_exploitation", _by(["default_labour"]))
    PREF.setdefault(f"pmg_exploitation_{_crop}", _by(["default_labour"]))
PREF["pmg_refinement_building_sugar_plantation"] = _by(["vacuum_pan_sugar"], None, None, ["ox_driven_rollers_sugar"], None)

# special instances of a building (chosen by gen_econ per state)
VARIANTS = {
    "tanks": {"pmg_tanks": _by(["pm_tank_production"])},
    "hardwood": {"pmg_hardwood": _by(["pm_hardwood"])},
    "distillery": {"pmg_base_building_food_industry": _by(["pm_bakery"])},
    # wooden hulls: the only shipbuilding methods that make clippers (trawlers and ports need them)
    "wooden": {"pmg_base_building_shipyard": _by(["pm_complex_shipbuilding", "pm_basic_shipbuilding"])},
}
