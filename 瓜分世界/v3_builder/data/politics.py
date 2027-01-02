"""Data tables of gen_politics.py (techs, laws, government types, institutions, treasury).
Owner: politics.

A law set is a whitespace separated list of law names without the "law_" prefix. Sets are merged
left to right, a later law replaces an earlier one of the same law group:
    BASE  <-  profile of the country  <-  per-tag override
gen_politics.py refuses to build if a law is unknown, lacks a technology, or conflicts.
"""

# ---------------------------------------------------------------- technology
# early era 6 (1932-1938) picks; tier 1 gets all era <= 5 plus these
EARLY_ERA6_TIER1 = {
    "cathode_tube", "enhanced_cracking_distillation", "modern_tools", "kraft_recovery_process",
    "elastomers", "advanced_wire", "alkaline_battery",
    "semi_automatic_rifle", "air_support", "military_encryption", "naval_oil_propulsion",
    "computability_theory", "cryptographic_communication", "government_broadcasting",
    "highway_systems", "funded_research_projects", "market_studies",
    "national_power_grid",  # law_national_electric_system and power grid stations
    "socialdemocracy",      # law_compulsory_secondary_school
}
EARLY_ERA6_TIER2 = {
    "enhanced_cracking_distillation", "modern_tools", "semi_automatic_rifle",
    "naval_oil_propulsion", "government_broadcasting", "highway_systems",
    "national_power_grid",
}
EXCLUDED_ERA5 = {"decolonization", "atomic_bomb"}  # nobody has these
TIER2_SKIPPED_ERA5 = {
    "polyethylene", "synthetic_cosmetics", "molecular_biology", "analytical_philosophy",
    "geothermal_energy", "flash_freezing", "carrier_tech",
}
# tier 3: all era <= 4 plus these
TIER3_EXTRA = (
    "arc_welding", "compression_ignition", "offset_printing", "battleship_tech",
    "destroyer", "modern_warplanes", "nco_training", "concrete_fortifications",
    "modern_urban_planning", "macroeconomics", "antibiotics", "mass_propaganda",
)
# tier 4: all era <= 3 plus these
TIER4_EXTRA = (
    "bolt_action_rifles", "automatic_machine_guns", "trench_works", "electric_railway",
    "combustion_engine", "conveyors", "mechanized_farming", "oil_distillation",
    "pre_dreadnought_tech", "submarine", "corporate_management", "elevator",
)
# tier 5: all era <= 2 plus these
TIER5_EXTRA = (
    "breech_loading_artillery", "repeaters", "electric_telegraph",
    "identification_documents", "dynamite", "open_hearth_process",
    "pumpjacks", "rubber_mastication",  # Gulf oil wells, Congo / Liberia rubber
)
COUNTRY_EXTRA_TECH = {
    "JAP": ("carrier_tech",),  # tier 2 has no carrier tech, but the Japanese navy has carriers
}

# ---------------------------------------------------------------- laws
# every country
BASE = """
slavery_banned migration_controls no_protection mining_unrestricted life_rights data_free_harvest
uranium_civil_usage no_compulsory_secondary_school no_national_electric_system
"""
# added for tech tiers 1 and 2 (they get national_power_grid)
GRID_LAW = "national_electric_system"
GRID_TIERS = (1, 2)

