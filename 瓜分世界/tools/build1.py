"""drawing, stage 1: country shapes, colours, dependency lines, river borders, canals"""
from lib import *
from geo import *
from fontTools.pens.basePen import BasePen
import collections,html,shapely
import geomio,oldmap,provinces,austria,arctic
from oldnames import tr
F=geomio.load(); G=F['G']; CP=oldmap.load(); PV=provinces.shapes()
def desliver(G):
    '''hair-thin leftovers wholly inside a neighbour go to that neighbour'''
    from shapely.ops import unary_union as uu_
    for k in list(G):
        for p in polys(G[k]):
            if p.area<.2 and 2*p.area/p.exterior.length<.06:
                near=[j for j in G if j!=k and G[j].distance(p)<.03]
                if not near: continue
                sh={j:p.exterior.intersection(G[j].buffer(.03)).length for j in near}; j=max(sh,key=sh.get)
                if sum(sh.values())<.9*p.exterior.length: continue
                G[k]=uu_([q for q in polys(G[k]) if not q.equals(p)]); G[j]=uu_([G[j],p.buffer(.02,join_style=2)]); print('sliver',k,'->',j,round(p.area,3),[round(v,1) for v in p.representative_point().coords[0]])
desliver(G)
def give(p,a,b):
    '''hand the island at p from a to b'''
    from shapely.geometry import Point as P_; from shapely.ops import unary_union as uu_
    q=min(polys(G[a]),key=lambda q:q.distance(P_(p))); assert q.distance(P_(p))<.5
    G[a]=uu_([r for r in polys(G[a]) if not r.equals(q)]); G[b]=uu_([G[b],q]); print('given',p,a,'->',b)
give((913.55,432.87),'GB','FR'); give((923.84,428.27),'FR','GB')   # Reunion French, Mauritius British
from seanames import plain_sea
S=plain_sea(SRC)
from colors import *
PAL=palette()
S=recolor(S,PAL)
def n2(v,d=2):
    s=('%.*f'%(d,v)).rstrip('0').rstrip('.') if d else '%d'%round(v)
    if s in('-0',''): s='0'
    return s.replace('0.','.',1) if s.startswith('0.') else s.replace('-0.','-.',1) if s.startswith('-0.') else s
def fp(p,d=2): return n2(p[0],d)+' '+n2(p[1],d)
# ------------------------------------------------------------------ paths with the old corner rounding
def tidy(V,closed=True,eps=.012):
    W=[]
    for v in V:
        v=(round(v[0],2),round(v[1],2))
        if not W or math.dist(v,W[-1])>eps: W.append(v)
    if closed and len(W)>1 and math.dist(W[0],W[-1])<=eps: W.pop()
    ch=True
    while ch:                      # drop collinear points left by cutting and merging
        ch=False; n=len(W); keep=[True]*n
        for i in range(n if closed else n-1):
            if not closed and i==0: continue
            a,b,c=W[i-1],W[i],W[(i+1)%n]
            if not keep[i-1]: continue
            L=math.dist(a,c)
            if L<1e-9: 
                keep[i]=False; ch=True; continue
            h=abs((c[0]-a[0])*(a[1]-b[1])-(a[0]-b[0])*(c[1]-a[1]))/L; t=((b[0]-a[0])*(c[0]-a[0])+(b[1]-a[1])*(c[1]-a[1]))/L/L
            if h<.008 and 0<t<1: keep[i]=False; ch=True
        W=[w for w,k in zip(W,keep) if k]
        if len(W)<4: break
    return W
def ringpath(V,r=.15,f=.36):
    V=tidy(V); n=len(V)
    if n<3: return ''
    out=[]
    for i in range(n):
        a,b,c=V[i-1],V[i],V[(i+1)%n]; l1=math.dist(a,b); l2=math.dist(b,c); d1=min(r,f*l1); d2=min(r,f*l2)
        p=(b[0]+(a[0]-b[0])*d1/l1,b[1]+(a[1]-b[1])*d1/l1); q=(b[0]+(c[0]-b[0])*d2/l2,b[1]+(c[1]-b[1])*d2/l2)
        out.append(('M' if i==0 else 'L')+fp(p)+'Q'+fp(b)+' '+fp(q))
    return ''.join(out)+'Z'
