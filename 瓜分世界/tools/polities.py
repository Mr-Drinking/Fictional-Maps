"""what may be lettered on the map, and when 'X-owned' stands before a name (check.py holds the map to it)

1  Nothing inside a homeland or a dependency is lettered: a name needs ground of its own, bounded by a dependency line, by the sea or by another country.
2  A dependency has exactly one seat, marked with a star, and a star stands for nothing else. Whether an island is a colony of its own or merely part of one
   follows its administration in 1938, whoever owns it on this map; so does the seat. Islands that are part of a colony or of a homeland carry their name, and a dot at most.
3  'X-owned' is written only where the bare name would mislead: PREFIX gives the three reasons. A name that says what it is (dominion, kingdom, khanate, government) goes without,
   and so does a protected state that keeps its own ruler (Afghanistan, Nejd, Oman, Egypt, Tunis, Nepal ...); a group of islands takes it once, at the name of the group."""
def _t(s): return dict(e.strip().split('=') for e in s.replace('\n',' ').split(' ') if e.strip())
COUNTRY='联合王国 法兰西 德意志帝国 俄罗斯帝国 奥斯曼帝国 意大利 西班牙 葡萄牙 尼德兰 比利时 瑞士联邦 斯堪的纳维亚联邦 美利坚合众国 大日本帝国'.split()
# dependency = its seat
SEAT=_t('''
加拿大自治领=渥太华 纽芬兰=圣约翰斯 百慕大=汉密尔顿 巴哈马=拿骚 牙买加=金斯敦 特立尼达=西班牙港 英属圭亚那=乔治敦 英属洪都拉斯=伯利兹 米斯基托王国=布卢菲尔兹 英属背风群岛=圣约翰 英属向风群岛=圣乔治 巴巴多斯=布里奇敦 英属福克兰群岛=斯坦利 圣赫勒拿=詹姆斯敦
马恩岛=道格拉斯 马耳他=瓦莱塔 冈比亚=巴瑟斯特 塞拉利昂=弗里敦 黄金海岸=阿克拉 尼日利亚=拉各斯 埃及=开罗 英埃苏丹=喀土穆 英属索马里兰=柏培拉 乌干达=恩德培 英属东非=内罗毕 罗德西亚=索尔兹伯里 尼亚萨兰=松巴 贝专纳=马弗京 南非联邦=比勒陀利亚 塞舌尔=维多利亚 毛里求斯=路易港
内志=利雅得 科威特=科威特城 英属南也门=亚丁 阿曼=马斯喀特 特鲁西尔诸邦=沙迦 英属波斯=伊斯法罕 阿富汗=喀布尔 甘丹颇章=拉萨 英属印度=德里 尼泊尔=加德满都 锡金=甘托克 不丹=普那卡 英属印度支那=仰光 锡兰=科伦坡 马尔代夫=马累 马来亚=新加坡 文莱保护国=文莱城
英属广东=香港 英属广西=梧州 英属贵州=贵阳 四川自治政府=成都 湖南自治政府=长沙 长江联省=南京
英属新几内亚=拉包尔 巴布亚=莫尔兹比港 所罗门群岛=图拉吉 英属新赫布里底=维拉港 斐济=苏瓦 吉尔伯特及埃利斯群岛=大洋岛 英属萨摩亚=阿皮亚 皮特凯恩岛=亚当斯敦 澳大利亚自治领=堪培拉 新西兰自治领=惠灵顿
圣皮埃尔和密克隆=圣皮埃尔 法属圣多曼格=太子港 美属圣多明各=圣多明各 瓜德罗普=巴斯特尔 马提尼克=法兰西堡 法属圭亚那=卡宴 法属摩洛哥=拉巴特 阿尔及利亚=阿尔及尔 法属西非=达喀尔 法属赤道非洲=布拉柴维尔 法属索马里=吉布提 马达加斯加=塔那那利佛 留尼汪=圣但尼 法属印度=本地治里 法属印度支那联邦=河内 新喀里多尼亚=努美阿 塔希提=帕皮提
墨西哥自治邦=墨西哥城 西属中美洲=危地马拉城 新格拉纳达=波哥大 西属秘鲁=利马 西属智利=圣地亚哥 拉普拉塔=布宜诺斯艾利斯 西属摩洛哥=得土安 西属撒哈拉=朱比角 西属几内亚=圣伊莎贝尔
美属古巴=哈瓦那 波多黎各=圣胡安 菲律宾=马尼拉 美属利比里亚=蒙罗维亚
大满洲帝国=新京 华北联省=石家庄 山西=太原 浙赣联省自治政府=杭州 日属福建=福州 朝鲜=京城 台湾=台北 桦太=丰原 日属南洋群岛=科罗尔 日属关岛=阿加尼亚 日属瑙鲁=亚伦
苏里南=帕拉马里博 荷属库拉索=威廉斯塔德 荷属东印度=巴达维亚 比属刚果=利奥波德维尔
巴西王国=里约热内卢 佛得角=普拉亚 葡属几内亚=博拉马 圣多美和普林西比=圣多美 安哥拉=罗安达 莫桑比克=洛伦索马贵斯 葡属印度=果阿 葡属帝汶与索洛=帝力
德属多哥=洛美 德属喀麦隆=布埃亚 德属东非=达累斯萨拉姆 桑给巴尔苏丹国=桑给巴尔 德属西南非=温得和克 山东自治政府=济南
突尼斯=突尼斯城 利比亚=的黎波里 厄立特里亚=阿斯马拉 意属东非=亚的斯亚贝巴 意属索马里=摩加迪沙 多德卡尼斯群岛=罗得
格陵兰=戈特霍布 斯属西印度=夏洛特阿马利亚 希瓦汗国=希瓦 布哈拉埃米尔国=布哈拉 陕甘联省自治政府=西安 希腊=雅典 塞尔维亚=贝尔格莱德 瓦拉几亚=布加勒斯特 摩尔达维亚=雅西''')
# ground of a homeland, or of a dependency lettered elsewhere, that lies apart: the bare name
APART='阿拉斯加 夏威夷 冰岛 爱尔兰 海南 巴林 卡塔尔 科摩罗 索科特拉'.split()
PREFIX=dict(
 # the name is shared by several powers, or is that of a whole region
 shared='''英属圭亚那 法属圭亚那 英属洪都拉斯 斯属西印度 英属背风群岛 英属向风群岛 英属维尔京 西属中美洲 法属摩洛哥 西属摩洛哥 西属撒哈拉 法属西非 法属赤道非洲 英属东非 德属东非 意属东非 德属西南非 比属刚果 西属几内亚 葡属几内亚
  英属索马里兰 法属索马里 意属索马里 英属南也门 英属波斯 英属印度 法属印度 葡属印度 英属印度支那 法属印度支那联邦 荷属东印度 葡属帝汶与索洛 日属南洋群岛 英属新几内亚 英属圣诞岛'''.split(),
 # a colony, not a protected state, whose owner is not the one a reader of 1938 would expect
 owner='''美属古巴 美属圣多明各 法属圣多曼格 西属秘鲁 西属智利 西属复活节岛 西属加拉帕戈斯群岛 美属利比里亚 德属多哥 德属喀麦隆 英属广东 英属广西 英属贵州 日属福建 日属关岛 日属威克岛 日属瑙鲁 英属萨摩亚 英属新赫布里底'''.split(),
 # small islands beside another country of nearly the same colour
 colour='荷属库拉索 英属科科斯群岛 英属福克兰群岛'.split())
OWNED='英法德俄日美西葡荷比意斯奥土瑞'
