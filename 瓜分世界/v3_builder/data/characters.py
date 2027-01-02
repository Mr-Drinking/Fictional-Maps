"""Data tables of gen_characters.py. Owner: characters.

One row per person (a monarch shared by several realms is one row with several tags).

  P(tags, role, (first_en, first_zh), (last_en, last_zh), born, culture, religion, ig, ideology, ...)

role
  ruler     head of state (add leads=True in republics and autocracies: also interest group leader)
  heir      heir to the throne; written only if the country is a monarchy with its own succession
  leader    interest group leader (prime minister, party leader, notable)
  governor  colonial governor: ruler + interest group leader
Keywords
  died        real date of death ("Y.M.D", or a year after 1938); None = none recorded here
  diverged    why somebody who died before 1938-06-24 in real history is alive in this world
  invented    fictional person (historical = no)
  note        debatable or invented choice, listed in the build log for the user
  flag        variable set on the character (guafen_regent: gen_politics titles Tibet as a regency)
  alt_ig      heir only: if no heir can be written for this tag, add the person as leader of this group
  shared_ig   ruler only: if the tag shares its overlord's ruler, add the person as leader of this group
  colony_ig   ruler only: if the laws are not a monarchy, add the person as leader of this group instead
              (the governor row of the same tag then rules; under a monarchy that governor is only a leader)
Names are given / family; han, manchu, japanese and hungarian cultures are displayed family name first.
"""

PEOPLE = []


def P(tags, role, first, last, born, culture, religion, ig, ideology, **kw):
    PEOPLE.append(dict(tags=(tags,) if isinstance(tags, str) else tuple(tags), role=role, first=first, last=last,
                       born=born, culture=culture, religion=religion, ig=ig, ideology=ideology, **kw))


LAND, ARMY, IND, INT, PETTY, RURAL, UNION, CHURCH = (
    "ig_landowners", "ig_armed_forces", "ig_industrialists", "ig_intelligentsia", "ig_petty_bourgeoisie",
    "ig_rural_folk", "ig_trade_unions", "ig_devout")
MOD, TRAD, REF, AUTH, LIB, MARKET = (
    "ideology_moderate", "ideology_traditionalist", "ideology_reformer", "ideology_authoritarian",
    "ideology_liberal_leader", "ideology_market_liberal")
DEMSOC, RELDEM, ROYAL, PROT, JINGO, SOV, INTEG, PACI, HUMAN = (
    "ideology_democratic_socialist", "ideology_religious_democrat", "ideology_royalist", "ideology_protectionist",
    "ideology_jingoist_leader", "ideology_sovereignist_leader", "ideology_integralist", "ideology_pacifist",
    "ideology_humanitarian")

# ====================================================================== United Kingdom and its realms
REALMS = ("GBR", "CAN", "AST", "NZL", "SAF", "IRE")  # one Crown: the dominions are not republics
P(REALMS, "ruler", ("George", "乔治"), ("of Saxe-Coburg-Gotha", "萨克森-科堡-哥达"), "1895.12.14",
  "british", "protestant", LAND, MOD, died="1952.2.6", noble=True, traits=("reserved", "honorable"))
P(REALMS, "heir", ("Elizabeth", "伊丽莎白"), ("of Saxe-Coburg-Gotha", "萨克森-科堡-哥达"), "1926.4.21",
  "british", "protestant", LAND, MOD, died=2022, female=True, noble=True)
P("GBR", "leader", ("Neville", "内维尔"), ("Chamberlain", "张伯伦"), "1869.3.18", "british", "protestant", LAND, MOD,
  died="1940.11.9", note="英国首相用张伯伦，记为地主集团领袖（对应保守党），开局即在政府")
P("GBR", "leader", ("Winston", "温斯顿"), ("Churchill", "丘吉尔"), "1874.11.30", "british", "protestant", ARMY, JINGO,
  died=1965, traits=("inspirational_orator", "ambitious"))
P("GBR", "leader", ("Clement", "克莱门特"), ("Attlee", "艾德礼"), "1883.1.3", "british", "protestant", UNION, DEMSOC,
  died=1967)
P("GBR", "leader", ("David", "戴维"), ("Lloyd George", "劳合·乔治"), "1863.1.17", "welsh", "protestant", RURAL, REF,
  died=1945, dna="dna_david_lloyd_george", traits=("inspirational_orator", "experienced_political_operator"))
P("GBR", "leader", ("John Maynard", "约翰·梅纳德"), ("Keynes", "凯恩斯"), "1883.6.5", "british", "atheist", INT, LIB,
  died=1946, dna="dna_john_maynard_keynes", traits=("erudite",))
P("GBR", "leader", ("William", "威廉"), ("Morris", "莫里斯"), "1877.10.10", "british", "protestant", IND, MARKET,
  died=1963, traits=("experienced_entrepreneur",))
P("GBR", "leader", ("Cosmo", "科斯莫"), ("Lang", "朗"), "1864.10.31", "british", "protestant", CHURCH, TRAD,
  died=1945)

# dominion prime ministers
P("CAN", "leader", ("Mackenzie", "麦肯齐"), ("King", "金"), "1874.12.17", "anglo_canadian", "protestant", INT, MOD,
  died=1950, traits=("cautious", "experienced_political_operator"))
P("AST", "leader", ("Joseph", "约瑟夫"), ("Lyons", "莱昂斯"), "1879.9.15", "australian", "catholic", IND, MOD,
  died="1939.4.7")
P("NZL", "leader", ("Michael", "迈克尔"), ("Savage", "萨维奇"), "1872.3.23", "australian", "catholic", UNION, DEMSOC,
  died="1940.3.27")
P("SAF", "leader", ("Barry", "巴里"), ("Hertzog", "赫尔佐格"), "1866.4.3", "boer", "protestant", LAND, TRAD, died=1942)
P("SAF", "leader", ("Jan", "扬"), ("Smuts", "史末资"), "1870.5.24", "boer", "protestant", ARMY, MOD, died=1950,
  traits=("erudite",))
P("IRE", "leader", ("Éamon", "埃蒙"), ("de Valera", "德·瓦莱拉"), "1882.10.14", "irish", "catholic", PETTY, TRAD,
  died=1975, traits=("persistent",))

# ====================================================================== the other fourteen sovereigns
# France
P("FRA", "ruler", ("Albert", "阿尔贝"), ("Lebrun", "勒布伦"), "1871.8.29", "french", "catholic", PETTY, MOD, leads=True,
  died=1950, traits=("reserved", "tactful"))
P("FRA", "leader", ("Édouard", "爱德华"), ("Daladier", "达拉第"), "1884.6.18", "french", "catholic", INT, MOD,
  died=1970)
