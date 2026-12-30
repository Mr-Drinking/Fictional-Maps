"""changes of 30 Dec 2026: China after the author's draft (1911 provinces, walls, rivers, treaty lines), Finland back to the Kymi, Balkan vassals, islands, Portuguese and French India"""
from paths import repo
from gt import *
from cnproj import pj
from geoall import geo
import china as c5
import geomio
F=pickle.load(open(repo('work/geom4.pkl'),'rb')); G=F['G']
terr,arcs=pickle.load(open(repo('work/china.pkl'),'rb')); OW=c5.OWNER
pjl=lambda L:[pj(*p[:2]) for p in L]
TOL=.045; SIG=.17
def arc(a,b):
    """all pieces of the common border, chained end to end"""
    v=[list(l.coords) for l in arcs[tuple(sorted((a,b)))]]; L=v.pop(0)
    while v:
        best=None
        for i,q in enumerate(v):
            for r in(0,1):
                q_=q[::-1] if r else q
                for d,m in((math.dist(L[-1][:2],q_[0][:2]),'t'),(math.dist(L[0][:2],q_[-1][:2]),'h')):
                    if best is None or d<best[0]: best=(d,m,i,q_)
        d,m,i,q=best; v.pop(i)
        if d>.12: print('gap',a,b,round(d,2)); continue
        L=L+q if m=='t' else q+L
    return smooth(despur(pjl(L)),SIG,tol=TOL)
def along(g,p,q,via):
    """stretch of the ring g between p and q that passes near via (lon/lat)"""
    r=max(polys(g),key=lambda x:x.area).exterior; c=list(r.coords)[:-1]; n=len(c); i,j=[min(range(n),key=lambda k:math.dist(c[k][:2],w)) for w in(p,q)]
    A=[c[(i+k)%n][:2] for k in range((j-i)%n+1)]; B=[c[(i-k)%n][:2] for k in range((i-j)%n+1)]
    return min((A,B),key=lambda L:ls(L).distance(Point(via)))
# ------------------------------------------------------------------ 1. China
OLD={k:v for k,v in G.items()}
nw=min(((x,y) for p in polys(G['GB']) for x,y in p.exterior.coords if 1050<x<1055 and 196<y<200),key=lambda v:math.dist(v,pj(90.95,36.18))); print('west joint',nw,'K',pj(90.95,36.18))
own=[]; dep=[]; riv=[]
PAIR={}
for a,b in arcs:
    if not arcs[(a,b)]: continue
    PAIR[(a,b)]=arc(a,b)
def P2(a,b,start=None):
    L=PAIR[tuple(sorted((a,b)))]
    if start and math.dist(L[-1],start)<math.dist(L[0],start): L=L[::-1]
    return list(L)
# Tibet | Russia: only east of the old joint
tr=P2('RUD','TB',pj(79.04,34.34)); i=min(range(len(tr)),key=lambda k:math.dist(tr[k],nw)); tr=[nw]+tr[i+1:]; own.append(('RU|GB',tr))
# Red River to the frontier of Tonkin, then the frontier of 1895 to Laos
ry=P2('DW','YN',pj(101.62,26.59)); end=arcs[('DW','YN')][0].coords; end=min((end[0],end[-1]),key=lambda p:p[1])[:2]
tk=along(c5.P['云南'],end,(102.14,22.42),(102.9,22.6)); tk=smooth(despur(pjl(tk)),SIG,tol=TOL)
lj=min(((x,y) for p in polys(G['FR']) for x,y in p.exterior.coords if 1094.5<x<1096.8 and 257.8<y<259.2),key=lambda v:math.dist(v,tk[-1])); print('Laos joint',lj,tk[-1])
ryt=ry+tk[1:]; own.append(('GB|FR',ryt+[lj]))
gy=P2('GN','YN',pj(103.77,26.88)); fr=G['FR'].boundary; q=nearest_points(fr,Point(gy[-1]))[0]; print('Nanpan joint',gy[-1],(q.x,q.y)); NANP=(q.x,q.y); gy=gy[:-1]+[NANP]; own.append(('GB|FR',gy)); own.append(('GB|FR',P2('CH','YN')))
# Manchukuo | Russia ends where Korea, Russia and Manchuria met
mr=P2('MC','RUD',pj(116.45,40.56)); tri=(1205.75,168.22); i=min(range(len(mr)),key=lambda k:math.dist(mr[k],pj(130.33,42.9))); mr=mr[:i+1]+[tri]; own.append(('RU|JP',mr))
for a,b in PAIR:
    if OW[a]!=OW[b] and (a,b) not in {('RUD','TB'),('DW','YN'),('GN','YN'),('CH','YN'),('MC','RUD')} and not('GX' in(a,b) and 'YN' in(a,b)): own.append((OW[a]+'|'+OW[b],PAIR[(a,b)]))
