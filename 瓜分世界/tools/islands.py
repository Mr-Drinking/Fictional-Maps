"""geometry, last stage: small islands of the West Indies, the Lesser Sundas and the oceans, British Honduras and the Miskito Kingdom, the divisions of Spanish America, the African frontiers that only the Great War moved, the exchange of the Casamance for Macao, the border along the Suez canal, the border of the United States and Mexico, Zanzibar and the Ionian Islands, which are British, Batum, which is Ottoman, Igdir, which is Russian, and Olivenza, which is Portuguese. Works on data/geometry.json itself and may be run again and again
(run.py islands); whoever holds an island before, it ends up with the owner named here."""
import math
from shapely import affinity
from shapely.geometry import Point,Polygon,MultiPolygon,LineString,box
from shapely.ops import unary_union,nearest_points
import geomio,provinces
from geoall import geo
from geomio import polys
from gt import smooth,despur
# islands of the base map: a point on each (map units), its owner
WEST={'圣托马斯与圣约翰':((445.7,220.0),'SC'),'圣克罗伊':((445.2,222.9),'SC'),'英属维尔京群岛':((447.0,220.0),'GB'),
      '阿鲁巴':((425.3,243.9),'NL'),'库拉索':((428.8,245.5),'NL'),'博奈尔':((431.5,245.5),'NL')}
# islands that have changed hands since: a point on each, its owner. Zanzibar and Pemba are the British protectorate they became in 1890; Mafia stays German.
# The Ionian Islands, British since 1815, never went to Greece (1864), which is only a principality here. Leukas is not in this list: see leukas()
SINCE={'桑给巴尔':((850.93,372.78),'GB'),'奔巴':((852.84,369.03),'GB'),
       '科孚':((774.71,182.83),'GB'),'凯法利尼亚':((777.98,188.7),'GB'),'扎金索斯':((778.89,190.79),'GB'),'基西拉':((787.56,198.0),'GB')}
# whole island provinces of the base map -> owner
OCEAN={'Easter_Island':'ES','Galapagos_Islands':'ES','New_Caledonia':'FR','Sao_Tome':'PT','Cocos_Islands':'GB','Christmas_Island':'GB','Attu_Island':'US'}
def ocean(k): return unary_union([v for n,v in provinces.shapes().items() if n.rsplit('_',1)[0]==k])
# St Martin, French north and Dutch south
MARTIN=((451.9,221.2),(451.8,221.9)); CUT=[(450.0,221.42),(453.5,221.72)]
# islands the base map leaves out. Outline in lon/lat (Natural Earth 1:10m), drawn 1.5 to 11 times too large and set where they do not touch their neighbours: centre in map units, scale, owner
NEW={'安圭拉':([(-63.038,18.268),(-62.973,18.276),(-63.001,18.227),(-63.1,18.176),(-63.168,18.169),(-63.134,18.204),(-63.086,18.218)],(451.1,219.75),1.5,'GB'),
     '圣巴泰勒米':([(-62.839,17.882),(-62.861,17.905),(-62.866,17.929),(-62.792,17.915),(-62.81,17.892)],(453.6,222.6),2.8,'SC'),
     '萨巴':([(-63.238,17.647),(-63.224,17.629),(-63.238,17.615),(-63.251,17.624)],(450.5,223.1),5.5,'NL'),
     '圣尤斯特歇斯':([(-62.997,17.526),(-62.945,17.485),(-62.959,17.465),(-62.981,17.468),(-62.995,17.492)],(451.3,224.3),3.6,'NL'),
     # Ocean Island (Banaba), seat of the Gilbert and Ellice Islands Colony until 1942
     '大洋岛':([(169.539,-.875),(169.53,-.872),(169.523,-.868),(169.523,-.859),(169.528,-.851),(169.541,-.848),(169.549,-.852),(169.556,-.86),(169.554,-.869),(169.551,-.876),(169.543,-.878)],(1358.2,352.4),11,'GB'),
     # the main island of the Pescadores
     '澎湖':([(119.527,23.54),(119.564,23.517),(119.6,23.528),(119.668,23.549),(119.648,23.603),(119.613,23.61),(119.552,23.59)],(1163.4,253.5),2.6,'JP')}
# Portugal keeps Timor, Flores and the Solor and Alor islands. The rest of the chain is Dutch: provinces of the base map, some of which reach over to Celebes and the Moluccas
SUNDA=box(1140,372,1200,394); FLORES=378.4          # islands of the province of Flores north of this line lie off Celebes
def dutch(n): return n.startswith('Lesser_Sunda_Islands') or n=='East_Nusa_Tenggara_8'
def outline(c,at,k):
    x0=(min(p[0] for p in c)+max(p[0] for p in c))/2; y0=(min(p[1] for p in c)+max(p[1] for p in c))/2
    return Polygon([(round(at[0]+3.9*k*(x-x0),3),round(at[1]-4.1*k*(y-y0),3)) for x,y in c])
def take(G,test,but=None):
    """lift every polygon that passes the test off the map, except those which country but already holds"""
    out=[]
    for o in G:
        if o==but: continue
        P=polys(G[o]); m=[p for p in P if test(p)]
        if m: G[o]=MultiPolygon([p for p in P if not any(p is q for q in m)]); out+=m
    return out