P("FRA", "leader", ("Léon", "莱昂"), ("Blum", "布鲁姆"), "1872.4.9", "french", "jewish", UNION, DEMSOC, died=1950,
  traits=("erudite",))
P("FRA", "leader", ("Charles", "夏尔"), ("Maurras", "莫拉斯"), "1868.4.20", "french", "catholic", LAND, INTEG,
  died=1952, dna="dna_charles_maurras")
P("FRA", "leader", ("Jean", "让"), ("Verdier", "韦尔迪耶"), "1864.2.19", "french", "catholic", CHURCH, MOD,
  died="1940.4.9")
P("FRA", "leader", ("Maurice", "莫里斯"), ("Gamelin", "甘末林"), "1872.9.20", "french", "catholic", ARMY, MOD,
  died=1958, traits=("cautious",))

# Germany
P("GER", "ruler", ("Wilhelm", "威廉"), ("von Hohenzollern", "冯·霍亨索伦"), "1859.1.27", "north_german", "protestant",
  ARMY, TRAD, died="1941.6.4", noble=True, house="house_hohenzollern", traits=("arrogant", "reckless"))
P("GER", "heir", ("Wilhelm", "威廉"), ("von Hohenzollern", "冯·霍亨索伦"), "1882.5.6", "north_german", "protestant",
  ARMY, TRAD, died=1951, noble=True, house="house_hohenzollern")
P("GER", "leader", ("Kuno", "库诺"), ("von Westarp", "冯·韦斯塔普"), "1864.8.12", "north_german", "protestant", LAND,
  TRAD, died=1945)
P("GER", "leader", ("Werner", "维尔纳"), ("von Blomberg", "冯·勃洛姆堡"), "1878.9.2", "north_german", "protestant",
  ARMY, MOD, died=1946)
P("GER", "leader", ("Alfred", "阿尔弗雷德"), ("Hugenberg", "胡根贝格"), "1865.6.19", "north_german", "protestant", IND,
  PROT, died=1951, dna="dna_hugenberg")
P("GER", "leader", ("Theodor", "特奥多尔"), ("Heuss", "豪斯"), "1884.1.31", "south_german", "protestant", INT, LIB,
  died=1963)
P("GER", "leader", ("Konrad", "康拉德"), ("Adenauer", "阿登纳"), "1876.1.5", "north_german", "catholic", CHURCH, RELDEM,
  died=1967)
P("GER", "leader", ("Otto", "奥托"), ("Wels", "韦尔斯"), "1873.9.15", "north_german", "protestant", UNION, DEMSOC,
  died="1939.9.16")

# Russia
P("RUS", "ruler", ("Nikolai", "尼古拉"), ("Romanov", "罗曼诺夫"), "1868.5.18", "russian", "orthodox", LAND, AUTH,
  diverged="no war and no revolution, so no 1918", dna="dna_tsar_nicolas_02", noble=True, house="house_romanov",
  traits=("pious", "reserved"))
P("RUS", "heir", ("Alexei", "阿列克谢"), ("Romanov", "罗曼诺夫"), "1904.8.12", "russian", "orthodox", LAND, TRAD,
  diverged="no war and no revolution, so no 1918", dna="dna_alexei_ii_of_russia", noble=True,
  house="house_romanov", traits=("hemophilia",))
P("RUS", "leader", ("Vasily", "瓦西里"), ("Shulgin", "舒利金"), "1878.1.13", "russian", "orthodox", LAND, ROYAL,
  died=1976)
P("RUS", "leader", ("Anton", "安东"), ("Denikin", "邓尼金"), "1872.12.16", "russian", "orthodox", ARMY, AUTH,
  died=1947, dna="dna_anton_denikin")
P("RUS", "leader", ("Alexander", "亚历山大"), ("Konovalov", "科诺瓦洛夫"), "1875.9.29", "russian", "orthodox", IND,
  MARKET, died=1949)
P("RUS", "leader", ("Pavel", "帕维尔"), ("Milyukov", "米留可夫"), "1859.1.27", "russian", "orthodox", INT, LIB,
  died=1943, dna="dna_pavel_milyukov", traits=("erudite",))
P("RUS", "leader", ("Viktor", "维克托"), ("Chernov", "切尔诺夫"), "1873.12.7", "russian", "orthodox", RURAL,
  "ideology_land_reformer", died=1952, dna="dna_chernov")
P("RUS", "leader", ("Sergius", "谢尔吉"), ("Stragorodsky", "斯特拉戈罗茨基"), "1867.1.23", "russian", "orthodox",
  CHURCH, TRAD, died=1944)

# Ottoman Empire
P("TUR", "ruler", ("Abdülmecid", "阿卜杜勒-迈吉德"), ("Osmanoglu", "奥斯曼奥卢"), "1868.5.29", "turkish", "sunni", INT,
  MOD, died=1944, noble=True, traits=("aesthete", "tolerant"))
P("TUR", "heir", ("Ahmed Nihad", "艾哈迈德·尼哈德"), ("Osmanoglu", "奥斯曼奥卢"), "1883.7.5", "turkish", "sunni", LAND,
  MOD, died=1954, noble=True, note="奥斯曼储君按长支年长继承取艾哈迈德·尼哈德（不是苏丹之子奥马尔·法鲁克）")
P("TUR", "leader", ("Mustafa Kemal", "穆斯塔法·凯末尔"), ("Pasha", "帕夏"), "1881.5.19", "turkish", "sunni", ARMY,
  "ideology_modernizer_leader", died="1938.11.10", traits=("ambitious", "direct"),
  note="凯末尔在没有大战的世界里是一名现代化派将领（军方领袖）")
P("TUR", "leader", ("Sabahaddin", "萨巴赫丁"), ("Osmanoglu", "奥斯曼奥卢"), "1879.2.13", "turkish", "sunni", LAND, REF,
  died=1948, dna="dna_sabahaddin_prince")
P("TUR", "leader", ("Said", "赛义德"), ("Nursi", "努尔西"), "1877.3.12", "turkish", "sunni", CHURCH, TRAD, died=1960)

# Greater Austria (its crown lands share the emperor)
P("KUK", "ruler", ("Franz Ferdinand", "弗朗茨·斐迪南"), ("von Habsburg", "冯·哈布斯堡"), "1863.12.18", "south_german",
  "catholic", LAND, MOD, diverged="he never went to Sarajevo", dna="dna_archduke_franz_ferdinand_of_austria",
  noble=True, house="house_habsburg", traits=("experienced_diplomat", "imperious"))
P("KUK", "heir", ("Otto", "奥托"), ("von Habsburg", "冯·哈布斯堡"), "1912.11.20", "south_german", "catholic", LAND, MOD,
  died=2011, noble=True, house="house_habsburg",
  note="大奥地利储君取奥托；其父卡尔史实 1922 年死于流亡，本世界若让卡尔在世，储君应改为卡尔")
