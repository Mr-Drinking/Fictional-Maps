"""CHGIS V5: provinces of 1911 (lon/lat)"""
from paths import repo
import re
from shapely.geometry import Polygon
from shapely import make_valid
from shapely.ops import unary_union
def crd(s): return [tuple(float(v) for v in p.split(',')[:2]) for p in s.split()]
def polyg(b):
    out=[]
    for p in re.findall(r'<Polygon>(.*?)</Polygon>',b,re.S):
        o=re.search(r'<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>',p,re.S); inn=re.findall(r'<innerBoundaryIs>(.*?)</innerBoundaryIs>',p,re.S); H_=[]
        for i in inn: H_+=[crd(c) for c in re.findall(r'<coordinates>(.*?)</coordinates>',i,re.S)]
        c=crd(o.group(1))
        if len(c)>=4: g=Polygon(c,[h for h in H_ if len(h)>=4]); out.append(g if g.is_valid else make_valid(g))
    return out
def provinces():
    t=open(repo('work/chgis/1911_province_polygons.kml'),encoding='utf-8',errors='replace').read(); R={}
    for b in re.findall(r'<Placemark.*?</Placemark>',t,re.S):
        n=re.search(r'<name>([^<]*)</name>',b).group(1); g=polyg(b)
        if g: R.setdefault(n,[]).extend(g)
    return {k:unary_union(v) for k,v in R.items()}