def linepath(V,r=.34,f=.42):
    V=tidy(V,closed=False); n=len(V); out=['M'+fp(V[0])]
    for i in range(1,n-1):
        a,b,c=V[i-1],V[i],V[i+1]; l1=math.dist(a,b); l2=math.dist(b,c); d1=min(r,f*l1); d2=min(r,f*l2)
        p=(b[0]+(a[0]-b[0])*d1/l1,b[1]+(a[1]-b[1])*d1/l1); q=(b[0]+(c[0]-b[0])*d2/l2,b[1]+(c[1]-b[1])*d2/l2); out.append('L'+fp(p)+'Q'+fp(b)+' '+fp(q))
    return ''.join(out)+'L'+fp(V[-1])
OLD={k:{frozenset(v):t for t,v in d['rings']} for k,d in CP.items()}
stat={}
DRAW=arctic.drawn(G)     # what is painted: the frontiers, with the north that the base map leaves off
def outline(o):
    parts=[]; same=0
    for p in sorted(polys(DRAW[o]),key=lambda p:-p.area):
        for l in [p.exterior]+list(p.interiors):
            V=[(round(a,2),round(b,2)) for a,b in l.coords[:-1]]; key=frozenset(V)
            if key in OLD[o]: parts.append(OLD[o][key].strip()); same+=1
            else: parts.append(ringpath(V))
    stat[o]=(same,len(parts)); return ''.join(parts)
# province bookkeeping: majority owner of each base-map province in the finished geometry
from shapely.strtree import STRtree
from shapely.ops import nearest_points
def prov_owner():
    P=[];O=[]
    for o,g in G.items():
        for p in polys(g): P.append(p); O.append(o)
    T=STRtree(P); R={}
    for k,g in PV.items():
        b={}; pt=g.representative_point()
        for i in T.query(g):
            a=P[i].intersection(g).area if P[i].is_valid else P[i].buffer(0).intersection(g).area
            if a>0: b[O[i]]=b.get(O[i],0)+a
        R[k]=max(b,key=b.get) if b else None
    return R
POW=prov_owner(); CNT=collections.Counter(v for v in POW.values() if v)
CHG=[o for o in G if not (len(polys(DRAW[o]))==len(CP[o]['polys']) and abs(DRAW[o].area-sum(p.area for p,_ in CP[o]['polys']))<1e-6)]
for o in G:
    if o in CHG:
        d=outline(o); m=re.search(r'(<path d=")[^"]+(" id="outline-%s")|(<path[^>]*?id="outline-%s"[^>]*? d=")[^"]+(")'%(o,o),S)
        S=S[:m.start()]+(m.group(1) or m.group(3))+d+(m.group(2) or m.group(4))+S[m.end():]
    S=re.sub(r'(<g id="country-%s"[^>]*data-provinces=")\d+(")'%o,lambda m:m.group(1)+str(CNT[o])+m.group(2),S)
print('changed outlines',CHG,stat); print('province counts',dict(CNT),sum(CNT.values()))
KEYOLD=dict(GB='#752831',JP='#742d4f',FR='#29466e',RU='#37502b',AH='#655135',OT='#195b47',BE='#795121',NL='#924628',PT='#2a5d72',US='#233f76',ES='#893e1f',SC='#3b657f',DE='#323c50',IT='#255236',CH='#631c2a')
KEYC={o:hx(p['key']) for o,p in PAL.items()}
for o,c in KEYOLD.items(): S=S.replace(c,KEYC[o])
GLOW={o:re.search(r'<g id="country-%s".*?stroke="(#[0-9a-fA-F]+)"'%o,S,re.S).group(1) for o in KEYC}
LABC={o:hx(p['label']) for o,p in PAL.items()}; HALC={o:hx(p['halo']) for o,p in PAL.items()}
FILLC={o:re.search(r'<linearGradient id="tint-%s".*?stop-color="[^"]*".*?stop-color="(#[0-9A-Fa-f]+)"'%o,S,re.S).group(1) for o in KEYC}
# ------------------------------------------------------------------ line weights: the border between two powers always outranks a line inside one
KEY_W,BAND_O='.29','.6'                        # national border: ink line, light band inside it
DEP_CASE,DEP_INK=('.46','.4'),('.165','.8')    # line between the lands of one power: light casing, ink (width, opacity)
RIN_CASE,RIN_INK=('.52','.45'),('.22','.9')    # the same where it follows a river
for a_,b_ in(('stroke-width=".225" stroke-opacity=".93"','stroke-width="%s" stroke-opacity=".93"'%KEY_W),('stroke="#fff2be" opacity=".42"','stroke="#fff2be" opacity="%s"'%BAND_O)):
    assert S.count(a_)==len(G),(a_,S.count(a_)); S=S.replace(a_,b_)