PROFILES = {
    # ---- great and middle powers
    "power": """
        monarchy universal_suffrage national_supremacy freedom_of_conscience appointed_bureaucrats
        mass_conscription professional_navy interventionism protectionism proportional_taxation
        commercialized_agriculture colonial_exploitation dedicated_police public_schools
        charitable_health_system right_of_assembly national_guard right_to_associate regulatory_bodies
        compulsory_primary_school women_in_the_workplace poor_laws
    """,
    "condominium": """
        presidential_republic oligarchy national_supremacy freedom_of_conscience appointed_bureaucrats
        professional_army interventionism free_trade per_capita_based_taxation tenant_farmers
        no_colonial_affairs dedicated_police public_schools charitable_health_system right_of_assembly
        national_guard right_to_associate regulatory_bodies compulsory_primary_school
        women_in_the_workplace no_social_security
    """,
    # ---- dominions: parliamentary, the British monarch is head of state
    "dominion": """
        monarchy universal_suffrage cultural_exclusion freedom_of_conscience appointed_bureaucrats
        professional_army professional_navy interventionism protectionism proportional_taxation
        commercialized_agriculture no_colonial_affairs dedicated_police public_schools
        charitable_health_system protected_speech guaranteed_liberties right_to_associate
        regulatory_bodies compulsory_primary_school womens_suffrage old_age_pension
    """,
    "latin_crown": """
        monarchy wealth_voting national_supremacy state_religion appointed_bureaucrats
        professional_army professional_navy interventionism protectionism per_capita_based_taxation
        tenant_farmers no_colonial_affairs dedicated_police religious_schools charitable_health_system
        right_of_assembly national_guard right_to_associate regulatory_bodies compulsory_primary_school
        women_own_property poor_laws
    """,
    "crown_land": """
        monarchy universal_suffrage cultural_exclusion freedom_of_conscience appointed_bureaucrats
        mass_conscription interventionism protectionism proportional_taxation commercialized_agriculture
        no_colonial_affairs dedicated_police public_schools public_health_insurance right_of_assembly
        national_guard right_to_associate regulatory_bodies compulsory_primary_school
        women_in_the_workplace old_age_pension
    """,
    # ---- protectorates
    "balkan": """
        monarchy universal_suffrage national_supremacy state_religion appointed_bureaucrats
        mass_conscription interventionism protectionism per_capita_based_taxation tenant_farmers
        no_colonial_affairs dedicated_police religious_schools charitable_health_system
        right_of_assembly national_guard right_to_associate regulatory_bodies compulsory_primary_school
        women_own_property poor_laws
    """,
    "emirate": """
        monarchy autocracy subjecthood state_religion hereditary_bureaucrats peasant_levies
        traditionalism protectionism land_based_taxation tenant_farmers no_colonial_affairs no_police
        religious_schools no_health_system censorship no_home_affairs combination_acts
        no_workers_rights child_labor_allowed no_womens_rights no_social_security
    """,
    "hill_kingdom": """
        monarchy autocracy subjecthood state_religion hereditary_bureaucrats peasant_levies
        traditionalism protectionism land_based_taxation tenant_farmers no_colonial_affairs local_police
        religious_schools no_health_system censorship no_home_affairs combination_acts
        no_workers_rights child_labor_allowed women_own_property no_social_security
    """,
    "protected_state": """
        monarchy autocracy national_supremacy freedom_of_conscience appointed_bureaucrats
        professional_army interventionism protectionism per_capita_based_taxation tenant_farmers
        no_colonial_affairs local_police religious_schools charitable_health_system censorship
        national_guard combination_acts no_workers_rights restricted_child_labor women_own_property
        no_social_security
    """,
    # ---- Chinese provincial governments
    "warlord": """
        presidential_republic autocracy national_supremacy freedom_of_conscience appointed_bureaucrats
        professional_army interventionism protectionism per_capita_based_taxation tenant_farmers
        no_colonial_affairs local_police public_schools charitable_health_system censorship
        national_guard combination_acts no_workers_rights restricted_child_labor women_own_property
        no_social_security
    """,
    # ---- colonies: colonial administration, never a monarchy of their own
    "colony_developed": """
        colonial_administration oligarchy cultural_exclusion freedom_of_conscience appointed_bureaucrats
        professional_army interventionism protectionism per_capita_based_taxation tenant_farmers
        no_colonial_affairs dedicated_police religious_schools charitable_health_system
        right_of_assembly national_guard right_to_associate regulatory_bodies compulsory_primary_school
        women_own_property poor_laws
    """,
    "colony_middle": """
        colonial_administration oligarchy cultural_exclusion freedom_of_conscience appointed_bureaucrats
        professional_army interventionism protectionism per_capita_based_taxation tenant_farmers
        no_colonial_affairs local_police religious_schools charitable_health_system censorship
        national_guard combination_acts no_workers_rights restricted_child_labor women_own_property
        no_social_security
    """,
    "colony_basic": """
        colonial_administration oligarchy cultural_exclusion freedom_of_conscience appointed_bureaucrats
        professional_army extraction_economy protectionism per_capita_based_taxation tenant_farmers
        no_colonial_affairs local_police religious_schools no_health_system censorship national_guard
        combination_acts no_workers_rights child_labor_allowed women_own_property no_social_security
    """,
}