P("KUK", "leader", ("Leopold", "利奥波德"), ("Berchtold", "贝希托尔德"), "1863.4.18", "south_german", "catholic", LAND,
  MOD, died=1942)
P("KUK", "leader", ("Karl", "卡尔"), ("Renner", "伦纳"), "1870.12.14", "south_german", "catholic", UNION, DEMSOC,
  died=1950)
P("KUK", "leader", ("Theodor", "特奥多尔"), ("Innitzer", "英尼策"), "1875.12.25", "south_german", "catholic", CHURCH,
  TRAD, died=1955)
P("KUK", "leader", ("Camillo", "卡米洛"), ("Castiglioni", "卡斯蒂廖尼"), "1879.10.22", "north_italian", "jewish", IND,
  MARKET, died=1957)
P("HUN", "leader", ("István", "伊什特万"), ("Bethlen", "拜特伦"), "1874.10.8", "hungarian", "protestant", LAND, TRAD,
  died=1946)
P("BOH", "leader", ("Edvard", "爱德华"), ("Beneš", "贝内什"), "1884.5.28", "czech", "catholic", INT, LIB, died=1948)
P("CRO", "leader", ("Vladko", "弗拉德科"), ("Maček", "马切克"), "1879.6.20", "croat", "catholic", RURAL, RELDEM,
  died=1964)
P("GAL", "leader", ("Wincenty", "温岑蒂"), ("Witos", "维托斯"), "1874.1.21", "polish", "catholic", RURAL,
  "ideology_land_reformer", died=1945)

# Italy
P("ITA", "ruler", ("Vittorio Emanuele", "维托里奥·埃马努埃莱"), ("di Savoia", "迪·萨伏依"), "1869.11.11",
  "north_italian", "catholic", ARMY, MOD, died=1947, noble=True, house="house_savoy", traits=("reserved",))
P("ITA", "heir", ("Umberto", "翁贝托"), ("di Savoia", "迪·萨伏依"), "1904.9.15", "north_italian", "catholic", ARMY, MOD,
  died=1983, noble=True, house="house_savoy")
P("ITA", "leader", ("Vittorio Emanuele", "维托里奥·埃马努埃莱"), ("Orlando", "奥兰多"), "1860.5.19", "south_italian",
  "catholic", LAND, LIB, died=1952)
P("ITA", "leader", ("Enrico", "恩里科"), ("Caviglia", "卡维利亚"), "1862.5.4", "north_italian", "catholic", ARMY, TRAD,
  died=1945)
P("ITA", "leader", ("Giovanni", "乔瓦尼"), ("Agnelli", "阿涅利"), "1866.8.13", "north_italian", "catholic", IND, MOD,
  died=1945, dna="dna_giovanni_agnelli")
P("ITA", "leader", ("Giovanni", "乔瓦尼"), ("Gentile", "秦梯利"), "1875.5.30", "south_italian", "catholic", INT, MOD,
  died=1944, dna="dna_giovanni_gentille")
P("ITA", "leader", ("Luigi", "路易吉"), ("Sturzo", "斯图尔佐"), "1871.11.26", "south_italian", "catholic", CHURCH,
  RELDEM, died=1959)

# Spain: a Bourbon descending from Ferdinand VII and Charlotte Bonaparte; Mexico has the same king
SPANISH_REALMS = ("SPA", "MEX")
P(SPANISH_REALMS, "ruler", ("Fernando", "费尔南多"), ("de Borbón", "德·波旁"), "1884.10.14", "spanish", "catholic", LAND,
  TRAD, invented=True, noble=True, house="house_bourbon",
  note="西班牙（兼墨西哥）国王为虚构人物：费尔南多·德·波旁，斐迪南七世与夏洛特·波拿巴的后裔，生于 1884 年")
P(SPANISH_REALMS, "heir", ("Carlos", "卡洛斯"), ("de Borbón", "德·波旁"), "1913.5.2", "spanish", "catholic", LAND, MOD,
  invented=True, noble=True, house="house_bourbon", note="西班牙储君卡洛斯为虚构人物")
P("SPA", "leader", ("Niceto", "尼塞托"), ("Alcalá-Zamora", "阿尔卡拉-萨莫拉"), "1877.7.6", "spanish", "catholic", LAND,
  MOD, died=1949)
P("SPA", "leader", ("Manuel", "曼努埃尔"), ("Azaña", "阿萨尼亚"), "1880.1.10", "spanish", "atheist", INT, LIB,
  died="1940.11.3")
P("SPA", "leader", ("Francisco", "弗朗西斯科"), ("Largo Caballero", "拉尔戈·卡瓦列罗"), "1869.10.15", "spanish",
  "catholic", UNION, DEMSOC, died=1946)
P("SPA", "leader", ("Francesc", "弗朗塞斯克"), ("Cambó", "坎博"), "1876.9.2", "spanish", "catholic", IND, PROT,
  died=1947)
P("SPA", "leader", ("Francisco", "弗朗西斯科"), ("Vidal y Barraquer", "比达尔-巴拉克尔"), "1868.10.3", "spanish",
  "catholic", CHURCH, MOD, died=1943)

# Portugal and Brazil
P("POR", "ruler", ("Pedro de Alcântara", "佩德罗·德·阿尔坎塔拉"), ("de Bragança", "德·布拉干萨"), "1875.10.15",
  "portuguese", "catholic", LAND, MOD, died="1940.1.29", noble=True, house="house_braganca", traits=("honorable",))
P("POR", "heir", ("Pedro Gastão", "佩德罗·加斯唐"), ("de Bragança", "德·布拉干萨"), "1913.2.19", "portuguese",
  "catholic", LAND, MOD, died=2007, noble=True, house="house_braganca")
P("BRZ", "ruler", ("Pedro Gastão", "佩德罗·加斯唐"), ("de Bragança", "德·布拉干萨"), "1913.2.19", "brazilian",
  "catholic", LAND, MOD, died=2007, noble=True, house="house_braganca", shared_ig=LAND,
  note="巴西王储佩德罗·加斯唐：巴西若保持共主邦联（与葡萄牙共用君主），他只能作为地主集团领袖出现")
P("POR", "leader", ("Henrique", "恩里克"), ("de Paiva Couceiro", "德·派瓦·科塞罗"), "1861.12.30", "portuguese",
  "catholic", ARMY, TRAD, died=1944)
P("POR", "leader", ("António", "安东尼奥"), ("de Oliveira Salazar", "德·奥利韦拉·萨拉查"), "1889.4.28", "portuguese",
  "catholic", CHURCH, "ideology_corporatist_leader", died=1970, traits=("meticulous",))
