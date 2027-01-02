"""Data tables of gen_military.py. Owner: military.

Army and fleet sizes come from data/econ_*.json (through gen_econ.py); this file only holds names,
default fleet headquarters and the commanders the great powers start with.
"""

# tag -> (name key of the main fleet, HQ strategic region if gen_econ gives none, Chinese name, English name)
FLEETS = {
    "GBR": ("Royal_Navy", "region_western_europe", "皇家海军", "Royal Navy"),
    "USA": ("United_States_Navy", "region_atlantic_coast", "美国海军", "United States Navy"),
    "JAP": ("Imperial_Japanese_Navy", "region_northeast_asia", "大日本帝国海军", "Imperial Japanese Navy"),
    "GER": ("Kaiserliche_Marine", "region_central_europe", "德意志帝国海军", "Imperial German Navy"),
    "FRA": ("Marine_Nationale", "region_western_europe", "法国海军", "French Navy"),
    "ITA": ("Regia_Marina", "region_southern_europe", "意大利王家海军", "Royal Italian Navy"),
    "RUS": ("Imperial_Russian_Navy", "region_russia", "俄罗斯帝国海军", "Imperial Russian Navy"),
    "KUK": ("K_u_K_Kriegsmarine", "region_southern_europe", "帝国暨王家海军", "Imperial and Royal Navy"),
    "TUR": ("Ottoman_Navy", "region_balkans", "奥斯曼海军", "Ottoman Navy"),
    "SPA": ("Armada_Espanola", "region_southern_europe", "西班牙王家海军", "Royal Spanish Navy"),
    "POR": ("Armada_Portuguesa", "region_southern_europe", "葡萄牙王家海军", "Royal Portuguese Navy"),
    "NET": ("Koninklijke_Marine", "region_western_europe", "荷兰王家海军", "Royal Netherlands Navy"),
    "SCA": ("Scandinavian_Navy", "region_northern_europe", "斯堪的纳维亚联邦海军", "Scandinavian Federal Navy"),
}

# label of a secondary army or fleet by the strategic region of its headquarters
REGION_LABEL = {
    "region_western_europe": ("西欧", "Western"), "region_southern_europe": ("南欧", "Southern"),
    "region_central_europe": ("中欧", "Central"), "region_northern_europe": ("北欧", "Northern"),
    "region_balkans": ("巴尔干", "Balkan"), "region_russia": ("中央", "Central"), "region_eastern_europe": ("东欧", "Eastern"),
    "region_atlantic_coast": ("大西洋", "Atlantic"), "region_pacific_coast": ("太平洋", "Pacific"),
    "region_great_plains": ("中部", "Central"), "region_central_america": ("中美洲", "Central American"),
    "region_canada": ("北美", "North American"), "region_north_africa": ("北非", "North African"),
    "region_nile_basin": ("尼罗", "Nile"), "region_near_east": ("近东", "Near East"), "region_arabia": ("阿拉伯", "Arabian"),
    "region_greater_persia": ("波斯", "Persian"), "region_central_asia": ("中亚", "Turkestan"),
    "region_siberia": ("西伯利亚", "Siberian"), "region_northeast_asia": ("东北亚", "Northeast Asian"),
    "region_north_china": ("华北", "North China"), "region_south_china": ("华南", "South China"),
    "region_indochina": ("远东", "Far Eastern"), "region_indonesia": ("南洋", "East Indies"),
    "region_north_india": ("北印度", "North Indian"), "region_south_india": ("南印度", "South Indian"),
    "region_himalayas": ("喜马拉雅", "Himalayan"), "region_oceania": ("大洋洲", "Oceanic"),
    "region_southern_africa": ("南非", "South African"), "region_west_africa": ("西非", "West African"),
    "region_east_africa": ("东非", "East African"), "region_equatorial_africa": ("赤道非洲", "Equatorial"),
    "region_horn_of_africa": ("非洲之角", "Horn of Africa"), "region_brazil": ("巴西", "Brazilian"),
    "region_la_plata": ("拉普拉塔", "La Plata"), "region_andes": ("安第斯", "Andean"),
    "region_gran_colombia": ("大哥伦比亚", "Colombian"),
}