# sovereign powers (profile "power"), dominions, crowns, protectorates, puppets: tag -> (profile, override)
COUNTRY_LAWS = {
    # ---- 15 sovereign powers + condominium
    "GBR": ("power", """cultural_exclusion professional_army free_trade graduated_taxation public_health_insurance
            protected_speech guaranteed_liberties womens_suffrage worker_protections old_age_pension"""),
    "FRA": ("power", """presidential_republic cultural_exclusion total_separation graduated_taxation
            peasant_proprietorship public_health_insurance protected_speech guaranteed_liberties
            worker_protections old_age_pension"""),
    "GER": ("power", "public_health_insurance worker_protections old_age_pension"),
    "RUS": ("power", """wealth_voting official_nationality caesaropapism internal_colonization religious_schools
            censorship okhrana anti_strike_laws"""),
    "TUR": ("power", """wealth_voting subjecthood millet_system religious_schools per_capita_based_taxation
            no_colonial_affairs tenant_farmers"""),
    "KUK": ("power", "cultural_exclusion no_colonial_affairs public_health_insurance old_age_pension"),
    "ITA": ("power", "public_health_insurance old_age_pension tenant_farmers"),
    "SPA": ("power", "state_religion religious_schools per_capita_based_taxation tenant_farmers"),
    "POR": ("power", "wealth_voting state_religion religious_schools per_capita_based_taxation tenant_farmers"),
    "NET": ("power", """laissez_faire free_trade public_health_insurance protected_speech guaranteed_liberties
            womens_suffrage old_age_pension"""),
    "BEL": ("power", "free_trade public_health_insurance protected_speech guaranteed_liberties old_age_pension"),
    "SWI": ("power", """presidential_republic total_separation national_militia laissez_faire free_trade
            no_colonial_affairs private_health_insurance protected_speech guaranteed_liberties"""),
    "SCA": ("power", """cultural_exclusion graduated_taxation public_health_insurance protected_speech
            guaranteed_liberties womens_suffrage worker_protections old_age_pension
            compulsory_secondary_school"""),
    "USA": ("power", """presidential_republic racial_segregation total_separation professional_army
            graduated_taxation homesteading private_health_insurance protected_speech guaranteed_liberties
            womens_suffrage worker_protections old_age_pension compulsory_secondary_school"""),
    "JAP": ("power", """public_health_insurance censorship secret_police anti_strike_laws tenant_farmers
            old_age_pension"""),
    "GJJ": ("condominium", ""),
    # ---- dominions
    "CAN": ("dominion", "internal_colonization private_health_insurance"),
    "AST": ("dominion", "internal_colonization worker_protections"),
    "NZL": ("dominion", "public_health_insurance worker_protections"),
    "SAF": ("dominion", "racial_segregation right_of_assembly national_guard"),
    "IRE": ("dominion", "national_supremacy religious_schools right_of_assembly national_guard"),
    "MEX": ("latin_crown", ""),
    "BRZ": ("latin_crown", ""),
    # ---- Greater Austria
    "HUN": ("crown_land", "wealth_voting"),
    "BOH": ("crown_land", ""),
    "GAL": ("crown_land", ""),
    "CRO": ("crown_land", "professional_navy"),
    "VEN": ("crown_land", "professional_navy"),
    # ---- Ottoman, British, Russian, Japanese, Italian protectorates
    "GRE": ("balkan", "peasant_proprietorship"),
    "SER": ("balkan", "peasant_proprietorship"),
    "WAL": ("balkan", "wealth_voting"),
    "MOL": ("balkan", "wealth_voting"),
    "EGY": ("protected_state", """wealth_voting state_religion commercialized_agriculture dedicated_police
            right_of_assembly"""),
    "TUN": ("protected_state", "subjecthood state_religion"),
    "SRW": ("protected_state", "free_trade"),
    "DMZ": ("protected_state", """public_schools secret_police anti_strike_laws compulsory_primary_school
            dedicated_police"""),
    "ZAN": ("emirate", ""), "ADE": ("emirate", ""), "OMA": ("emirate", ""), "ABU": ("emirate", ""),
    "QTR": ("emirate", ""), "BHN": ("emirate", ""), "KAL": ("emirate", ""), "MLD": ("emirate", ""),
    "KWT": ("emirate", ""), "JBS": ("emirate", ""), "NEJ": ("emirate", ""), "KHI": ("emirate", ""),
    "BKA": ("emirate", ""),
    "YEM": ("emirate", "theocracy"),
    "AFG": ("hill_kingdom", ""),
    "NEP": ("hill_kingdom", ""),
    "SIK": ("hill_kingdom", ""),
    "BHU": ("hill_kingdom", ""),
    "MIS": ("hill_kingdom", "freedom_of_conscience"),
    "TIB": ("hill_kingdom", "theocracy serfdom no_schools no_police"),
    # ---- China
    "GUI": ("warlord", ""), "SCG": ("warlord", ""), "HNA": ("warlord", ""), "JNB": ("warlord", ""),
    "SHX": ("warlord", ""), "SHG": ("warlord", ""),
    "CJS": ("warlord", "oligarchy right_of_assembly"),
    "ZGS": ("warlord", "oligarchy"),
}