P("POR", "leader", ("Bernardino", "贝纳迪诺"), ("Machado", "马查多"), "1851.3.28", "portuguese", "catholic", INT, LIB,
  died=1944)

# Netherlands
P("NET", "ruler", ("Wilhelmina", "威廉明娜"), ("van Oranje-Nassau", "范·奥兰治-拿骚"), "1880.8.31", "dutch",
  "protestant", IND, MOD, died=1962, female=True, noble=True, traits=("persistent", "direct"))
P("NET", "heir", ("Juliana", "朱丽安娜"), ("van Oranje-Nassau", "范·奥兰治-拿骚"), "1909.4.30", "dutch", "protestant",
  INT, MOD, died=2004, female=True, noble=True)
P("NET", "leader", ("Hendrikus", "亨德里库斯"), ("Colijn", "科莱恩"), "1869.6.22", "dutch", "protestant", IND, TRAD,
  died=1944)
P("NET", "leader", ("Willem", "威廉"), ("Drees", "德雷斯"), "1886.7.5", "dutch", "protestant", UNION, DEMSOC, died=1988)

# Belgium
P("BEL", "ruler", ("Léopold", "利奥波德"), ("de Saxe-Cobourg", "德·萨克森-科堡"), "1901.11.3", "flemish", "catholic",
  IND, MOD, died=1983, noble=True)
P("BEL", "heir", ("Baudouin", "博杜安"), ("de Saxe-Cobourg", "德·萨克森-科堡"), "1930.9.7", "wallonian", "catholic",
  IND, MOD, died=1993, noble=True)
P("BEL", "leader", ("Paul-Émile", "保罗-埃米尔"), ("Janson", "让松"), "1872.5.30", "wallonian", "catholic", IND, LIB,
  died=1944)
P("BEL", "leader", ("Paul-Henri", "保罗-亨利"), ("Spaak", "斯帕克"), "1899.1.25", "wallonian", "catholic", UNION, DEMSOC,
  died=1972)

# Switzerland
P("SWI", "ruler", ("Johannes", "约翰内斯"), ("Baumann", "鲍曼"), "1874.11.27", "alemannic", "protestant", INT, MARKET,
  leads=True, died=1953)
P("SWI", "leader", ("Rudolf", "鲁道夫"), ("Minger", "明格尔"), "1881.11.13", "alemannic", "protestant", RURAL, MOD,
  died=1955)
P("SWI", "leader", ("Giuseppe", "朱塞佩"), ("Motta", "莫塔"), "1871.12.29", "north_italian", "catholic", CHURCH, MOD,
  died="1940.1.23")
P("SWI", "leader", ("Robert", "罗伯特"), ("Grimm", "格里姆"), "1881.4.16", "alemannic", "protestant", UNION, DEMSOC,
  died=1958)

# Scandinavian Federation
P("SCA", "ruler", ("Gustaf", "古斯塔夫"), ("Bernadotte", "贝纳多特"), "1858.6.16", "swedish", "protestant", LAND, MOD,
  died=1950, noble=True, traits=("tactful",))
P("SCA", "heir", ("Gustaf Adolf", "古斯塔夫·阿道夫"), ("Bernadotte", "贝纳多特"), "1882.11.11", "swedish", "protestant",
  INT, MOD, died=1973, noble=True)
P("SCA", "leader", ("Per Albin", "佩尔·阿尔宾"), ("Hansson", "汉松"), "1885.10.28", "swedish", "protestant", UNION,
  DEMSOC, died=1946)
P("SCA", "leader", ("Thorvald", "托瓦尔德"), ("Stauning", "斯陶宁"), "1873.10.26", "danish", "protestant", INT, DEMSOC,
  died=1942)
P("SCA", "leader", ("Axel", "阿克塞尔"), ("Pehrsson-Bramstorp", "佩尔松-布拉姆斯托普"), "1883.8.19", "swedish", "protestant",
  RURAL, MOD, died=1954)
P("SCA", "leader", ("Johan Ludwig", "约翰·路德维希"), ("Mowinckel", "莫温克尔"), "1870.10.22", "norwegian",
  "protestant", IND, MARKET, died=1943)
P("SCA", "leader", ("Carl Gustaf", "卡尔·古斯塔夫"), ("Mannerheim", "曼纳海姆"), "1867.6.4", "swedish", "protestant",
  ARMY, MOD, died=1951, dna="dna_carl_gustaf_emil_mannerheim", traits=("experienced_defensive_strategist",))

# United States
P("USA", "ruler", ("Franklin", "富兰克林"), ("Roosevelt", "罗斯福"), "1882.1.30", "yankee", "protestant", INT, REF,
  leads=True, died=1945, traits=("charismatic", "expert_political_operator"))
P("USA", "leader", ("Herbert", "赫伯特"), ("Hoover", "胡佛"), "1874.8.10", "yankee", "protestant", IND, MARKET, died=1964)
P("USA", "leader", ("John Nance", "约翰·南斯"), ("Garner", "加纳"), "1868.11.22", "dixie", "protestant", RURAL, MOD,
  died=1967)
P("USA", "leader", ("John", "约翰"), ("Lewis", "刘易斯"), "1880.2.12", "yankee", "protestant", UNION, DEMSOC, died=1969)
P("USA", "leader", ("William", "威廉"), ("Borah", "博拉"), "1865.6.29", "yankee", "protestant", PETTY, PROT,
  died="1940.1.19")
P("USA", "leader", ("Douglas", "道格拉斯"), ("MacArthur", "麦克阿瑟"), "1880.1.26", "yankee", "protestant", ARMY, JINGO,
  died=1964)

# Japan
P("JAP", "ruler", ("Hirohito", "裕仁"), ("Yamato", "大和"), "1901.4.29", "japanese", "shinto", ARMY, MOD,
  died=1989, dna="dna_showa_yamato", noble=True, house="house_yamato",
  traits=("reserved", "meticulous"))
P("JAP", "heir", ("Akihito", "明仁"), ("Yamato", "大和"), "1933.12.23", "japanese", "shinto", INT, MOD, noble=True,
  house="house_yamato")
P("JAP", "leader", ("Fumimaro", "文麿"), ("Konoe", "近卫"), "1891.10.12", "japanese", "shinto", LAND, MOD, died=1945,
  noble=True)
P("JAP", "leader", ("Kazushige", "一成"), ("Ugaki", "宇垣"), "1868.8.9", "japanese", "shinto", ARMY, MOD, died=1956)
P("JAP", "leader", ("Shigeaki", "成彬"), ("Ikeda", "池田"), "1867.8.15", "japanese", "shinto", IND, MARKET, died=1950)
P("JAP", "leader", ("Tatsukichi", "达吉"), ("Minobe", "美浓部"), "1873.5.7", "japanese", "shinto", INT, LIB, died=1948)
P("JAP", "leader", ("Toyohiko", "丰彦"), ("Kagawa", "贺川"), "1888.7.10", "japanese", "protestant", RURAL, PACI,
  died=1960)
