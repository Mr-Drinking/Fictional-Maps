"""Complete polity catalog for 《瓜分世界》 (1938-06-24) on Victoria 3 1.15.3 + Tech & Res."""
import os

import guafen_config as cfg
import genlib

_pol = genlib.load_module(os.path.join(cfg.TOOLS_DIR, "polities.py"), "guafen_tools_polities")
_col = genlib.load_module(os.path.join(cfg.TOOLS_DIR, "colors.py"), "guafen_tools_colors")

# Tags that collided with a different vanilla polity (old -> current). For data written against the old tags.
TAG_RENAMES = {
    "BKH": "BKA", "BRG": "BGU", "CAY": "GUF", "GCO": "GDC", "MNC": "DMZ",
    "NGU": "NGB", "PUE": "PTR", "SML": "ITS", "SUR": "SRM", "ETH": "AOI",
}

# Each entry:
#   tag: {
#     "zh": Chinese display name, "en": English display name,
#     "overlord": None (sovereign) or sovereign tag,
#     "subject_type": None / dominion / protectorate / puppet / colony / personal_union / vassal / tributary / crown_land,
#     "ctype": recognized / colonial / unrecognized,
#     "tier": hegemony / empire / kingdom / grand_duchy / principality / city_state,
#     "capital": STATE_...,
#     "cultures": [...],
#     "religion": ...,
#     "color": (r, g, b),
#     "seat": Chinese name from polities.SEAT (for auditing),
#     "is_new_tag": True if not in vanilla/ZTR (checked automatically),
#     "gov": monarchy / parliamentary_republic / presidential_republic / council_republic / theocracy,
#     "pop_1938": target approximate population in millions (for sovereign homeland + direct holdings, or subject itself),
#     "tech_tier": 1..5 (1=leading industrial GP 1938, 2=strong power, 3=secondary/dominion, 4=semi-industrial/warlord, 5=colonial/tribal),
#   }

SOV = _col.V3  # dict GB/US/RU/FR/JP/SC/DE/OT/AH/IT/ES/PT/NL/BE/CH -> (r,g,b)

def _c(ov):
    return {
        "GBR": SOV["GB"], "USA": SOV["US"], "RUS": SOV["RU"], "FRA": SOV["FR"], "JAP": SOV["JP"],
        "SCA": SOV["SC"], "GER": SOV["DE"], "TUR": SOV["OT"], "KUK": SOV["AH"], "ITA": SOV["IT"],
        "SPA": SOV["ES"], "POR": SOV["PT"], "NET": SOV["NL"], "BEL": SOV["BE"], "SWI": SOV["CH"],
    }[ov]

COUNTRIES = {
    # ===================== 15 SOVEREIGN POWERS =====================
    "GBR": dict(zh="联合王国", en="United Kingdom", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_HOME_COUNTIES", cultures=["british", "scottish"], religion="protestant", color=SOV["GB"],
                gov="monarchy", law_dist="landed_voting", tech_tier=1, pop_1938=48.0),
    "FRA": dict(zh="法兰西共和国", en="French Republic", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_ILE_DE_FRANCE", cultures=["french"], religion="catholic", color=SOV["FR"],
                gov="parliamentary_republic", law_dist="universal_suffrage", tech_tier=1, pop_1938=42.0),
    "GER": dict(zh="德意志帝国", en="German Empire", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_BRANDENBURG", cultures=["north_german", "south_german"], religion="protestant", color=SOV["DE"],
                gov="monarchy", law_dist="wealth_voting", tech_tier=1, pop_1938=78.0),
    "RUS": dict(zh="俄罗斯帝国", en="Russian Empire", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_INGRIA", cultures=["russian"], religion="orthodox", color=SOV["RU"],
                gov="monarchy", law_dist="wealth_voting", tech_tier=2, pop_1938=195.0),
    "TUR": dict(zh="奥斯曼帝国", en="Ottoman Empire", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_EASTERN_THRACE", cultures=["turkish"], religion="sunni", color=SOV["OT"],
                gov="monarchy", law_dist="wealth_voting", tech_tier=3, pop_1938=56.0),
    "KUK": dict(zh="大奥地利合众国", en="United States of Greater Austria", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_AUSTRIA", cultures=["south_german", "slovene", "hungarian", "czech", "polish", "croat", "north_italian"], religion="catholic", color=SOV["AH"],
                gov="monarchy", law_dist="universal_suffrage", tech_tier=2, pop_1938=9.5),
    "ITA": dict(zh="意大利王国", en="Kingdom of Italy", overlord=None, subject_type=None, ctype="recognized", tier="kingdom",
                capital="STATE_LAZIO", cultures=["north_italian", "south_italian"], religion="catholic", color=SOV["IT"],
                gov="monarchy", law_dist="wealth_voting", tech_tier=2, pop_1938=41.0),
    "SPA": dict(zh="西班牙王国", en="Kingdom of Spain", overlord=None, subject_type=None, ctype="recognized", tier="kingdom",
                capital="STATE_NEW_CASTILE", cultures=["spanish"], religion="catholic", color=SOV["ES"],
                gov="monarchy", law_dist="wealth_voting", tech_tier=3, pop_1938=23.0),
    "POR": dict(zh="葡萄牙王国", en="Kingdom of Portugal", overlord=None, subject_type=None, ctype="recognized", tier="kingdom",
                capital="STATE_ESTREMADURA", cultures=["portuguese", "galician"], religion="catholic", color=SOV["PT"],
                gov="monarchy", law_dist="wealth_voting", tech_tier=3, pop_1938=10.5),
    "NET": dict(zh="尼德兰", en="Netherlands", overlord=None, subject_type=None, ctype="recognized", tier="kingdom",
                capital="STATE_HOLLAND", cultures=["dutch"], religion="protestant", color=SOV["NL"],
                gov="monarchy", law_dist="universal_suffrage", tech_tier=1, pop_1938=8.7),
    "BEL": dict(zh="比利时", en="Belgium", overlord=None, subject_type=None, ctype="recognized", tier="kingdom",
                capital="STATE_FLANDERS", cultures=["flemish", "wallonian"], religion="catholic", color=SOV["BE"],
                gov="monarchy", law_dist="universal_suffrage", tech_tier=1, pop_1938=8.4),
    "SWI": dict(zh="瑞士", en="Switzerland", overlord=None, subject_type=None, ctype="recognized", tier="kingdom",
                capital="STATE_WEST_SWITZERLAND", cultures=["alemannic", "francoprovencal", "north_italian"], religion="protestant", color=SOV["CH"],
                gov="parliamentary_republic", law_dist="universal_suffrage", tech_tier=1, pop_1938=4.2),
    "SCA": dict(zh="斯堪的纳维亚联邦", en="Scandinavian Federation", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_SVEALAND", cultures=["swedish", "norwegian", "danish", "finnish"], religion="protestant", color=SOV["SC"],
                gov="monarchy", law_dist="universal_suffrage", tech_tier=1, pop_1938=16.5),
    "USA": dict(zh="美利坚合众国", en="United States of America", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_DISTRICT_OF_COLUMBIA", cultures=["yankee", "dixie"], religion="protestant", color=SOV["US"],
                gov="presidential_republic", law_dist="universal_suffrage", tech_tier=1, pop_1938=135.0),
    "JAP": dict(zh="大日本帝国", en="Empire of Japan", overlord=None, subject_type=None, ctype="recognized", tier="empire",
                capital="STATE_KANTO", cultures=["japanese", "korean"], religion="shinto", color=SOV["JP"],
                gov="monarchy", law_dist="wealth_voting", tech_tier=2, pop_1938=96.0),

    # ===================== 1 CONDOMINIUM =====================
    "GJJ": dict(zh="五国共管区", en="Five-Power Jingjin Condominium", overlord=None, subject_type=None, ctype="recognized", tier="city_state",
                capital="STATE_BEIJING", cultures=["han", "british", "french", "north_german", "russian", "japanese"], religion="confucian", color=(186, 178, 152),
                gov="presidential_republic", law_dist="oligarchy", tech_tier=3, pop_1938=5.8, condominium=True),
}

