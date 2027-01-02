"""Data tables of gen_diplomacy.py (relations, rivalries, power blocs, treaties) and of diplo_rules.py
(limits of AI annexation). Owner: diplomacy.

LOC_ZH / LOC_EN (bloc, treaty and clause names) are merged into the main localisation file by
gen_countries_loc.py: add keys here. RULES_LOC_* is written by diplo_rules.py.
"""

# ---------------------------------------------------------------- relations (1938 tensions)
RELATIONS = [
    ("GBR", "GER", -20), ("GBR", "FRA", 35), ("GBR", "RUS", -10), ("GBR", "TUR", 25),
    ("GBR", "JAP", 15), ("GBR", "USA", 40), ("GBR", "POR", 50), ("GBR", "ITA", 5),
    ("GER", "KUK", 45), ("GER", "FRA", -25), ("GER", "TUR", 20), ("GER", "RUS", -15), ("GER", "JAP", -10),
    ("RUS", "TUR", -35), ("RUS", "SCA", -20), ("RUS", "KUK", -25), ("RUS", "FRA", 25), ("RUS", "JAP", 10),
    ("ITA", "KUK", -30), ("ITA", "TUR", -25), ("ITA", "FRA", 10), ("ITA", "GER", 10),
    ("SPA", "POR", -25), ("SPA", "USA", -20), ("SPA", "FRA", 15), ("SPA", "GBR", 10),
    ("USA", "JAP", 5), ("USA", "FRA", 25), ("USA", "GER", 5),
    ("SWI", "GER", 10), ("SWI", "FRA", 15), ("SWI", "KUK", 10), ("SWI", "ITA", 10),
    ("BEL", "GBR", 35), ("BEL", "FRA", 35), ("NET", "GBR", 25), ("NET", "GER", 10),
]

RIVALRIES = [("GBR", "GER"), ("RUS", "TUR"), ("ITA", "KUK"), ("FRA", "GER")]

# ---------------------------------------------------------------- power blocs
# (leader, name key, colour, founding date, identity, principle 1, principle 2 (DLC), members)
POWER_BLOCS = [
    ("GBR", "PB_BRITISH_EMPIRE_1938", "{ 230 69 78 }", "1784.5.12", "identity_sovereign_empire", "principle_vassalization_2", "principle_colonial_offices_2", []),
    ("GER", "PB_GERMAN_SPHERE_1938", "{ 147 130 110 }", "1834.1.1", "identity_trade_league", "principle_internal_trade_2", "principle_defensive_cooperation_1", ["KUK"]),
    ("RUS", "PB_RUSSIAN_EMPIRE_1938", "{ 47 91 18 }", "1825.12.1", "identity_sovereign_empire", "principle_vassalization_2", "principle_defensive_cooperation_1", []),
    ("FRA", "PB_FRENCH_UNION_1938", "{ 38 99 156 }", "1871.1.1", "identity_sovereign_empire", "principle_colonial_offices_2", "principle_internal_trade_1", []),
    ("TUR", "PB_OTTOMAN_REALM_1938", "{ 170 206 162 }", "1876.12.23", "identity_sovereign_empire", "principle_vassalization_1", "principle_defensive_cooperation_1", []),
    ("SPA", "PB_SPANISH_REALM_1938", "{ 212 136 6 }", "1821.6.25", "identity_sovereign_empire", "principle_internal_trade_1", "principle_colonial_offices_1", []),
    ("JAP", "PB_JAPANESE_SPHERE_1938", "{ 194 53 60 }", "1899.1.1", "identity_sovereign_empire", "principle_vassalization_2", "principle_internal_trade_2", []),
    ("USA", "PB_AMERICAN_SYSTEM_1938", "{ 66 94 193 }", "1848.2.2", "identity_trade_league", "principle_internal_trade_2", "principle_foreign_investment_2", []),
]


# ---------------------------------------------------------------- treaties
def _art(article, source, target, **inputs):
    d = {"article": article, "source_country": f"c:{source}", "target_country": f"c:{target}"}
    if inputs:
        d["inputs"] = list(inputs.items())
    return d


def _clause(key):
    """A declarative clause of this mod (DECLARATIONS below): mutual, free of cost, no game effect."""
    return {"article": "guafen_clause_" + key}