def put(G,o,P): G[o]=MultiPolygon(polys(G[o])+list(P))
def islands(G):
    for n,(p,o) in {**WEST,**SINCE}.items():
        if owner(G,p)==o: continue
        m=take(G,lambda q:q.contains(Point(p))); assert len(m)==1 and m[0].area<8,n; put(G,o,m)
    for k,o in OCEAN.items():
        z=ocean(k); m=take(G,lambda q:q.area<30 and q.intersects(z) and q.intersection(z).area>.5*q.area,but=o); put(G,o,m)
        if m: print(k,'->',o,[round(q.area,2) for q in m])
    if (owner(G,MARTIN[0]),owner(G,MARTIN[1]))!=('FR','NL'):
        m=unary_union([q.buffer(0) for q in take(G,lambda q:any(q.contains(Point(p)) for p in MARTIN))]); assert m.geom_type=='Polygon' and m.area<2,'圣马丁'
        a,b=CUT; north=m.intersection(Polygon([a,b,(b[0],215),(a[0],215)])); south=m.difference(Polygon([a,b,(b[0],215),(a[0],215)])); put(G,'FR',polys(north)); put(G,'NL',polys(south))
    for n,(c,at,k,o) in NEW.items():
        z=outline(c,at,k); assert z.is_valid,n
        if any(q.equals_exact(z,.001) for q in polys(G[o])): continue
        take(G,lambda q:q.area<1 and q.contains(z.representative_point()))
        near=min(g.distance(z) for g in G.values()); assert near>.3,(n,near); put(G,o,[z])
    PV=provinces.shapes(); S={k:v for k,v in PV.items() if (dutch(k) or k.startswith('East_Nusa_Tenggara')) and SUNDA.contains(v.centroid)}; DU=unary_union([v for k,v in S.items() if dutch(k)]); FL=unary_union([v for k,v in S.items() if not dutch(k)])
    m=take(G,lambda q:q.area<60 and SUNDA.contains(q) and (q.intersection(DU).area>.5*q.area or q.centroid.y<FLORES and q.intersection(FL).area>.5*q.area),but='NL'); put(G,'NL',m)
    print('Lesser Sundas to the Dutch',[(round(q.centroid.x,1),round(q.centroid.y,1),round(q.area,2)) for q in m])
# colonies on a coast, each cut from provinces of the base map: a point in it, dependency line that now ends on its border, western limit (degrees), from whom, to whom.
# The Miskito Kingdom reaches inland to 84 15 W, the limit of the treaty of Managua (1860). After a change here run geometry, not islands
COLONY={'British_Honduras_1':((352.1,224.9),'墨西哥|中美洲',None,'ES','GB'),'Nicaragua_4':((371.0,239.5),None,-84.25,'ES','GB'),'Portuguese_Guinea':((638.0,300.0),None,None,'FR','PT'),
        # Santo Domingo is American, Saint-Domingue French: the dependency line between them (marked -) gives way to a border
        'Dominican_Republic':((423.0,217.5),'-圣多曼格|圣多明各',None,'FR','US')}
def colony(F,prov):
    """cut a province with its cays out of the mainland and hand it over"""
    G=F['G']; at,line,west,a,b=COLONY[prov]
    if owner(G,at)==b: return
    z=unary_union([v.buffer(.012) for n,v in provinces.shapes().items() if prov in(n,n.rsplit('_',1)[0])])
    if west: m=[geo(west,la,'NAmerica') for la in(16,11)]; z=z.intersection(Polygon([(p[0],p[1]) for p in m]+[(m[-1][0]+15,m[-1][1]),(m[0][0]+15,m[0][1])]))
    main=max(polys(z),key=lambda q:q.area); cays=take(G,lambda q:q.area<3 and q.intersection(z).area>.5*q.area); put(G,b,cays)
    P=polys(G[a]); i=next(i for i,p in enumerate(P) if p.contains(Point(at))); cut=max(polys(P[i].intersection(main,grid_size=.001)),key=lambda q:q.area)
    rest=polys(P[i].difference(cut,grid_size=.001)); big=max(rest,key=lambda q:q.area); crumbs=[q for q in rest if q is not big]; assert all(q.area<.4 for q in crumbs),[q.area for q in crumbs]
    cut=unary_union([cut]+[q.buffer(.002) for q in crumbs]).difference(big); cut=max(polys(cut),key=lambda q:q.area); P[i]=big; G[a]=MultiPolygon(P); put(G,b,[cut])
    if line and line[0]=='-': F['dep']=[d for d in F['dep'] if d[0]!=line[1:]]
    for k,(n,o,L) in enumerate(F['dep']):
        if n!=line: continue
        l=LineString(L).difference(cut.buffer(.12)); l=max(getattr(l,'geoms',[l]),key=lambda q:q.length); c=list(l.coords); e=0 if Point(c[0]).distance(cut)<Point(c[-1]).distance(cut) else -1
        q=nearest_points(cut.exterior,Point(c[e]))[0]; c=[(q.x,q.y)]+c if e==0 else c+[(q.x,q.y)]; F['dep'][k]=(n,o,c); print(n,c[0],c[-1])
    print(prov,round(cut.area,1),'cays',[round(q.area,2) for q in cays],'crumbs',[round(q.area,3) for q in crumbs])
def owner(G,p): return next((o for o,g in G.items() if g.contains(Point(p))),None)
# The base map leaves Leukas fast to the mainland and presses Corfu against it, which did not show while all of it was Ottoman. Leukas comes off as province Epirus_12 draws it;
# both then stand a third of a map unit off their places, so that the coast lines, .29 wide together, leave water between them
LEUKAS=(778.45,186.75); STRAIT=.25; LEUKAS_OFF=(-.28,-.08); CORFU_OFF=(-.34,.08); WATER=.38
def corfu(G):
    P=polys(G['GB']); i=next(i for i,p in enumerate(P) if p.contains(Point(SINCE['科孚'][0])))
    if P[i].distance(G['OT'])<WATER: P[i]=affinity.translate(P[i],*CORFU_OFF); G['GB']=MultiPolygon(P); print('Corfu stands off',round(P[i].distance(G['OT']),2))
