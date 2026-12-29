"""geometry, stage 4: the remaining dependency and river lines, Panama Canal Zone -> work/geom4.pkl"""
from paths import repo
from geom3 import *
rE='EAsia'
def clipin(L,o,eps=.0):
    """keep the parts of a line inside owner's territory (lines are drawn with a clip as well)"""
    g=ls(L).intersection(G[o].buffer(.05)); m=linemerge(g) if g.geom_type.startswith('Multi') else g
    return [list(l.coords) for l in lines(m) if l.length>.3]
def near_end(L,g_boundary,which=-1,reach=1.6):
    """prolong a line end a little so that it surely reaches the outer border"""
    return extend(L,reach,end=(which==-1))
# Afghanistan: Durand line
du=simp(tomap(shared(C['AFG'],C['PAK'])[0],rA),.07); du=du if du[0][0]>du[-1][0] else du[::-1]; du=[(990.73,193.40),(990.0,193.74),(989.3,194.0),(988.5,194.22)]+du[2:]; add('阿富汗|印度','GB',du)
# Tibet | British Indochina
mm=tomap(max(shared(C['CHN'],C['MMR']),key=lambda l:l.length),rE); a=pt(97.33,28.22,rE); tr=join(route('d-GD-YZ',seed=9))[::-1]
i=min(range(len(mm)),key=lambda i:math.dist(mm[i],a)); j=min(range(len(mm)),key=lambda i:math.dist(mm[i],tr[0])); mmc=mm[i:j+1] if i<=j else mm[j:i+1][::-1]
print('MMR part',mmc[0],mmc[-1],len(mmc),'trace',tr[0],tr[-1]); td=simp(mmc,.07)+tr[1:]; td=td+[EA['GB_XN'][0][1][0]] if False else td; add('甘丹颇章|印支','GB',extend(td,.8))
# internal lines of the British south-China group, Malaya
add('印支|广西','GB',extend(extend(join(route('d-YZ-GX')),.5),.5,end=False)); add('广西|广东','GB',extend(join(route('d-GX-GDg')),.8)); add('印支|马来亚','GB',extend(extend(join(route('d-ML')),1.0),1.0,end=False))
# Japanese sphere
RIV=[]
def addr(n,o,L): RIV.append((n,o,[(float(a),float(b)) for a,b in L]))
hx=join(route('d-HB-XN')); addr('华北|西南','JP',hx)
xw=pin(join(route('d-XN-WX',seed=13)),hx[-1],EA['J4']); add('西南|维新','JP',xw)
w=route('d-WX-HB'); W_=pin(join(w),hx[-1],None); W_=extend(W_,2.0)
hu=unary_union([ls(tomap(l,rE)) for l in rivers('Huang')]).buffer(.22)
# split into river / land stretches
def split_by(L,zone,minlen=2.0):
    t=ls(L).intersection(zone); keep=[l for l in lines(linemerge(t) if t.geom_type.startswith('Multi') else t) if l.length>minlen]
    z=unary_union([k.buffer(.05) for k in keep]) if keep else Polygon(); return [list(k.coords) for k in keep],[list(l.coords) for l in lines(ls(L).difference(z)) if l.length>.15]
rv,ld=split_by(W_,hu)
for l in rv: addr('华北|维新','JP',l)
def undent(l):
    e=l[-1]
    if math.dist(e,(1149.43,199.11))>.6: return l
    i=min(range(len(l)),key=lambda i:math.dist(l[i],(1146.2,198.35))); print('undent from',l[i]); return l[:i+1]+[(1147.2,198.45),(1148.1,198.62),(1148.9,198.8),e]
for l in ld: add('华北|维新','JP',undent(l))
add('满洲|华北','JP',extend(extend(join(route('d-MZ-HB')),1.5),.6,end=False))
# French Indochina per hand map
cv=simp(tomap(shared(C['CHN'],C['VNM'])[0],rE),.07); add('广州湾|越南','FR',extend(cv,1.0,end=False))
lv=simp(tomap(shared(C['LAO'],C['VNM'])[0],rE),.07); lt=simp(tomap(shared(C['LAO'],C['THA'])[0],rE),.07); kt=simp(tomap(shared(C['KHM'],C['THA'])[0],rE),.07); kl=simp(tomap(shared(C['KHM'],C['LAO'])[0],rE),.07)
add('越南|老挝','FR',lv); add('东泰|柬埔寨','FR',extend(kt,1.0,end=False)); add('老挝|柬埔寨','FR',kl)
tri3=kl[-1] if kl[-1][0]>kl[0][0] else kl[0]
add('越南|柬埔寨','FR',extend(wig([tri3,(1118.0,290.9),(1119.6,290.35),(1121.2,290.6),(1122.47,290.33)],51,amp=.2),1.5))
# Laos | East Siam: only the stretch east of the Nan border
lt=lt if lt[0][1]<lt[-1][1] else lt[::-1]; cn=pt(100.98,17.5,rE); i_=min(range(len(lt)),key=lambda i:math.dist(lt[i],cn)); lt2=lt[i_:]
# west of the Heung river the hand-drawn dashes run WSW to the Nan river, not north along today's border
wst=wig([pt(100.0,17.36,rE),pt(100.35,17.27,rE),pt(100.7,17.33,rE),lt2[0]],77,amp=.12,step=.7); print('Laos/E-Siam corner',lt2[0],'west end',wst[0],'south end',lt2[-1])
q=extend(wst,1.2,end=False)+lt2[1:]; q=extend(q,.5); add('老挝|东泰','FR',q)
# river stretches of the Anglo-French line
def rivs(runs,minlen,names_=''):
    out=[]
    for k,q in runs:
        if k=='RV' and ls(q).length>=minlen: out.append(q)
    return out
