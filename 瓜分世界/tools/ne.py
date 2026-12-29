"""Natural Earth 1:10m: countries, first-level units, rivers; small line tools"""
from paths import repo
import json
import numpy as np
from geo import *
from lib import lines,polys
from shapely.geometry import shape,LineString,MultiLineString,Point,box
from shapely.ops import linemerge,unary_union
_c0=None;_a1=None;_rv=None
def c0():
    global _c0
    if _c0 is None: _c0={}; 
    if not _c0:
        for x in json.load(open(repo('work/geo/ne_10m_admin_0_countries.geojson'),encoding='utf-8'))['features']:
            if x['geometry']: _c0[x['properties'].get('ADM0_A3') or x['properties'].get('adm0_a3')]=shape(x['geometry'])
    return _c0
def a1(a3):
    global _a1
    if _a1 is None:
        _a1={}
        for x in json.load(open(repo('work/geo/ne_10m_admin_1_states_provinces.geojson'),encoding='utf-8'))['features']:
            if x['geometry']: _a1.setdefault(x['properties'].get('adm0_a3'),[]).append((x['properties'].get('name'),shape(x['geometry'])))
    return _a1.get(a3,[])
def rivers(name,bb=None):
    global _rv
    if _rv is None: _rv=[(x['properties'].get('name'),shape(x['geometry'])) for x in json.load(open(repo('work/geo/ne_10m_rivers_lake_centerlines.geojson'),encoding='utf-8'))['features'] if x['geometry']]
    L=[g for n,g in _rv if n==name]
    if bb: L=[g.intersection(box(*bb)) for g in L]
    L=[l for g in L for l in lines(g)]
    m=linemerge(L) if L else LineString(); return sorted(lines(m),key=lambda l:-l.length)
def shared(A,B):
    x=A.boundary.intersection(B.boundary); L=[l for l in lines(x) if l.length>0]
    if not L: return []
    m=linemerge(L); return sorted(lines(m),key=lambda l:-l.length)
def tomap(l,reg):
    c=np.array(l.coords if hasattr(l,'coords') else l)[:,:2]; X,Y=ll2xy(c[:,0],c[:,1],reg); return [(float(a),float(b)) for a,b in zip(X,Y)]
def pt(lo,la,reg): X,Y=ll2xy(lo,la,reg); return (float(X),float(Y))
def cut(P,a,b):
    """sub-polyline of P between the vertices nearest to a and b, oriented a->b"""
    Q=np.array(P); i=int(np.argmin(np.hypot(*(Q-np.array(a)).T))); j=int(np.argmin(np.hypot(*(Q-np.array(b)).T)))
    return P[i:j+1] if i<=j else P[j:i+1][::-1]
def chain(*S):
    """concatenate polylines, flipping pieces so that ends meet"""
    out=list(S[0])
    if len(S)>1:
        import math
        n=S[1]
        if min(math.dist(out[0],n[0]),math.dist(out[0],n[-1]))<min(math.dist(out[-1],n[0]),math.dist(out[-1],n[-1])): out=out[::-1]
    for s in S[1:]:
        import math
        s=list(s)
        if math.dist(out[-1],s[-1])<math.dist(out[-1],s[0]): s=s[::-1]
        out+=s
    return out