def leukas(G):
    if owner(G,LEUKAS)=='GB': return
    z=next(q for q in polys(provinces.shapes()['Epirus_12']) if q.distance(Point(LEUKAS))<.1)
    P=polys(G['OT']); i=next(i for i,p in enumerate(P) if p.contains(Point(LEUKAS)))
    rest=polys(P[i].difference(z.buffer(.08,join_style='mitre'),grid_size=.001)); big=max(rest,key=lambda q:q.area); assert all(q.area<.05 for q in rest if q is not big),[q.area for q in rest]
    isle=affinity.translate(max(polys(z.difference(big.buffer(STRAIT))),key=lambda q:q.area),*LEUKAS_OFF); P[i]=big; G['OT']=MultiPolygon(P); put(G,'GB',[isle]); print('Leukas -> GB',round(isle.area,2))
def check(G):
    """nothing left out, everything with its owner"""
    want=dict(WEST)     # Attu is left to fareast.check, which redraws it later
    want.update({n:(outline(c,at,k).representative_point().coords[0],o) for n,(c,at,k,o) in NEW.items()}); want.update({'圣马丁（法）':(MARTIN[0],'FR'),'圣马丁（荷）':(MARTIN[1],'NL')})
    want.update({'龙目':((1151.1,383.0),'NL'),'松巴哇':((1155.4,383.5),'NL'),'松巴':((1165.1,387.2),'NL'),'萨武':((1172.6,390.5),'NL'),'韦塔':((1189.8,379.5),'NL'),'坎格安':((1147.2,376.0),'NL'),
                 '弗洛勒斯':((1168.0,382.6),'PT'),'阿洛':((1183.7,381.5),'PT'),'西帝汶':((1180.0,388.6),'PT'),'东帝汶':((1187.5,383.8),'PT'),'洪都拉斯':((352.1,224.9),'GB'),'米斯基托王国':((371.0,239.5),'GB'),'葡属几内亚':((638.0,300.0),'PT'),'米斯基托以西':((367.5,237.5),'ES'),'马那瓜':((362.5,244.6),'ES'),'佩滕':((346.7,226.1),'ES'),'尤卡坦':((353.3,215.7),'ES'),'阿克里':((433.0,330.0),'ES'),'圣多明各':((423.0,217.5),'US'),'圣多曼格':((415.5,217.0),'FR'),
                 '奥祖':((765.95,260.55),'FR'),'萨拉':((783.1,261.1),'GB'),'欧韦纳特':((794.9,260.1),'GB'),'贾格布卜':((793.55,226.77),'GB'),'库夫拉':((788.85,250.75),'IT'),'加特':((737.8,247.3),'IT'),'图莫以北':((754.0,255.5),'IT'),'大弯以西':((291.0,173.4),'ES'),'大弯以东':((295.8,175.4),'US'),'基斯马尤':((863.2,350.2),'GB'),'摩加迪沙':((872.8,340.0),'IT'),'卡萨曼萨':(CASAMANCE[0],'PT'),'卡萨曼萨河口':(BAR,None),'澳门':(MACAO,'FR'),'冈比亚河口以北':((636.5,293.5),'FR'),'冈比亚':((640.5,295.2),'GB')}); want.update({n:(at,b) for n,(at,b,_) in BANKS.items()})
    want.update({k+str(i):(q.representative_point().coords[0],o) for k,o in OCEAN.items() if k!='Attu_Island' for i,q in enumerate(polys(ocean(k)))})
    want.update(SINCE); want.update({'莱夫卡达':(LEUKAS,'GB'),'沃尼察':(geo(20.89,38.92),'OT'),'马菲亚':((852.87,379.96),'DE'),'巴统':(geo(*BATUM),'OT'),'胡洛':(geo(42.31,41.65),'OT'),'奥祖尔格蒂':(geo(42.0,41.92),'RU'),
                 '阿哈尔齐赫':(geo(42.99,41.64),'RU'),'伊德尔':(geo(*SURMALU),'RU'),'图兹卢卡':(geo(43.66,40.04),'RU'),'多乌巴亚泽特':(geo(44.08,39.55),'OT'),'卡古兹曼':(geo(43.13,40.15),'OT'),'奥利文萨':(geo(*OLIVENZA_TOWN),'PT'),'塔利加':(geo(-7.005,38.52),'PT'),'巴达霍斯':(geo(-6.9,38.88),'ES')})
    want.update({'图森':(geo(-110.97,32.22),'ES'),'梅西亚':(geo(-106.9,32.25),'ES'),'尤马以南':(geo(-114.5,32.5),'ES'),'凤凰城':(geo(-112.07,33.45),'US'),'圣丽塔':(geo(-108.07,32.8),'US'),'埃尔帕索':(geo(-106.4,31.85),'US'),'古巴':(geo(-79.5,22.0),'US')})
    for n,(p,o) in want.items(): assert owner(G,p)==o,(n,owner(G,p),o)
    for p in(SINCE['科孚'][0],LEUKAS): q=next(q for q in polys(G['GB']) if q.contains(Point(p))); assert q.distance(G['OT'])>WATER,('科孚、莱夫卡达的水道被盖住了',p,q.distance(G['OT']))
    assert all(G[o].distance(Point(p))<.01 for o in('GB','OT') for p in SUEZ),'苏伊士运河不在英奥分界上'
    assert all(G[o].boundary.distance(Point(p))<.001 for o in('US','ES') for p in MEXICO[1]),'格兰德河、希拉河不在美西分界上'
    return len(want)
