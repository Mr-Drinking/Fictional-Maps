"""China after the author's draft of 30 Dec 2026, year 1938: territories in lon/lat, shared borders as single arcs.
No present-day administrative line is used: provinces of 1911 (CHGIS), Great Wall, ranges, rivers and the Russo-Japanese lines of 1907/1912."""
from paths import repo
import math,itertools,collections,pickle,random
from ne import a1,rivers
from chgis import provinces
from lib import polys,lines
import shapely
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union,polygonize,linemerge
from shapely.strtree import STRtree
P=provinces()          # CHGIS V5, provinces as they stood in 1911
def wig(L,seed,amp=.27,step=.09,cap=.15):
    """small natural irregularity for hand-set lines, lon/lat"""
    r=random.Random(seed); P_=[tuple(v) for v in L]
    while True:
        Q=[P_[0]]; ch=False
        for a,b in zip(P_[:-1],P_[1:]):
            d=math.dist(a,b)
            if d>step*1.5:
                ch=True; o=max(-cap,min(cap,r.gauss(0,amp*d*.55))); n=(-(b[1]-a[1])/d,(b[0]-a[0])/d); t=.5+r.uniform(-.12,.12); Q.append((a[0]+(b[0]-a[0])*t+n[0]*o,a[1]+(b[1]-a[1])*t+n[1]*o))
            Q.append(b)
        P_=Q
        if not ch: return P_
def rv(name,a,b,bb=None):
    """stretch of a river between two points, oriented a->b"""
    L=[l for l in rivers(name,bb)]; best=None
    for l in L:
        d=l.distance(Point(a))+l.distance(Point(b))
        if best is None or d<best[0]: best=(d,l)
    l=best[1]; s,t=l.project(Point(a)),l.project(Point(b)); from_=shapely.ops.substring(l,min(s,t),max(s,t)); c=[p[:2] for p in from_.coords]; c=c if s<=t else c[::-1]
    print('river',name,'off',round(best[0],2),'from',[round(v,2) for v in c[0]],'to',[round(v,2) for v in c[-1]],len(c)); return c