P("JAP", "leader", ("Bunji", "文治"), ("Suzuki", "铃木"), "1885.9.4", "japanese", "shinto", UNION, MOD, died=1946)

# Five-power condominium
P("GJJ", "ruler", ("Chaozong", "朝宗"), ("Jiang", "江"), "1861.6.1", "han", "confucian", LAND, MOD, leads=True,
  died=1943, traits=("compliant",), note="五国共管区首脑用江朝宗（史实 1937-38 年的北平市长），出生日期只确知年份")

# ====================================================================== Chinese autonomous governments
P("SHX", "ruler", ("Xishan", "锡山"), ("Yan", "阎"), "1883.10.8", "han", "confucian", ARMY, MOD, leads=True, died=1960,
  traits=("cautious", "experienced_political_operator"))
P("JNB", "ruler", ("Yuxiang", "玉祥"), ("Feng", "冯"), "1882.11.6", "han", "confucian", ARMY, REF, leads=True,
  died=1948, traits=("ambitious", "brave"),
  note="华北联省首脑改用冯玉祥（滦州起义出身、1924 年逐溥仪出宫，合设定'靠讨清起家、不向新京称臣'）；Gemini 原用吴佩孚")
P("SCG", "ruler", ("Wenhui", "文辉"), ("Liu", "刘"), "1895.1.10", "han", "confucian", ARMY, MOD, leads=True, died=1976,
  note="四川用刘文辉（刘湘史实已于 1938 年 1 月去世）")
P("HNA", "ruler", ("Jian", "键"), ("He", "何"), "1887.4.10", "han", "confucian", ARMY, TRAD, leads=True, died=1956)
P("HNA", "leader", ("Hengti", "恒惕"), ("Zhao", "赵"), "1880.12.30", "han", "confucian", INT, REF, died=1971)
P("GUI", "ruler", ("Jialie", "家烈"), ("Wang", "王"), "1893.5.10", "han", "confucian", ARMY, TRAD, leads=True, died=1966)
P("CJS", "ruler", ("Jingwei", "精卫"), ("Wang", "汪"), "1883.5.4", "han", "confucian", INT, REF, leads=True, died=1944,
  traits=("inspirational_orator",), note="长江联省首脑沿用汪精卫（本世界是英国扶持的南京政府）")
P("ZGS", "ruler", ("Yi", "仪"), ("Chen", "陈"), "1883.5.3", "han", "confucian", ARMY, MOD, leads=True, died=1950,
  note="浙赣联省首脑选陈仪（浙江人、留日、对日往来深）")
P("SHG", "ruler", ("Hucheng", "虎城"), ("Yang", "杨"), "1893.11.26", "han", "confucian", ARMY, MOD, leads=True,
  died=1949, traits=("brave",))
P("DMZ", "ruler", ("Puyi", "溥仪"), ("Aisin-Gioro", "爱新觉罗"), "1906.2.7", "manchu", "confucian", LAND, TRAD,
  died=1967, noble=True, traits=("compliant",))
P("DMZ", "heir", ("Pujie", "溥杰"), ("Aisin-Gioro", "爱新觉罗"), "1907.4.16", "manchu", "confucian", ARMY, MOD,
  died=1994, noble=True)
P("DMZ", "leader", ("Jinghui", "景惠"), ("Zhang", "张"), "1871.6.1", "han", "confucian", ARMY, TRAD, died=1959)

# ====================================================================== protectorates and subject dynasties
P("EGY", "ruler", ("Abbas Hilmi", "阿拔斯·希尔米"), ("al-Alawi", "阿拉维"), "1874.7.14", "misri", "sunni", LAND, MOD,
  died="1944.12.19", noble=True, traits=("ambitious",))
P("EGY", "heir", ("Muhammad Abdel Moneim", "穆罕默德·阿卜杜勒-莫尼姆"), ("al-Alawi", "阿拉维"), "1899.2.20", "misri",
  "sunni", LAND, MOD, died=1979, noble=True)
P("EGY", "leader", ("Mostafa", "穆斯塔法"), ("el-Nahhas", "纳哈斯"), "1879.6.15", "misri", "sunni", PETTY, LIB, died=1965)
P("EGY", "leader", ("Talaat", "塔拉特"), ("Harb", "哈尔卜"), "1867.11.25", "misri", "sunni", IND, MOD, died=1941,
  dna="dna_talaat_harb")
P("MOR", "ruler", ("Muhammad", "穆罕默德"), ("al-Alawi", "阿拉维"), "1909.8.10", "maghrebi", "sunni", CHURCH, REF,
  died=1961, noble=True, traits=("charismatic", "honorable"), colony_ig=CHURCH,
  note="摩洛哥：现按直辖殖民地处理，总督是驻扎官诺盖，苏丹穆罕默德五世作虔信者领袖；若政体改为君主国，苏丹自动成为元首、哈桑为储君")
P("MOR", "heir", ("Hassan", "哈桑"), ("al-Alawi", "阿拉维"), "1929.7.9", "maghrebi", "sunni", LAND, MOD, died=1999,
  noble=True)
P("MOR", "governor", ("Charles", "夏尔"), ("Noguès", "诺盖"), "1876.8.13", "french", "catholic", ARMY, MOD, died=1971)
P("TUN", "ruler", ("Ahmad", "艾哈迈德"), ("al-Husayni", "侯赛尼"), "1862.4.13", "maghrebi", "sunni", LAND, TRAD,
  died=1942, noble=True)
P("TUN", "heir", ("Muhammad al-Munsif", "穆罕默德·蒙塞夫"), ("al-Husayni", "侯赛尼"), "1881.3.4", "maghrebi", "sunni",
  INT, REF, died=1948, noble=True)
P("ZAN", "ruler", ("Khalifa bin Harub", "哈利法·本·哈鲁布"), ("Al Busaidi", "布赛义迪"), "1879.8.26", "bedouin",
  "ibadi", LAND, MOD, died=1960, noble=True)
P("ZAN", "heir", ("Abdullah", "阿卜杜拉"), ("Al Busaidi", "布赛义迪"), "1910.2.12", "bedouin", "ibadi", LAND, MOD,
  died=1963, noble=True)
P("OMA", "ruler", ("Said bin Taimur", "赛义德·本·泰穆尔"), ("Al Busaidi", "布赛义迪"), "1910.8.13", "bedouin", "ibadi",
  LAND, TRAD, died=1972, noble=True)