# Brazil ends in the south-west where Spain and Portugal drew the line in 1777 (San Ildefonso): up the Madeira to a point halfway to the Amazon, thence west to the Javari. Acre became Brazilian only in 1903
MADEIRA=[(442.9,332.65),(444.7,332.1),(446.4,330.5),(448.5,328.8),(450.1,327.7),(451.1,326.4),(452.6,325.6),(452.5,324.1)]; JAVARI=(409.62,323.2)
def acre(F):
    G=F['G']; at=(433,330)
    if owner(G,at)=='ES': return
    z=Polygon([(442.4,333.3),*MADEIRA,JAVARI,(404,323.2),(404,345),(442.0,345)]); P=polys(G['PT']); i=next(i for i,p in enumerate(P) if p.contains(Point(at))); cut=P[i].intersection(z,grid_size=.001)
    rest=polys(P[i].difference(z,grid_size=.001)); P[i]=max(rest,key=lambda q:q.area); assert all(q.area<.4 for q in rest if q is not P[i]),[q.area for q in rest]; G['PT']=MultiPolygon(P)
    Q=polys(G['ES']); j=max(range(len(Q)),key=lambda k:Q[k].area); new=unary_union([Q[j],cut.buffer(.006).difference(P[i])]); new=max(polys(new),key=lambda q:q.area)
    Q[j]=Polygon(new.exterior,[h for h in new.interiors if Polygon(h).area>.2]); G['ES']=MultiPolygon(Q); print('Acre to Spain',round(cut.area))
# Spanish South America, divided as Spain itself last had it (about 1810), not along the borders of later republics. Lines in map units, ends on the coast or on the border of Brazil.
# New Granada and Venezuela: a captaincy general of its own since 1777, with Maracaibo and Guayana.
# New Granada and Peru: the decree of 1802 put Maynas and Quijos under Lima, along the Napo, Putumayo and Yapura as far up as they can be navigated; Jaen, Macas and Papallacta stayed with Quito.
# Peru and La Plata: Upper Peru (Charcas) went to Buenos Aires in 1776; Arica and Tarapaca belonged to the intendancy of Arequipa, down to the Loa.
# La Plata and Chile: Atacama was a district of Potosi, so Chile begins south of Paposo; from there the Andes, as on the base map (AND; south of 36 30 S as south.py redraws them), with the Strait and Tierra del Fuego Chilean
SPAIN={'委内瑞拉|新格拉纳达':[(419.7,246.6),(417.9,246.5),(416.3,247.5),(414.4,250.2),(413.7,251.8),(413.1,252.4),(412.7,255.8),(411.7,257.1),(413.7,257.9),(414.4,259.8),(415.3,260.9),(414.8,264.1),(416.2,265.6),(417.5,266.3),(420.3,266.3),(422.3,265.7),(424.7,266.9),(427.1,270.1),(428.3,269.6),(430.7,269.9),(434.2,269.4),(434.6,270.1),(433.8,271.5),(433.8,272.3),(432.8,273.7),(433.3,278.2),(435.0,280.7),(432.7,283.0),(434.1,283.4),(435.4,284.9),(436.5,287.6),(436.92,289.79)],
       '新格拉纳达|秘鲁':[(383.61,308.4),(383.9,309.4),(383.1,310.8),(383.7,311.9),(385.6,311.4),(386.8,311.2),(387.3,312.3),(388.3,313.0),(388.4,314.4),(387.5,315.2),(388.1,316.7),(389.9,317.4),(390.9,317.3),(392.3,315.4),(392.2,314.0),(393.2,312.8),(395.1,312.0),
                       (395.7,310.4),(395.1,308.4),(395.6,306.2),(395.0,303.6),(395.4,301.2),(394.6,299.0),(394.9,297.2),(394.1,295.6),(394.6,294.0),(396.1,293.2),(397.4,291.9),(399.2,291.7),(400.8,290.9),(402.9,291.7),(404.6,291.6),(406.8,293.1),(409.0,293.4),(410.9,294.9),(413.4,295.1),(416.1,296.0),(418.2,297.5),(420.6,297.6),(422.6,299.1),(424.9,299.0),(427.03,299.72)],
       '秘鲁|拉普拉塔':[(428.0,323.59),(427.4,326.8),(427.9,329.6),(426.6,332.6),(426.9,335.4),(425.65,337.77),(426.4,337.9),(428.4,341.1),(429.9,344.1),(429.1,346.4),(428.3,348.7),(428.8,350.1),(427.9,352.1),(427.0,353.8),(427.8,355.1),(427.6,357.6),(428.6,359.2),(428.5,360.8),(426.3,362.3),(426.4,364.3),(428.4,366.9),(429.1,371.0),(430.0,371.1),(430.5,372.3),(430.0,373.8),(430.9,374.5),(429.8,376.1),(430.7,377.3),(430.6,378.2),(431.8,380.3),(430.2,381.9),(428.4,381.7),(427.0,380.9),(424.4,380.9)],
       '拉普拉塔|智利':[(423.27,397.78),(425.3,398.8),(427.0,399.2),(429.3,398.5)]}; AND=(430.54,398.7)
