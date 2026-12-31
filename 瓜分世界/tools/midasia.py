"""geometry, last stage: Persia, Khiva, Bukhara and Kalat (run.py midasia). Works on data/geometry.json itself and may be run again and again: every line named below is drawn anew.
Lines are in lon/lat. Rivers and mapped frontiers are thinned out from Natural Earth 1:10m (public domain); a hand-set stretch gets a little natural irregularity (wig)."""
from gt import *
import geomio
from geoall import geo
mp=lambda L:[tuple(map(float,geo(*p[:2]))) for p in L]
SIG=.14; TOL=.045
hand=lambda L,seed,amp=.11:wig(L,seed,amp=amp,step=.16,cap=.07)          # degrees
# ------------------------------------------------------------------ Persia
# the Ottoman share ends on the main ridge of the Zagros; T is the vertex of the older border from which it is drawn anew
T=(880.59,194.83); ZAGROS=[(47.05,36.72),(47.35,36.42),(47.68,36.12),(47.92,35.75),(48.02,35.3),(48.03,34.85),(48.08,34.5),(48.3,34.12),(48.65,33.75),(49.05,33.45),(49.45,33.13),(49.85,32.7),(50.18,32.25),(50.38,31.8),(50.4,31.35),(50.25,30.95),(50.1,30.55),(50.03,30.2),(50.0,29.85)]
# Russia and Britain. The convention of 1907 ran the line from Kasr-i Shirin through Isfahan, Yezd and Kakhk; in March 1915 Britain took the neutral zone and Russia asked for the districts of both towns "forming with them one inseparable whole".
# So the line passes south of the dependencies of Isfahan (Chahar Mahal, Dehaqan, Qumisheh, Abarquh) and of Yezd (Pusht-i Kuh, Mehriz, Bafq, Bahabad) and then straight to Kakhk
SECRET=[(49.9,31.98),(50.32,31.87),(50.6,31.8),(50.93,31.66),(51.3,31.62),(51.75,31.62),(52.1,31.59),(52.5,31.56),(52.82,31.44),(53.0,31.18),(53.25,30.93),(53.55,30.79),(53.85,30.8),(54.1,30.95),(54.5,31.01),(55.05,31.0),(55.35,31.1),(55.85,31.32),(56.2,31.55),(56.55,31.78),(56.75,32.1),(57.1,32.5),(57.55,32.97),(58.05,33.48),(58.4,33.88),(58.56,34.08)]
# Gilan, Mazandaran and Astarabad are Russian soil. Their land border: the crest of the Talish hills from the frontier of 1828 to the gorge of the Safid Rud below Lowshan, the crest between Dailaman and Alamut to Khashchal,
# then the watershed of the Elburz after Rabino (1908-09): Salambar, Takht-i Sulaiman, Kandavan, Kharsang, Imamzada Hashim, Safid Ab, Shalfin, Gaduk, the two Bashm passes, Gahvara Kuh, Shah Kuh, Abr, Khush Yailaq, the gorge of the Gurgan, the Atrek, the Palizan ridge
CASPIAN=[(48.61,38.4),(48.75,38.3),(48.52,38.07),(48.46,37.88),(48.55,37.68),(48.87,37.35),(48.88,37.2),(49.14,37.03),(49.25,36.81),(49.34,36.78),(49.47,36.62),(49.81,36.56),(50.09,36.66),(50.33,36.62),
 (50.535,36.54),(50.7,36.52),(50.73,36.45),(50.85,36.38),(50.96,36.34),(51.08,36.24),(51.15,36.18),(51.33,36.15),(51.43,36.16),(51.585,36.09),(51.7,36.0),(51.64,35.94),(51.69,35.9),(51.83,35.855),(51.97,35.83),(52.035,35.782),(52.16,35.78),(52.265,35.76),(52.3,35.835),(52.385,35.85),(52.44,35.93),(52.57,35.947),(52.72,35.95),(52.85,35.917),(52.93,35.836),
 (53.02,35.86),(53.14,35.74),(53.21,35.745),(53.3,35.81),(53.445,35.847),(53.56,35.93),(53.67,35.975),(53.81,36.046),(53.96,36.16),(53.985,36.24),(53.975,36.34),(54.03,36.43),(54.13,36.5),(54.29,36.48),(54.46,36.52),(54.57,36.5),(54.69,36.53),(54.76,36.576),(54.93,36.686),(55.04,36.73),(55.2,36.8),(55.342,36.821),(55.47,36.87),(55.565,36.93),(55.62,37.03),(55.7,37.19),(55.73,37.28),(55.91,37.335),(55.99,37.37),(56.005,37.45),(56.07,37.6),(56.21,37.86),(56.3,37.92),(56.29,38.08)]