# ------------------------------------------------------------------ dependency, river and canal layers
# One country in one colour; six named, unpainted views of the polygons bounded by the stored state lines.
AH_AREAS=austria.areas(F,PV)
state_paths=[]
for name,(title,seat) in austria.STATES.items():
    d=''.join(ringpath(list(r.coords)[:-1]) for p in polys(AH_AREAS[name]) for r in [p.exterior,*p.interiors])
    state_paths.append('<path id="state-%s" inkscape:label="%s" data-seat="%s" d="%s"><title>%s · %s</title></path>'%
                       (tr(name),tr(title),tr(seat),d,tr(title),tr(seat)))
FED=('<g id="austrian-states" inkscape:groupmode="layer" inkscape:label="大奥地利合众国六邦" clip-path="url(#clip-AH)" '
     'fill="none" fill-rule="evenodd" pointer-events="all"><title>大奧地利合衆國六邦</title>'+''.join(state_paths)+'</g>')
DEFS=[]; DEPG=[]
by=collections.defaultdict(list)
for n,o,L in F['dep']: by[o].append((n,L))
NAMEZ=dict(GB='英国',JP='日本',FR='法国',RU='俄国',AH='奥地利',ES='西班牙',IT='意大利',OT='奥斯曼',DE='德国')
for o,LL in by.items():
    d=''.join(linepath(L) for n,L in LL); DEFS.append('<path id="dependency-%s" d="%s"/>'%(o,d))
    u='<use xlink:href="#dependency-%s"'%o
    DEPG.append('<g id="dependencies-%s" inkscape:label="%s" clip-path="url(#clip-%s)"><g stroke="%s">%s stroke-width="1.7" stroke-opacity=".07"/>%s stroke-width="1.15" stroke-opacity=".09"/></g>%s stroke="#ffe9c4" stroke-width="%s" stroke-opacity="%s"/>%s stroke="%s" stroke-width="%s" stroke-opacity="%s"/></g>'%(o,('大奥地利邦界' if o=='AH' else NAMEZ[o]+'属地界'),o,GLOW[o],u,u,u,*DEP_CASE,u,KEYC[o],*DEP_INK))
RIVG=[]
land=shapely.union_all([g.buffer(.01) for g in G.values()]) if 'shapely' in globals() else None
rd=[]
for n,o,L in F['riv']: rd.append((n,o,linepath(L,r=.3)))
DEFS.append('<path id="river-lines" d="%s"/>'%''.join(d for n,o,d in rd if not o)); rin=collections.OrderedDict()
for n,o,d in rd:
    if o: rin.setdefault(o,[]).append(d)