# Mexico and Central America by the same rule. Chiapas, with Soconusco, was an intendancy of Guatemala until 1821 and went to Mexico only as a republic (1824, 1842); the line of 1882 is that of two republics.
# The old limit of New Spain and Guatemala: the bar of Tonala at 16 N (1549), the Chilillo (its principal point in 1794), the Jineta and the Cerro de los Martinez, all four where the Supreme Court of Mexico placed them (controversia 121/2012, Diario Oficial of 25 March 2022),
# then along Veracruz and Tabasco to the Usumacinta (state borders, Natural Earth). From there to British Honduras the line stays: Spain had set the north of Guatemala at 17 49 N in 1787
CHIAPAS=[(331.28,229.61),(331.16,228.63),(330.79,228.14),(331.76,225.33),(332.84,224.59),(333.21,223.77),(333.63,223.24),(334.02,222.06),(334.22,221.91),(334.49,221.96),(334.88,222.22),(335.22,222.21),(335.26,222.51),(335.19,223.04),(335.29,223.62),(335.61,223.88),(335.92,224.31),
         (336.18,224.43),(336.44,224.34),(337.56,223.38),(337.8,223.04),(338.77,222.68),(339.08,222.29),(339.79,222.35),(339.93,222.49),(339.98,222.91),(340.28,223.07),(340.38,223.2),(340.53,223.76),(340.97,224.01),(341.13,224.26),(341.42,224.47),(341.44,224.6),(341.49,224.751)]
def spain(F):
    L=next(L for n,o,L in F['dep'] if n=='拉普拉塔|智利'); j=min(range(len(L)),key=lambda i:math.dist(L[i],AND)); assert math.dist(L[j],AND)<.1
    N={**SPAIN,'拉普拉塔|智利':SPAIN['拉普拉塔|智利']+[tuple(p) for p in L[j:]]}; land=max(polys(F['G']['ES']),key=lambda p:p.area)
    k=min(i for i,d in enumerate(F['dep']) if d[0] in N); F['dep']=[d for d in F['dep'] if d[0] not in N and d[0]!='秘鲁|智利']
    for n,c in N.items():
        l=LineString(c); assert l.is_simple and all(land.exterior.distance(Point(c[i]))<.1 for i in(0,-1)),n
        F['dep'][k:k]=[(n,'ES',[tuple(p) for p in q.coords]) for q in getattr(l.intersection(land.buffer(.05)),'geoms',[l]) if q.length>.6]          # a line stops at the shores of Titicaca
    k=next(i for i,d in enumerate(F['dep']) if d[0]=='墨西哥|中美洲'); L=F['dep'][k][2]; j=min(range(len(L)),key=lambda i:math.dist(L[i],CHIAPAS[-1])); c=CHIAPAS+[tuple(p) for p in L[j+1:]]
    assert math.dist(L[j],CHIAPAS[-1])<.01 and LineString(c).is_simple and land.exterior.distance(Point(c[0]))<.1,'墨西哥|中美洲'; F['dep'][k]=('墨西哥|中美洲','ES',c)
# The Great War was never fought, so Italy was never paid for it (article 13 of the treaty of London, 1915) and the African frontiers drawn on that account between 1919 and 1935 go back to where they were. Map units; the ground inside each outline goes to the country named.
# French Equatorial Africa ends on the line of the Anglo-French declaration of 1899, from the Tropic of Cancer and 16 E to 19 30 N, 24 E, with Libya and then the Sudan beyond it; west of 16 E the border runs by 15 E, 23 N to Tummo. The Aouzou strip south of the line was promised to Italy in 1935, partly for its rights in Tunis,
#   which is Italian here to begin with, and never handed over.
# The Sudan is "bounded on the north by the 22nd parallel ... on the west by a line running through the Libyan Desert", that same line (Gleichen, The Anglo-Egyptian Sudan, 1905). The Sarra triangle between the two went to Libya in 1934.
# Egypt reaches to 24 E as far north as 30 N, then the border turns to Sollum (Foreign Office handbook 127, Italian Libya, 1920). That leaves it Jaghbub, which it claimed in 1911 and gave up in 1925.
# British East Africa ends on the Juba (protocol of 1891, river after Natural Earth); Jubaland went to Italy in 1925.
# Libya keeps the ground between Ghadames, Ghat and Tummo that France yielded in 1919. It had only been claimed: nothing south of Ghadames was marked out by 1911, France had agreed in 1906 not to pass 8 20 E, and with Tunis Italian its hinterland is that of Algeria alone (handbook 127).
P22=259.64; E24=791.4; TUMMO=(752.09,257.29); TROPIC=(760.39,253.71); FOOT=(791.34,270.21); APEX=(round(TROPIC[0]+(P22-TROPIC[1])*(FOOT[0]-TROPIC[0])/(FOOT[1]-TROPIC[1]),3),P22); TCHAD=(756.49,255.6)
DOLO=(861.726,331.831); JUBA=[DOLO,(861.93,332.2),(862.57,332.37),(863.11,332.75),(863.37,333.12),(863.71,333.38),(863.78,333.55),(863.53,334.61),(863.68,335.18),(863.48,335.66),(863.57,336.26),(863.77,336.54),(863.74,336.83),(863.47,337.26),(862.97,337.73),(862.96,338.27),(862.74,338.71),(862.8,339.28),(862.56,339.58),
      (862.26,339.49),(862.12,339.62),(862.41,339.91),(862.2,340.07),(862.21,340.28),(862.36,340.51),(862.69,340.75),(862.65,341.22),(862.81,341.6),(863.04,341.88),(863.26,342.34),(863.28,343.12),(863.4,343.41),(863.73,343.8),(863.89,344.27),(863.94,345.4),(864.12,345.61),(864.38,346.12),(864.51,346.63),(864.46,347.07),(864.52,348.01),(864.35,348.55),(863.98,348.92),(863.89,349.14),(863.91,349.37),(863.94,349.8)]