# the frontier of 1828: the Aras from the corner of the Ottoman border, the steppe of Moghan and the Talish hills; in the north-east the frontier of 1881 along the Kopet Dag
CORNER=(874.25,184.75); ARAS=[(45.43,39.06),(45.52,38.98),(46.13,38.86),(46.37,38.92),(46.55,38.89),(46.87,39.17),(46.95,39.16),(47.02,39.19),(47.1,39.31),(47.29,39.38),(47.41,39.48),(47.54,39.52),(47.8,39.67),(47.97,39.7)]
TALYSH=[(47.97,39.7),(48.34,39.38),(48.15,39.32),(48.11,39.27),(48.14,39.18),(48.27,39.11),(48.3,39.02),(48.24,38.97),(48.06,38.95),(47.99,38.89),(48.01,38.82),(48.22,38.72),(48.23,38.66),(48.31,38.6),(48.42,38.62),(48.43,38.57),(48.61,38.4)]
KOPET=[(56.29,38.08),(56.32,38.09),(56.3,38.18),(56.44,38.26),(56.59,38.23),(56.73,38.27),(56.83,38.22),(57.04,38.19),(57.15,38.27),(57.21,38.27),(57.34,38.08),(57.33,37.99),(57.35,37.97),(57.5,37.92),(57.69,37.92),(57.8,37.87),(57.85,37.87),(58.16,37.79),(58.21,37.68),(58.36,37.63),(58.48,37.64),(58.53,37.7),(58.68,37.64),(58.78,37.66),(58.8,37.69),(59.05,37.62),(59.21,37.52),(59.31,37.53),(59.36,37.48),(59.37,37.32),(59.46,37.25),(59.46,37.21),(59.56,37.2),(59.6,37.12),(59.65,37.15),(60.02,37.03),(60.26,36.74),(60.31,36.65),(61.17,36.64),(61.19,36.55),(61.15,36.36),(61.22,36.12),(61.17,36.01),(61.13,35.97),(61.19,35.95),(61.25,35.88),(61.26,35.77),(61.23,35.7),(61.27,35.62),(61.3,35.4)]
V=(926.33,207.45); TEHRAN=(51.39,35.69); SHIRAZ=(52.53,29.59); BASRA=(47.6,30.7)
# ------------------------------------------------------------------ Khiva and Bukhara
# Khiva after the treaty of Gandemian (1873): the Amu from Kukertli down, its westernmost branch (Taldyk) to the Aral, Cape Urgu, the foot of the cliff of the Ust-Urt, round the Sary-Kamish basin and across the sands by the wells of Laily to the Amu,
# as the official Atlas of Asiatic Russia (1914) draws it. Above Meshekli the right bank is Bukharan (treaty of September 1873), below it Russian
KUKERTLI=(62.35,40.43); MESHEKLI=(61.72,41.21); SANDY=(62.28,40.07)
AMU=[KUKERTLI,(62.19,40.5),(62.13,40.58),(62.1,40.66),(62.04,40.72),(61.98,40.89),(61.98,41.0),(61.9,41.11),MESHEKLI,(61.57,41.28),(61.43,41.3),(61.39,41.24),(61.29,41.27),(61.19,41.39),(61.09,41.41),(60.98,41.48),(60.74,41.64),(60.65,41.76),(60.54,41.79),(60.44,41.98),(60.3,42.01),(60.25,42.13),(60.05,42.27),(59.91,42.33),(59.79,42.31),(59.64,42.37),(59.43,42.52),(59.3,42.6),
     (59.1,42.75),(58.98,43.0),(59.05,43.3),(58.99,43.55),(58.98,43.78),(58.98,44.4)]