# Rules of the game's articles that the table has to respect:
#   - an article works only in the direction written: source grants, target receives;
#   - strait_access and no_strait_closure of the same source exclude each other in one treaty;
#   - guarantee_independence needs a guarantor whose rank is not below the protected country's;
#   - a puppet or colony cannot be a party; free_text cannot be filled in by create_treaty.
# (name key, first country, second country, entered into force, binding years, articles)
TREATIES = [
    # Suez Canal 1906: GBR controls the west bank (through Egypt), TUR the east bank
    ("treaty_suez_canal_1906", "GBR", "TUR", "1906.10.1", 60, [
        _art("strait_access", "GBR", "TUR"),
        _art("strait_access", "TUR", "GBR"),
        _art("toll_exemption", "GBR", "TUR"),
        _clause("suez"),
    ]),
    # Panama Canal 1898: USA holds the zone, Spain the isthmus around it (New Granada, a colony, signs nothing)
    ("treaty_panama_canal_1898", "USA", "SPA", "1898.12.10", 75, [
        _art("strait_access", "USA", "SPA"),
        _art("strait_access", "SPA", "USA"),
        _art("toll_exemption", "USA", "SPA"),
        _art("money_transfer", "USA", "SPA", quantity=5000),
        _clause("panama"),
    ]),
] + [
    # Jingjin five-power condominium (1928): five bilateral charters, each named after its power
    (f"treaty_jingjin_{pw.lower()}", pw, "GJJ", "1928.6.1", 32, [
        _clause("jingjin"),
        _art("foreign_investment_rights", "GJJ", pw),
        _art("trade_privilege", "GJJ", pw),
        _art("military_access", "GJJ", pw),
    ]) for pw in ("GBR", "FRA", "GER", "RUS", "JAP")
] + [
    # US lowest-tariff note for Jingjin
    ("treaty_us_jingjin_tariff", "USA", "GJJ", "1928.9.1", 20, [_art("trade_privilege", "GJJ", "USA")]),
] + [
    # 1856 Anglo-French-Austrian guarantee of the Ottoman Empire. Austria's rank is below the Ottoman one
    # today, so its guarantee article would break at once: it keeps the declaration only.
    (f"treaty_ottoman_1856_{pw.lower()}", pw, "TUR", "1856.4.15", 99, [_art("guarantee_independence", pw, "TUR")])
    for pw in ("GBR", "FRA")
] + [
    ("treaty_ottoman_1856_kuk", "KUK", "TUR", "1856.4.15", 99, [_clause("ottoman")]),
    # 1924 Khuzestan / Abadan oil concession (GBR keeps the oil, pays royalties to TUR)
    ("treaty_abadan_oil_1924", "GBR", "TUR", "1924.5.1", 40, [
        _art("foreign_investment_rights", "TUR", "GBR"),
        _art("money_transfer", "GBR", "TUR", quantity=6000),
    ]),
    # 1899 Anglo-Kuwaiti secret agreement: no cession to a third power
    ("treaty_kuwait_secret_1899", "GBR", "KWT", "1899.1.23", 99, [_clause("kuwait")]),
    # 1921 Anglo-Japanese naval consultation pact
    ("treaty_anglo_japanese_naval_1921", "GBR", "JAP", "1921.12.1", 30, [_clause("naval")]),
    # Anglo-Portuguese perpetual alliance
    ("treaty_anglo_portuguese_1938", "GBR", "POR", "1834.4.22", 200, [
        {"article": "defensive_pact"},
        _art("trade_privilege", "GBR", "POR"),
        _art("trade_privilege", "POR", "GBR"),
    ]),
    # Siam divided along the Chao Phraya, Bangkok held jointly
    ("treaty_bangkok_condominium", "GBR", "FRA", "1925.11.1", 50, [_clause("bangkok")]),
    # Britain accepts Russian Sinkiang; the Kunlun is the line and neither side garrisons it
    ("treaty_kunlun_1929", "GBR", "RUS", "1929.6.1", 50, [
        _clause("kunlun"),
        _art("trade_privilege", "GBR", "RUS"),
        _art("trade_privilege", "RUS", "GBR"),
    ]),
    # German-Austrian dual alliance
    ("treaty_dual_alliance_1879", "GER", "KUK", "1879.10.7", 80, [{"article": "defensive_pact"}]),
    # US coaling rights in Samoa and the Japanese Marianas
    ("treaty_samoa_coaling", "USA", "GBR", "1899.12.2", 60, [_clause("samoa")]),
    ("treaty_marianas_coaling", "USA", "JAP", "1899.2.12", 60, [_clause("marianas")]),
    # agreements the lore relies on
    ("treaty_lausanne_1912", "ITA", "TUR", "1912.10.18", 99, [_clause("lausanne")]),
    ("treaty_russo_japanese_1912", "RUS", "JAP", "1912.7.8", 60, [_clause("manchuria")]),
    ("treaty_anglo_ottoman_1913", "GBR", "TUR", "1913.7.29", 99, [_clause("arabia")]),
    ("treaty_canton_truce_1927", "GBR", "FRA", "1927.12.31", 50, [_clause("canton")]),
    ("treaty_yangtze_exchange", "GBR", "JAP", "1932.1.1", 50, [_clause("yangtze")]),
]