LAND=uu([g.intersection(box(1020,120,1215,290)) for g in G.values()])
def shore(L):
    """prolong ends that stop short of (or on) the coast"""
    for e in(True,False):
        p=Point(L[-1] if e else L[0]); others=[ls(M) for _,M in own if M is not L]
        if min((o.distance(p) for o in others),default=9)>.02 and p.distance(LAND.boundary)<1.6: L=ext(L,1.8,end=e)
    return L
NL=[shore(L) for n,L in own]
TM={}
for u,g in terr.items():
    ps=[]
    for p in polys(g):
        q=Polygon(pjl(p.exterior.coords),[pjl(h.coords) for h in p.interiors]); ps.append(q if q.is_valid else shapely.make_valid(q))
    TM[u]=uu(ps)
KEYS=list(TM); TT=STRtree([TM[k] for k in KEYS])
def label(f,old):
    sh=collections.Counter(); tot=0
    for i in TT.query(f):
        a=f.intersection(TM[KEYS[i]]).area
        if a<=0: continue
        k=KEYS[i]; o=OW[k]
        if k in('GX','GE'): o='FR' if old=='FR' else 'GB'
        sh[o]+=a; tot+=a
    rp=f.representative_point()
    if rp.x<nw[0]-.02 and rp.y<210 and f.bounds[2]<nw[0]+.5: return old            # frontier west of the joint stays
    if tot<.35*f.area: return old if f.area>.02 else None
    if f.area<.004: return None
    return sh.most_common(1)[0][0]
win=box(1030,125,1212,275)
G=relabel(G,win,NL,label)
for o in('RU','GB','JP','FR','DE'): print(o,round(OLD[o].area),'->',round(G[o].area),len(polys(OLD[o])),len(polys(G[o])))
zz=box(1030,125,1212,275)
for o in('RU','GB','JP','FR','DE'):
    near=[p for p in polys(G[o]) if p.intersects(zz)]; far=[p for p in polys(G[o]) if not p.intersects(zz)]; G[o]=uu(far+[despike(uu(near))])
# ---- dependency lines and river stretches of China
from ne import rivers
RV=lambda *n:unary_union([ls(pjl(l.coords)) for k in n for l in rivers(k)])
HUANG=RV('Huang'); JIN=RV('Jinsha')
D5=[]; R5=[]
def dl(a,b,o,L): D5.append((a+'|'+b,o,L))
def rl(n,o,L): R5.append((n,o,L))
NM=dict(CH='四川',CJ='长江',DW='印支',GN='贵州',TB='甘丹颇章',XI='湖南',GE='广东',GX='广西',HB='华北',JX='山西',MC='满洲',FJ='福建',ZG='浙赣',RUD='俄',SG='陕甘')
for a,b in PAIR:
    if OW[a]!=OW[b] or {a,b}=={'GX','GE'} or {a,b}=={'GN','GX'} or {a,b}=={'DW','TB'}: continue
    L=PAIR[(a,b)]; o=OW[a]
    if {a,b}=={'HB','JX'}:
        r,d=on_river(L,HUANG,buf=.3)
        for x in r: rl('黄河',o,x)
        for x in d: dl(NM[a],NM[b],o,x)
    else: dl(NM[a],NM[b],o,L)
# Tibet | Upper Burma goes on along the crest to the old meeting point with Assam
ft=P2('DW','TB',pj(100.72,27.78)); W=[pj(97.95,28.34),pj(97.62,28.46),(1076.87,234.09)]; ft=[p for p in ft if p[0]>pj(98.20,28.2)[0]]+W; dl('甘丹颇章','印支','GB',ft)
# Kwangsi: only what lies on the British bank of the river
fr=G['FR']
def british(L,start):
    L=P2(*L,start); x=ls(L).difference(fr.buffer(.12)); m=max(lines(linemerge(x) if x.geom_type.startswith('Multi') else x),key=lambda l:l.length); c=list(m.coords); q=nearest_points(fr.boundary,Point(c[-1]))[0]; return (c if math.dist(c[0],start)<math.dist(c[-1],start) else c[::-1])[:]+[(q.x,q.y)]