ARAL=(925.68,161.9)          # the south-western corner of the lake on the base map, by Cape Urgu
USTURT=[(58.55,43.58),(58.35,43.42),(58.3,43.2),(58.62,43.08),(58.66,42.85),(58.5,42.64),(58.26,42.6),(58.5,42.3),(58.1,42.3),(57.75,42.18),(57.45,42.21),(57.15,42.0),(57.17,41.65),(57.08,41.4),(56.97,41.26)]
LAILY=[(56.97,41.26),(57.5,41.22),(58.1,41.05),(58.66,40.92),(59.6,40.85),(60.58,40.78),(61.33,40.55),(61.88,40.3),SANDY]
# Bukhara, from Meshekli clockwise: the Kyzyl-Kum, Nurata and its valley, west of Katta-Kurgan, Jam, the pass of Takhta-Karacha, the Hissar range south of the Zeravshan (Samarkand, Penjikent, Falghar and Mastchoh are Russian since 1868-70),
# the Alay and the end of the Trans-Alay; then the watershed that parts Rushan, Shughnan and Wakhan (Bukharan since 1896, though Russian officers ran them from 1905) from the eastern Pamir of the province of Fergana
KYZYLKUM=[MESHEKLI,(62.25,41.19),(62.75,41.145),(63.22,41.1),(63.5,41.2),(63.9,41.24),(64.27,41.32),(64.83,41.27),(65.1,41.18),(65.32,41.03),(65.46,40.89),(65.7,40.85),(65.9,40.7),(66.2,40.66),(66.5,40.61),(66.78,40.46),(66.72,40.23),(66.4,40.27),(66.16,40.3),(66.1,40.02),(66.08,39.78),(66.1,39.6),(65.97,39.47),(66.1,39.37),(66.41,39.43)]
HISSAR=[(66.41,39.43),(66.85,39.4),(66.94,39.285),(67.18,39.33),(67.35,39.29),(67.62,39.15),(67.69,39.02),(67.95,39.02),(68.2,38.91),(68.5,38.96),(68.66,39.05),(68.865,39.084),(69.18,39.08),(69.44,39.17),(69.66,39.25),(69.9,39.33),(70.12,39.32),(70.36,39.38),(70.69,39.52),(70.78,39.42),(70.92,39.4),(71.08,39.45),(71.24,39.54),(71.4,39.58),(71.566,39.574)]
PAMIR=[(71.566,39.574),(71.61,39.455),(71.775,39.43),(71.78,39.3),(71.91,39.22),(71.95,39.09),(72.05,39.0),(72.04,38.85),(72.19,38.77),(72.25,38.57),(72.27,38.35),(72.37,38.22),(72.46,38.09),(72.52,37.97),(72.38,37.82),(72.34,37.62),(72.47,37.51),(72.65,37.45),(72.65,37.27),(72.61,37.15),(72.67,37.02),(72.66,36.5)]
# the left bank is Bukharan too, a strip with Charjui, Burdalik and Kerki as far as Bosaga
SANDS=[SANDY,(62.36,39.9),(62.47,39.74),(62.7,39.58),(62.85,39.42),(63.05,39.22),(63.27,39.14),(63.51,38.99),(63.74,38.83),(63.91,38.62),(64.16,38.37),(64.58,38.08),(64.84,38.01),(65.12,37.78),(65.41,37.61),(65.68,37.5),(65.72,36.7)]
# ------------------------------------------------------------------ Kalat
# The khanate has all Baluchistan. Nadir Shah made Nasir Khan I beglerbeg of the whole of it (1739), and the Khans of Kalat held it as far as Kasarkand and Dizak until Persia came east in the 1840s; the British province with its leased districts, tribal areas and states is all in, and so is Gwadar, which the Khans never gave up.
# MALIK is the corner of Persia, Afghanistan and Baluchistan at the Kuh-i Malik Siah as the map has it.
MALIK=(935.735,226.676)
# Persian Baluchistan as it was governed from Bampur (1890-1930): south of Sistan and of the fort of Nasratabad-Sipi, which was Kerman's; the western foot of the Sarhad and of Bazman; the pass of Saif-ud-Din between Rigan and Bampur;
# the Jaz Murian east of Zeh Kalut; between Ramishk (Bashakird) and Kutich; the river Sadaich, limit of the district of Jask, to the sea. Goldsmid 1876, Sykes 1902, Lorimer 1908; from the pass to Kutich today's line of the province of Kerman
BALUCH_WEST=[(60.55,29.84),(60.28,29.82),(60.04,29.8),(59.93,29.7),(59.9,29.5),(59.95,29.28),(59.98,29.05),(60.07,28.8),(60.1,28.58),(59.86,28.45),(59.63,28.39),(59.38,28.28),(59.17,28.17),(58.92,28.08),(58.89,27.63),(58.77,27.23),(58.82,26.88),(59.03,26.71),(58.89,26.58),(58.94,26.5),(58.88,26.32),(59.04,26.13),(59.085,26.006),(58.91,25.944),(58.81,25.86),(58.709,25.702),(58.697,25.57),(58.69,25.3)]
# towards Sind, the Punjab and the North-West Frontier, unchanged since 1903: the Hab, the Kirthar range, the plain of Kachhi north-west of Jacobabad, the foot of the Bugti hills, the Sulaiman range, the Gomal; then up to the Durand line
BALUCH_EAST=[(66.66,24.7),(66.704,24.896),(66.991,25.067),(67.138,25.276),(67.221,25.501),(67.374,25.673),(67.435,25.831),(67.437,26.111),(67.291,26.355),(67.162,26.605),(67.15,26.929),(67.135,27.253),(67.193,27.532),(67.301,27.696),(67.402,27.864),(67.671,27.923),(67.925,28.023),(68.185,28.241),(68.382,28.35),(68.473,28.455),(68.775,28.465),(69.08,28.477),(69.385,28.487),(69.332,28.577),(69.471,28.693),(69.531,28.825),(69.52,28.938),
     (69.707,29.13),(69.743,29.307),(69.662,29.401),(69.57,29.436),(69.6,29.647),(69.839,29.812),(69.94,30.014),(70.029,30.252),(69.93,30.289),(70.073,30.697),(70.238,30.822),(70.232,31.1),(70.258,31.392),(70.22,31.486),(70.025,31.33),(70.004,31.454),(69.915,31.515),(69.932,31.705),(69.944,31.895),(69.844,31.871),(69.822,32.058),(69.662,32.031),(69.536,31.941),(69.3,31.939)]