# ---------------------------------------------------------------- clauses
# key: (the pairs that may sign it, (zh name, zh text), (en name, en text))
DECLARATIONS = {
    "suez": ([("GBR", "TUR")],
             ("运河分界条款", "两国以苏伊士运河为界，苏伊士城共管。奥斯曼不在东岸架设重炮，英国军舰照常通行。"),
             ("Canal Line Clause", "The Suez Canal is the line and Suez town is held jointly. No heavy guns on the east bank; British warships pass as before.")),
    "panama": ([("USA", "SPA")],
               ("运河区共管条款", "巴拿马运河区由美利坚与西班牙两国共管。"),
               ("Canal Zone Clause", "The Panama Canal zone is administered jointly by the United States and Spain.")),
    "jingjin": ([(p, "GJJ") for p in ("GBR", "FRA", "GER", "RUS", "JAP")],
                ("五国共管章程", "北京经天津至山海关由英、法、德、俄、日五国公署会同管理。境内不开战，任何一国不得单独扩界。"),
                ("Five-Power Charter", "Peking, Tientsin and the line to Shanhaiguan are run by the Five-Power Commission. No war is made inside it, and no power extends its bounds alone.")),
    "ottoman": ([("KUK", "TUR")],
                ("领土担保声明", "奥地利同英、法一道担保奥斯曼帝国的领土完整。俄国再动手，即同三国开战。"),
                ("Declaration of Guarantee", "Austria joins Britain and France in guaranteeing Ottoman territory: a new Russian attack means war with all three.")),
    "kuwait": ([("GBR", "KWT")],
               ("不割让条款", "未经英国同意，科威特不把任何土地让与或租给第三国。"),
               ("Non-Cession Clause", "Kuwait cedes and leases no land to a third power without British consent.")),
    "naval": ([("GBR", "JAP")],
              ("海军磋商条款", "两国舰队大举调动之前互相知会，每年会商一次。"),
              ("Naval Consultation Clause", "Each side gives notice of large fleet movements; the two staffs meet once a year.")),
    "bangkok": ([("GBR", "FRA")],
                ("曼谷共管条款", "两国以湄南河为界，曼谷共管。未经对方同意，谁也不向湄南河流域进兵。"),
                ("Bangkok Condominium Clause", "The Chao Phraya is the line and Bangkok is held jointly. Neither sends troops into its basin without the other's consent.")),
    "kunlun": ([("GBR", "RUS")],
               ("昆仑划界条款", "英国认下新疆归俄国，两国以昆仑山为界，双方都不在界上驻兵。"),
               ("Kunlun Line Clause", "Britain accepts Russian Sinkiang. The Kunlun is the line and neither side garrisons it.")),
    "samoa": ([("USA", "GBR")],
              ("萨摩亚添煤条款", "美国军舰可以进萨摩亚港口添煤补给。"),
              ("Samoa Coaling Clause", "American warships may coal and take supplies in Samoan ports.")),
    "marianas": ([("USA", "JAP")],
                 ("南洋添煤条款", "日本买下的南洋各岛，仍准美国军舰添煤、海缆照常过境。"),
                 ("South Seas Coaling Clause", "American warships may still coal in the islands Japan bought, and the cables stay.")),
    "lausanne": ([("ITA", "TUR")],
                 ("归还群岛条款", "奥斯曼军政人员撤出利比亚后，意大利归还多德卡尼斯群岛。意方以尚未撤尽为由，至今未还。"),
                 ("Restitution Clause", "Italy returns the Dodecanese once Ottoman officers and officials have left Libya. Italy holds that they have not all left.")),
    "manchuria": ([("RUS", "JAP")],
                  ("日俄分界条款", "南北满与内蒙古东西两部，两国各守一边，互不相争。"),
                  ("Partition Line Clause", "Manchuria and Inner Mongolia are divided; neither side contests the other's half.")),
    "arabia": ([("GBR", "TUR")],
               ("阿拉伯划界条款", "科威特、哈伊勒、内志和也门留在奥斯曼之下，两国各认对方在阿拉伯半岛和海湾的界线。"),
               ("Arabian Line Clause", "Kuwait, Hail, Nejd and Yemen stay under the Porte; each side recognises the other's line in Arabia and the Gulf.")),
    "canton": ([("GBR", "FRA")],
               ("广州分界条款", "停火线即为广州分界，英、法两军各守一边。"),
               ("Canton Line Clause", "The ceasefire line through Canton is the boundary; each army keeps its side.")),
    "yangtze": ([("GBR", "JAP")],
                ("长江换地条款", "日本得苏北，铁路直通长江；英国得宁波、舟山和赣南。上海两国分治。"),
                ("Yangtze Exchange Clause", "Japan takes northern Kiangsu and its railway to the Yangtze; Britain takes Ningpo, Chusan and southern Kiangsi. Shanghai is divided.")),
}

