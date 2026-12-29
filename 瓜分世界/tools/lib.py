"""reads the original SVG: outline paths, their rings and vertices, even-odd polygons"""
from paths import repo
import re,json,pickle,math
import numpy as np
from svgpath import parse
from shapely.geometry import Polygon,MultiPolygon,LineString,MultiLineString,Point,box
from shapely.ops import unary_union,polygonize,linemerge
from shapely import make_valid
SRC=open(repo('source/瓜分世界_原版.svg'),encoding='utf-8').read()
def outlines():
    return {m.group(1):m.group(2) for m in re.finditer(r'<path[^>]*?id="outline-(\w\w)"[^>]*? d="([^"]+)"',SRC)} or {m.group(2):m.group(1) for m in re.finditer(r'<path d="([^"]+)" id="outline-(\w\w)"',SRC)}
def split_rings(d):
    """-> list of (text, vertices)"""
    out=[]
    for part in re.findall(r'M[^M]+',d):
        V=[]; P=parse(part)
        for i,(c,a) in enumerate(P):
            if c=='Q': V.append((a[0],a[1]))
            elif c in 'ML':
                nx=P[i+1][0] if i+1<len(P) else 'Z'
                if nx!='Q' and not (c=='M' and P[-2][0]=='Q'): V.append((a[0],a[1]))
        W=[V[0]] if V else []
        for v in V[1:]:
            if v!=W[-1]: W.append(v)
        if len(W)>1 and W[0]==W[-1]: W.pop()
        out.append((part,W))
    return out
def polyset(rings):
    """even-odd assembling: rings=list of vertex lists -> list of (polygon, [ring idx])"""
    P=[Polygon(r) for r in rings]; P=[p if p.is_valid else make_valid(p) for p in P]
    o=sorted(range(len(P)),key=lambda i:-P[i].area); par={}; depth={}
    from shapely.strtree import STRtree
    T=STRtree(P)
    for i in o:
        pt=P[i].representative_point(); c=[j for j in T.query(pt) if j!=i and P[j].area>P[i].area and P[j].contains(pt)]
        depth[i]=len(c); par[i]=min(c,key=lambda j:P[j].area) if c else None
    res=[]
    for i in o:
        if depth[i]%2==0:
            h=[j for j in o if par[j]==i and depth[j]%2==1]; g=P[i]
            if h: g=g.difference(unary_union([P[j] for j in h]))
            res.append((g,[i]+h))
    return res
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    if hasattr(g,'geoms'): return [p for q in g.geoms for p in polys(q)]
    return []
def lines(g):
    if g is None or g.is_empty: return []
    if g.geom_type in('LineString','LinearRing'): return [g]
    if g.geom_type=='Polygon': return [g.exterior]+list(g.interiors)
    if hasattr(g,'geoms'): return [p for q in g.geoms for p in lines(q)]
    return []