# ------------------------------------------------------------------ drawing
def blunt(p,w=2e-6):
    """polygon p without needles of no width (out and straight back). A cut along a line that the border follows already can leave one; rounded to the six decimals of geometry.json it would cross itself"""
    def ring(r):
        V=[q[:2] for q in r.coords[:-1]]; i=still=0
        while still<len(V)>3:
            a,b,c=V[i-1],V[i],V[(i+1)%len(V)]; u=(a[0]-b[0],a[1]-b[1]); v=(c[0]-b[0],c[1]-b[1]); m=max(math.hypot(*u),math.hypot(*v))
            if m<w or u[0]*v[0]+u[1]*v[1]>0 and abs(u[0]*v[1]-u[1]*v[0])<w*m: V.pop(i); i=(i-1)%len(V); still=0
            else: i=(i+1)%len(V); still+=1
        return V
    return Polygon(ring(p.exterior),[ring(h) for h in p.interiors])
def hand_over(G,a,b,z,home):
    """what country a holds inside z goes to b, whose mainland holds the point home. All other vertices stay as they are"""
    P=polys(G[a]); left=[]; take=[]; isles=[]
    for p in P:
        c=[q for q in polys(p.intersection(z)) if q.area>.02] if p.intersects(z) else []
        if not c: left.append(p); continue
        r=sorted(polys(p.difference(z)),key=lambda q:-q.area); left+=map(blunt,r[:1]); crumbs=r[1:]; assert sum(q.area for q in crumbs)<.6,[round(q.area,2) for q in crumbs]
        if r: take+=c+crumbs
        else: isles.append(p)
    if not take+isles: return 0
    Q=polys(G[b]); j=next(j for j,q in enumerate(Q) if q.contains(Point(geo(*home)))); rest=unary_union([g for k,g in G.items() if k not in(a,b)]+left)
    add=unary_union([q.buffer(.004) for q in take]).difference(rest); new=max(polys(unary_union([Q[j],add])),key=lambda q:q.area)
    # hairline cracks along the old border are filled, nothing else is touched
    seam=add.boundary.buffer(.05); fill=new.intersection(add.buffer(.3)).buffer(.03,join_style='mitre').buffer(-.03,join_style='mitre').intersection(seam).difference(rest); new=max(polys(unary_union([new,fill])),key=lambda q:q.area)
    Q[j]=blunt(Polygon(new.exterior,[h for h in new.interiors if Polygon(h).area>.05 or Polygon(h).distance(add)>.05])); G[a]=MultiPolygon(left); G[b]=MultiPolygon(Q+isles); return sum(q.area for q in take+isles)