AFRICA={'奥祖地带':((766.0,260.6),'FR',[TUMMO,TCHAD,TROPIC,APEX,FOOT,(791.31,273.43),(791.31,274.5),(752.09,274.5)]),
        '萨拉三角与贾格布卜':((784.0,263.0),'GB',[APEX,(E24,P22),(E24,225.68),(794.84,219.72),(797,221),(797,270.21),FOOT]),
        '朱巴兰':((860.9,341.0),'GB',JUBA+[(866,352),(866,358),(850,358),(850,340),(857,335),(860.39,333.11),(860.398,333.099)])}
# The Suez canal is the border of Egypt and Ottoman Sinai. It is drawn from these very points (build1.py): the true course, its ends moved by .05 to the coast of the base map at Port Said and at the head of the gulf. The provinces of the base map part up to .7 beside it
SUEZ=[(823.81,220.31),(823.863,221.244),(823.902,222.251),(823.979,222.776),(823.863,223.388),(823.785,223.955),(824.135,224.391),(824.603,224.784),(824.836,225.307),(824.87,226.09)]
BANKS={'运河西岸':((824.45,225.3),'GB',SUEZ+[(824.6,226.6),(820,226.6),(820,220.5)]),'运河东岸':((824.1,220.8),'OT',SUEZ+[(828,226.5),(828,219.5),(823.81,219.5)])}
def cede(G,n,at,b,z):
    """all ground inside z goes to country b and grows together with its mainland"""
    z=Polygon(z); assert z.is_valid,n
    if owner(G,at)==b: return
    got=[]
    for a in G:
        if a==b: continue
        P=polys(G[a]); hit=[i for i,p in enumerate(P) if p.area>20 and p.intersection(z).area>1e-4]
        for i in hit:
            rest=polys(P[i].difference(z,grid_size=.001)); got+=polys(P[i].intersection(z,grid_size=.001)); P[i]=max(rest,key=lambda q:q.area); crumbs=[q for q in rest if q is not P[i]]; assert all(q.area<.05 for q in crumbs),(n,a,[q.area for q in crumbs]); got+=crumbs
        if hit: G[a]=MultiPolygon(P)
    Q=polys(G[b]); j=max(range(len(Q)),key=lambda k:Q[k].intersection(z.buffer(.5)).area); others=unary_union([p.buffer(0) for o in G if o!=b for p in polys(G[o]) if p.intersects(z.buffer(1))])
    new=unary_union([Q[j]]+[q.buffer(.03,join_style='mitre').difference(others) for q in got]); new=max(polys(new),key=lambda q:q.area)
    Q[j]=Polygon(new.exterior,[h for h in new.interiors if Polygon(h).area>.2]); G[b]=MultiPolygon(Q); print(n,'->',b,round(sum(q.area for q in got),1))
def africa(F):
    for n,(at,b,z) in AFRICA.items(): cede(F['G'],n,at,b,z)
    ends={'埃及|苏丹':lambda L:[(E24+.2,P22)]+[p for p in L if p[0]>795.5],'西非|赤道非洲':lambda L:[p for p in L if p[1]>258.5]+[TCHAD],'东非|索马里':lambda L:[DOLO]+[p for p in L if p[0]>862]}          # dependency lines run on, or stop short, at the new borders
    F['dep']=[(n,o,ends[n](L) if n in ends else L) for n,o,L in F['dep']]
    if not any(n=='朱巴河' for n,*_ in F['riv']): F['riv'].append(('朱巴河',None,JUBA))
# Portugal and France have exchanged Macao for the Casamance. The Casamance is the sixth province of Senegal on the base map: all French ground south of the Gambia, as far east as the outline below; the rest of the outline runs through the Gambia, the sea and Portuguese Guinea.
# It joins that colony, with which it was Portuguese until the convention of 1886, and no line parts the two.
# Macao lies on the French shore of the estuary, and is a member of the Indochinese federation, marked with a dot (towns.py, MACAO) without ground of its own; what an earlier version cut out for it goes back
CASAMANCE=((639.0,297.0),'PT',[(643.95,295.1),(644.06,295.09),(644.38,295.22),(644.69,295.61),(645.07,296.78),(645.0,297.6),(644.85,298.1),(644.6,298.55),(644.48,298.95),(643.0,300.0),(631.0,300.0),(631.0,296.2),(632.8,296.0),(634.5,296.2),(636.5,295.9),(638.0,295.5),(640.1,295.1),(641.2,295.8),(643.7,295.7)]); MACAO=(1140.15,258.9)
# the mouth of the Casamance river, open on the base map; the old border ran across it
MOUTH=[(634.0,298.14),(635.3,298.12),(635.3,298.46),(634.0,298.48)]; BAR=(634.7,298.3)
def exchange(F):
    G=F['G']; cede(G,'卡萨曼萨',*CASAMANCE)
    if owner(G,BAR)=='PT':
        P=polys(G['PT']); i=next(i for i,p in enumerate(P) if p.contains(Point(BAR))); q=sorted(polys(P[i].difference(Polygon(MOUTH),grid_size=.001)),key=lambda q:q.area); assert not q[-1].interiors and sum(c.area for c in q[:-1])<.001,'卡萨曼萨河口'; P[i]=q[-1]; G['PT']=MultiPolygon(P)
    m=take(G,lambda q:q.area<1 and q.contains(Point(MACAO)),but='FR')
    if m:
        P=polys(G['FR']); i=min(range(len(P)),key=lambda k:P[k].distance(m[0]) if P[k].area>20 else 99); q=unary_union([P[i]]+[q.buffer(.03,join_style='mitre') for q in m]); assert q.geom_type=='Polygon','澳门'
        P[i]=Polygon(q.exterior,[h for h in q.interiors if Polygon(h).area>.2]); G['FR']=MultiPolygon(P); print('澳门 -> FR',round(m[0].area,2))