# ------------------------------------------------------------------ hand-set lines
# Tibet | Russian Turkestan, Kansu corridor: Kunlun, Altyn Tagh, Nan Shan crests
TBN=wig([(90.95,36.18),(90.98,36.55),(90.85,37.0),(91.1,37.45),(90.95,37.95),(90.6,38.35),(90.75,38.68),(91.35,38.88),(92.4,39.02),(93.4,39.08),(94.4,39.12),(95.1,38.92),(95.9,38.74),(96.7,38.82),(97.4,39.08),(98.2,39.02),(98.9,38.86),(99.5,38.52),(100.2,38.26),(100.8,38.12),(101.35,37.86)],3)
# Russian Mongolia | Shensi-Kansu: Wushaoling, the Sungshan wall, the inner wall of Kuyuan, then the Great Wall by Yulin
SGN=wig([(101.35,37.86),(101.9,37.62),(102.4,37.36),(102.95,37.40),(103.6,37.48),(104.25,37.40),(104.75,37.20),(105.35,37.10),(105.95,37.14),(106.45,37.26),(107.0,37.42),(107.45,37.72),(107.95,37.58),(108.5,37.52),(109.0,37.86),(109.5,38.22),(110.0,38.46),(110.45,38.86),(110.8,39.14),(111.12,39.36)],5)
# Russian Mongolia | Shansi and North China: outer Great Wall, Laoniuwan - Shahukow - Tehshengpu - Kalgan - Tushihkow - Szehaiyeh
WALLW=wig([(111.12,39.36),(111.30,39.50),(111.44,39.65),(111.72,39.62),(111.88,39.68),(111.98,39.86),(112.14,40.06),(112.32,40.24),(112.62,40.21),(112.92,40.32),(113.22,40.39),(113.66,40.48),(113.9,40.60),(114.08,40.70)],6)
WALL=WALLW+wig([(114.08,40.70),(114.5,40.90),(114.86,40.88),(115.15,41.06),(115.5,41.24),(115.76,41.33),(115.98,41.14),(116.10,40.88),(116.30,40.66),(116.45,40.56)],7)[1:]
# Manchukuo | North China: the wall from the Peking meridian by Kupeikow to Shanhaikwan
W2=wig([(116.45,40.56),(116.62,40.60),(116.86,40.74),(117.14,40.70),(117.32,40.48),(117.58,40.24),(117.95,40.26),(118.32,40.41),(118.72,40.18),(119.12,40.22),(119.45,40.26),(119.72,40.12),(119.82,39.98),(120.0,39.80)],9)
# Manchukuo west: the meridian of Peking, 116 27 E (secret convention of 1912)
IO=P['内蒙古'].boundary.intersection(P['乌里雅苏台'].buffer(.02)); IO=max(lines(linemerge([l for l in lines(IO)])) if IO.geom_type!='LineString' else [IO],key=lambda l:l.length); IO=list(IO.coords); IO=IO if IO[0][0]<IO[-1][0] else IO[::-1]
iw=min(range(len(IO)),key=lambda k:abs(IO[k][0]-116.45)+(9 if IO[k][1]<45 else 0)); io=IO[iw:]; print('outer Mongolia frontier',len(IO),IO[0],IO[-1],'meets the meridian at',io[0])
# up to the source of the Shara Muren, thence the crest of the Great Khingan to the frontier of Outer Mongolia
MCW=[(116.45,40.56),(116.45,41.4),(116.45,42.3)]+wig([(116.45,42.3),(116.72,42.72),(117.02,43.12),(117.42,43.52),(117.86,43.94),(118.32,44.34),(118.78,44.80),(119.26,45.24),(119.60,45.72),(119.84,46.30),(119.92,46.80)],12)[1:]
# 1907/1912 line: Taoerh - Nonni - Sungari - Lake Birten - Hunchun
tao=rv('Tao’er',(122.02,46.08),(124.05,45.72)); nen=rv('Di’er Songhua',(124.35,45.66),(124.68,45.43),(123.4,45.38,124.75,47)); sun=rv('Di’er Songhua',(124.70,45.40),(126.25,44.62),(124.6,42.5,127.5,45.42))
TREATY=MCW[-1:]+wig([MCW[-1],(120.35,46.62),(120.9,46.47),(121.5,46.30),tao[0]],13)[1:-1]+list(LineString(tao).simplify(.02).coords)+[(124.2,45.68)]+nen+sun+wig([sun[-1],(127.6,44.38),(128.95,44.04)],15,amp=.05)[1:]+wig([(128.95,44.04),(129.65,43.5),(130.36,42.88)],16,amp=.05)[1:]+[(130.5,42.66),(130.66,42.42),(130.72,42.28),(130.85,42.05)]
RUDP=Polygon([(60,36.0)]+TBN+SGN[1:-1]+WALL+MCW[1:]+TREATY[1:]+[(140,42),(140,56),(60,56)]); print('RUDP valid',RUDP.is_valid); RUDP=RUDP if RUDP.is_valid else shapely.make_valid(RUDP)
# Tibet | Shensi-Kansu: Sun-and-Moon Mountain, Laji Shan, Taitzu Shan, Min Shan
D=wig([(101.35,37.86),(101.2,37.5),(101.12,37.0),(101.06,36.46),(101.3,36.2),(101.75,36.06),(102.15,35.72),(102.6,35.42),(103.0,35.22),(103.12,34.86),(103.3,34.5),(103.42,34.14),(103.46,33.84)],17)
# Tibet | Szechwan: Min Shan, Chiunglai Shan, the Tatu at Lutingkiao, the Yalung
E=wig([(103.46,33.84),(103.32,33.4),(103.2,32.9),(102.96,32.45),(102.7,31.95),(102.76,31.45),(102.9,30.95),(102.66,30.6),(102.44,30.25),(102.24,29.92),(102.2,29.55),(102.1,29.2),(101.82,28.82),(101.62,28.4),(101.5,28.0),(101.15,27.8),(100.72,27.78)],19)
# ... but the Kinchwan lands (Szechwan garrison districts since 1776) and the four chiefdoms of Barkam lie on the Szechwan side: here the line runs west of them, east of Tanpa
def nearest(L,p): return min(range(len(L)),key=lambda k:math.dist(L[k],p))
E=E[:nearest(E,(102.96,32.45))+1]+wig([(102.96,32.45),(102.5,32.28),(102.02,32.22),(101.68,32.0),(101.58,31.7),(101.7,31.4),(101.93,31.18),(102.1,30.98),(102.18,30.72),(102.36,30.48),(102.44,30.25)],31)[1:-1]+E[nearest(E,(102.44,30.25)):]
# Tibet | Upper Burma and western Yunnan
FL=wig([(100.72,27.78),(100.42,28.06),(100.1,28.4),(99.65,28.5),(99.3,28.46),(98.95,28.62),(98.62,28.4),(98.3,28.16),(97.95,28.34),(97.62,28.46),(97.33,28.22)],21)
TBP=Polygon([(60,38.5)]+[(88,37.5)]+TBN+D[1:]+E[1:]+FL[1:]+[(96.5,27.5),(60,20)]); TBP=TBP if TBP.is_valid else shapely.make_valid(TBP)
# Yunnan: Red River and Tali on the British side
JS=rv('Jinsha',(100.6,26.3),(103.0,27.4))
RED=[(101.62,26.62),(101.42,26.22),(101.14,25.96),(100.96,25.62),(100.90,25.28)]        # Yupao river, then the Red River
hong=rv('Hong',(100.9,25.05),(104.02,22.46)); REDL=wig(RED,23)+hong+[(104.3,22.1)]
DWP=Polygon([(96,30)]+[(100.72,30)]+[(100.72,27.78),(101.9,27.3)]+REDL+[(104.3,20),(96,20)]); DWP=DWP if DWP.is_valid else shapely.make_valid(DWP)
# the Niulan river parts Chaotung (Szechwan side) from the rest of Yunnan
NIU=wig([(102.70,26.72),(102.90,26.66),(103.16,26.74),(103.40,26.80),(103.58,26.92),(103.76,26.92),(104.0,26.90)],27,amp=.1)
ZTP=Polygon(NIU+[(105.6,26.9),(105.6,29.2),(102.5,29.2),(102.5,26.72)])
SHL=wig([(120.86,30.98),(121.05,30.95),(121.22,30.98),(121.40,31.02),(121.47,31.12),(121.50,31.23),(121.53,31.30),(121.51,31.39),(121.9,31.50),(122.6,31.5)],25,amp=.08)
SHN=Polygon(SHL+[(122.6,33),(120.85,33)])
MCHB=Polygon(W2+[(121,40),(123,46),(116.45,46)]); MCHB=MCHB if MCHB.is_valid else shapely.make_valid(MCHB)
CUT=dict(RUD=TBN+SGN[1:-1]+WALL+MCW[1:]+TREATY[1:],E=E,F=FL,RED=REDL,SH=SHL,W2=W2,NIU=NIU)
def rule(p,q):
    n=lambda g:g.contains(q)
    if n(RUDP): return 'RUD'
    if p in('西藏','青海'): return 'TB'
    if p in('甘肃','陕西'): return 'SG'
    if p=='新疆': return 'TB' if n(TBP) else 'RUD'
    if p=='四川': return 'TB' if n(TBP) else 'CH'
    if p=='云南': return 'TB' if n(TBP) else 'CH' if n(ZTP) else 'DW' if n(DWP) else 'YN'
    if p in('奉天','吉林','黑龙江','内蒙古','乌里雅苏台'): return 'MC' if q.x>116.4 else 'SG' if q.x<111.2 else 'JX'
    if p=='直隶': return 'MC' if n(MCHB) else 'HB'
    if p=='江苏': return 'ZG' if (q.x>120.9 and q.y<31.45 and not n(SHN)) else 'CJ'
    return {'山西':'JX','河南':'HB','山东':'SD','安徽':'CJ','湖北':'CJ','浙江':'ZG','江西':'ZG','福建':'FJ','湖南':'XI','贵州':'GN','广西':'GX','广东':'GE'}.get(p)
