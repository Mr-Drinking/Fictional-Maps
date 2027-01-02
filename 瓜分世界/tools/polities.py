"""what may be lettered on the map, and when 'X-owned' stands before a name (check.py holds the map to it)

1  Nothing inside a homeland or a dependency is lettered: a name needs ground of its own, bounded by a dependency line, by the sea or by another country.
2  A dependency has exactly one seat, marked with a star, and a star stands for nothing else. Where the seat is all the ground it has, as on Sanmen Bay and at Sha-ch'eng, which are all of Italian and of Austrian East Asia, and at Weihaiwei, the star stands on a disc in the colour of the owner. Whether an island is a colony of its own or merely part of one
   follows its administration in 1938, whoever owns it on this map; so does the seat. Islands that are part of a colony or of a homeland carry their name, and a dot at most.
   Three are of this map's own making (世界观与分歧点.md): Malaya, which is the Straits Settlements and the Malay States in one, Sarawak, which has taken in North Borneo and Brunei,
   and Cabinda, which was run as part of Angola in 1938.
   In the Indochinese federation the dots of the first level are the seats of its members (INDOCHINA) and no others; its other towns are ordinary ones.
3  A state with a ruler or a government of its own is lettered with its full name (kingdom, sultanate, khanate, dominion, autonomous government ...), a colony under direct rule
   with the bare name of the country. 'X-owned' comes before a colony's name only if that name is used by several powers on this map or is that of a whole region;
   whether the owner is the historical one does not matter. A group of islands takes it once, at the name of the group.
4  A colony that has grown inland from a port keeps the name of the port, as Hong Kong did when Kowloon (1860) and the New Territories (1898) came to it: here it reaches to Kweilin and Kanchow,
   as Kwangchowwan does to western Kwangtung and Hainan on the French side. It does not take the name of a region of which it holds only a part (South China, the Pearl River), nor one that only
   makes sense as seen from China (Nanling), nor 'united provinces' (联省), which is for governments of their own."""