P("OMA", "heir", ("Tariq", "塔里克"), ("Al Busaidi", "布赛义迪"), "1921.6.1", "bedouin", "ibadi", ARMY, MOD, died=1980,
  noble=True)
P("ABU", "ruler", ("Shakhbut", "沙赫布特"), ("Al Nahyan", "阿勒纳哈扬"), "1905.6.1", "bedouin", "sunni", LAND, TRAD,
  died=1989, noble=True, note="特鲁西尔诸邦以阿布扎比统治者沙赫布特代表")
P("ABU", "heir", ("Zayed", "扎耶德"), ("Al Nahyan", "阿勒纳哈扬"), "1918.5.6", "bedouin", "sunni", LAND, MOD, died=2004,
  noble=True)
P("QTR", "ruler", ("Abdullah bin Jassim", "阿卜杜拉·本·贾西姆"), ("Al Thani", "阿勒萨尼"), "1880.6.1", "bedouin",
  "sunni", LAND, TRAD, died=1957, noble=True)
P("QTR", "heir", ("Hamad", "哈马德"), ("Al Thani", "阿勒萨尼"), "1896.6.1", "bedouin", "sunni", LAND, MOD, died=1948,
  noble=True)
P("BHN", "ruler", ("Hamad bin Isa", "哈马德·本·伊萨"), ("Al Khalifa", "阿勒哈利法"), "1872.6.1", "bedouin", "sunni",
  LAND, MOD, died=1942, noble=True)
P("BHN", "heir", ("Salman", "萨勒曼"), ("Al Khalifa", "阿勒哈利法"), "1894.6.1", "bedouin", "sunni", LAND, MOD,
  died=1961, noble=True)
P("KWT", "ruler", ("Ahmad al-Jaber", "艾哈迈德·贾比尔"), ("Al Sabah", "阿勒萨巴赫"), "1885.6.1", "bedouin", "sunni", IND,
  MOD, died=1950, noble=True)
P("KWT", "heir", ("Abdullah al-Salim", "阿卜杜拉·萨利姆"), ("Al Sabah", "阿勒萨巴赫"), "1895.6.1", "bedouin", "sunni",
  INT, REF, died=1965, noble=True)
P("JBS", "ruler", ("Muhammad bin Talal", "穆罕默德·本·塔拉勒"), ("Al Rashid", "阿勒拉希德"), "1904.6.1", "bedouin",
  "sunni", LAND, TRAD, died=1954, noble=True,
  note="哈伊勒埃米尔用拉希德家末代埃米尔穆罕默德·本·塔拉勒（本世界未被沙特吞并）")
P("NEJ", "ruler", ("Abdulaziz", "阿卜杜勒阿齐兹"), ("Al Saud", "阿勒沙特"), "1875.1.15", "bedouin", "sunni", CHURCH, TRAD,
  died=1953, noble=True, traits=("imposing", "pious"))
P("NEJ", "heir", ("Saud", "沙特"), ("Al Saud", "阿勒沙特"), "1902.1.12", "bedouin", "sunni", LAND, TRAD, died=1969,
  noble=True)
P("YEM", "ruler", ("Yahya", "叶海亚"), ("Hamid al-Din", "哈米德丁"), "1869.6.18", "yemenite", "shiite", CHURCH, TRAD,
  leads=True, died=1948, noble=True)
P("YEM", "heir", ("Ahmad", "艾哈迈德"), ("Hamid al-Din", "哈米德丁"), "1891.6.18", "yemenite", "shiite", ARMY, TRAD,
  died=1962, noble=True, alt_ig=ARMY)
P("ADE", "ruler", ("Abdul Karim", "阿卜杜勒卡里姆"), ("al-Abdali", "阿卜达利"), "1880.6.1", "yemenite", "sunni", LAND,
  MOD, died=1947, noble=True, note="亚丁保护国以拉赫季苏丹阿卜杜勒卡里姆代表，生年约数")
P("ADE", "heir", ("Fadl", "法德勒"), ("al-Abdali", "阿卜达利"), "1911.6.1", "yemenite", "sunni", LAND, MOD, noble=True)
P("KAL", "ruler", ("Ahmad Yar", "艾哈迈德·亚尔"), ("Khan", "汗"), "1902.6.1", "baluchi", "sunni", LAND, MOD, died=1979,
  noble=True)
P("AFG", "ruler", ("Mohammed Zahir", "穆罕默德·查希尔"), ("Shah", "沙阿"), "1914.10.15", "pashtun", "sunni", LAND, MOD,
  died=2007, noble=True)
P("AFG", "heir", ("Ahmad", "艾哈迈德"), ("Shah", "沙阿"), "1934.9.23", "pashtun", "sunni", LAND, MOD, noble=True)
P("AFG", "leader", ("Mohammad Hashim", "穆罕默德·哈希姆"), ("Khan", "汗"), "1884.6.1", "pashtun", "sunni", LAND, TRAD,
  died=1953)
P("TIB", "ruler", ("Reting", "热振"), ("Rinpoche", "呼图克图"), "1912.6.1", "tibetan", "gelugpa", CHURCH, TRAD,
  leads=True, died=1947, flag="guafen_regent", note="西藏由摄政热振呼图克图掌政（十四世达赖尚未坐床）")
P("NEP", "ruler", ("Tribhuvan", "特里布万"), ("Shah", "沙阿"), "1906.6.23", "nepali", "hindu", INT, MOD, died=1955,
  noble=True)
P("NEP", "heir", ("Mahendra", "马亨德拉"), ("Shah", "沙阿"), "1920.6.11", "nepali", "hindu", LAND, MOD, died=1972,
  noble=True)
P("NEP", "leader", ("Juddha Shamsher", "朱达·沙姆谢尔"), ("Rana", "拉纳"), "1875.4.19", "nepali", "hindu", LAND, AUTH,
  died=1952, noble=True, traits=("experienced_political_operator",))
P("SIK", "ruler", ("Tashi", "扎西"), ("Namgyal", "南嘉"), "1893.10.26", "tibetan", "gelugpa", LAND, MOD, died=1963,
  noble=True)
P("SIK", "heir", ("Paljor", "班觉"), ("Namgyal", "南嘉"), "1921.11.26", "tibetan", "gelugpa", ARMY, MOD, died=1941,
  noble=True)
P("BHU", "ruler", ("Jigme", "吉格梅"), ("Wangchuck", "旺楚克"), "1905.6.1", "tibetan", "gelugpa", LAND, MOD, died=1952,
  noble=True)
P("BHU", "heir", ("Jigme Dorji", "吉格梅·多尔济"), ("Wangchuck", "旺楚克"), "1929.5.2", "tibetan", "gelugpa", LAND, MOD,
  died=1972, noble=True)
