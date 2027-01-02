"""State and hub (city / port / farm / mine / wood) names (owner: gen_countries_loc).

HUBS: (state, hub type, zh, en, variants)
  variants None: also override every culture variant of the key (HUB_NAME_<state>_<hub>_*), so the name the
  game assigns by culture at start cannot put another one back. A tuple limits that to the listed variants.
Capitals carry the name of the seat marked on the original map; the rest remove names that cannot exist here
(Soviet-era or post-independence names) or that the game shows untranslated.
"""

HUBS = [
    # ---------------------------------------------------------------- seats of government
    ("STATE_OROMIA", "city", "亚的斯亚贝巴", "Addis Ababa", None),
    ("STATE_KENYA", "city", "内罗毕", "Nairobi", None),
    ("STATE_NORTHERN_CAPE", "wood", "马弗京", "Mafeking", None),
    ("STATE_GUATEMALA", "port", "伯利兹", "Belize", None),
    ("STATE_GUATEMALA", "mine", "危地马拉城", "Guatemala City", None),
    ("STATE_BERMUDA", "port", "汉密尔顿", "Hamilton", None),
    ("STATE_RIO_DE_JANEIRO", "city", "里约热内卢", "Rio de Janeiro", None),
    ("STATE_UGANDA", "city", "恩德培", "Entebbe", None),
    ("STATE_CONGO", "port", "卡宾达", "Cabinda", None),
    ("STATE_ONTARIO", "city", "渥太华", "Ottawa", None),
    ("STATE_BAS_CONGO", "city", "利奥波德维尔", "Leopoldville", None),
    ("STATE_CONGO", "city", "布拉柴维尔", "Brazzaville", None),
    # Spanish Sahara: the seat at Cape Juby lies just north of this hub, and its own strip up there has none
    ("STATE_WEST_SAHARA", "city", "朱比角", "Cape Juby", None),
    ("STATE_SOUTHERN_MANCHURIA", "city", "新京", "Hsinking", None),
    ("STATE_FIJI", "port", "苏瓦", "Suva", None),
    ("STATE_FUJIAN", "city", "福州", "Foochow", None),
    ("STATE_SENEGAL", "port", "达喀尔", "Dakar", None),
    ("STATE_SENEGAL", "farm", "巴瑟斯特", "Bathurst", None),
    ("STATE_EAST_GALICIA", "city", "伦贝格", "Lemberg", None),
    ("STATE_BOMBAY", "port", "果阿", "Goa", None),
    ("STATE_CENTRAL_HUNGARY", "city", "布达佩斯", "Budapest", None),
    ("STATE_BASRA", "port", "科威特城", "Kuwait City", None),
    ("STATE_LIBERIA", "city", "蒙罗维亚", "Monrovia", None),
    ("STATE_WEST_MICRONESIA", "port", "科罗尔", "Koror", None),
    ("STATE_LOURENCO_MARQUES", "port", "洛伦索马贵斯", "Lourenco Marques", None),
    ("STATE_WEST_INDIES", "city", "法兰西堡", "Fort-de-France", None),
    ("STATE_VANUATU", "city", "维拉港", "Port Vila", None),
    ("STATE_MOCAMBIQUE", "mine", "松巴", "Zomba", None),
    ("STATE_GUINEA", "farm", "博拉马", "Bolama", None),
    ("STATE_ZAMBEZI", "city", "索尔兹伯里", "Salisbury", None),
    ("STATE_SOUTH_CAMEROON", "farm", "圣伊莎贝尔", "Santa Isabel", None),
    ("STATE_SOLOMON_ISLANDS", "city", "图拉吉", "Tulagi", None),
    ("STATE_AL_RIF", "mine", "得土安", "Tetuan", None),
    ("STATE_TAHITI", "city", "帕皮提", "Papeete", None),
    ("STATE_TUNISIA", "city", "突尼斯城", "Tunis", None),
    # the map letters the Ottoman capital with the owner's own name
    ("STATE_EASTERN_THRACE", "city", "康斯坦丁尼耶", "Kostantiniyye", ("turkish",)),

    # Nantong went to North China with the north bank; the port of this state is at the mouth of the Whangpoo
    ("STATE_SUZHOU", "port", "吴淞", "Woosung", None),

    # ---------------------------------------------------------------- names that do not exist in this world
    ("STATE_CONGO_ORIENTALE", "city", "斯坦利维尔", "Stanleyville", None),
    ("STATE_WEST_JAVA", "city", "巴达维亚", "Batavia", None),
    ("STATE_SEOUL", "city", "京城", "Keijo", None),
    ("STATE_BANAT", "city", "特默斯发", "Temesvar", None),
    ("STATE_SLOVAKIA", "farm", "卡绍", "Kassa", None),
    ("STATE_MORAVIA", "city", "布吕恩", "Brunn", None),

    # ---------------------------------------------------------------- untranslated or placeholder names
    ("STATE_BAHAMAS", "mine", "马修敦", "Matthew Town", None),
    ("STATE_JAMAICA", "mine", "曼德维尔", "Mandeville", None),
    ("STATE_JAMAICA", "wood", "安东尼奥港", "Port Antonio", None),
    ("STATE_SANTIAGO", "city", "圣地亚哥", "Santiago", None),
    ("STATE_SANTIAGO", "port", "圣安东尼奥", "San Antonio", None),
    ("STATE_SANTIAGO", "mine", "法雷洛内斯", "Farellones", None),
    ("STATE_ARAUCANIA", "city", "特木科", "Temuco", None),
    ("STATE_ARAUCANIA", "port", "萨韦德拉港", "Puerto Saavedra", None),
    ("STATE_ARAUCANIA", "farm", "库拉考廷", "Curacautin", None),
    ("STATE_ARAUCANIA", "wood", "普孔", "Pucon", None),
    ("STATE_LOS_RIOS", "city", "瓦尔迪维亚", "Valdivia", None),
    ("STATE_LOS_RIOS", "port", "科拉尔", "Corral", None),
    ("STATE_LOS_RIOS", "farm", "潘吉普利", "Panguipulli", None),
]

# states whose vanilla name is a later or obsolete one
STATES = [
    ("STATE_ZAMBIA", "北罗得西亚", "Northern Rhodesia"),
    ("STATE_BOTSWANA", "贝专纳", "Bechuanaland"),
    ("STATE_HOKKAIDO", "北海道", "Hokkaido"),
    ("STATE_OUTER_MANCHURIA", "滨海", "Primorye"),
]