def suez(F):
    for n,(at,b,z) in BANKS.items(): cede(F['G'],n,at,b,z)
# The United States and Mexico part where the peace of 1848 drew the line. What the Mexican republic sold in 1853, south of the Gila, Spain never did.
# From the Gulf up the Rio Grande to 32 22 N, on which the commissioners of both sides settled in 1851, three degrees west, north to the Gila, down it to the Colorado, then straight to the Pacific a league south of San Diego (this last stretch as the base map has it).
# Both rivers after Natural Earth, evened out like the other rivers (gt.py). The base map has the line of 1853, in chords between corners of provinces. Both countries take these very points, between two corners they had before: one by Mexicali, the other the last before the Gulf or on its coast
RIO=[(281.33,160.93),(281.39,161.22),(281.95,162.21),(282.25,163.12),(282.33,163.26),(282.62,163.54),(283.19,163.77),(283.6,164.49),(283.93,164.89),(284.76,165.32),(287.03,167.49),(287.86,167.91),(288.42,168.33),(288.84,168.75),(289.17,169.57),(289.72,170.44),(289.71,171.13),(289.82,171.59),(290.36,172.68),(290.54,172.9),(290.94,173.23),(291.44,173.44),(292.26,174.18),(293.2,174.48),(293.55,174.78),
     (294.14,175.01),(294.75,175.44),(295.36,175.63),(295.78,175.6),(296.37,174.9),(296.75,174.62),(296.75,174.31),(297.01,173.5),(297.52,172.52),(297.79,172.37),(298.56,172.21),(298.9,171.85),(299.08,171.84),(299.8,172.12),(300.8,172.14),(301.58,172.25),(301.95,172.17),(302.44,172.31),(302.93,172.95),(303.17,173.03),
     (303.35,173.35),(303.84,173.64),(304.15,174.02),(304.89,174.58),(305.38,175.23),(305.58,175.93),(305.93,176.47),(306.14,177.01),(306.62,177.74),(306.71,178.16),(306.95,178.73),(307.72,179.35),(308.34,180.27),(308.65,180.86),(309.16,181.36),(309.63,181.55),(309.83,181.73),(310.0,182.28),(309.93,182.86),(310.16,183.32),
     (310.15,183.98),(310.88,184.97),(311.22,186.04),(311.44,186.33),(311.56,186.69),(312.65,186.95),(313.17,187.37),(314.12,187.59),(314.68,188.03),(314.95,188.16),(315.58,188.24),(316.44,188.22),(317.03,188.36),(317.62,188.82),(318.07,189.07),(318.22,189.07),(318.37,188.84),(318.62,188.71),(318.81,188.68)]
GILA=[(250.69,159.41),(251.61,159.34),(251.98,159.1),(252.11,159.15),(252.32,159.41),(252.53,159.5),(253.15,159.33),(253.52,159.35),(253.8,159.19),(254.2,159.1),(254.96,158.73),(255.35,158.62),(255.92,158.3),(256.46,158.1),(256.86,158.04),(257.2,157.79),(258.17,158.07),(258.4,158.07),(258.54,157.99),(258.59,157.78),(258.49,157.44),(258.26,157.04),
      (258.28,156.84),(258.52,156.69),(259.22,156.55),(259.69,156.36),(260.02,156.46),(261.11,157.35),(261.67,157.43),(263.14,158.01),(263.49,157.94),(264.09,157.68),(264.86,157.55),(265.32,157.62),(265.63,157.85),(266.1,158.03),(266.44,157.7),(267.1,157.29),(267.81,157.22),(268.34,157.29),(268.61,157.4),(269.23,157.86),(269.65,158.5)]
THIRD=(269.65,160.93)          # three degrees west of the Rio Grande, where the line along 32 22 N turns north
MEXICO=((249.73,159.38),GILA+[THIRD]+RIO,{'US':(319.02,188.58),'ES':None})
def follow(p,line,far=1):
    """polygon p with its outline laid along line, between the corners nearest to the two ends of line; what it replaces ran within far of it"""
    c=[q[:2] for q in p.exterior.coords[:-1]]; n=len(c); i,j=[min(range(n),key=lambda k:math.dist(c[k],q)) for q in(line[0],line[-1])]; assert max(math.dist(c[i],line[0]),math.dist(c[j],line[-1]))<.02,(c[i],c[j]); l=LineString(line)
    arc=lambda a,b:[c[(a+k)%n] for k in range((b-a)%n+1)]; near=lambda q:max(l.distance(Point(v)) for v in q)<far; a,b=arc(i,j),arc(j,i); assert near(a)!=near(b)
    q=Polygon(line+b[1:-1] if near(a) else line[::-1]+a[1:-1],p.interiors); assert q.is_valid; return q
def mexico(F):
    G=F['G']; west,border,east=MEXICO
    for o,e in east.items():
        line=[west]+border+([e] if e else []); P=polys(G[o]); i=min(range(len(P)),key=lambda k:P[k].exterior.distance(Point(west)) if P[k].area>20 else 99); q=follow(P[i],line,8); print('美墨边界',o,round(q.area-P[i].area,2)); P[i]=q; G[o]=MultiPolygon(P)
    F['riv']=[r for r in F['riv'] if r[0] not in('格兰德河','希拉河','科罗拉多河')]+[('格兰德河',None,RIO),('希拉河',None,GILA)]