# Primary cultures of the subjects
#   A colony under direct rule (no ruler, government or legislature of its own: the ones the map letters with
#   the bare name of the country) has the overlord's primary culture(s) and no local one. The list written in
#   its _add line below only records who lives there ("local_cultures").
#   Dominions, protectorates, Chinese autonomous governments, crown lands, Mexico and Brazil have rulers or
#   governments of their own and keep the cultures of their _add line. So do the six Spanish American
#   viceroyalties and captaincies general, which are subject type colony but have had assemblies of their own
#   since 1821 (世界观与分歧点.md).
OWN_ASSEMBLY_COLONIES = ("UCA", "CLM", "VNZ", "PEU", "CHL", "ARG")

def _add(tag, zh, en, ov, stype, ctype, tier, cap, cultures, rel, gov="monarchy", tech=4, pop=None, seat=None, color=None):
    assert tag not in COUNTRIES, f"Duplicate tag {tag}"
    local = list(cultures)
    if stype == "colony" and tag not in OWN_ASSEMBLY_COLONIES:
        cultures = list(COUNTRIES[ov]["cultures"])
    COUNTRIES[tag] = dict(
        zh=zh, en=en, overlord=ov, subject_type=stype, ctype=ctype, tier=tier,
        capital=cap, cultures=cultures, local_cultures=local, religion=rel, color=color or _c(ov),
        gov=gov, tech_tier=tech, pop_1938=pop, seat=seat or zh,
    )