# colonies not listed here get the profile of their tech tier
COLONY_PROFILE_BY_TIER = {1: "colony_developed", 2: "colony_developed", 3: "colony_developed",
                          4: "colony_middle", 5: "colony_basic"}
COLONY_OVERRIDES = {
    # ---- British
    "NEW": "public_schools",                              # Commission of Government: no elections
    "IOM": "universal_suffrage public_schools",           # Tynwald
    "BMU": "landed_voting", "BAH": "landed_voting", "BRB": "landed_voting", "JAM": "wealth_voting",
    "ION": "wealth_voting", "MLT": "state_religion",      # Maltese self-government suspended 1933
    "CEY": "universal_suffrage",                          # Donoughmore constitution 1931
    "BIC": "hindu_caste_not_enforced",                    # the franchise stays Britain's to grant
    # settler self-government. Not racial_segregation: with British primary culture only it would leave the
    # provinces without settlers (STATE_KAZEMBE) unable to staff their government administration
    "RHO": "wealth_voting",
    "HKG": "free_trade", "NBO": "free_trade",
    # ---- French: the old colonies send deputies to Paris
    "SPM": "universal_suffrage", "GDL": "universal_suffrage", "MTQ": "universal_suffrage",
    "REU": "universal_suffrage", "GUF": "universal_suffrage", "PND": "universal_suffrage",
    "ALD": "wealth_voting",                               # settlers vote, most Algerians do not
    # ---- Spanish America: own assemblies since 1821, captains general from Madrid
    "CHL": "wealth_voting state_religion", "ARG": "wealth_voting state_religion",
    "CLM": "landed_voting state_religion", "VNZ": "landed_voting state_religion",
    "PEU": "landed_voting state_religion", "UCA": "landed_voting state_religion",
    "SMR": "", "SSH": "", "SGN": "",
    # ---- US
    "PTR": "universal_suffrage", "PHI": "universal_suffrage", "DOM": "landed_voting",
    # ---- Japanese
    "TAI": "secret_police censorship", "FJZ": "secret_police censorship",
    # ---- Dutch, Scandinavian
    "SRM": "landed_voting", "CUR": "landed_voting", "DWI": "landed_voting",
    # ---- German
    "GSA": "racial_segregation",
    # ---- Portuguese colonies and Spanish Guinea keep the colony default, freedom_of_conscience: a state religion
    # takes 25 off the acceptance of everybody of another faith, and with the overlord as the only primary culture
    # that bars half to three quarters of their people from government work (violent hostility)
}

# order of activate_law (prerequisites first)
GROUP_ORDER = (
    "governance_principles", "distribution_of_power", "slavery", "citizenship", "church_and_state",
    "economic_system", "trade_policy", "taxation", "land_reform", "colonization", "bureaucracy",
    "army_model", "navy_model", "education_system", "health_system", "policing", "free_speech",
    "internal_security", "labour_associations", "labor_rights", "childrens_rights",
    "advanced_education", "rights_of_women", "welfare", "migration", "environmental_policy",
    "mining_policy", "national_electric_system", "bioethics", "data_policy", "uranium_usage",
    "caste_hegemony",
)

# ---------------------------------------------------------------- institutions (INTERFACE)
# Levels are NOT set here: the economy step fills them in, either in this table or in a
# data/institutions.json with the same shape ({"GBR": {"institution_schools": 3}}), which is merged
# over this table. gen_politics.institutions_for(tag) returns the institutions the country's laws
# allow; a level for any other institution stops the build.
INSTITUTION_LEVELS = {}