PAIR[('GE','GX')]=despur(PAIR[('GE','GX')],w=1.35,maxlen=14)          # Hwaitsi, a loop of Kwangsi inside Kwangtung, is straightened out
g1=british(('GN','GX'),pj(109.48,26.03)); g2=british(('GE','GX'),pj(112.02,24.74)); print('Kwangsi lines end',g1[-1],g2[-1]); dl('贵州','广西','GB',g1); dl('广西','广东','GB',g2)
# rivers between owners
ysh=arc('JX','SG'); r,d=on_river(ysh,HUANG,buf=.35,minl=2,gap=2.5); print('Yellow river Shansi',[round(ls(x).length,1) for x in r]); [rl('黄河',None,x) for x in r]
yc=arc('CH','YN'); print('CH|YN',yc[0],yc[-1],round(ls(yc).length,1)); rl('金沙江-牛栏江',None,yc if yc[0][0]<yc[-1][0] else yc[::-1])
i=min(range(len(ry)),key=lambda k:math.dist(ry[k],pj(100.90,25.28))); hk=pj(103.70,22.75); j=min(range(len(ry)),key=lambda k:math.dist(ry[k],hk)); rl('红河',None,ry[i:j+1])
i,j=[min(range(len(mr)),key=lambda k:math.dist(mr[k],pj(*w))) for w in((122.02,46.08),(126.25,44.62))]; rl('洮儿河-嫩江-松花江',None,mr[i:j+1])
# what stays of the old lines
KILL={'甘丹颇章|印支','印支|广西','广西|广东','西南|维新','华北|维新','满洲|华北','华北|西南'}
DEP=[(n,o,L) for n,o,L in F['dep'] if n not in KILL]; RIVS=[]
for n,o,L in F['riv']:
    if n in KILL: continue
    if n.startswith('南盘江'):
        k=min(range(len(L)),key=lambda i:math.dist(L[i],NANP)); L=[NANP]+[tuple(p) for p in L[k:] if math.dist(p,NANP)>.05]; print('Nanpan river from',L[:3])
    RIVS.append((n,o,L))
# ------------------------------------------------------------------ 2. Finland: the border of 1743 - 1809, on the Kymi
g_=lambda L:[tuple(map(float,geo(*p[:2]))) for p in L]
KY=[(26.47,60.48),(26.55,60.60),(26.72,60.75),(26.62,60.91),(26.64,61.06),(26.88,61.42),(27.25,61.40),(27.6,61.35),(28.1,61.58),(28.6,61.98),(29.2,62.0),(29.8,61.92),(30.2,61.95),(30.6,62.2),(31.0,62.3),(31.35,62.6),(31.58,62.91),(31.1,63.25),(30.5,63.6),(29.95,63.8),(29.9,64.1),(30.1,64.6),(29.75,64.9),(29.65,65.6),(30.05,66.2),(30.0,66.9),(29.95,67.6),(29.35,68.07),(28.7,68.2),(28.45,68.5),(28.6,68.85),(28.93,69.05)]
nor=[(811.5,19.6),(812.4,18.7),(813.6,17.9),(815.0,17.6),(816.6,17.35),(817.4,17.0),(818.0,16.3),(818.35,15.72)]       # Pasvik and Jakobselv, treaty of 1826
from china import wig
fin=g_(wig(KY,61,amp=.14)); fin=smooth(ext(fin,1.6,end=False),.14,tol=TOL)+[]; fin=fin+ext(smooth(wig([fin[-1]]+nor,62,amp=.14,step=.35),.14,tol=TOL),1.2)[1:]
east=Polygon(fin+[(872,8),(872,96),(fin[0][0],96)]); east=east if east.is_valid else shapely.make_valid(east)
def lab_f(f,old):
    if old!='SC': return old
    return 'RU' if f.intersection(east).area>.5*f.area else 'SC'
a0=G['SC'].area; G=relabel(G,box(795,-6,868,92),[fin],lab_f); print('Scandinavia',round(a0),'->',round(G['SC'].area),'Russia',round(G['RU'].area))
KYMI=fin[:next(i for i,p in enumerate(fin) if math.dist(p,g_([(26.64,61.06)])[0])<.5)+1]; KYMI=max(inside(KYMI,uu([G['SC'],G['RU']]),tol=.01),key=lambda l:ls(l).length); RIVS.append(('屈米河',None,KYMI))
# ------------------------------------------------------------------ 3. the Ottoman tributaries of 1829
from balkans import balkans
B=balkans(G); OT=G['OT']; sm=lambda L:smooth(L,.13,tol=TOL)
def otd(n,L,river=False):
    for l in inside(L,OT,minl=.4): (RIVS if river else DEP).append((n,'OT',l))