# ===================== GBR DEPENDENCIES (46) =====================
_add("CAN", "加拿大自治领", "Dominion of Canada", "GBR", "dominion", "colonial", "kingdom", "STATE_ONTARIO", ["anglo_canadian", "franco_canadian"], "protestant", "parliamentary_republic", 2, 11.2)
_add("NEW", "纽芬兰", "Newfoundland", "GBR", "colony", "colonial", "principality", "STATE_NEWFOUNDLAND", ["anglo_canadian"], "protestant", "parliamentary_republic", 2, 0.3)
_add("BMU", "百慕大", "Bermuda", "GBR", "colony", "colonial", "city_state", "STATE_BERMUDA", ["british", "afro_caribbean"], "protestant", "parliamentary_republic", 3, 0.03)
_add("BAH", "巴哈马", "Bahamas", "GBR", "colony", "colonial", "principality", "STATE_BAHAMAS", ["afro_caribbean", "british"], "protestant", "parliamentary_republic", 3, 0.07)
_add("JAM", "牙买加", "Jamaica", "GBR", "colony", "colonial", "principality", "STATE_JAMAICA", ["afro_caribbean", "british"], "protestant", "parliamentary_republic", 4, 1.15)
_add("TTB", "特立尼达", "Trinidad", "GBR", "colony", "colonial", "principality", "STATE_WEST_INDIES", ["afro_caribbean", "british"], "protestant", "parliamentary_republic", 4, 0.46)
_add("BGU", "英属圭亚那", "British Guiana", "GBR", "colony", "colonial", "principality", "STATE_GUAYANA", ["afro_caribbean", "british"], "protestant", "parliamentary_republic", 4, 0.34)
_add("BLZ", "洪都拉斯", "British Honduras", "GBR", "colony", "colonial", "principality", "STATE_GUATEMALA", ["british", "central_american"], "protestant", "parliamentary_republic", 4, 0.06)
_add("MIS", "米斯基托王国", "Kingdom of Mosquitia", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_NICARAGUA", ["miskito", "central_american"], "protestant", "monarchy", 5, 0.12)
_add("LWI", "英属背风群岛", "British Leeward Islands", "GBR", "colony", "colonial", "principality", "STATE_WEST_INDIES", ["afro_caribbean", "british"], "protestant", "parliamentary_republic", 4, 0.10)
_add("WWI", "英属向风群岛", "British Windward Islands", "GBR", "colony", "colonial", "principality", "STATE_WEST_INDIES", ["afro_caribbean", "british"], "protestant", "parliamentary_republic", 4, 0.25)
_add("BRB", "巴巴多斯", "Barbados", "GBR", "colony", "colonial", "city_state", "STATE_WEST_INDIES", ["afro_caribbean", "british"], "protestant", "parliamentary_republic", 4, 0.19)
_add("FLK", "福克兰群岛", "Falkland Islands", "GBR", "colony", "colonial", "city_state", "STATE_SOUTH_ATLANTIC_ISLANDS", ["british"], "protestant", "parliamentary_republic", 3, 0.003)
_add("SHL", "圣赫勒拿", "Saint Helena", "GBR", "colony", "colonial", "city_state", "STATE_SOUTH_ATLANTIC_ISLANDS", ["british"], "protestant", "parliamentary_republic", 3, 0.005)
_add("IRE", "爱尔兰自治领", "Dominion of Ireland", "GBR", "dominion", "recognized", "kingdom", "STATE_LEINSTER", ["irish"], "catholic", "parliamentary_republic", 2, 2.95)
_add("IOM", "马恩岛", "Isle of Man", "GBR", "colony", "colonial", "city_state", "STATE_LANCASHIRE", ["british"], "protestant", "parliamentary_republic", 2, 0.05)
_add("MLT", "马耳他", "Malta", "GBR", "colony", "colonial", "city_state", "STATE_MALTA", ["maltese", "british"], "catholic", "parliamentary_republic", 3, 0.26)
_add("ION", "伊奥尼亚群岛", "Ionian Islands", "GBR", "colony", "colonial", "principality", "STATE_IONIAN_ISLANDS", ["greek", "british"], "orthodox", "parliamentary_republic", 3, 0.22)
_add("ZAN", "桑给巴尔苏丹国", "Sultanate of Zanzibar", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_ZANZIBAR", ["swahili", "bedouin"], "sunni", "monarchy", 5, 0.25)
_add("GAM", "冈比亚", "Gambia", "GBR", "colony", "colonial", "principality", "STATE_SENEGAL", ["wolof", "mande"], "sunni", "parliamentary_republic", 5, 0.20)
_add("SIL", "塞拉利昂", "Sierra Leone", "GBR", "colony", "colonial", "principality", "STATE_SIERRA_LEONE", ["mande", "british"], "protestant", "parliamentary_republic", 5, 1.8)
_add("GDC", "黄金海岸", "Gold Coast", "GBR", "colony", "colonial", "principality", "STATE_GOLD_COAST", ["akan", "british"], "protestant", "parliamentary_republic", 5, 3.6)
_add("NIG", "尼日利亚", "Nigeria", "GBR", "colony", "colonial", "kingdom", "STATE_YORUBA_STATES", ["yoruba", "hausa", "ibo"], "protestant", "parliamentary_republic", 5, 22.0)
_add("EGY", "埃及王国", "Kingdom of Egypt", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_LOWER_EGYPT", ["misri"], "sunni", "monarchy", 4, 16.0)
_add("SUD", "英埃苏丹", "Anglo-Egyptian Sudan", "GBR", "colony", "colonial", "kingdom", "STATE_BLUE_NILE", ["sudanese", "fur"], "sunni", "parliamentary_republic", 5, 6.2)
_add("BSL", "英属索马里兰", "British Somaliland", "GBR", "colony", "colonial", "principality", "STATE_SOMALILAND", ["somali"], "sunni", "parliamentary_republic", 5, 0.4)
_add("BUG", "乌干达", "Uganda", "GBR", "colony", "colonial", "kingdom", "STATE_UGANDA", ["baganda"], "protestant", "parliamentary_republic", 5, 4.1)
_add("BEA", "英属东非", "British East Africa", "GBR", "colony", "colonial", "kingdom", "STATE_KENYA", ["kikuyu", "swahili"], "protestant", "parliamentary_republic", 5, 4.5)
_add("RHO", "罗德西亚", "Rhodesia", "GBR", "colony", "colonial", "kingdom", "STATE_ZAMBEZI", ["british", "shona"], "protestant", "parliamentary_republic", 3, 2.9)
_add("NYS", "尼亚萨兰", "Nyasaland", "GBR", "colony", "colonial", "principality", "STATE_MOCAMBIQUE", ["chewa"], "protestant", "parliamentary_republic", 5, 1.9)
_add("BEC", "贝专纳", "Bechuanaland", "GBR", "colony", "colonial", "principality", "STATE_BOTSWANA", ["tswana"], "protestant", "parliamentary_republic", 5, 0.27)
_add("SAF", "南非联邦", "Union of South Africa", "GBR", "dominion", "colonial", "kingdom", "STATE_TRANSVAAL", ["boer", "british"], "protestant", "parliamentary_republic", 2, 10.0)
_add("SEY", "塞舌尔", "Seychelles", "GBR", "colony", "colonial", "city_state", "STATE_INDIAN_OCEAN_TERRITORY", ["british", "french"], "catholic", "parliamentary_republic", 4, 0.03)
_add("MAU", "毛里求斯", "Mauritius", "GBR", "colony", "colonial", "city_state", "STATE_INDIAN_OCEAN_TERRITORY", ["british", "french", "bengali"], "protestant", "parliamentary_republic", 4, 0.42)
_add("ADE", "亚丁保护国", "Aden Protectorate", "GBR", "protectorate", "unrecognized", "principality", "STATE_YEMEN", ["yemenite"], "sunni", "monarchy", 5, 0.7)
_add("OMA", "阿曼苏丹国", "Sultanate of Oman", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_OMAN", ["bedouin"], "ibadi", "monarchy", 5, 0.4)
_add("ABU", "特鲁西尔诸邦", "Trucial States", "GBR", "protectorate", "unrecognized", "principality", "STATE_ABU_DHABI", ["bedouin"], "sunni", "monarchy", 5, 0.1)
_add("QTR", "卡塔尔酋长国", "Sheikhdom of Qatar", "GBR", "protectorate", "unrecognized", "principality", "STATE_ABU_DHABI", ["bedouin"], "sunni", "monarchy", 5, 0.03)
_add("BHN", "巴林酋长国", "Sheikhdom of Bahrain", "GBR", "protectorate", "unrecognized", "principality", "STATE_ABU_DHABI", ["bedouin", "mashriqi"], "shiite", "monarchy", 5, 0.10)
_add("BPE", "英属波斯", "British Persia", "GBR", "colony", "colonial", "kingdom", "STATE_FARS", ["persian", "british"], "shiite", "parliamentary_republic", 4, 3.8)
_add("KAL", "卡拉特汗国", "Khanate of Kalat", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_BALUCHISTAN", ["baluchi"], "sunni", "monarchy", 5, 1.1)
_add("AFG", "阿富汗王国", "Kingdom of Afghanistan", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_KABUL", ["pashtun", "tajik"], "sunni", "monarchy", 5, 6.8)
_add("TIB", "甘丹颇章", "Ganden Phodrang", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_LHASA", ["tibetan"], "gelugpa", "theocracy", 5, 3.2)
_add("BIC", "英属印度", "British India", "GBR", "colony", "colonial", "empire", "STATE_DELHI", ["british", "bengali", "hindustani"], "hindu", "parliamentary_republic", 3, 355.0)
_add("NEP", "尼泊尔王国", "Kingdom of Nepal", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_HIMALAYAS", ["nepali"], "hindu", "monarchy", 5, 6.0)
_add("SIK", "锡金王国", "Kingdom of Sikkim", "GBR", "protectorate", "unrecognized", "principality", "STATE_EASTERN_HIMALAYAS", ["tibetan", "nepali"], "gelugpa", "monarchy", 5, 0.12)
_add("BHU", "不丹王国", "Kingdom of Bhutan", "GBR", "protectorate", "unrecognized", "principality", "STATE_EASTERN_HIMALAYAS", ["tibetan"], "gelugpa", "monarchy", 5, 0.5)
_add("BUR", "英属印度支那", "British Indochina", "GBR", "colony", "colonial", "kingdom", "STATE_PEGU", ["burmese", "thai"], "theravada", "parliamentary_republic", 4, 24.5)
_add("CEY", "锡兰", "Ceylon", "GBR", "colony", "colonial", "kingdom", "STATE_CEYLON", ["sinhala", "tamil"], "theravada", "parliamentary_republic", 4, 5.8)
_add("MLD", "马尔代夫苏丹国", "Sultanate of Maldives", "GBR", "protectorate", "unrecognized", "principality", "STATE_CEYLON", ["sinhala"], "sunni", "monarchy", 5, 0.08)
_add("MLY", "马来亚", "Malaya", "GBR", "colony", "colonial", "kingdom", "STATE_MALAYA", ["malay", "british", "han"], "sunni", "parliamentary_republic", 3, 5.4)
_add("SRW", "砂拉越王国", "Kingdom of Sarawak", "GBR", "protectorate", "unrecognized", "kingdom", "STATE_NORTH_BORNEO", ["british", "malay", "bornean"], "protestant", "monarchy", 4, 0.85)
_add("HKG", "香港", "Hong Kong", "GBR", "colony", "colonial", "kingdom", "STATE_SHAOZHOU", ["british", "yue", "han"], "protestant", "parliamentary_republic", 3, 21.0)
_add("NBO", "宁波", "Ningbo", "GBR", "colony", "colonial", "principality", "STATE_ZHEJIANG", ["british", "han"], "protestant", "parliamentary_republic", 3, 3.2)
_add("GUI", "贵州自治政府", "Guizhou Autonomous Government", "GBR", "puppet", "unrecognized", "kingdom", "STATE_GUIZHOU", ["han", "miao"], "confucian", "presidential_republic", 4, 11.5)
_add("SCG", "四川自治政府", "Sichuan Autonomous Government", "GBR", "puppet", "unrecognized", "kingdom", "STATE_SICHUAN", ["han"], "confucian", "presidential_republic", 4, 48.0)
_add("HNA", "湖南自治政府", "Hunan Autonomous Government", "GBR", "puppet", "unrecognized", "kingdom", "STATE_HUNAN", ["han"], "confucian", "presidential_republic", 4, 29.0)
_add("CJS", "长江联省", "Yangtze United Provinces", "GBR", "puppet", "unrecognized", "kingdom", "STATE_NANJING", ["han"], "confucian", "presidential_republic", 4, 62.0)
_add("NGB", "英属新几内亚", "British New Guinea", "GBR", "colony", "colonial", "principality", "STATE_EASTERN_NEW_GUINEA", ["melanesian", "british"], "protestant", "parliamentary_republic", 5, 1.3)
_add("SLM", "所罗门群岛", "Solomon Islands", "GBR", "colony", "colonial", "principality", "STATE_SOLOMON_ISLANDS", ["melanesian"], "protestant", "parliamentary_republic", 5, 0.09)
_add("NHB", "新赫布里底", "New Hebrides", "GBR", "colony", "colonial", "city_state", "STATE_VANUATU", ["melanesian"], "protestant", "parliamentary_republic", 5, 0.04)
_add("FJI", "斐济", "Fiji", "GBR", "colony", "colonial", "principality", "STATE_FIJI", ["melanesian"], "protestant", "parliamentary_republic", 5, 0.21)
_add("GEI", "吉尔伯特及埃利斯群岛", "Gilbert and Ellice Islands", "GBR", "colony", "colonial", "city_state", "STATE_EAST_MICRONESIA", ["micronesian"], "protestant", "parliamentary_republic", 5, 0.03)
_add("SAM", "萨摩亚", "Samoa", "GBR", "colony", "colonial", "city_state", "STATE_TONGA", ["polynesian"], "protestant", "parliamentary_republic", 5, 0.06)
_add("PTC", "皮特凯恩", "Pitcairn", "GBR", "colony", "colonial", "city_state", "STATE_TAHITI", ["british"], "protestant", "parliamentary_republic", 4, 0.001)
_add("AST", "澳大利亚自治领", "Commonwealth of Australia", "GBR", "dominion", "colonial", "kingdom", "STATE_NEW_SOUTH_WALES", ["australian"], "protestant", "parliamentary_republic", 2, 6.9)
_add("NZL", "新西兰自治领", "Dominion of New Zealand", "GBR", "dominion", "colonial", "kingdom", "STATE_NORTH_ISLAND", ["australian", "maori"], "protestant", "parliamentary_republic", 2, 1.6)

# ===================== FRA DEPENDENCIES (16) =====================
_add("SPM", "圣皮埃尔和密克隆", "Saint Pierre and Miquelon", "FRA", "colony", "colonial", "city_state", "STATE_NEWFOUNDLAND", ["french"], "catholic", "parliamentary_republic", 3, 0.004)
_add("HAI", "圣多曼格", "Saint-Domingue", "FRA", "colony", "colonial", "principality", "STATE_HAITI", ["afro_antillean", "french"], "catholic", "parliamentary_republic", 4, 2.7)
_add("GDL", "瓜德罗普", "Guadeloupe", "FRA", "colony", "colonial", "city_state", "STATE_WEST_INDIES", ["afro_antillean", "french"], "catholic", "parliamentary_republic", 4, 0.28)
_add("MTQ", "马提尼克", "Martinique", "FRA", "colony", "colonial", "city_state", "STATE_WEST_INDIES", ["afro_antillean", "french"], "catholic", "parliamentary_republic", 4, 0.25)
_add("GUF", "法属圭亚那", "French Guiana", "FRA", "colony", "colonial", "principality", "STATE_GUAYANA", ["french", "afro_antillean"], "catholic", "parliamentary_republic", 4, 0.03)
_add("MOR", "法属摩洛哥", "French Morocco", "FRA", "colony", "colonial", "kingdom", "STATE_FEZ", ["maghrebi", "berber"], "sunni", "monarchy", 4, 6.5)
_add("ALD", "阿尔及利亚", "Algeria", "FRA", "colony", "colonial", "kingdom", "STATE_ALGIERS", ["maghrebi", "french"], "sunni", "parliamentary_republic", 3, 7.5)
_add("FWA", "法属西非", "French West Africa", "FRA", "colony", "colonial", "empire", "STATE_SENEGAL", ["wolof", "mande", "fulbe", "french"], "sunni", "parliamentary_republic", 5, 15.0)
_add("FEA", "法属赤道非洲", "French Equatorial Africa", "FRA", "colony", "colonial", "kingdom", "STATE_CONGO", ["fluvian_bantu", "fang", "french"], "animist", "parliamentary_republic", 5, 3.6)
_add("DJI", "法属索马里", "French Somaliland", "FRA", "colony", "colonial", "city_state", "STATE_ERITREA", ["somali", "afar"], "sunni", "parliamentary_republic", 5, 0.05)
_add("MAD", "马达加斯加", "Madagascar", "FRA", "colony", "colonial", "kingdom", "STATE_NORTH_MADAGASCAR", ["malagasy", "french"], "animist", "parliamentary_republic", 5, 3.9)
_add("REU", "留尼汪", "Reunion", "FRA", "colony", "colonial", "city_state", "STATE_INDIAN_OCEAN_TERRITORY", ["french", "afro_antillean"], "catholic", "parliamentary_republic", 4, 0.21)
_add("PND", "法属印度", "French India", "FRA", "colony", "colonial", "city_state", "STATE_MADRAS", ["tamil", "french"], "hindu", "parliamentary_republic", 4, 0.30)
_add("INC", "法属印度支那联邦", "French Indochinese Federation", "FRA", "colony", "colonial", "empire", "STATE_TONKIN", ["vietnamese", "khmer", "lao", "han", "thai", "french"], "mahayana", "parliamentary_republic", 4, 52.0)
_add("NCL", "新喀里多尼亚", "New Caledonia", "FRA", "colony", "colonial", "principality", "STATE_KANAK", ["melanesian", "french"], "catholic", "parliamentary_republic", 5, 0.06)
_add("TAH", "塔希提", "Tahiti", "FRA", "colony", "colonial", "principality", "STATE_TAHITI", ["polynesian", "french"], "protestant", "parliamentary_republic", 4, 0.05)

# ===================== SPA DEPENDENCIES (10) =====================
_add("MEX", "墨西哥自治邦", "Autonomous State of Mexico", "SPA", "dominion", "recognized", "empire", "STATE_MEXICO", ["mexican"], "catholic", "monarchy", 3, 18.5)
_add("UCA", "西属中美洲", "Spanish Central America", "SPA", "colony", "colonial", "kingdom", "STATE_GUATEMALA", ["central_american"], "catholic", "monarchy", 4, 7.6)
_add("CLM", "新格拉纳达", "New Granada", "SPA", "colony", "colonial", "kingdom", "STATE_CUNDINAMARCA", ["north_andean", "spanish"], "catholic", "monarchy", 4, 11.4)
_add("VNZ", "委内瑞拉", "Venezuela", "SPA", "colony", "colonial", "kingdom", "STATE_MIRANDA", ["north_andean", "spanish"], "catholic", "monarchy", 4, 3.6)
_add("PEU", "秘鲁", "Peru", "SPA", "colony", "colonial", "kingdom", "STATE_LIMA", ["south_andean", "spanish"], "catholic", "monarchy", 4, 6.8)
_add("CHL", "智利", "Chile", "SPA", "colony", "colonial", "kingdom", "STATE_SANTIAGO", ["south_andean", "spanish"], "catholic", "monarchy", 3, 4.9)
_add("ARG", "拉普拉塔", "La Plata", "SPA", "colony", "colonial", "empire", "STATE_BUENOS_AIRES", ["platinean", "spanish"], "catholic", "monarchy", 3, 17.5)
_add("SMR", "西属摩洛哥", "Spanish Morocco", "SPA", "colony", "colonial", "principality", "STATE_AL_RIF", ["maghrebi", "berber"], "sunni", "monarchy", 4, 0.85)
_add("SSH", "西属撒哈拉", "Spanish Sahara", "SPA", "colony", "colonial", "principality", "STATE_WEST_SAHARA", ["bidan", "berber"], "sunni", "monarchy", 5, 0.05)
_add("SGN", "西属几内亚", "Spanish Guinea", "SPA", "colony", "colonial", "principality", "STATE_SOUTH_CAMEROON", ["fang", "spanish"], "catholic", "monarchy", 5, 0.16)

# ===================== USA DEPENDENCIES (4) =====================
_add("DOM", "圣多明各", "Santo Domingo", "USA", "colony", "colonial", "principality", "STATE_SANTO_DOMINGO", ["caribeno", "afro_caribeno"], "catholic", "presidential_republic", 4, 1.6)
_add("PTR", "波多黎各", "Puerto Rico", "USA", "colony", "colonial", "principality", "STATE_PUERTO_RICO", ["caribeno", "yankee"], "catholic", "presidential_republic", 3, 1.8)
_add("PHI", "菲律宾", "Philippines", "USA", "colony", "colonial", "kingdom", "STATE_LUZON", ["tagalog", "visayan"], "catholic", "presidential_republic", 4, 15.8)
_add("LIB", "利比里亚", "Liberia", "USA", "colony", "colonial", "principality", "STATE_LIBERIA", ["afro_american", "mande"], "protestant", "presidential_republic", 5, 0.78)

# ===================== JAP DEPENDENCIES (9) =====================
_add("DMZ", "大满洲帝国", "Empire of Manchuria", "JAP", "protectorate", "unrecognized", "empire", "STATE_SOUTHERN_MANCHURIA", ["manchu", "han"], "confucian", "monarchy", 3, 30.0)
_add("JNB", "华北联省", "North China United Provinces", "JAP", "puppet", "unrecognized", "kingdom", "STATE_ZHILI", ["han"], "confucian", "presidential_republic", 4, 58.0)
_add("SHX", "山西", "Shanxi", "JAP", "puppet", "unrecognized", "kingdom", "STATE_SHANXI", ["han"], "confucian", "presidential_republic", 4, 11.5)
_add("ZGS", "浙赣联省自治政府", "Zhejiang-Jiangxi Autonomous Government", "JAP", "puppet", "unrecognized", "kingdom", "STATE_ZHEJIANG", ["han"], "confucian", "presidential_republic", 4, 34.0)
_add("FJZ", "福建", "Fukien", "JAP", "colony", "colonial", "kingdom", "STATE_FUJIAN", ["han", "min", "japanese"], "confucian", "monarchy", 4, 12.0)
_add("TAI", "台湾", "Formosa", "JAP", "colony", "colonial", "kingdom", "STATE_FORMOSA", ["min", "han", "japanese"], "confucian", "monarchy", 3, 5.7)
_add("MCR", "日属南洋群岛", "Japanese South Seas Mandate", "JAP", "colony", "colonial", "principality", "STATE_WEST_MICRONESIA", ["micronesian", "japanese"], "shinto", "monarchy", 4, 0.12)
_add("GUM", "关岛", "Guam", "JAP", "colony", "colonial", "city_state", "STATE_WEST_MICRONESIA", ["micronesian", "japanese"], "catholic", "monarchy", 4, 0.02)
_add("NRU", "瑙鲁", "Nauru", "JAP", "colony", "colonial", "city_state", "STATE_NAURU", ["micronesian", "japanese"], "protestant", "monarchy", 4, 0.003)

# ===================== NET DEPENDENCIES (3) =====================
_add("SRM", "苏里南", "Suriname", "NET", "colony", "colonial", "principality", "STATE_GUAYANA", ["dutch", "afro_caribbean"], "protestant", "parliamentary_republic", 4, 0.17)
_add("CUR", "库拉索", "Curacao", "NET", "colony", "colonial", "city_state", "STATE_WEST_INDIES", ["dutch", "afro_caribbean"], "catholic", "parliamentary_republic", 3, 0.10)
_add("DEI", "荷属东印度", "Dutch East Indies", "NET", "colony", "colonial", "empire", "STATE_WEST_JAVA", ["javan", "sumatran", "dutch"], "sunni", "parliamentary_republic", 4, 68.0)

# ===================== BEL DEPENDENCIES (1) =====================
_add("COG", "比属刚果", "Belgian Congo", "BEL", "colony", "colonial", "empire", "STATE_BAS_CONGO", ["bakongo", "fluvian_bantu", "flemish"], "catholic", "monarchy", 5, 10.5)

# ===================== POR DEPENDENCIES (9) =====================
_add("BRZ", "巴西王国", "Kingdom of Brazil", "POR", "personal_union", "recognized", "empire", "STATE_RIO_DE_JANEIRO", ["brazilian", "portuguese"], "catholic", "monarchy", 3, 41.5)
_add("CVB", "佛得角", "Cape Verde", "POR", "colony", "colonial", "city_state", "STATE_CAPE_VERDE", ["portuguese", "afro_brazilian"], "catholic", "monarchy", 4, 0.17)
_add("PGU", "葡属几内亚", "Portuguese Guinea", "POR", "colony", "colonial", "principality", "STATE_GUINEA", ["fulbe", "mande", "portuguese"], "animist", "monarchy", 5, 0.55)
_add("STP", "圣多美和普林西比", "Sao Tome and Principe", "POR", "colony", "colonial", "city_state", "STATE_SOUTH_CAMEROON", ["portuguese"], "catholic", "monarchy", 4, 0.06)
_add("ANG", "安哥拉", "Angola", "POR", "colony", "colonial", "kingdom", "STATE_NORTH_ANGOLA", ["ovimbundu", "kavango_bantu", "portuguese"], "catholic", "monarchy", 5, 3.6)
_add("CAB", "卡宾达", "Cabinda", "POR", "colony", "colonial", "city_state", "STATE_CONGO", ["bakongo", "portuguese"], "catholic", "monarchy", 5, 0.05)
_add("MOZ", "莫桑比克", "Mozambique", "POR", "colony", "colonial", "kingdom", "STATE_LOURENCO_MARQUES", ["sena", "makua", "portuguese"], "catholic", "monarchy", 5, 4.8)
_add("GOA", "葡属印度", "Portuguese India", "POR", "colony", "colonial", "city_state", "STATE_BOMBAY", ["marathi", "portuguese"], "catholic", "monarchy", 4, 0.62)
_add("TMR", "帝汶与索洛", "Timor and Solor", "POR", "colony", "colonial", "principality", "STATE_SUNDA_ISLANDS", ["moluccan", "portuguese"], "catholic", "monarchy", 5, 1.1)

# ===================== GER DEPENDENCIES (5) =====================
_add("TOG", "多哥", "Togo", "GER", "colony", "colonial", "principality", "STATE_TOGO", ["ewe", "north_german"], "animist", "monarchy", 4, 1.1)
_add("CMR", "喀麦隆", "Kamerun", "GER", "colony", "colonial", "kingdom", "STATE_SOUTH_CAMEROON", ["equatorial_bantu", "fulbe", "north_german"], "animist", "monarchy", 4, 3.4)
_add("GDA", "德属东非", "German East Africa", "GER", "colony", "colonial", "kingdom", "STATE_ZANZIBAR", ["swahili", "lacustrine_bantu", "north_german"], "sunni", "monarchy", 4, 6.2)
_add("GSA", "德属西南非", "German South West Africa", "GER", "colony", "colonial", "kingdom", "STATE_HEREROLAND", ["herero", "khoisan", "north_german"], "protestant", "monarchy", 4, 0.33)
_add("GEA", "德属东亚", "German East Asia", "GER", "colony", "colonial", "kingdom", "STATE_SHANDONG", ["han", "north_german"], "confucian", "monarchy", 3, 37.0)

# ===================== ITA DEPENDENCIES (7) =====================
_add("TUN", "突尼斯贝伊国", "Beylik of Tunis", "ITA", "protectorate", "unrecognized", "kingdom", "STATE_TUNISIA", ["maghrebi"], "sunni", "monarchy", 4, 2.7)
_add("LBY", "利比亚", "Libya", "ITA", "colony", "colonial", "kingdom", "STATE_TRIPOLI", ["maghrebi", "bedouin", "south_italian"], "sunni", "monarchy", 4, 0.9)
_add("ERI", "厄立特里亚", "Eritrea", "ITA", "colony", "colonial", "principality", "STATE_ERITREA", ["tigray", "afar", "south_italian"], "oriental_orthodox", "monarchy", 4, 0.7)
_add("AOI", "意属东非", "Italian East Africa", "ITA", "colony", "colonial", "empire", "STATE_OROMIA", ["amhara", "oromo", "south_italian"], "oriental_orthodox", "monarchy", 5, 11.5)
_add("ITS", "意属索马里", "Italian Somaliland", "ITA", "colony", "colonial", "principality", "STATE_SOMALILAND", ["somali", "south_italian"], "sunni", "monarchy", 5, 1.1)
_add("DOD", "多德卡尼斯群岛", "Dodecanese Islands", "ITA", "colony", "colonial", "city_state", "STATE_EAST_AEGEAN_ISLANDS", ["greek", "south_italian"], "orthodox", "monarchy", 3, 0.14)
_add("IEA", "意属东亚", "Italian East Asia", "ITA", "colony", "colonial", "city_state", "STATE_ZHEJIANG", ["han", "south_italian"], "confucian", "monarchy", 3, 0.35)

# ===================== SCA DEPENDENCIES (2) =====================
_add("GRN", "格陵兰", "Greenland", "SCA", "colony", "colonial", "principality", "STATE_GREENLAND", ["inuit", "danish"], "protestant", "monarchy", 4, 0.02)
_add("DWI", "斯属西印度", "Scandinavian West Indies", "SCA", "colony", "colonial", "city_state", "STATE_WEST_INDIES", ["afro_caribbean", "danish"], "protestant", "monarchy", 3, 0.03)

# ===================== RUS DEPENDENCIES (4) =====================
_add("RPE", "俄属波斯", "Russian Persia", "RUS", "colony", "colonial", "kingdom", "STATE_IRAKAJEMI", ["persian", "azerbaijani", "russian"], "shiite", "monarchy", 4, 8.2)
_add("KHI", "希瓦汗国", "Khanate of Khiva", "RUS", "protectorate", "unrecognized", "kingdom", "STATE_KHIVA", ["uzbek", "turkmen"], "sunni", "monarchy", 5, 0.9)
_add("BKA", "布哈拉埃米尔国", "Emirate of Bukhara", "RUS", "protectorate", "unrecognized", "kingdom", "STATE_UZBEKIA", ["uzbek", "tajik"], "sunni", "monarchy", 5, 3.3)
_add("SHG", "陕甘联省自治政府", "Shaanxi-Gansu Autonomous Government", "RUS", "puppet", "unrecognized", "kingdom", "STATE_XIAN", ["han"], "confucian", "presidential_republic", 4, 18.0)

# ===================== TUR DEPENDENCIES (8) =====================
_add("KWT", "科威特酋长国", "Sheikhdom of Kuwait", "TUR", "protectorate", "unrecognized", "principality", "STATE_BASRA", ["bedouin"], "sunni", "monarchy", 4, 0.08)
_add("JBS", "哈伊勒酋长国", "Emirate of Hail", "TUR", "protectorate", "unrecognized", "principality", "STATE_HAIL", ["bedouin"], "sunni", "monarchy", 5, 0.45)
_add("NEJ", "内志酋长国", "Emirate of Nejd", "TUR", "protectorate", "unrecognized", "kingdom", "STATE_NEJD", ["bedouin"], "sunni", "monarchy", 5, 1.3)
_add("YEM", "也门教长国", "Imamate of Yemen", "TUR", "protectorate", "unrecognized", "kingdom", "STATE_YEMEN", ["yemenite"], "shiite", "theocracy", 5, 2.5)
_add("GRE", "希腊公国", "Principality of Greece", "TUR", "protectorate", "recognized", "kingdom", "STATE_ATTICA", ["greek"], "orthodox", "monarchy", 3, 2.4)
_add("SER", "塞尔维亚公国", "Principality of Serbia", "TUR", "protectorate", "recognized", "principality", "STATE_WESTERN_SERBIA", ["serb"], "orthodox", "monarchy", 3, 3.5)
_add("WAL", "瓦拉几亚公国", "Principality of Wallachia", "TUR", "protectorate", "recognized", "principality", "STATE_WALLACHIA", ["romanian"], "orthodox", "monarchy", 3, 4.9)
_add("MOL", "摩尔达维亚公国", "Principality of Moldavia", "TUR", "protectorate", "recognized", "principality", "STATE_MOLDAVIA", ["romanian"], "orthodox", "monarchy", 3, 4.2)

# ===================== KUK FEDERAL CROWN LANDS (5, austria.py) =====================
_add("HUN", "匈牙利王国", "Kingdom of Hungary", "KUK", "crown_land", "recognized", "kingdom", "STATE_CENTRAL_HUNGARY", ["hungarian", "slovak", "romanian"], "catholic", "monarchy", 2, 22.5, seat="AH:匈牙利")
_add("BOH", "波希米亚王国", "Kingdom of Bohemia", "KUK", "crown_land", "recognized", "kingdom", "STATE_BOHEMIA", ["czech", "south_german"], "catholic", "monarchy", 2, 11.2, seat="AH:波希米亚")
_add("GAL", "加利西亚与洛多梅里亚王国", "Kingdom of Galicia and Lodomeria", "KUK", "crown_land", "recognized", "kingdom", "STATE_EAST_GALICIA", ["polish", "ukrainian"], "catholic", "monarchy", 3, 10.8, seat="AH:加利西亚")
_add("CRO", "克罗地亚王国", "Kingdom of Croatia", "KUK", "crown_land", "recognized", "kingdom", "STATE_CROATIA", ["croat", "serb"], "catholic", "monarchy", 3, 3.8, seat="AH:克罗地亚")
_add("VEN", "威尼西亚王国", "Kingdom of Venetia", "KUK", "crown_land", "recognized", "kingdom", "STATE_VENETIA", ["north_italian"], "catholic", "monarchy", 2, 5.2, seat="AH:威尼托")

# Verify 100% coverage of polities.SEAT (excluding KUK federal states from austria.py)!
# Leased ground that the map letters with a seat of its own but that is no country here: its power holds it directly.
LEASES = {"威海卫"}
_seat_names = {v["seat"] for v in COUNTRIES.values() if v.get("overlord") is not None and not str(v.get("seat", "")).startswith("AH:")}
_missing = set(_pol.SEAT.keys()) - _seat_names - LEASES
_extra = _seat_names - set(_pol.SEAT.keys())
assert not _missing, f"Missing SEAT polities: {_missing}"
assert not _extra, f"Extra SEAT polities: {_extra}"

if __name__ == "__main__":
    print(f"Catalog OK! Total countries: {len(COUNTRIES)}")
    sov = [t for t, v in COUNTRIES.items() if v["overlord"] is None and not v.get("condominium")]
    cond = [t for t, v in COUNTRIES.items() if v.get("condominium")]
    subs = [t for t, v in COUNTRIES.items() if v["overlord"] is not None]
    print(f"  Sovereign: {len(sov)}, Condominiums: {len(cond)}, Subjects: {len(subs)}")
    by_ov = {}
    for t, v in COUNTRIES.items():
        if v["overlord"]:
            by_ov.setdefault(v["overlord"], []).append(t)
    for ov, lst in sorted(by_ov.items(), key=lambda kv: -len(kv[1])):
        print(f"  {ov}: {len(lst)} subjects")