# where a power calls a region something else: (tag, headquarters region) -> label
ARMY_LABEL = {
    ("GER", "region_western_europe"): ("西部", "Western"), ("GER", "region_eastern_europe"): ("东部", "Eastern"),
    ("RUS", "region_eastern_europe"): ("西部", "Western"), ("RUS", "region_northeast_asia"): ("远东", "Far Eastern"),
    ("FRA", "region_southern_europe"): ("南方", "Southern"),
}
FLEET_LABEL = {
    ("GBR", "region_southern_europe"): ("地中海", "Mediterranean"), ("FRA", "region_southern_europe"): ("地中海", "Mediterranean"),
    ("GER", "region_eastern_europe"): ("波罗的海", "Baltic"), ("RUS", "region_russia"): ("波罗的海", "Baltic"),
    ("RUS", "region_eastern_europe"): ("黑海", "Black Sea"), ("RUS", "region_northern_europe"): ("北方", "Northern"),
    ("RUS", "region_northeast_asia"): ("太平洋", "Pacific"), ("USA", "region_central_america"): ("加勒比", "Caribbean"),
    ("USA", "region_oceania"): ("中太平洋", "Central Pacific"),
}

G, A = "general", "admiral"
# tag -> [(kind, (first en, zh), (last en, zh), birth date, culture, religion, commander rank)]
COMMANDERS = {
    "GBR": [(G, ("John", "约翰"), ("Gort", "戈特"), "1886.7.10", "british", "protestant", 4),
            (G, ("Edmund", "埃德蒙"), ("Ironside", "艾恩赛德"), "1880.5.6", "scottish", "protestant", 3),
            (A, ("Dudley", "达德利"), ("Pound", "庞德"), "1877.8.29", "british", "protestant", 4),
            (A, ("Andrew", "安德鲁"), ("Cunningham", "坎宁安"), "1883.1.7", "scottish", "protestant", 3)],
    "USA": [(G, ("Malin", "马林"), ("Craig", "克雷格"), "1875.8.5", "yankee", "protestant", 3),
            (G, ("George", "乔治"), ("Marshall", "马歇尔"), "1880.12.31", "yankee", "protestant", 2),
            (A, ("William", "威廉"), ("Leahy", "莱希"), "1875.5.6", "yankee", "catholic", 4),
            (A, ("Ernest", "欧内斯特"), ("King", "金"), "1878.11.23", "yankee", "protestant", 3)],
    "GER": [(G, ("Werner", "维尔纳"), ("von Fritsch", "冯·弗里奇"), "1880.8.4", "north_german", "protestant", 4),
            (G, ("Gerd", "格尔德"), ("von Rundstedt", "冯·伦德施泰特"), "1875.12.12", "north_german", "protestant", 4),
            (A, ("Erich", "埃里希"), ("Raeder", "雷德尔"), "1876.4.24", "north_german", "protestant", 4)],
    "FRA": [(G, ("Maxime", "马克西姆"), ("Weygand", "魏刚"), "1867.1.21", "french", "catholic", 4),
            (G, ("Henri", "亨利"), ("Giraud", "吉罗"), "1879.1.18", "french", "catholic", 3),
            (A, ("Francois", "弗朗索瓦"), ("Darlan", "达尔朗"), "1881.8.7", "french", "catholic", 4)],
    "RUS": [(G, ("Lavr", "拉夫尔"), ("Kornilov", "科尔尼洛夫"), "1870.8.30", "russian", "orthodox", 4),
            (G, ("Boris", "鲍里斯"), ("Shaposhnikov", "沙波什尼科夫"), "1882.10.2", "russian", "orthodox", 3),
            (A, ("Alexander", "亚历山大"), ("Kolchak", "高尔察克"), "1874.11.16", "russian", "orthodox", 4)],
    "JAP": [(G, ("Hajime", "元"), ("Sugiyama", "杉山"), "1880.1.2", "japanese", "shinto", 4),
            (G, ("Shunroku", "俊六"), ("Hata", "畑"), "1879.7.26", "japanese", "shinto", 3),
            (A, ("Isoroku", "五十六"), ("Yamamoto", "山本"), "1884.4.4", "japanese", "shinto", 3)],
    "ITA": [(G, ("Rodolfo", "鲁道夫"), ("Graziani", "格拉齐亚尼"), "1882.8.11", "south_italian", "catholic", 4),
            (A, ("Domenico", "多梅尼科"), ("Cavagnari", "卡瓦尼亚里"), "1876.7.20", "north_italian", "catholic", 3)],
    "KUK": [(G, ("Alfred", "阿尔弗雷德"), ("Jansa", "扬萨"), "1884.7.16", "south_german", "catholic", 3)],
    "TUR": [(G, ("Fevzi", "费夫齐"), ("Cakmak", "恰克马克"), "1876.1.12", "turkish", "sunni", 4),
            (A, ("Rauf", "拉乌夫"), ("Orbay", "奥尔拜"), "1881.7.12", "turkish", "sunni", 3)],
    "SPA": [(G, ("Miguel", "米格尔"), ("Cabanellas", "卡瓦内利亚斯"), "1872.1.1", "spanish", "catholic", 3)],
}