# ---------------------------------------------------------------- government (ruling interest groups)
RULING = {
    "GBR": ("landowners", "industrialists", "petty_bourgeoisie"),
    "FRA": ("petty_bourgeoisie", "intelligentsia"),
    "GER": ("landowners", "armed_forces", "industrialists"),
    "RUS": ("landowners", "armed_forces", "devout"),
    "TUR": ("landowners", "armed_forces", "intelligentsia"),
    "KUK": ("landowners", "industrialists"),
    "ITA": ("landowners", "industrialists", "armed_forces"),
    "SPA": ("landowners", "devout", "armed_forces"),
    "POR": ("landowners", "devout", "industrialists"),
    "NET": ("industrialists", "petty_bourgeoisie"),
    "BEL": ("industrialists", "devout"),
    "SWI": ("intelligentsia", "industrialists"),
    "SCA": ("trade_unions", "rural_folk"),
    "USA": ("intelligentsia", "industrialists"),
    "JAP": ("armed_forces", "industrialists", "landowners"),
    "GJJ": ("industrialists", "landowners"),
    "CAN": ("intelligentsia", "industrialists"),
    "AST": ("industrialists", "petty_bourgeoisie"),
    "NZL": ("trade_unions", "intelligentsia"),
    "SAF": ("rural_folk", "landowners"),
    "IRE": ("rural_folk", "petty_bourgeoisie", "devout"),
    "MEX": ("landowners", "armed_forces"),
    "BRZ": ("landowners", "industrialists"),
    "NEJ": ("devout", "landowners"),
    "TIB": ("devout",),
    "YEM": ("devout",),
    "CJS": ("intelligentsia", "industrialists"),
    "ZGS": ("industrialists", "landowners"),
}
RULING_BY_PROFILE = {
    "crown_land": ("landowners", "industrialists"),
    "warlord": ("armed_forces", "landowners"),
    "balkan": ("landowners", "petty_bourgeoisie"),
    "colony_developed": ("landowners", "industrialists"),
    "colony_middle": ("landowners", "industrialists"),
    "colony_basic": ("landowners",),
}
RULING_DEFAULT = ("landowners",)

# next general election for countries with a voting law (the game plans later ones itself)
ELECTION_DATES = {"GBR": "1940.10.1", "USA": "1940.11.5", "FRA": "1940.5.1", "AST": "1940.9.21",
                  "CAN": "1940.3.26", "NZL": "1938.10.15", "IRE": "1943.6.1", "SAF": "1943.7.1",
                  "BEL": "1939.4.2", "NET": "1941.5.1", "SWI": "1939.10.29", "SCA": "1940.9.15",
                  "JAP": "1941.4.30", "GER": "1941.1.12", "ITA": "1939.3.26", "KUK": "1939.5.1"}
ELECTION_DATE_DEFAULT = "1940.6.1"

# ---------------------------------------------------------------- history variables
COUNTRY_VARIABLES = {
    "GBR": ["suez_survey_complete"],
    "USA": ["panama_survey_complete"],
    "BRZ": ["kingdom_var"],  # united kingdom of Portugal and Brazil: "King", not "Emperor-King"
    "FRA": ["{ name = fra_republic_counter value = 3 }"],  # Third Republic
}