def line(L,t=TOL): return smooth(L,SIG,tol=t)
def onto(p,g):
    q=nearest_points(g,Point(p))[0]; return (q.x,q.y)
def clip(L,g): return [l for l in inside(L,g,minl=.3,tol=.02)]
KEEP=('波斯|俄','希瓦|俄','希瓦|布哈拉','布哈拉|俄'); KEEPR=('阿拉斯河','阿姆河')
def midasia(F):
    G=F['G']
    # the three shares of Persia. First the ridge, then the Anglo-Russian line; from V on that is the border of the base map, which runs by Kakhk to the Afghan frontier
    Z=[T]+line(mp(hand(ZAGROS,69))); L=line(mp(hand(SECRET,71)))[:-1]+[V]
    west=Polygon(Z+[(889.5,224.6),(886,218),(881,208),(877,200),(877,T[1])]); east=Polygon(Z+[(930,Z[-1][1]),(930,T[1])])
    north=Polygon(L+[(V[0],190),(L[0][0]-9,190),(L[0][0]-9,L[0][1])]); south=Polygon(L+[(V[0],236),(L[0][0]-9,236),(L[0][0]-9,L[0][1])])
    assert all(q.is_valid for q in(west,east,north,south)),'界线自交'
    print([(a,b,round(hand_over(G,a,b,z,h),1)) for a,b,z,h in(('GB','OT',west,BASRA),('RU','OT',west,BASRA),('GB','RU',north.intersection(east),TEHRAN),('RU','GB',south.intersection(east),SHIRAZ),('OT','RU',east.intersection(north),TEHRAN),('OT','GB',east.intersection(south),SHIRAZ))])
    # dependencies of Russia
    ru=G['RU']; at=min(i for i,d in enumerate(F['dep']) if d[0] in KEEP); dep=[]; riv=[]
    def d(n,L): dep.extend((n,'RU',l) for l in clip(L,ru))
    def r(n,L): riv.extend((n,'RU',l) for l in clip(L,ru))
    r('阿拉斯河',line([CORNER]+mp(ARAS))); d('波斯|俄',line(mp(TALYSH+CASPIAN[1:]))+line(mp(KOPET))[1:])
    amu=line(mp(AMU)); r('阿姆河',amu); river=ls(amu)
    d('希瓦|俄',[ARAL]+line(mp(USTURT))+line(mp(hand(LAILY,75)))[1:]); d('希瓦|布哈拉',mp([SANDY,(62.29,40.22)])+[amu[0]])
    kk=line(mp(KYZYLKUM)); d('布哈拉|俄',[onto(kk[0],river)]+kk[1:]+line(mp(HISSAR))[1:]+line(mp(PAMIR))[1:]); d('布哈拉|俄',line(mp(SANDS)))
    F['dep']=[e for e in F['dep'] if e[0] not in KEEP]; F['dep'][at:at]=dep; F['riv']=[e for e in F['riv'] if e[0] not in KEEPR]+riv