def _t(s): return dict(e.strip().split('=') for e in s.replace('\n',' ').split(' ') if e.strip())
COUNTRY='联合王国 法兰西共和国 德意志帝国 俄罗斯帝国 奥斯曼帝国 意大利王国 西班牙王国 葡萄牙王国 尼德兰 比利时 瑞士 斯堪的纳维亚联邦 美利坚合众国 大日本帝国'.split()
# dependency = its seat
SEAT=_t('''
加拿大自治领=渥太华 纽芬兰=圣约翰斯 百慕大=汉密尔顿 巴哈马=拿骚 牙买加=金斯敦 特立尼达=西班牙港 英属圭亚那=乔治敦 洪都拉斯=伯利兹 米斯基托王国=布卢菲尔兹 英属背风群岛=圣约翰 英属向风群岛=圣乔治 巴巴多斯=布里奇敦 福克兰群岛=斯坦利 圣赫勒拿=詹姆斯敦
爱尔兰自治领=都柏林 马恩岛=道格拉斯 马耳他=瓦莱塔 伊奥尼亚群岛=科孚 桑给巴尔苏丹国=桑给巴尔 冈比亚=巴瑟斯特 塞拉利昂=弗里敦 黄金海岸=阿克拉 尼日利亚=拉各斯 埃及王国=开罗 英埃苏丹=喀土穆 英属索马里兰=柏培拉 乌干达=恩德培 英属东非=内罗毕 罗德西亚=索尔兹伯里 尼亚萨兰=松巴 贝专纳=马弗京 南非联邦=比勒陀利亚 塞舌尔=维多利亚 毛里求斯=路易港
亚丁保护国=亚丁 阿曼苏丹国=马斯喀特 特鲁西尔诸邦=沙迦 卡塔尔酋长国=多哈 巴林酋长国=麦纳麦 英属波斯=设拉子 卡拉特汗国=卡拉特 阿富汗王国=喀布尔 甘丹颇章=拉萨 英属印度=德里 尼泊尔王国=加德满都 锡金王国=甘托克 不丹王国=普那卡 英属印度支那=仰光 锡兰=科伦坡 马尔代夫苏丹国=马累 马来亚=新加坡 砂拉越王国=古晋
威海卫=爱德华港 香港=香港 宁波=定海 贵州自治政府=贵阳 四川自治政府=成都 湖南自治政府=长沙 长江联省=南京
英属新几内亚=莫尔兹比港 所罗门群岛=图拉吉 新赫布里底=维拉港 斐济=苏瓦 吉尔伯特及埃利斯群岛=大洋岛 萨摩亚=阿皮亚 皮特凯恩=亚当斯敦 澳大利亚自治领=堪培拉 新西兰自治领=惠灵顿
圣皮埃尔和密克隆=圣皮埃尔 圣多曼格=太子港 圣多明各=圣多明各 瓜德罗普=巴斯特尔 马提尼克=法兰西堡 法属圭亚那=卡宴 法属摩洛哥=拉巴特 阿尔及利亚=阿尔及尔 法属西非=达喀尔 法属赤道非洲=布拉柴维尔 法属索马里=吉布提 马达加斯加=塔那那利佛 留尼汪=圣但尼 法属印度=本地治里 法属印度支那联邦=河内 新喀里多尼亚=努美阿 塔希提=帕皮提
墨西哥自治邦=墨西哥城 西属中美洲=危地马拉城 新格拉纳达=波哥大 委内瑞拉=加拉加斯 秘鲁=利马 智利=圣地亚哥 拉普拉塔=布宜诺斯艾利斯 西属摩洛哥=得土安 西属撒哈拉=朱比角 西属几内亚=圣伊莎贝尔
波多黎各=圣胡安 菲律宾=马尼拉 利比里亚=蒙罗维亚
大满洲帝国=新京 华北联省=石家庄 山西=太原 浙赣联省自治政府=杭州 福建=福州 台湾=台北 日属南洋群岛=科罗尔 关岛=阿加尼亚 瑙鲁=亚伦
苏里南=帕拉马里博 库拉索=威廉斯塔德 荷属东印度=巴达维亚 比属刚果=利奥波德维尔
巴西王国=里约热内卢 佛得角=普拉亚 葡属几内亚=博拉马 圣多美和普林西比=圣多美 安哥拉=罗安达 卡宾达=卡宾达 莫桑比克=洛伦索马贵斯 葡属印度=果阿 帝汶与索洛=帝力
多哥=洛美 喀麦隆=布埃亚 德属东非=达累斯萨拉姆 德属西南非=温得和克 德属东亚=济南
突尼斯贝伊国=突尼斯城 利比亚=的黎波里 厄立特里亚=阿斯马拉 意属东非=亚的斯亚贝巴 意属索马里=摩加迪沙 多德卡尼斯群岛=罗得 意属东亚=健跳
奥属东亚=沙埕
格陵兰=戈特霍布 斯属西印度=夏洛特阿马利亚 俄属波斯=德黑兰 希瓦汗国=希瓦 布哈拉埃米尔国=布哈拉 陕甘联省自治政府=西安 科威特酋长国=科威特城 哈伊勒酋长国=哈伊勒 内志酋长国=利雅得 也门教长国=萨那 希腊公国=雅典 塞尔维亚公国=贝尔格莱德 瓦拉几亚公国=布加勒斯特 摩尔达维亚公国=雅西''')
# members of the Indochinese federation = their seats. Hanoi, seat of the federation too, has the star. The first five and Kwangchowwan are the members of 1938;
# Yunnan, southern Kwangsi, Siam east of the Menam and Macao (had for the Casamance) are French on this map only, and so are western Kwangtung and Hainan, which go with Kwangchowwan (Bangkok is held jointly, so Siam has its seat at Chantaboon, which France held from 1893 to 1904; Pattaya was a fishing village then)
INDOCHINA=_t('北圻=河内 中圻=顺化 南圻=西贡 柬埔寨=金边 老挝=万象 广州湾=湛江 云南=昆明 广西=南宁 暹罗=尖竹汶 澳门=澳门')
# ground of a homeland, or of a dependency lettered elsewhere, that lies apart: the bare name, and dots for its towns. Japan counts Korea and Karafuto as homeland, Formosa as a colony; Cuba is a state of the Union (世界观与分歧点.md)
# The one such ground without a name is the north of Ireland, six counties that stayed in the United Kingdom when the rest became a dominion: the author wants only the line (ireland.py) and the dot of Belfast there
APART='阿拉斯加 夏威夷 古巴 冰岛 朝鲜 海南 科摩罗 索科特拉'.split()
# the ground that five powers hold jointly round Peking and Tientsin (jingjin.py): the words stand beside it on the sea, and it has no seat
JOINT=['五国共管']
# states with a ruler or a government of their own: the full name, which ends in one of TITLE
TITLE='王国 帝国 苏丹国 汗国 埃米尔国 贝伊国 酋长国 教长国 公国 保护国 自治领 联邦 自治邦 自治政府 诸邦 颇章'.split()
STATE='''爱尔兰自治领 加拿大自治领 澳大利亚自治领 新西兰自治领 南非联邦 米斯基托王国 埃及王国 亚丁保护国 阿曼苏丹国 特鲁西尔诸邦 卡塔尔酋长国 巴林酋长国 卡拉特汗国 阿富汗王国 甘丹颇章 尼泊尔王国 锡金王国 不丹王国 马尔代夫苏丹国 砂拉越王国 四川自治政府 湖南自治政府 贵州自治政府
 墨西哥自治邦 法属印度支那联邦 大满洲帝国 浙赣联省自治政府 巴西王国 桑给巴尔苏丹国 突尼斯贝伊国 希瓦汗国 布哈拉埃米尔国 陕甘联省自治政府 科威特酋长国 哈伊勒酋长国 内志酋长国 也门教长国 希腊公国 塞尔维亚公国 瓦拉几亚公国 摩尔达维亚公国'''.split()
# colonies whose name is used by several powers on this map, or is that of a whole region
PREFIX='''英属圭亚那 法属圭亚那 斯属西印度 英属背风群岛 英属向风群岛 英属维尔京 法属圣马丁 荷属圣马丁 西属中美洲 法属摩洛哥 西属摩洛哥 西属撒哈拉 法属西非 法属赤道非洲 英属东非 德属东非 意属东非 德属西南非 比属刚果 西属几内亚 葡属几内亚
 英属索马里兰 法属索马里 意属索马里 英属波斯 俄属波斯 英属印度 法属印度 葡属印度 英属印度支那 法属印度支那联邦 荷属东印度 日属南洋群岛 英属新几内亚 德属东亚 意属东亚 奥属东亚'''.split()
OWNED='英法德俄日美西葡荷比意斯奥土瑞'