print({k:(len(v),[round(c,1) for c in v[0]],[round(c,1) for c in v[-1]]) for k,v in B.items()})
DN=ls(sm(B['dan']))
def onto(p): q=nearest_points(DN,Point(p))[0]; return (q.x,q.y)
tm=sm(B['timok']); tm=[onto(tm[0])]+tm[1:]; ms=sm(B['mil']+B['sir'][1:]); ms=ms[:-1]+[onto(ms[-1])]
otd('塞尔维亚|奥斯曼',sm(B['ser'])); otd('塞尔维亚|奥斯曼',sm(B['drina']),True); otd('塞尔维亚|奥斯曼',tm,True)
otd('瓦拉几亚|奥斯曼',sm(B['dan']),True); otd('摩尔达维亚|瓦拉几亚',ms,True)
otd('摩尔达维亚|奥斯曼',sm(B['prut']),True); otd('摩尔达维亚|奥斯曼',ext(sm(B['wall']),.6)); otd('希腊|奥斯曼',ext(ext(sm(B['grc']),.6),.6,end=False))
# ------------------------------------------------------------------ 4. islands and enclaves
def give(a,b,test,what):
    m=[p for p in polys(G[a]) if test(p)]; assert m,what
    G[a]=uu([p for p in polys(G[a]) if not test(p)]); G[b]=uu([G[b]]+m); print(what,a,'->',b,[(round(p.area,2),[round(v,1) for v in p.representative_point().coords[0]]) for p in m])
at=lambda *P:(lambda p:p.area<40 and any(p.distance(Point(q))<.45 for q in P))
give('IT','GB',at((754.4,199.4),(753.1,198.7)),'Malta'); give('ES','GB',at((458.9,252.8),(461.2,249.1)),'Trinidad and Tobago')
give('ES','PT',lambda p:p.area<5 and 595<p.centroid.x<610 and 276<p.centroid.y<293,'Cape Verde'); give('JP','GB',lambda p:p.centroid.x>1386 and 411<p.centroid.y<424,'Fiji')
give('JP','GB',lambda p:p.area<8 and 1368<p.centroid.x<1400 and 333<p.centroid.y<392,'Gilbert and Ellice'); give('US','GB',at((396.8,221.3),(380.7,216.2),(385.5,214.8),(386.6,214.7)),'Jamaica and the Caymans')
give('JP','GB',lambda p:p.area<6 and 1168<p.centroid.x<1173.5 and 215.5<p.centroid.y<219.8,'Tsungming')
def patch(o,p,r,frm):
    """a small enclave on the coast"""
    z=Point(p).buffer(r).intersection(uu([G[k] for k in frm])); z=max(polys(z),key=lambda q:q.area)
    for k in frm: G[k]=MultiPolygon([r for q in polys(G[k].difference(z)) for r in(polys(despike(q)) if q.distance(z)<.01 else [q])])          # the grid leaves hairs along the rim
    G[o]=uu([G[o],z]); print('enclave',o,p,round(z.area,2)); return z
ENC=dict(GIB=patch('GB',(677.35,198.05),.62,['ES']),MAC=patch('PT',(1140.15,259.35),.62,['FR','GB']))
# Portuguese and French India: Goa and Pondicherry are provinces of the base map, the other seats are small enclaves
import provinces
from towns import INDIA,ADJ
PV=provinces.shapes()
def cede(what,o,z,frm='GB'):
    """cut z out of the one polygon it lies in and hand it to o; every other polygon stays as it is"""
    P=polys(G[frm]); i=max(range(len(P)),key=lambda i:P[i].intersection(z).area)
    z=max(polys(P[i].intersection(z,grid_size=.001)),key=lambda q:q.area); rest=polys(P[i].difference(z,grid_size=.001)); crumb=[q for q in rest if q.area<.05]
    if crumb: z=uu([z]+crumb)          # bits of coast outside the outline of the base map
    assert z.geom_type=='Polygon' and len(rest)-len(crumb)==1,what
    P[i]=polys(despike(max(rest,key=lambda q:q.area)))[0]; G[frm]=MultiPolygon(P); G[o]=MultiPolygon(polys(G[o])+[z]); print('ceded',what,frm,'->',o,round(z.area,2),len(crumb))
for n,o in(('Goa_1','PT'),('French_India_1','FR')): cede(n,o,PV[n].buffer(.012))
for t,lo,la,o in INDIA: (x,y),(dx,dy)=geo(lo,la),ADJ.get(t,(0,0)); cede(t,o,Point(x+dx,y+dy).buffer(.62))          # stays under its marker
# Beijing - Huangcun - Langfang - Yangcun - Tianjin. Width exaggerated for the world sheet.
jingjin=[geo(lon,lat) for lon,lat in [(116.4,39.9),(116.34,39.75),(116.68,39.52),(117.05,39.37),(117.2,39.13)]]
zone=LineString(jingjin).buffer(.83).simplify(.025)
# Keep the exterior and other islands unchanged. The shared territory is a hole in JP.
parts=geomio.polys(G['JP'])
i=next(i for i,p in enumerate(parts) if p.contains(zone))
p=parts[i]; parts[i]=Polygon(p.exterior,[*p.interiors,zone.exterior])
G['JP']=MultiPolygon(parts)
geomio.save(dict(F,G=G,dep=DEP+D5,riv=RIVS+R5,jingjin=jingjin,jingjin_zone=zone)); print('written')