for o,d in rin.items(): DEFS.append('<path id="river-lines-%s" d="%s"/>'%(o,''.join(d)))
RGL=''.join('<g clip-path="url(#clip-%s)">'%o+''.join('<use xlink:href="#river-lines-%s" stroke="%s" stroke-width="%s" stroke-opacity="%s"/>'%(o,c,w,a) for c,(w,a) in((GLOW[o],('1.7','.07')),(GLOW[o],('1.15','.09')),('#ffe9c4',RIN_CASE),('#1f6d72',RIN_INK)))+'</g>' for o in rin)
from oldnames import RNAME
RIV='<g id="river-borders" inkscape:groupmode="layer" inkscape:label="河界" fill="none"><title>河界</title><desc>%s</desc>%s<use xlink:href="#river-lines" stroke="#ffe9c4" stroke-width=".8" stroke-opacity=".88"/><use xlink:href="#river-lines" stroke="#1f6d72" stroke-width=".345" stroke-opacity=".96"/></g>'%('、'.join(dict.fromkeys(RNAME.get(n,n) for n,o,d in rd)),RGL)
DEP='<g id="dependencies" inkscape:groupmode="layer" inkscape:label="邦界、属地界" fill="none"><title>邦界、属地界</title>'+''.join(DEPG)+'</g>'
# Panama Canal Zone: US-blue / Spanish-orange stripes, canal in the middle
z=F['zone']; zp=ringpath(list(z.exterior.coords)[:-1],r=.05); cn=linepath(F['canal'],r=.1)
DEFS.append('<pattern id="condominium-US-ES" width=".34" height=".34" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width=".34" height=".34" fill="%s"/><rect width=".12" height=".34" fill="%s"/></pattern>'%(FILLC['US'],FILLC['ES']))
from islands import SUEZ as sx          # the canal is the border
sz=linepath(sx,r=.2)
CAN='<g id="canals"  inkscape:groupmode="layer" inkscape:label="运河与运河区" fill="none"><title>运河与运河区</title><g id="panama-canal-zone" inkscape:label="巴拿马运河区（美西共管）"><title>巴拿马运河区 · 美西共管</title><path d="%s" fill="url(#condominium-US-ES)" stroke="#fff0cf" stroke-width=".26" stroke-opacity=".85"/><path d="%s" stroke="#2b2f55" stroke-width=".105"/><path d="%s" stroke="#e9f3ee" stroke-width=".17" stroke-opacity=".95"/><path d="%s" stroke="#1f6d72" stroke-width=".085"/></g><g id="suez-canal" inkscape:label="苏伊士运河"><title>苏伊士运河</title><path d="%s" stroke="#ffe9c4" stroke-width=".52" stroke-opacity=".8"/><path d="%s" stroke="#1f6d72" stroke-width=".2"/></g></g>'%(zp,zp,cn,cn,sz,sz)
SUEZ_CITY=sx[-1]
# The joint ground from Peking to the sea has the same five colours as the markers of Peking and Tientsin.
JINGJIN_POWERS=('RU','JP','DE','GB','FR')
stripes=''.join('<rect x="%s" width=".42" height="2" fill="%s"/>'%(n2(i*.4),hx(PAL[o]['duo'])) for i,o in enumerate(JINGJIN_POWERS))
DEFS.append('<pattern id="jingjin-stripes" patternUnits="userSpaceOnUse" width="2" height="2" patternTransform="rotate(36)">%s</pattern>'%stripes)
import jingjin          # for townmarks.py
DEFS.append('<path id="jingjin-outline" d="%s"/><clipPath id="clip-jingjin"><use xlink:href="#jingjin-outline"/></clipPath>'%ringpath(list(F['jingjin_zone'].exterior.coords)[:-1]))
JINGJIN=('<g id="jingjin-corridor" inkscape:groupmode="layer" inkscape:label="京津共管区（五国共管）" fill="none" stroke-linejoin="round">'
         '<title>京津共管區 · 五國共管</title><desc>英、法、德、俄、日五國，即一九一三年善後大借款之五國銀行團，借款以鹽稅為抵押。範圍依一九〇一年《辛丑條約》第九款，自北京沿鐵路經天津、塘沽至山海關，取十二處駐地，連同鐵路以南至海之長蘆鹽灘。條約定鐵路兩側各二英里，圖上加寬，僅為示意。</desc>'
         '<use xlink:href="#jingjin-outline" fill="url(#jingjin-stripes)"/>'
         # its border is that of any country: a light band inside, the ink line on top
         '<g clip-path="url(#clip-jingjin)"><use xlink:href="#jingjin-outline" stroke="#fff2be" stroke-width=".83" opacity="%s"/></g>'
         '<use xlink:href="#jingjin-outline" stroke="%s" stroke-width="%s" stroke-opacity=".93"/></g>')%(BAND_O,KEYC['JP'],KEY_W)