P("MLD", "ruler", ("Hassan Nooraddeen", "哈桑·努尔丁"), ("Iskandar", "伊斯坎达尔"), "1887.4.21", "sinhala", "sunni", LAND,
  MOD, died=1967, noble=True)
P("SRW", "ruler", ("Charles Vyner", "查尔斯·维纳"), ("Brooke", "布鲁克"), "1874.9.26", "british", "protestant", LAND, MOD,
  died=1963, noble=True)
P("SRW", "heir", ("Anthony", "安东尼"), ("Brooke", "布鲁克"), "1912.12.10", "british", "protestant", INT, REF, died=2011,
  noble=True)
P("MIS", "ruler", ("Norton Cuthbert", "诺顿·卡思伯特"), ("Clarence", "克拉伦斯"), "1905.6.1", "miskito", "protestant", LAND,
  MOD, noble=True, note="米斯基托国王用王室后人诺顿·卡思伯特·克拉伦斯（史料很少，生年为估计）")
P("KHI", "ruler", ("Sayid Temur", "赛义德·帖木儿"), ("Qongirat", "昆格拉特"), "1897.6.1", "uzbek", "sunni", LAND, TRAD,
  invented=True, noble=True, note="希瓦汗为虚构人物（弘吉剌王朝末代汗 1933 年已死）")
P("BKA", "ruler", ("Mohammed Alim", "穆罕默德·阿利姆"), ("Khan", "汗"), "1880.1.3", "uzbek", "sunni", LAND, TRAD,
  died=1944, noble=True)
P("BKA", "heir", ("Shah Murad", "沙阿·穆拉德"), ("Khan", "汗"), "1914.6.1", "uzbek", "sunni", LAND, MOD, noble=True,
  note="布哈拉储君沙阿·穆拉德生年不详，取约数")
P("GRE", "ruler", ("George", "乔治"), ("of Glucksburg", "格吕克斯堡"), "1890.7.19", "greek", "orthodox", LAND, MOD,
  died=1947, noble=True)
P("GRE", "heir", ("Paul", "保罗"), ("of Glucksburg", "格吕克斯堡"), "1901.12.14", "greek", "orthodox", ARMY, MOD,
  died=1964, noble=True)
P("SER", "ruler", ("Aleksandar", "亚历山大"), ("Karađorđević", "卡拉乔尔杰维奇"), "1888.12.16", "serb", "orthodox", ARMY,
  MOD, diverged="no Yugoslavia, so no assassination at Marseille in 1934", noble=True,
  house="house_karadordevic", traits=("reserved", "brave"))
P("SER", "heir", ("Petar", "彼得"), ("Karađorđević", "卡拉乔尔杰维奇"), "1923.9.6", "serb", "orthodox", LAND, MOD,
  died=1970, noble=True, house="house_karadordevic")
P("WAL", "ruler", ("Barbu", "巴尔布"), ("Știrbey", "什蒂尔贝伊"), "1872.11.4", "romanian", "orthodox", LAND, MOD,
  died=1946, noble=True, traits=("tactful",), note="瓦拉几亚大公用什蒂尔贝伊家的巴尔布（其祖上曾任大公）")
P("MOL", "ruler", ("Mihail", "米哈伊尔"), ("Sturdza", "斯图尔扎"), "1886.8.28", "romanian", "orthodox", LAND, TRAD,
  died=1980, noble=True, note="摩尔达维亚大公用斯图尔扎家的米哈伊尔（史实后来是铁卫团外长，如不喜欢可换人）")

# ====================================================================== colonies: governors and local notables
G = "governor"
# British
P("BIC", G, ("Victor", "维克托"), ("Linlithgow", "林利思戈"), "1887.9.24", "british", "protestant", LAND, MOD, died=1952)
P("BIC", "leader", ("Mohandas", "莫罕达斯"), ("Gandhi", "甘地"), "1869.10.2", "gujarati", "hindu", RURAL, PACI,
  died=1948, dna="dna_mahatma_gandhi")
P("BIC", "leader", ("Jawaharlal", "贾瓦哈拉尔"), ("Nehru", "尼赫鲁"), "1889.11.14", "kashmiri", "hindu", INT, SOV,
  died=1964, dna="dna_jawaharlal_nehru")
P("BIC", "leader", ("Muhammad Ali", "穆罕默德·阿里"), ("Jinnah", "真纳"), "1876.12.25", "gujarati", "sunni", PETTY, MOD,
  died=1948, dna="dna_muhammad_ali_jinnah")
P("SUD", G, ("Stewart", "斯图尔特"), ("Symes", "赛姆斯"), "1882.7.29", "british", "protestant", ARMY, MOD, died=1962)
P("NIG", G, ("Bernard", "伯纳德"), ("Bourdillon", "布尔迪永"), "1883.12.3", "british", "protestant", LAND, MOD, died=1948)
P("GDC", G, ("Arnold", "阿诺德"), ("Hodson", "霍德森"), "1881.6.1", "british", "protestant", LAND, MOD, died=1944)
P("BEA", G, ("Robert", "罗伯特"), ("Brooke-Popham", "布鲁克-波帕姆"), "1878.9.18", "british", "protestant", ARMY, MOD,
  died=1953)
P("RHO", G, ("Godfrey", "戈弗雷"), ("Huggins", "哈金斯"), "1883.7.6", "british", "protestant", LAND, MOD, died=1971)
P("MLY", G, ("Shenton", "申顿"), ("Thomas", "托马斯"), "1879.10.10", "british", "protestant", IND, MOD, died=1962)
P("CEY", G, ("Andrew", "安德鲁"), ("Caldecott", "考尔德科特"), "1884.10.26", "british", "protestant", LAND, MOD, died=1951)
P("BUR", G, ("Archibald", "阿奇博尔德"), ("Cochrane", "科克伦"), "1885.1.8", "british", "protestant", LAND, MOD, died=1958)
P("BPE", G, ("Arnold", "阿诺德"), ("Wilson", "威尔逊"), "1884.7.18", "british", "protestant", IND, MOD, died="1940.5.31")
P("HKG", G, ("Geoffry", "杰弗里"), ("Northcote", "诺斯科特"), "1881.6.1", "british", "protestant", LAND, MOD, died=1948)
P("NGB", G, ("Hubert", "休伯特"), ("Murray", "默里"), "1861.12.29", "british", "catholic", LAND, HUMAN, died="1940.2.27")
P("MLT", G, ("Charles", "查尔斯"), ("Bonham-Carter", "博纳姆-卡特"), "1876.2.25", "british", "protestant", ARMY, MOD,
  died=1955)
