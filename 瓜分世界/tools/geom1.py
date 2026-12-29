"""final political geometry: old outlines + new image differences + corrections"""
from paths import repo
from lib import *
from geo import *
import shapely, random
from shapely import set_precision
from shapely.geometry import shape
from shapely.ops import substring, nearest_points, snap as _snap
import oldmap,provinces
CP=oldmap.load(); T,R=pickle.load(open(repo('work/east2.pkl'),'rb'))
PV=provinces.shapes()
G={k:unary_union([p for p,_ in v['polys']]) for k,v in CP.items()}
def uu(L,g=.001): L=[x for x in L if x is not None and not x.is_empty]; return shapely.union_all(L,grid_size=g) if L else Polygon()
def ls(p): return LineString(p)
def roughen(p,amp=.16,step=.45,seed=1,cap=.38):
    """fractal midpoint displacement, for hand-drawn stretches that follow no mapped feature"""
    rnd=random.Random(seed); P=[tuple(v) for v in p]
    while True:
        Q=[P[0]]; ch=False
        for a,b in zip(P[:-1],P[1:]):
            L=math.dist(a,b)
            if L>step*1.5:
                ch=True; o=max(-cap,min(cap,rnd.gauss(0,amp*L*.55))); nx,ny=-(b[1]-a[1])/L,(b[0]-a[0])/L; t=.5+rnd.uniform(-.12,.12)
                Q.append((a[0]+(b[0]-a[0])*t+nx*o,a[1]+(b[1]-a[1])*t+ny*o))
            Q.append(b)
        P=Q
        if not ch: return P
def route(n,seed=1,tol=.07,amp=.16):
    """snapped route -> list of (kind,points): natural detail kept, free stretches roughened"""
    p,s=R[n]; runs=[]
    kind=lambda a:'TR' if a=='TR' else ('RV' if a.startswith('RV') else 'BD')
    i=0
    while i<len(p):
        j=i
        while j+1<len(p) and kind(s[j+1])==kind(s[i]): j+=1
        runs.append([kind(s[i]),p[i:j+1]]); i=j+1
    # merge very short runs into neighbours
    out=[]
    for k,q in runs:
        if out and (len(q)<4 or out[-1][0]==k): out[-1][1]+=q
        elif out and len(out[-1][1])<4: out[-1][1]+=q; out[-1][0]=k
        else: out.append([k,list(q)])
    res=[]
    for n0,(k,q) in enumerate(out):
        if res: q=[res[-1][1][-1]]+q
        if len(q)<2: continue
        l=ls(q); q=list(l.simplify(tol if k!='TR' else .02).coords)
        if k=='TR' and ls(q).length>1.2: q=roughen(q,amp=amp,seed=seed+n0)
        res.append((k,q))
    return res
def join(runs):
    P=[]
    for k,q in runs: P+=q if not P else q[1:]
    Q=[P[0]]
    for v in P[1:]:
        if math.dist(v,Q[-1])>.02: Q.append(v)
    return Q
def pin(P,a=None,b=None):
    P=list(P)
    if a is not None: P=([a] if math.dist(P[0],a)>.02 else [])+P; P[0]=a
    if b is not None: P=P+([b] if math.dist(P[-1],b)>.02 else []); P[-1]=b
    return P
def extend(P,d=2.0,end=True):
    a,b=(P[-2],P[-1]) if end else (P[1],P[0]); L=math.dist(a,b) or 1; q=(b[0]+(b[0]-a[0])/L*d,b[1]+(b[1]-a[1])/L*d)
    return P+[q] if end else [q]+P
def close_inner(parts,r=.07):
    """fill hairline cracks between neighbouring countries, leave coast alone"""
    U=uu(parts); C=U.buffer(r,join_style='mitre').buffer(-r,join_style='mitre'); add=C.difference(U)
    Z=[]
    for i,a in enumerate(parts):
        ab=a.buffer(r*1.3)
        for b in parts[i+1:]:
            if ab.intersects(b): Z.append(ab.intersection(b.buffer(r*1.3)))
    return uu([U]+([add.intersection(uu(Z))] if Z else []))
def recut(win,lines_,seeds,owners=None,minarea=.3,log=''):
    """re-partition the land of `owners` inside window `win` with new border lines; seeds: [(x,y,owner)]"""
    owners=owners or list(G); IN={}; OUT={}
    for o in owners:
        g=G[o]; ins=[];outs=[]
        for p in polys(g):
            if p.intersects(win): ins.append(p.intersection(win,grid_size=.001)); outs.append(p.difference(win,grid_size=.001))
            else: outs.append(p)
        IN[o]=[q for x in ins for q in polys(x)]; OUT[o]=[q for x in outs for q in polys(x)]
    LN=[ls(l) for l in lines_]; LU=unary_union(LN)
    # only landmasses touched by a line are re-cut; other islands keep their owner
    allp=[(o,p) for o in owners for p in IN[o]]; land=close_inner([p for o,p in allp])
    keep={o:[] for o in owners}; work=[]
    for m in polys(land):
        if m.intersects(LU): work.append(m)
        else:
            for o in owners:
                x=[p for p in IN[o] if p.representative_point().within(m)]
                keep[o]+=x
    faces=[]
    for m in work:
        E=shapely.union_all([m.boundary]+[l.intersection(m.buffer(.5)) for l in LN],grid_size=.001)
        for f in polygonize(E):
            if f.representative_point().within(m): faces.append(f)
    own=[None]*len(faces)
    for x,y,o in seeds:
        pt=Point(x,y); hit=[i for i,f in enumerate(faces) if f.contains(pt)]
        if not hit: print(log,'seed misses land',x,y,o); continue
        if own[hit[0]] not in(None,o): print(log,'SEED CONFLICT',x,y,o,own[hit[0]])
        own[hit[0]]=o
    left=[i for i in range(len(faces)) if own[i] is None]; big=[(round(faces[i].area,2),tuple(round(v,1) for v in faces[i].representative_point().coords[0])) for i in left if faces[i].area>minarea]
    if big: print(log,'unseeded faces',big)
    while left:
        best=None
        for i in left:
            for j in range(len(faces)):
                if own[j] is not None:
                    L=sum(l.length for l in lines(faces[i].boundary.intersection(faces[j].boundary)))
                    if L>0 and (best is None or L>best[0]): best=(L,i,j)
        if best is None:
            for i in left:
                rp=faces[i].representative_point(); o=min(owners,key=lambda o:min([p.distance(rp) for p in IN[o]] or [9e9])); own[i]=o
            break
        own[best[1]]=own[best[2]]; left.remove(best[1])
    for o in owners:
        new=[f for f,w in zip(faces,own) if w==o]
        G[o]=uu([uu(OUT[o]+keep[o]+new)])
    for o in owners: # heal cracks along the window edge only
        zone=win.boundary.buffer(.2); g=G[o]; c=g.intersection(zone).buffer(.04,join_style='mitre').buffer(-.04,join_style='mitre').intersection(zone.buffer(-.05)); 
        others=uu([G[k].intersection(zone) for k in owners if k!=o]); G[o]=uu([g,c.difference(others)])
    return faces,own
