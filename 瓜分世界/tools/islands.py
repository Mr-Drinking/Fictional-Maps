"""geometry, last stage: small islands of the West Indies, the Lesser Sundas and the oceans, British Honduras and the Miskito Kingdom, and the divisions of Spanish South America. Works on data/geometry.json itself and may be run again and again
(run.py islands); whoever holds an island before, it ends up with the owner named here."""
import math
from shapely.geometry import Point,Polygon,MultiPolygon,LineString,box
from shapely.ops import unary_union,nearest_points
import geomio,provinces
from geoall import geo
from geomio import polys
# islands of the base map: a point on each (map units), its owner
WEST={'圣托马斯与圣约翰':((445.7,220.0),'SC'),'圣克罗伊':((445.2,222.9),'SC'),'英属维尔京群岛':((447.0,220.0),'GB'),
      '阿鲁巴':((425.3,243.9),'NL'),'库拉索':((428.8,245.5),'NL'),'博奈尔':((431.5,245.5),'NL')}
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
    for n,(p,o) in WEST.items():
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
def check(G):
    """nothing left out, everything with its owner"""
    want=dict(WEST); want.update({n:(outline(c,at,k).representative_point().coords[0],o) for n,(c,at,k,o) in NEW.items()}); want.update({'圣马丁（法）':(MARTIN[0],'FR'),'圣马丁（荷）':(MARTIN[1],'NL')})
    want.update({'龙目':((1151.1,383.0),'NL'),'松巴哇':((1155.4,383.5),'NL'),'松巴':((1165.1,387.2),'NL'),'萨武':((1172.6,390.5),'NL'),'韦塔':((1189.8,379.5),'NL'),'坎格安':((1147.2,376.0),'NL'),
                 '弗洛勒斯':((1168.0,382.6),'PT'),'阿洛':((1183.7,381.5),'PT'),'西帝汶':((1180.0,388.6),'PT'),'东帝汶':((1187.5,383.8),'PT'),'洪都拉斯':((352.1,224.9),'GB'),'米斯基托王国':((371.0,239.5),'GB'),'葡属几内亚':((638.0,300.0),'PT'),'米斯基托以西':((367.5,237.5),'ES'),'马那瓜':((362.5,244.6),'ES'),'佩滕':((346.7,226.1),'ES'),'尤卡坦':((353.3,215.7),'ES'),'阿克里':((433.0,330.0),'ES'),'圣多明各':((423.0,217.5),'US'),'圣多曼格':((415.5,217.0),'FR')})
    want.update({k+str(i):(q.representative_point().coords[0],o) for k,o in OCEAN.items() for i,q in enumerate(polys(ocean(k)))})
    for n,(p,o) in want.items(): assert owner(G,p)==o,(n,owner(G,p),o)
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
# La Plata and Chile: Atacama was a district of Potosi, so Chile begins south of Paposo; from there the Andes, as on the base map (AND), with the Strait and Tierra del Fuego Chilean
SPAIN={'委内瑞拉|新格拉纳达':[(419.7,246.6),(417.9,246.5),(416.3,247.5),(414.4,250.2),(413.7,251.8),(413.1,252.4),(412.7,255.8),(411.7,257.1),(413.7,257.9),(414.4,259.8),(415.3,260.9),(414.8,264.1),(416.2,265.6),(417.5,266.3),(420.3,266.3),(422.3,265.7),(424.7,266.9),(427.1,270.1),(428.3,269.6),(430.7,269.9),(434.2,269.4),(434.6,270.1),(433.8,271.5),(433.8,272.3),(432.8,273.7),(433.3,278.2),(435.0,280.7),(432.7,283.0),(434.1,283.4),(435.4,284.9),(436.5,287.6),(436.92,289.79)],
       '新格拉纳达|秘鲁':[(383.61,308.4),(383.9,309.4),(383.1,310.8),(383.7,311.9),(385.6,311.4),(386.8,311.2),(387.3,312.3),(388.3,313.0),(388.4,314.4),(387.5,315.2),(388.1,316.7),(389.9,317.4),(390.9,317.3),(392.3,315.4),(392.2,314.0),(393.2,312.8),(395.1,312.0),
                       (395.7,310.4),(395.1,308.4),(395.6,306.2),(395.0,303.6),(395.4,301.2),(394.6,299.0),(394.9,297.2),(394.1,295.6),(394.6,294.0),(396.1,293.2),(397.4,291.9),(399.2,291.7),(400.8,290.9),(402.9,291.7),(404.6,291.6),(406.8,293.1),(409.0,293.4),(410.9,294.9),(413.4,295.1),(416.1,296.0),(418.2,297.5),(420.6,297.6),(422.6,299.1),(424.9,299.0),(427.03,299.72)],
       '秘鲁|拉普拉塔':[(428.0,323.59),(427.4,326.8),(427.9,329.6),(426.6,332.6),(426.9,335.4),(425.65,337.77),(426.4,337.9),(428.4,341.1),(429.9,344.1),(429.1,346.4),(428.3,348.7),(428.8,350.1),(427.9,352.1),(427.0,353.8),(427.8,355.1),(427.6,357.6),(428.6,359.2),(428.5,360.8),(426.3,362.3),(426.4,364.3),(428.4,366.9),(429.1,371.0),(430.0,371.1),(430.5,372.3),(430.0,373.8),(430.9,374.5),(429.8,376.1),(430.7,377.3),(430.6,378.2),(431.8,380.3),(430.2,381.9),(428.4,381.7),(427.0,380.9),(424.4,380.9)],
       '拉普拉塔|智利':[(423.27,397.78),(425.3,398.8),(427.0,399.2),(429.3,398.5)]}; AND=(430.54,398.7)
def spain(F):
    L=next(L for n,o,L in F['dep'] if n=='拉普拉塔|智利'); j=min(range(len(L)),key=lambda i:math.dist(L[i],AND)); assert math.dist(L[j],AND)<.1
    N={**SPAIN,'拉普拉塔|智利':SPAIN['拉普拉塔|智利']+[tuple(p) for p in L[j:]]}; land=max(polys(F['G']['ES']),key=lambda p:p.area)
    k=min(i for i,d in enumerate(F['dep']) if d[0] in N); F['dep']=[d for d in F['dep'] if d[0] not in N and d[0]!='秘鲁|智利']
    for n,c in N.items():
        l=LineString(c); assert l.is_simple and all(land.exterior.distance(Point(c[i]))<.1 for i in(0,-1)),n
        F['dep'][k:k]=[(n,'ES',[tuple(p) for p in q.coords]) for q in getattr(l.intersection(land.buffer(.05)),'geoms',[l]) if q.length>.6]          # a line stops at the shores of Titicaca
if __name__=='__main__':
    F=geomio.load(); islands(F['G']); [colony(F,p) for p in COLONY]; acre(F); spain(F); check(F['G']); geomio.save(F); print('written')