# ---------------------------------------------------------------- limits of the AI (diplo_rules.py)
AI_ANNEX = {
    "earliest": "1948.6.24",      # ten years after the start
    "max_population": 5000000,    # never a large country, however small it is next to the overlord
    "size_ratio": 10,             # the absorbing country has at least this many times its people
    "culture_share": 0.25,        # ... and is next door, or this share of its people have our primary cultures
    "cooldown_years": 5,          # one integration at a time
    # besides the sovereigns, the condominium and all crown lands
    "never": ["BIC", "DMZ", "JNB", "SHX", "SHG", "CJS", "ZGS", "SCG", "HNA", "GUI"],
}
CONDOMINIUM_INFLUENCE = 600       # pays for the condominium's six treaties

RULES_LOC_ZH = {
    "guafen_condominium_neutrality": "五国共管",
    "guafen_condominium_neutrality_desc": "京津至山海关由五国共同管理：不开战，不被宣战，不做任何一国的附属。",
    "guafen_condominium_no_war_tt": "五国共管区由五国共同管理：不得对它开战，它也不参与任何冲突",
    "guafen_fellow_subject_no_war_tt": "同一宗主的附属国之间不得开战",
}
RULES_LOC_EN = {
    "guafen_condominium_neutrality": "Five-Power Condominium",
    "guafen_condominium_neutrality_desc": "Held by five powers together: it makes no war, has no war made on it and is nobody's subject.",
    "guafen_condominium_no_war_tt": "The Five-Power Condominium can neither be attacked nor take part in any conflict",
    "guafen_fellow_subject_no_war_tt": "Subjects of the same power do not make war on each other",
}