KALAT=('卡拉特|波斯','卡拉特|印度','阿富汗|卡拉特','阿富汗|印度','印度|波斯')
def kalat(F):
    """dependency lines only: the ground is British on every side"""
    gb=F['G']['GB']; at=min(i for i,e in enumerate(F['dep']) if e[0] in KALAT); dep=[]
    durand=max(lines(linemerge([ls(l) for n,o,l in F['dep'] if n in('阿富汗|印度','阿富汗|卡拉特')])),key=lambda l:l.length); D=list(durand.coords); D=D if D[0][0]>D[-1][0] else D[::-1]; assert math.dist(D[-1],MALIK)<.01,D[-1]
    east=line(mp(BALUCH_EAST)); k=min(range(len(D)),key=lambda i:math.dist(D[i],east[-1])); east[-1]=D[k]
    dep+=[('阿富汗|印度','GB',D[:k+1]),('阿富汗|卡拉特','GB',D[k:])]+[('卡拉特|印度','GB',l) for l in clip(east,gb)]+[('卡拉特|波斯','GB',l) for l in clip([D[-1]]+line(mp(BALUCH_WEST)),gb)]
    F['dep']=[e for e in F['dep'] if e[0] not in KALAT]; F['dep'][at:at]=dep
# towns that must lie where history puts them: run.py check
TOWNS={'俄属波斯':'德黑兰 51.39 35.69;大不里士 46.29 38.08;阿尔达比勒 48.29 38.25;加兹温 50 36.27;哈马丹 48.52 34.8;苏丹阿巴德 49.69 34.09;库姆 50.88 34.64;卡尚 51.44 33.98;伊斯法罕 51.67 32.65;库姆谢 51.87 32.01;亚兹德 54.37 31.9;塞姆南 53.39 35.57;达姆甘 54.35 36.17;沙赫鲁德 54.97 36.42;马什哈德 59.6 36.3;博季努尔德 57.33 37.47;塔巴斯 56.93 33.6;托尔巴特贾姆 60.62 35.24',
       '俄国本土':'拉什特 49.59 37.28;恩泽利 49.47 37.47;拉希詹 50 37.2;通卡邦 50.87 36.82;阿莫勒 52.35 36.47;巴尔福鲁什 52.68 36.55;萨里 53.06 36.57;阿斯特拉巴德 54.44 36.84;贡巴德 55.17 37.25;连科兰 48.85 38.75;巴库 49.87 40.4;阿什哈巴德 58.38 37.95;撒马尔罕 66.96 39.65;卡塔库尔干 66.26 39.9;彭吉肯特 67.61 39.5;苦盏 69.62 40.28;乌拉秋别 69 39.91;吉扎克 67.84 40.12;穆尔加布 73.97 38.17;彼得罗亚历山德罗夫斯克 61.1 41.55;梅尔夫 61.83 37.6',
       '希瓦汗国':'希瓦 60.36 41.38;塔沙乌兹 59.97 41.83;库尼亚乌尔根奇 59.15 42.33;昆格勒 58.8 43.05;哈扎拉斯普 61.05 41.3',
       '布哈拉埃米尔国':'布哈拉 64.42 39.77;卡尔希 65.8 38.86;沙赫里萨布兹 66.83 39.06;克尔米涅 65.36 40.1;努拉塔 65.69 40.56;查尔朱 63.57 39.08;克尔基 65.22 37.83;希萨尔 68.55 38.52;库利亚布 69.78 37.91;加尔姆 70.37 39.03;卡拉伊胡姆 70.78 38.45;巴尔堂 72.0 38.06'}