fg=EA['FR_GB']; K=[k for k,q in fg]; print('FR-GB runs',[(k,round(ls(q).length,1)) for k,q in fg])
# Nanpan - Hongshui - Xun - Xi: one continuous river line from the first long river run to Canton
i0=next(i for i,(k,q) in enumerate(fg) if k=='RV' and ls(q).length>10); r1=[]
for k,q in fg[i0:]: r1+=q if not r1 else q[1:]
cant=pt(113.26,23.10,rE); j=min(range(len(r1)),key=lambda i:math.dist(r1[i],cant)); addr('南盘江-红水河-西江',None,r1[:j+1]); EA['CANTON']=r1[j]
fl=EA['FR_LAO']; print('LAO runs',[(k,round(ls(q).length,1)) for k,q in fl])
r2=fl[-1][1]; addr('难河-湄南河',None,r2)
me=[q for k,q in fl[:-1] if k=='RV']; mek=[]
i1=next(i for i,(k,q) in enumerate(fl) if k=='RV')
for k,q in fl[i1:-2]: mek+=q if not mek else q[1:]
addr('湄公河',None,mek)
INDO_OFF={'广州湾|越南','越南|老挝','东泰|柬埔寨','老挝|柬埔寨','越南|柬埔寨','老挝|东泰'}; DEP=[d for d in DEP if d[0] not in INDO_OFF]
# clip everything
D2=[]
for n,o,L in DEP:
    for l in clipin(L,o): D2.append((n,o,l))
R2=[]
allg=uu([G['GB'],G['FR'],G['JP']])
for n,o,L in RIV:
    g=ls(L).intersection((G[o] if o else allg).buffer(.03)); 
    for l in lines(linemerge(g) if g.geom_type.startswith('Multi') else g):
        if l.length>.6: R2.append((n,o,list(l.coords)))
# ------------------------------------------------------------------ make line ends meet
def heal(D2,R2,near=.95,wall=1.3):
    A=[(n,o,list(L),'d') for n,o,L in D2]+[(n,o,list(L),'r') for n,o,L in R2]
    for it in range(2):
        for i,(n,o,L,t) in enumerate(A):
            if o is None: continue
            oth=[ls(M) for j,(m,q,M,u) in enumerate(A) if j!=i and (q==o or q is None)]; U=unary_union(oth) if oth else None; B=G[o].boundary
            for end in(0,1):
                P=L if end==0 else L[::-1]; l=ls(P)
                x=l.intersection(U) if U is not None else Point()
                ps=[g for g in ([x] if x.geom_type=='Point' else getattr(x,'geoms',[])) if g.geom_type=='Point' and not g.is_empty]
                ds=sorted(l.project(g) for g in ps); ds=[d for d in ds if 1e-3<d<near and d<l.length*.4]
                if ds:
                    P=list(substring(l,ds[-1],l.length).coords)
                else:
                    e=Point(P[0]); d1=U.distance(e) if U is not None else 9; d2=B.distance(e)
                    if 1e-3<d1<near and d1<=d2+.25: q=nearest_points(U,e)[0]; P=[(q.x,q.y)]+P
                    elif 1e-3<d2<wall and d1>1e-3: q=nearest_points(B,e)[0]; P=[(q.x,q.y)]+P
                L=P if end==0 else P[::-1]
            A[i]=(n,o,L,t)
    return [(n,o,L) for n,o,L,t in A if t=='d'],[(n,o,L) for n,o,L,t in A if t=='r']
D2,R2=heal(D2,R2)
# drop the little spur where the Wei meets the Yellow River
R2=[(n,o,(L[:-3]+[(1127.42,205.38),(1127.66,205.45)] if n=='华北|西南' and math.dist(L[-1],(1127.32,204.81))<.1 else L)) for n,o,L in R2]
# ------------------------------------------------------------------ Panama Canal Zone (US-administered strip, 8 km each side)
v=json.load(open(repo('data/panama_fit.json'),encoding='utf-8')); pm=lambda lo,la:(v[0]+v[1]*(lo+80),v[2]-v[3]*(la-9))
can=[tuple(c[:2]) for c in rivers('Panama Canal')[0].coords]; can=[(-79.50,8.88)]+can+[(-79.92,9.36),(-79.93,9.42)] if can[0][1]<9.1 else [(-79.93,9.42),(-79.92,9.36)]+can+[(-79.50,8.88)]
axis=ls([pm(*c) for c in can]); half=8.047/111.2*(v[1]+v[3])/2
zone=axis.buffer(half,cap_style='flat',join_style='round').intersection(G['ES']); zone=max(polys(zone),key=lambda p:p.area)
city=Point(pm(-79.52,8.975)).buffer(.13).union(Point(pm(-79.895,9.362)).buffer(.07)); zone=max(polys(zone.difference(city)),key=lambda p:p.area)
canal=[c for c in axis.intersection(zone.buffer(.02)).coords] if axis.intersection(zone.buffer(.02)).geom_type=='LineString' else list(max(lines(axis.intersection(zone.buffer(.02))),key=lambda l:l.length).coords)
print('zone area',zone.area,'half',half,zone.bounds)
OUT=dict(G=G,dep=D2,riv=R2,zone=zone,canal=canal,EA=EA,L_OT=L_OT,MB=MB)
pickle.dump(OUT,open(repo('work/geom4.pkl'),'wb')); print(len(D2),len(R2))