P("NEW", G, ("Humphrey", "汉弗莱"), ("Walwyn", "沃尔温"), "1879.1.25", "british", "protestant", ARMY, MOD, died=1957)
# French
P("INC", G, ("Jules", "朱尔"), ("Brévié", "布雷维耶"), "1880.3.12", "french", "catholic", INT, MOD, died=1964)
P("ALD", G, ("Georges", "乔治"), ("Le Beau", "勒博"), "1879.6.1", "french", "catholic", LAND, MOD, died=1962)
P("FWA", G, ("Marcel", "马塞尔"), ("de Coppet", "德·科佩"), "1881.6.1", "french", "protestant", INT, REF, died=1968)
P("FEA", G, ("Joseph", "约瑟夫"), ("Reste", "雷斯特"), "1879.6.1", "french", "catholic", LAND, MOD, died=1976)
P("MAD", G, ("Léon", "莱昂"), ("Cayla", "凯拉"), "1881.6.1", "french", "catholic", LAND, MOD, died=1965)
# Dutch and Belgian
P("DEI", G, ("Alidius", "阿利迪厄斯"), ("Tjarda van Starkenborgh", "恰尔达·范·斯塔肯博赫"), "1888.3.7", "dutch",
  "protestant", LAND, MOD, died=1978)
P("SRM", G, ("Johannes", "约翰内斯"), ("Kielstra", "基尔斯特拉"), "1878.6.1", "dutch", "protestant", INT, AUTH, died=1951)
P("COG", G, ("Pierre", "皮埃尔"), ("Ryckmans", "里克曼斯"), "1891.11.23", "flemish", "catholic", INT, MOD, died=1959)
# American
P("PHI", G, ("Paul", "保罗"), ("McNutt", "麦克纳特"), "1891.7.19", "yankee", "protestant", INT, MOD, died=1955,
  note="菲律宾首脑为美国高级专员麦克纳特，奎松作小资产阶级领袖")
P("PHI", "leader", ("Manuel", "曼努埃尔"), ("Quezon", "奎松"), "1878.8.19", "tagalog", "catholic", PETTY, SOV, died=1944)
P("PTR", G, ("Blanton", "布兰顿"), ("Winship", "温希普"), "1869.11.23", "dixie", "protestant", ARMY, AUTH, died=1947)
# Spanish (peninsular officers and grandees appointed by the Crown)
SPANISH_NOTE = "西属美洲总督选自史实西班牙军政人物，任地为编排"
P("ARG", G, ("Dámaso", "达马索"), ("Berenguer", "贝伦格尔"), "1873.8.4", "spanish", "catholic", ARMY, MOD, died=1953,
  note=SPANISH_NOTE)
P("PEU", G, ("Francisco", "弗朗西斯科"), ("Gómez-Jordana", "戈麦斯-霍尔达纳"), "1876.2.1", "spanish", "catholic", ARMY, MOD,
  died=1944)
P("CLM", G, ("Gonzalo", "贡萨洛"), ("Queipo de Llano", "凯波·德·利亚诺"), "1875.2.5", "spanish", "catholic", ARMY, AUTH,
  died=1951)
P("UCA", G, ("José Enrique", "何塞·恩里克"), ("Varela", "巴雷拉"), "1891.4.17", "spanish", "catholic", ARMY, TRAD,
  died=1951)
P("VNZ", G, ("Antonio", "安东尼奥"), ("Magaz", "马加斯"), "1864.6.1", "spanish", "catholic", LAND, TRAD, died=1953)
P("CHL", G, ("Francisco", "弗朗西斯科"), ("Moreno", "莫雷诺"), "1883.6.1", "spanish", "catholic", ARMY, MOD, died=1945)
# Portuguese
P("ANG", G, ("António", "安东尼奥"), ("Lopes Mateus", "洛佩斯·马特乌斯"), "1878.6.1", "portuguese", "catholic", ARMY, MOD,
  died=1955)
# German
P("GDA", G, ("Heinrich", "海因里希"), ("Schnee", "施内"), "1871.2.4", "north_german", "protestant", INT, MOD, died=1949)
P("TOG", G, ("Adolf Friedrich", "阿道夫·弗里德里希"), ("zu Mecklenburg", "楚·梅克伦堡"), "1873.10.10", "north_german",
  "protestant", LAND, MOD, died=1969, noble=True)
P("GEA", G, ("Oskar", "奥斯卡"), ("Trautmann", "陶德曼"), "1877.5.7", "north_german", "protestant", INT, MOD, died=1950,
  note="德属东亚总督用陶德曼（史实的德国驻华大使）")
# Italian
P("LBY", G, ("Pietro", "彼得罗"), ("Badoglio", "巴多格里奥"), "1871.9.28", "north_italian", "catholic", ARMY, MOD,
  died=1956, note="利比亚总督用巴多格里奥（史实总督巴尔博的资历全靠法西斯运动，本世界不成立）")
P("AOI", G, ("Amedeo", "阿梅迪奥"), ("di Savoia-Aosta", "迪·萨伏依-奥斯塔"), "1898.10.21", "north_italian", "catholic", ARMY,
  MOD, died="1942.3.3", noble=True)
# Japanese
P("TAI", G, ("Seizo", "跻造"), ("Kobayashi", "小林"), "1877.10.1", "japanese", "shinto", ARMY, MOD, died=1962)
P("FJZ", G, ("Kiyoshi", "清"), ("Hasegawa", "长谷川"), "1883.5.7", "japanese", "shinto", ARMY, MOD, died=1970,
  note="福建总督用海军将领长谷川清（史实 1940 年任台湾总督）")
# Russian
P("RPE", G, ("Pyotr", "彼得"), ("Krasnov", "克拉斯诺夫"), "1869.9.22", "russian", "orthodox", ARMY, AUTH, died=1947)

# ---------------------------------------------------------------- read by gen_politics.ruler_groups()
# An elected or republican head of state must lead a group in government, so politics asks who rules.
RULERS = [{"tag": tag, "ig": p["ig"], "ruler": True}
          for p in PEOPLE if p["role"] in ("ruler", "governor") for tag in p["tags"]]

# ====================================================================== colonies without a named governor
# They get a governor of the metropole (random name from the game's culture lists) instead of a local "king".
GOVERNOR_CULTURE = {
    "GBR": ("british", "protestant"), "FRA": ("french", "catholic"), "SPA": ("spanish", "catholic"),
    "POR": ("portuguese", "catholic"), "GER": ("north_german", "protestant"), "ITA": ("north_italian", "catholic"),
    "USA": ("yankee", "protestant"), "JAP": ("japanese", "shinto"), "NET": ("dutch", "protestant"),
    "BEL": ("flemish", "catholic"), "SCA": ("swedish", "protestant"), "RUS": ("russian", "orthodox"),
    "TUR": ("turkish", "sunni"), "KUK": ("south_german", "catholic"),
}