# ---------------------------------------------------------------- government types
# Overrides of vanilla government types (REPLACE:, built from the vanilla text). Every rule works
# whatever the load order of the government type database is.
#   never      type disabled
#   exclude    tags that must not get this type
#   unless     trigger blocks that switch the type off
#   swap       (old text, new text) inside the type, must occur exactly once
TIBET_REGENCY = "AND = { c:TIB ?= this ruler ?= { has_variable = guafen_regent } }"
GOV_OVERRIDES = {
    # "EGY King Abbas II Hilmi", not a khedive
    "gov_khedive": {"never": True},
    # Sweden-led Scandinavia and the Mexican kingdom are kingdoms although their country tier is empire
    "gov_constitutional_kingdom": {
        "swap": [("country_tier = kingdom", "country_tier = kingdom\n\t\t\tc:SCA ?= this\n\t\t\tc:MEX ?= this")],
        "exclude": ("GRE", "SRW"),
    },
    "gov_constitutional_empire": {"exclude": ("SCA", "MEX")},
    "gov_absolute_kingdom": {"exclude": ("GRE", "NEJ", "BKA", "SRW")},
    "gov_kingdom": {"exclude": ("GRE", "NEJ", "BKA", "SRW")},
    # the Greek principality is titled like the other three principalities
    "gov_prince": {"swap": [("AND = { exists = c:SER c:SER ?= ROOT }",
                             "AND = { exists = c:SER c:SER ?= ROOT }\n\t\t\tAND = { exists = c:GRE c:GRE ?= ROOT }")]},
    # Nejd and Bukhara are emirates although their country tier is kingdom
    "gov_absolute_principality_muslim": {
        "swap": [("country_tier = principality", "OR = { country_tier = principality c:NEJ ?= this c:BKA ?= this }")],
    },
    # 1938: Tibet is governed by a regent until the regent character is gone
    "gov_dalai_lama": {"unless": [TIBET_REGENCY]},
    "gov_theocracy": {"unless": [TIBET_REGENCY]},
    "gov_theocratic_dictatorship": {"unless": [TIBET_REGENCY]},
    # the Maldives are a sultanate of their own, not an Indian princely state
    "gov_princely_state_sultan": {"exclude": ("MLD",)},
    "gov_sultanate": {"swap": [("AND = { exists = c:OMA c:OMA = ROOT }",
                                "AND = { exists = c:OMA c:OMA = ROOT }\n\t\t\tAND = { exists = c:MLD c:MLD = ROOT }")]},
    "gov_presidential_oligarchy": {"exclude": ("GJJ",)},
    # the five crown lands share the monarch of Greater Austria
    "gov_crown_land_governor_generic": {
        "swap": [('male_ruler = "RULER_TITLE_GOVERNOR"', 'male_ruler = "RULER_TITLE_KING"'),
                 ('female_ruler = "RULER_TITLE_GOVERNESS"', 'female_ruler = "RULER_TITLE_QUEEN"')],
    },
}
NEW_GOV_TYPES = """
gov_guafen_condominium = {
	transfer_of_power = dictatorial

	male_ruler = "RULER_TITLE_GUAFEN_COMMISSIONER"
	female_ruler = "RULER_TITLE_GUAFEN_COMMISSIONER"

	possible = {
		c:GJJ ?= this
		NOT = { has_law_or_variant = law_type:law_council_republic }
	}

	on_government_type_change = {
		change_to_dictatorial = yes
	}
	on_post_government_type_change = {
		post_change_to_dictatorial = yes
	}
}

gov_guafen_tibet_regency = {
	transfer_of_power = dictatorial

	male_ruler = "RULER_TITLE_REGENT"
	female_ruler = "RULER_TITLE_REGENT"

	possible = {
		c:TIB ?= this
		has_law_or_variant = law_type:law_theocracy
		ruler ?= { has_variable = guafen_regent }
	}

	on_government_type_change = {
		change_to_dictatorial = yes
	}
	on_post_government_type_change = {
		post_change_to_dictatorial = yes
	}
}

gov_guafen_rajah = {
	transfer_of_power = hereditary

	male_ruler = "RULER_TITLE_RAJA"
	female_ruler = "RULER_TITLE_RAJA"

	male_heir = "RULER_TITLE_PRINCE"
	female_heir = "RULER_TITLE_PRINCESS"

	possible = {
		c:SRW ?= this
		has_law = law_type:law_monarchy
	}

	on_government_type_change = {
		change_to_hereditary = yes
	}
	on_post_government_type_change = {
		post_change_to_hereditary = yes
	}
}
"""
LOC_ZH = {
    "gov_guafen_condominium": "五国共管公署",
    "RULER_TITLE_GUAFEN_COMMISSIONER": "首席专员",
    "gov_guafen_tibet_regency": "甘丹颇章摄政政府",
    "gov_guafen_rajah": "白人罗阇王国",
}
LOC_EN = {
    "gov_guafen_condominium": "Five-Power Commission",
    "RULER_TITLE_GUAFEN_COMMISSIONER": "Chief Commissioner",
    "gov_guafen_tibet_regency": "Ganden Phodrang Regency",
    "gov_guafen_rajah": "White Rajah Kingdom",
}

# ---------------------------------------------------------------- treasury
MAJOR_TREASURY = ("USA", "GBR", "GER", "FRA", "RUS", "JAP", "KUK", "ITA", "TUR")
TREASURY_MAJOR_AMOUNT = 5000000
TREASURY_MINOR_AMOUNT = 1500000
TREASURY_CONDOMINIUM_AMOUNT = 250000
