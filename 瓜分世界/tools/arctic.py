"""the north that the base map does not have. It stops at its top edge, which is at about 72 degrees in the Old World but only at 63 in the New, so once the New World is lowered
(shift.py) Canada, Alaska and Greenland would end in a straight line. The land comes from Natural Earth, set into the base map by fitting each landmass to the coast that
is already there; the western tip of Alaska, which the base map draws out of shape, is replaced along with it. It is kept in data/arctic.json, in the coordinates of the base map,
and only the drawing uses it: frontiers, checks and the placing of names are as before.
  run.py arctic        make data/arctic.json again (after fetch)"""
import json
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from shapely import make_valid
from paths import repo
from lib import polys
import geomio
FILE=repo('data/arctic.json')
TOP=-60                              # as far north as any lowered piece can show (map units of the base map)
CUT=83.6                             # Alaska west of here is redrawn: at this meridian the two coasts run together
def load():
    with open(FILE,encoding='utf-8') as h: D=json.load(h)
    add={o:unary_union([Polygon(geomio.unpack(r[0]),[geomio.unpack(q) for q in r[1:]]) for r in P]) for o,P in D['add'].items()}
    return add,{o:box(*b) for o,b in D['cut'].items()}
def drawn(G):
    '''the land as it is painted: the frontiers of data/geometry.json with the northern land set on'''
    add,cut=load(); R=dict(G)
    for o,a in add.items():
        g=G[o].difference(cut[o]) if o in cut else G[o]
        u=unary_union([g,a]).buffer(0)
        u=unary_union([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>.2]) for p in polys(u) if p.area>.02])      # no crumbs along the seam
        R[o]=u
    # the base map cuts the Old World off a third of a unit below the top of the sheet: carried up past the edge, no straight shore shows there
    for o,g in R.items():
        caps=[box(q.bounds[0],-3,q.bounds[2],.45) for q in polys(g.intersection(box(583,.25,1600,.42)))]
        if caps: R[o]=unary_union([g,*caps]).buffer(0)
    return R
# ------------------------------------------------------------------ making data/arctic.json
def make():
    from ne import c0
    from geoall import base,PJ
    G=geomio.load()['G']
    plain=lambda q:base(PJ['NAmerica'],q[:,0],q[:,1])
    def rings(a3,keep):
        for p in polys(c0()[a3]):
            c=np.array(p.exterior.coords)[:,:2]
            if keep(c): yield c
    def dense(a3,cond,step=.15):
        Q=[]
        for c in rings(a3,lambda c:True):
            n=np.maximum(1,(np.hypot(*np.diff(c,axis=0).T)/step).astype(int))
            Q+=[c[i]+(np.arange(n[i])/n[i])[:,None]*(c[i+1]-c[i]) for i in range(len(c)-1)]
        q=np.vstack(Q); return q[cond(q[:,0],q[:,1])]
    def coast(o,cond): return np.vstack([c[[cond(x,y) for x,y in c]] for c in (np.array(p.exterior.coords) for p in polys(G[o]) if p.area>2)])
    def fit(a3,o,lonlat,near,deg,tries=((.7,1.45),(.6,1.45))):
        '''a transform lon,lat -> base map for a landmass the base map has not set where the plain projection puts it: a coarse search for scale and shift, then nearest points'''
        X=plain(dense(a3,lonlat)); B=coast(o,near); cen=B.mean(0); Bs=B[::max(1,len(B)//200)]
        W=X[(X[:,0]>B[:,0].min()-40)&(X[:,0]<B[:,0].max()+40)&(X[:,1]>B[:,1].min()-40)&(X[:,1]<B[:,1].max()+40)]
        best=None
        for sx in np.arange(*tries[0],.05):
            for sy in np.arange(*tries[1],.05):
                T=cKDTree(((W-cen)*[sx,sy]+cen)[::2])
                for dx in range(-30,31,3):
                    for dy in range(-30,31,3):
                        v=np.minimum(T.query(Bs-[dx,dy])[0],4).mean()
                        if best is None or v<best[0]: best=(v,sx,sy,dx,dy)
        _,sx,sy,dx,dy=best; Y=(X-cen)*[sx,sy]+cen+[dx,dy]; m=X.mean(0)
        def M(Z,d):
            u=(Z-m)/[50,20]; f=[np.ones(len(u)),u[:,0],u[:,1]]
            if d>1: f+=[u[:,0]**2,u[:,0]*u[:,1],u[:,1]**2]
            return np.c_[tuple(f)]
        A=np.linalg.lstsq(M(X,1),Y,rcond=None)[0]; d_=1
        for it in range(60):
            r,i=cKDTree(M(X,d_)@A).query(B); k=r<max(.6,6*.9**it); d_=deg if it>30 else 1
            A=np.linalg.lstsq(M(X,d_)[i[k]],B[k],rcond=None)[0]
        r=cKDTree(M(X,d_)@A).query(B)[0]; print(a3,'fitted to the base coast: median %.2f, 90th percentile %.2f map units'%(np.median(r),np.percentile(r,90))); assert np.percentile(r,90)<.6,(a3,'接不上底图的海岸')
        return lambda q:M(plain(q),d_)@A
    def land(a3,f,keep=lambda c:c[:,0].max()<0):
        P=[Polygon(f(c)) for c in rings(a3,lambda c:keep(c) and c[:,1].max()>55)]
        return unary_union([make_valid(p.simplify(.12)) for p in P if p.area>.25])
    grl=fit('GRL','SC',lambda lo,la:(la>55)&(la<76),lambda x,y:x<590 and y>1.2,1)
    # Canada and the mainland of Alaska lie where the plain projection puts them
    am=unary_union([land('CAN',plain),land('USA',plain)])
    xb=max(x for p in polys(G['US']) for x,y in p.exterior.coords if y<1 and x<200)      # 141°W: the line between Alaska and Canada goes on north
    part=lambda g,*b:unary_union([p for p in polys(g.intersection(unary_union([box(*q) for q in b]))) if p.area>.25])
    add=dict(US=part(am,(20,TOP,xb,.9),(20,TOP,CUT+.8,42)),
             GB=part(am,(xb,TOP,583,.9)),
             SC=part(land('GRL',grl),(380,TOP,700,.9)))
    cut=dict(US=(20,TOP,CUT,41.6))
    J=lambda v:json.dumps(v,ensure_ascii=False); o=['{','"sources": %s,'%J('Natural Earth 1:10m (public domain), fitted to the MapChart coast'),'"cut": %s,'%J(cut),'"add": {']
    for k,(n,g) in enumerate(add.items()):
        P=polys(g); o.append('%s: ['%J(n))
        for i,p in enumerate(P): o.append(' ['+',\n  '.join(J(geomio.pack(list(r.coords)[:-1])) for r in [p.exterior,*p.interiors])+']'+(',' if i<len(P)-1 else ''))
        o.append(']'+(',' if k<len(add)-1 else '')); print(n,'pieces',len(P),'area',round(g.area))
    o+=['}}']
    geomio.ND=2
    with open(FILE,'w',encoding='utf-8',newline='\n') as h: h.write('\n'.join(o)+'\n')
if __name__=='__main__': make()
