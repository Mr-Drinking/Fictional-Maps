"""does every dependency have a capital with a star? prints dependency -> nearest star on the same soil"""
import json,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build2 as B
from shapely.geometry import Point
R=B.RES; ST=[c for c in R if c['k']=='P']
dep='''加拿大自治领 纽芬兰 百慕大 巴哈马 牙买加 特立尼达 英属圭亚那 萨摩亚 冈比亚 塞拉利昂 黄金海岸 英属尼日利亚 英属埃及 英埃苏丹 英属索马里兰 乌干达 英属东非 罗德西亚 尼亚萨兰 贝专纳 南非联邦 塞舌尔 毛里求斯 马耳他 英属内志 科威特 英属南也门 阿曼 特鲁西尔诸邦 英属索科特拉 英属波斯 阿富汗 甘丹颇章 英属印度 尼泊尔 锡金 不丹 英属印度支那 英属广东 英属广西 英属贵州 四川自治政府 湖南自治政府 长江联省 锡兰 英属马来亚 文莱保护国 英属新几内亚 巴布亚 新赫布里底 斐济 吉尔伯特及埃利斯群岛 英属澳大利亚 英属新西兰
海地 圣多明各 法属圭亚那 塔希提 摩洛哥 阿尔及利亚 法属西非 法属赤道非洲 法属索马里 马达加斯加 科摩罗 留尼汪 法属印度支那联邦
西属墨西哥 西属中美洲 新格拉纳达 西属秘鲁 西属智利 拉普拉塔 西属撒哈拉 西属几内亚 古巴 波多黎各 美属菲律宾 利比里亚
大满洲帝国 华北联省 山西 浙赣联省自治政府 日属福建 日属朝鲜 日属台湾 日属南洋群岛 关岛 苏里南 荷属东印度 葡属巴西 葡属安哥拉 莫桑比克 葡属帝汶 佛得角 德属多哥 德属喀麦隆 德属东非 德属西南非 山东自治政府 比属刚果
突尼斯 意属利比亚 厄立特里亚 意属东非 意属索马里 希瓦汗国 布哈拉埃米尔国 陕甘联省自治政府 匈牙利 格陵兰 希腊 塞尔维亚 瓦拉几亚 摩尔达维亚'''.split()
L={l['sid']:l for l in B.LAB}; miss=[]
for t in dep:
    if t not in L: print('no label',t); continue
    l=L[t]; pts=[p[:2] for p in l['pts']] if l['pts'] else [(l['x'],l['y'])]
    near=sorted(((min(Point(c['m'][:2]).distance(Point(p)) for p in pts),c['t'],B.OWN(*c['m'][:2])) for c in ST),key=lambda q:q[0])
    same=[n for n in near if n[2] in(l['o'],None)][:1]; print(t,'→',same[0][1],round(same[0][0],1),end='; ')
print(); print('labels not in list:',[l for l in L if l not in dep])
used={}; print('stars',len(ST),'dots',sum(c['k']=='S' for c in R),'capitals',sum(c['k']=='C' for c in R),'joint',sum(c['k']=='D' for c in R))
print('leaders',[c['t'] for c in R if c['leader']])