# The frontier of the treaty of Adrianople (1829) ran up the Choloki and along the Adjarian mountains, and but for the war of 1877 it stands: Batum and its country are Ottoman.
# The north and east sides of today's Adjara (Natural Earth 1:10m), from the sea to the frontier of Turkey
BATUM=(41.64,41.65)
def batum(G):
    from ne import a1,shared
    at=geo(*BATUM)
    if owner(G,at)=='OT': return
    T=a1('GEO'); c=shared(dict(T)['Ajaria'],unary_union([g for n,g in T if n!='Ajaria']))[0].coords; L=[geo(x,y) for x,y,*_ in c]; L=L if L[0][0]<L[-1][0] else L[::-1]
    L=smooth(despur(L),.13,tol=.045); (x0,y0),(x1,y1)=L[0],L[-1]
    cede(G,'巴统',at,'OT',[(x0-1,y0),*L,(x1-.2,y1+1.7),(x0-1,y1+1.7)])
# Surmalu, the country of Igdir between the Aras and Ararat, was Russian from the peace of Turkmenchay (1828). Turkey got it in 1920-21, after a war that was not fought here.
# Today's province of Igdir (Natural Earth 1:10m) is much the same ground: 3,664 square kilometres against the 3,582 of the district
SURMALU=(44.04,39.92)
def surmalu(G):
    from ne import a1
    at=geo(*SURMALU)
    if owner(G,at)=='RU': return
    ring=[geo(x,y) for x,y,*_ in max(polys(dict(a1('TUR'))['Iğdir']),key=lambda q:q.area).exterior.coords]; u=max(polys(Polygon(smooth(ring,.13,tol=.03)).buffer(0)),key=lambda q:q.area)
    ru=max(polys(G['RU']),key=lambda q:q.intersection(u.buffer(1)).area).intersection(u.buffer(1))
    # as at Olivenza: what the base map's straight strokes leave Ottoman between the province and Russia goes with it
    z=unary_union([u,ru]).buffer(.15).buffer(-.15).intersection(u.buffer(.3))
    cede(G,'苏尔马卢',at,'RU',max(polys(z),key=lambda q:q.area))
# Olivenza was taken from Portugal by the treaty of Badajoz (1801); at Vienna the powers bound themselves to help her get it back (article 105 of the final act), and here she has.
# The two municipalities of today, Olivenza and Taliga, which was part of it. OpenStreetMap contributors (ODbL), thinned out to .003 degrees
OLIVENZA=[(-7.011,38.486),(-7.028,38.527),(-7.066,38.573),(-7.121,38.576),(-7.123,38.584),(-7.132,38.587),(-7.148,38.584),(-7.166,38.597),(-7.19,38.593),
          (-7.188,38.6),(-7.192,38.604),(-7.207,38.607),(-7.212,38.604),(-7.213,38.608),(-7.219,38.605),(-7.218,38.611),(-7.227,38.61),(-7.229,38.604),
          (-7.232,38.607),(-7.245,38.602),(-7.248,38.61),(-7.26,38.606),(-7.259,38.612),(-7.244,38.624),(-7.247,38.628),(-7.266,38.627),(-7.272,38.638),
          (-7.267,38.7),(-7.258,38.714),(-7.259,38.725),(-7.213,38.745),(-7.19,38.77),(-7.15,38.786),(-7.151,38.779),(-7.145,38.779),(-7.137,38.77),
          (-7.128,38.77),(-7.095,38.748),(-7.072,38.748),(-7.053,38.733),(-7.035,38.702),(-7.022,38.69),(-7.022,38.683),(-7.028,38.678),(-7.023,38.67),
          (-7.031,38.667),(-7.027,38.649),(-7.019,38.645),(-7.025,38.631),(-7.02,38.63),(-7.019,38.619),(-7.01,38.617),(-7.01,38.612),(-7.003,38.607),
          (-6.995,38.612),(-6.996,38.608),(-6.987,38.605),(-6.989,38.598),(-6.979,38.598),(-6.957,38.587),(-6.968,38.58),(-6.953,38.559),(-6.965,38.505),
          (-6.973,38.488),(-6.967,38.466),(-6.97,38.461),(-6.982,38.462),(-6.987,38.454)]
OLIVENZA_TOWN=(-7.1,38.68)
def olivenza(G):
    at=geo(*OLIVENZA_TOWN)
    if owner(G,at)=='PT': return
    ring=[geo(*p) for p in OLIVENZA]; u=max(polys(Polygon(smooth(ring+ring[:1],.13,tol=.02)).buffer(0)),key=lambda q:q.area); pt=max(polys(G['PT']),key=lambda q:q.intersection(u.buffer(1)).area).intersection(u.buffer(1))
    # the base map's frontier is a few straight strokes: what it leaves Spanish between this ground and Portugal, along the Guadiana, goes with it
    z=unary_union([u,pt]).buffer(.12).buffer(-.12).intersection(u.buffer(.25))
    cede(G,'奥利文萨',at,'PT',max(polys(z),key=lambda q:q.area))
if __name__=='__main__':
    F=geomio.load(); islands(F['G']); [colony(F,p) for p in COLONY]; acre(F); spain(F); africa(F); exchange(F); suez(F); mexico(F); leukas(F['G']); corfu(F['G']); batum(F['G']); surmalu(F['G']); olivenza(F['G']); check(F['G']); geomio.save(F); print('written')