OTHERS={'GB':'设拉子 52.53 29.59;布什尔 50.84 28.97;阿巴代 52.65 31.16;克尔曼 57.08 30.28;比尔詹德 59.22 32.87','OT':'乌尔米耶 45.07 37.55;萨南达季 46.99 35.31;克尔曼沙赫 47.06 34.31;霍拉马巴德 48.36 33.49;阿瓦士 48.67 31.32;穆罕默拉 48.17 30.44'}
BRITISH={'卡拉特汗国':'卡拉特 66.59 29.03;奎达 67.0 30.18;锡比 67.88 29.54;洛拉莱 68.6 30.37;佐布 69.45 31.34;哈兰 65.42 28.58;贝拉 66.31 26.23;图尔伯德 63.04 26.0;本杰古尔 64.09 26.97;瓜达尔 62.35 25.25;班普尔 60.46 27.2;哈什 61.22 28.22;拉迪兹 61.32 28.93;巴兹曼 60.18 27.86;法努季 59.64 26.58;卡斯尔甘德 60.75 26.25;杜兹达布 60.86 29.4;恰赫巴哈尔 60.65 25.45;尼赫沙赫尔 60.21 26.23;萨拉万 62.33 27.37',
         '英属波斯':'设拉子 52.53 29.59;布什尔 50.95 29.05;克尔曼 57.08 30.28;巴姆 58.36 29.11;里甘 59.02 28.65;比尔詹德 59.22 32.87;扎博勒 61.45 31.0;米纳卜 57.08 27.15;贾斯克 57.8 25.75','阿富汗王国':'喀布尔 69.17 34.53;坎大哈 65.7 31.61;赫拉特 62.2 34.35;拉什卡尔加 64.36 31.58',
         '英属印度':'德里 77.2 28.6;卡拉奇 67.1 24.95;雅各布阿巴德 68.44 28.28;木尔坦 71.47 30.2;德拉加济汗 70.64 30.05;德拉伊斯梅尔汗 70.9 31.83;拉尔卡纳 68.2 27.56'}
def _t(s): return [(n,Point(geo(float(lo),float(la)))) for n,lo,la in(e.split() for e in s.split(';'))]
def check(F):
    """every town on its own side of the lines"""
    G=F['G']; W=box(866,150,1002,222); ru=G['RU'].intersection(W); L=[ls(l) for n,o,l in F['dep']+F['riv'] if o=='RU']
    faces=[f for f in polygonize(shapely.union_all([ru.boundary]+L,grid_size=.001)) if ru.contains(f.representative_point())]; seat={k:next(f for f in faces if f.contains(_t(v)[0][1])) for k,v in TOWNS.items() if k!='俄国本土'}
    bad=[(n,k) for k,v in TOWNS.items() for n,p in _t(v) if not(seat[k].contains(p) if k in seat else ru.contains(p) and not any(f.contains(p) for f in seat.values()))]
    bad+=[(n,o) for o,v in OTHERS.items() for n,p in _t(v) if G[o].distance(p)>.05]
    # the British side: Kalat against Persia, Afghanistan and India
    gb=G['GB'].intersection(box(885,190,1002,262)); L=[ls(l) for n,o,l in F['dep'] if o=='GB']; faces=[f for f in polygonize(shapely.union_all([gb.boundary]+L,grid_size=.001)) if gb.contains(f.representative_point())]
    mine={k:next((f for f in faces if f.contains(_t(v)[0][1])),None) for k,v in BRITISH.items()}; bad+=[(n,k) for k,v in BRITISH.items() for n,p in _t(v) if mine[k] is None or not mine[k].contains(p)]; assert len({id(f) for f in mine.values()})==len(mine),'两国之间没有界线'
    assert not bad,('城镇落在界线的另一侧',bad); return {k:round(f.area,1) for k,f in [*seat.items(),('卡拉特汗国',mine['卡拉特汗国'])]}
if __name__=='__main__':
    F=geomio.load(); midasia(F); kalat(F); print(check(F)); geomio.save(F); print('written')