OWNER=dict(RUD='RU',SG='RU',MC='JP',HB='JP',JX='JP',ZG='JP',FJ='JP',SD='DE',CJ='GB',XI='GB',CH='GB',GN='GB',GX='GB',GE='GB',DW='GB',TB='GB',YN='FR')
def partition():
    main={k:max(polys(g),key=lambda p:p.area) for k,g in P.items() if not k.startswith('台湾')}
    E_=unary_union([l for g in main.values() for l in lines(g)]+[LineString(v) for v in CUT.values()]+[])
    F=[f for f in polygonize(E_)]; T=STRtree(list(main.values())); K_=list(main); lab=[]; keep=[]
    for f in F:
        r=f.representative_point(); h=[K_[i] for i in T.query(r) if main[K_[i]].contains(r)]
        if h: keep.append(f); lab.append(rule(h[0],r))
        elif f.area<.35: keep.append(f); lab.append(None)          # crack between two provinces of the source
    F=keep; print('faces',len(F),collections.Counter(map(str,lab)))
    # hairline faces follow the longest neighbour
    T=STRtree(F)
    for rnd in range(4):
        ch=0
        for i in sorted(range(len(F)),key=lambda i:F[i].area):
            f=F[i]
            if f.area>.35: break
            same=[] if lab[i] is None else [j for j in T.query(f) if j!=i and lab[j]==lab[i] and f.boundary.intersection(F[j].boundary).length>1e-6]
            blob=f.area; seen={i}; st=list(same)
            while st and blob<=.35:
                j=st.pop()
                if j in seen: continue
                seen.add(j); blob+=F[j].area; st+=[k for k in T.query(F[j]) if k not in seen and lab[k]==lab[i] and F[k].boundary.intersection(F[j].boundary).length>1e-6]
            if blob>.35: continue
            sh=collections.Counter()
            for j in T.query(f):
                if j!=i and lab[j]!=lab[i] and lab[j]: sh[lab[j]]+=f.boundary.intersection(F[j].boundary).length
            if sh and sh.most_common(1)[0][1]>0: lab[i]=sh.most_common(1)[0][0]; ch+=1
        if not ch: break
    F=[f for f,l in zip(F,lab) if l]; lab=[l for l in lab if l]
    terr={k:unary_union([f for f,l in zip(F,lab) if l==k]) for k in set(lab)}
    # arcs
    by=collections.defaultdict(list); T=STRtree(F)
    for i,f in enumerate(F):
        for j in T.query(f):
            if j>i and lab[j]!=lab[i]:
                x=f.boundary.intersection(F[j].boundary); by[tuple(sorted((lab[i],lab[j])))]+= [l for l in lines(x) if l.length>1e-7]
    arcs={k:sorted(lines(linemerge(v)) if len(v)>1 else v,key=lambda l:-l.length) for k,v in by.items()}
    return terr,arcs
if __name__=='__main__':
    terr,arcs=partition()
    for k,g in terr.items(): print(k,round(g.area,2),len(polys(g)),[round(p.area,3) for p in polys(g)][:6])
    for k,v in sorted(arcs.items()): print(k,[(round(l.length,2),[round(c,2) for c in l.coords[0]],[round(c,2) for c in l.coords[-1]]) for l in v][:5])
    pickle.dump((terr,arcs),open(repo('work/china.pkl'),'wb'))