# ---------------------------------------------------------------- names
LOC_ZH = {
    "PB_BRITISH_EMPIRE_1938": "大英帝国体系",
    "PB_GERMAN_SPHERE_1938": "德意志经济圈",
    "PB_RUSSIAN_EMPIRE_1938": "俄罗斯帝国",
    "PB_GREATER_AUSTRIA_1938": "大奥地利合众国",
    "PB_FRENCH_UNION_1938": "法兰西海外联邦",
    "PB_OTTOMAN_REALM_1938": "奥斯曼帝国",
    "PB_SPANISH_REALM_1938": "西班牙王国联合体",
    "PB_JAPANESE_SPHERE_1938": "大日本帝国圈",
    "PB_AMERICAN_SYSTEM_1938": "美利坚体系",
    "treaty_suez_canal_1906": "1906年苏伊士运河共管协定",
    "treaty_panama_canal_1898": "1898年巴拿马运河共管协定",
    "treaty_jingjin_gbr": "1928年京津共管章程（英）",
    "treaty_jingjin_fra": "1928年京津共管章程（法）",
    "treaty_jingjin_ger": "1928年京津共管章程（德）",
    "treaty_jingjin_rus": "1928年京津共管章程（俄）",
    "treaty_jingjin_jap": "1928年京津共管章程（日）",
    "treaty_us_jingjin_tariff": "美商京津最低税率换文",
    "treaty_ottoman_1856_gbr": "1856年奥斯曼领土担保条约（英）",
    "treaty_ottoman_1856_fra": "1856年奥斯曼领土担保条约（法）",
    "treaty_ottoman_1856_kuk": "1856年奥斯曼领土担保条约（奥）",
    "treaty_abadan_oil_1924": "1924年胡齐斯坦油契与供油协定",
    "treaty_kuwait_secret_1899": "1899年英科密约",
    "treaty_anglo_japanese_naval_1921": "1921年英日海军磋商协定",
    "treaty_anglo_portuguese_1938": "英葡永久同盟",
    "treaty_bangkok_condominium": "曼谷英法共管协定",
    "treaty_kunlun_1929": "昆仑划界与中亚通商换文",
    "treaty_dual_alliance_1879": "1879年德奥同盟",
    "treaty_samoa_coaling": "萨摩亚美舰补给换文",
    "treaty_marianas_coaling": "南洋群岛海缆与添煤换文",
    "treaty_lausanne_1912": "1912年洛桑和约",
    "treaty_russo_japanese_1912": "1912年日俄密约",
    "treaty_anglo_ottoman_1913": "1913年英土阿拉伯划界条约",
    "treaty_canton_truce_1927": "1927年广州停火协定",
    "treaty_yangtze_exchange": "英日长江下游换地协定",
}
LOC_EN = {
    "PB_BRITISH_EMPIRE_1938": "British Empire",
    "PB_GERMAN_SPHERE_1938": "German Imperial Sphere",
    "PB_RUSSIAN_EMPIRE_1938": "Russian Empire",
    "PB_GREATER_AUSTRIA_1938": "United States of Greater Austria",
    "PB_FRENCH_UNION_1938": "French Overseas Union",
    "PB_OTTOMAN_REALM_1938": "Ottoman Realm",
    "PB_SPANISH_REALM_1938": "Spanish Commonwealth",
    "PB_JAPANESE_SPHERE_1938": "Japanese Imperial Sphere",
    "PB_AMERICAN_SYSTEM_1938": "American System",
    "treaty_suez_canal_1906": "1906 Suez Canal Convention",
    "treaty_panama_canal_1898": "1898 Panama Canal Convention",
    "treaty_jingjin_gbr": "1928 Jingjin Charter (Britain)",
    "treaty_jingjin_fra": "1928 Jingjin Charter (France)",
    "treaty_jingjin_ger": "1928 Jingjin Charter (Germany)",
    "treaty_jingjin_rus": "1928 Jingjin Charter (Russia)",
    "treaty_jingjin_jap": "1928 Jingjin Charter (Japan)",
    "treaty_us_jingjin_tariff": "US Jingjin Open-Door Tariff Exchange",
    "treaty_ottoman_1856_gbr": "1856 Ottoman Guarantee (Britain)",
    "treaty_ottoman_1856_fra": "1856 Ottoman Guarantee (France)",
    "treaty_ottoman_1856_kuk": "1856 Ottoman Guarantee (Austria)",
    "treaty_abadan_oil_1924": "1924 Khuzestan Oil Concession Accord",
    "treaty_kuwait_secret_1899": "1899 Anglo-Kuwaiti Secret Agreement",
    "treaty_anglo_japanese_naval_1921": "1921 Anglo-Japanese Naval Consultation Pact",
    "treaty_anglo_portuguese_1938": "Anglo-Portuguese Perpetual Alliance",
    "treaty_bangkok_condominium": "Bangkok Anglo-French Condominium Agreement",
    "treaty_kunlun_1929": "Kunlun Line and Central Asian Trade Exchange",
    "treaty_dual_alliance_1879": "1879 Dual Alliance",
    "treaty_samoa_coaling": "Samoa US Coaling Exchange",
    "treaty_marianas_coaling": "South Seas Cable and Coaling Exchange",
    "treaty_lausanne_1912": "1912 Peace of Lausanne",
    "treaty_russo_japanese_1912": "1912 Russo-Japanese Secret Convention",
    "treaty_anglo_ottoman_1913": "1913 Anglo-Ottoman Arabian Convention",
    "treaty_canton_truce_1927": "1927 Canton Truce",
    "treaty_yangtze_exchange": "Anglo-Japanese Lower Yangtze Exchange",
}


for _key, (_, _zh, _en) in DECLARATIONS.items():
    for _table, (_name, _text) in ((LOC_ZH, _zh), (LOC_EN, _en)):
        _k = "guafen_clause_" + _key
        _table[_k] = _name
        _table[_k + "_desc"] = _text
        _table[_k + "_effects_desc"] = _text
        _table[_k + "_article_short_desc"] = _text
