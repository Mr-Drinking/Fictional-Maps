"""small geometry helpers for the period borders (no side effects)"""
import math,random
from lib import *
import shapely,collections
from shapely.ops import substring,nearest_points
from shapely.strtree import STRtree
def ls(p): return LineString(p)
def uu(L,g=.001): L=[x for x in L if x is not None and not x.is_empty]; return shapely.union_all(L,grid_size=g) if L else Polygon()
def simp(P,t=.1): return [tuple(map(float,p[:2])) for p in ls(P).simplify(t).coords]
def ext(P,d=2.0,end=True):
    a,b=(P[-2],P[-1]) if end else (P[1],P[0]); L=math.dist(a,b) or 1; q=(b[0]+(b[0]-a[0])/L*d,b[1]+(b[1]-a[1])/L*d)
    return list(P)+[q] if end else [q]+list(P)
def mark_extent(P,d): return P
def close_inner(parts,r=.07):
    U=uu(parts); C=U.buffer(r,join_style='mitre').buffer(-r,join_style='mitre'); add=C.difference(U); Z=[]
    for i,a in enumerate(parts):
        ab=a.buffer(r*1.3)
        for b in parts[i+1:]:
            if ab.intersects(b): Z.append(ab.intersection(b.buffer(r*1.3)))
    return uu([U]+([add.intersection(uu(Z))] if Z else []))
def despur(P,w=.28,maxlen=3.2):
    """drop hair-pin spurs: stretches that come back to within w of where they left"""
    P=list(P); ch=True
    while ch:
        ch=False; n=len(P); cum=[0]
        for a,b in zip(P[:-1],P[1:]): cum.append(cum[-1]+math.dist(a,b))
        best=None
        for i in range(n-3):
            for j in range(i+3,n):
                L=cum[j]-cum[i]
                if L>maxlen: break
                d=math.dist(P[i],P[j])
                if d<w and L>4*d+.5 and (best is None or L>best[0]): best=(L,i,j)
        if best: _,i,j=best; P=P[:i+1]+P[j:]; ch=True
    return P
def relabel(G,win,newlines,label,log=''):
    """re-partition the land inside window win: faces of (old borders + newlines) are handed out by label(face, old owner)"""
    IN={};OUT={}
    for o,g in G.items():
        a=[];b=[]
        for p in polys(g):
            if p.intersects(win): a+=polys(p.intersection(win,grid_size=.001)); b+=polys(p.difference(win,grid_size=.001))
            else: b.append(p)
        IN[o]=a;OUT[o]=b
    allp=[(o,p) for o in G for p in IN[o]]; land=close_inner([p for _,p in allp]); T=STRtree([p for _,p in allp])
    N=[ls(l) for l in newlines]; LU=unary_union(N); new={o:list(v) for o,v in OUT.items()}; info=[]
    for m in polys(land):
        ii=[i for i in T.query(m) if allp[i][1].representative_point().within(m.buffer(.01))]
        ow={allp[i][0] for i in ii}
        if not m.intersects(LU) and len(ow)==1:
            o=label(m,next(iter(ow))) if m.area>0 else next(iter(ow)); new[o]+=[allp[i][1] for i in ii]; continue
        E=shapely.union_all([m.boundary]+[allp[i][1].boundary for i in ii]+[l.intersection(m.buffer(.4)) for l in N],grid_size=.001)
        for f in polygonize(E):
            if not f.representative_point().within(m): continue
            sh=collections.Counter()
            for i in T.query(f):
                a=f.intersection(allp[i][1]).area
                if a>0: sh[allp[i][0]]+=a
            old=sh.most_common(1)[0][0] if sh else None
            o=label(f,old)
            if o is None: info.append(f); continue
            new[o].append(f)
    for f in info:       # cracks: longest neighbour
        sh={o:sum(l.length for p in v for l in lines(f.boundary.intersection(p.boundary))) for o,v in new.items() if any(p.distance(f)<.01 for p in v)}
        if sh: new[max(sh,key=sh.get)].append(f)
    for o in G: G[o]=uu(new[o])
    zone=win.boundary.buffer(.2)
    for o in G:                       # heal the seam along the window edge
        c=G[o].intersection(zone).buffer(.04,join_style='mitre').buffer(-.04,join_style='mitre').intersection(zone.buffer(-.05)); oth=uu([G[k].intersection(zone) for k in G if k!=o]); G[o]=uu([G[o],c.difference(oth)])
    return G
def inside(L,g,minl=.25,tol=.03):
    x=ls(L).intersection(g.buffer(tol)); m=linemerge(x) if x.geom_type.startswith('Multi') or x.geom_type=='GeometryCollection' and False else x
    return [list(l.coords) for l in lines(m) if l.length>minl]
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
def on_river(L,riv,buf=.24,minl=1.6,gap=.8):
    """split a border into the parts that follow a river and the rest"""
    l=ls(L); t=l.intersection(riv.buffer(buf)); iv=[]
    for s in lines(linemerge(t) if t.geom_type.startswith('Multi') else t):
        a,b=sorted((l.project(Point(s.coords[0])),l.project(Point(s.coords[-1])))); iv.append([a,b])
    iv.sort(); J=[]
    for a,b in iv:
        if J and a-J[-1][1]<gap: J[-1][1]=max(b,J[-1][1])
        else: J.append([a,b])
    J=[(a,b) for a,b in J if b-a>minl]; R=[list(substring(l,a,b).coords) for a,b in J]; D=[];p=0
    for a,b in J+[(l.length,l.length)]:
        if a-p>.05: D.append(list(substring(l,p,a).coords))
        p=b
    return R,D
import numpy as np
def smooth(L,sig=.2,step=.06,tol=.03):
    """even out crumbs smaller than the line itself; ends stay put"""
    l=ls(L)
    if l.length<3*sig: return simp(L,tol)
    n=max(8,int(l.length/step)); P=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]); k=int(3*sig/step)+1; k=min(k,n)
    a=2*P[0]-P[1:k+1][::-1]; b=2*P[-1]-P[-k-1:-1][::-1]; Q=np.vstack([a,P,b]); w=np.exp(-.5*(np.arange(-k,k+1)*step/sig)**2); w/=w.sum()
    R=np.stack([np.convolve(Q[:,c],w,'valid') for c in(0,1)],1); R[0]=P[0]; R[-1]=P[-1]
    return simp([tuple(v) for v in R],tol)

def despike(g,ang=.06,gap=.012):
    """remove needle vertices (out and straight back) left by cutting along lines that nearly coincide"""
    out=[]
    for p in polys(g):
        R=[]
        for r in [p.exterior]+list(p.interiors):
            V=[tuple(v[:2]) for v in r.coords[:-1]]; ch=True
            while ch and len(V)>3:
                ch=False; n=len(V)
                for i in range(n):
                    a,b,c=V[i-1],V[i],V[(i+1)%n]; u=(a[0]-b[0],a[1]-b[1]); w=(c[0]-b[0],c[1]-b[1]); lu,lw=math.hypot(*u),math.hypot(*w)
                    if lu<1e-9 or lw<1e-9: V.pop(i); ch=True; break
                    co=(u[0]*w[0]+u[1]*w[1])/lu/lw
                    if co>math.cos(ang) and abs(u[0]*w[1]-u[1]*w[0])/max(lu,lw)<gap: V.pop(i); ch=True; break
            if len(V)>2: R.append(V)
        if R:
            q=Polygon(R[0],R[1:]); q=q if q.is_valid else shapely.make_valid(q); out+=[x for x in polys(q) if x.area>1e-4]
    return uu(out)
