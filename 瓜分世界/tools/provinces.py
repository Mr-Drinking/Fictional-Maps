"""the 10 159 land provinces of the base map (MapChart, Hearts of Iron IV provinces): shapes, owner in the MapChart save, share of each country in the original SVG"""
import re,json
from shapely.geometry import Polygon,MultiPolygon
from shapely.validation import make_valid
from shapely.ops import unary_union
from shapely import STRtree
from svgpath import rings
from paths import repo,cached
BASE='source/mapchart_base.svg'; SAVE='source/mapchartSave__hearts_of_iron_iv_provinces__瓜分世界__28_10_2026_14_52_44.txt'; ORIG='source/瓜分世界_原版.svg'
CODE=dict(zip('大不列颠及爱尔兰联合王国 大日本帝国 法兰西共和国 俄罗斯帝国 奥匈帝国 奥斯曼帝国 比利时王国 荷兰王国 葡萄牙王国 美利坚合众国 西班牙王国 斯堪的纳维亚联邦 德意志帝国 意大利王国 瑞士'.split(),'GB JP FR RU AH OT BE NL PT US ES SC DE IT CH'.split()))
def norm(n):
    m=re.match(r'^(.*)_0*(\d+)$',n); return f'{m[1]}_{m[2]}' if m else n
def ok(r): p=Polygon(r); return p if p.is_valid else make_valid(p)
def parts(g): return [g] if g.geom_type=='Polygon' else [q for p in getattr(g,'geoms',[]) for q in parts(p)]
def _shapes():
    s=open(repo(BASE),encoding='utf-8').read(); prov={}
    for m in re.finditer(r'<path\b([^>]*)/?>',s):
        a=m.group(1); i=re.search(r'\bid="([^"]+)"',a)[1]; d=re.search(r'\bd="([^"]+)"',a)[1]
        if i=='state_borders': continue
        gs=sorted((ok(r) for r in rings(d,steps=4) if len(r)>=3),key=lambda g:-g.area); g=gs[0]
        for h in gs[1:]: g=g.difference(h) if g.contains(h.representative_point()) else g.union(h)
        P=[p for p in parts(g) if p.area>1e-5]; prov[norm(i)]=P[0] if len(P)==1 else MultiPolygon(P)          # stray lines and specks left by make_valid are dropped
    return prov
def shapes(): return cached('provinces.pkl',[BASE],_shapes)
def owner():
    """province -> country in the MapChart save ("Name_1-7" stands for seven provinces)"""
    R={}
    for g in json.load(open(repo(SAVE),encoding='utf-8'))['groups'].values():
        for p in g['paths']:
            m=re.match(r'^(.*)_(\d+)-(\d+)$',p)
            for n in([f'{m[1]}_{i}' for i in range(int(m[2]),int(m[3])+1)] if m else [norm(p)]): R[n]=CODE[g['label']]
    return R
def _build(rs):
    """even-odd: rings -> polygons"""
    P=sorted((ok(r) for r in rs if len(r)>=3),key=lambda g:-g.area); T=STRtree(P); depth=[]; out=[]
    for i,p in enumerate(P): depth.append(sum(1 for j in T.query(p.representative_point(),predicate='within') if j!=i and P[j].area>p.area))
    for i,p in enumerate(P):
        if depth[i]%2==0:
            holes=[P[j] for j in T.query(p) if depth[j]==depth[i]+1 and p.contains(P[j].representative_point())]
            out.append(p.difference(unary_union(holes)) if holes else p)
    return out
def _share():
    from lib import outlines
    I=[(p,k) for k,d in outlines().items() for p in _build(rings(d,steps=4))]; T=STRtree([p for p,k in I]); R={}
    for n,g in shapes().items():
        a={}
        for j in T.query(g):
            v=I[j][0].intersection(g).area
            if v>0: a[I[j][1]]=a.get(I[j][1],0)+v
        R[n]={k:v/g.area for k,v in a.items()}
    return R
def share():
    """province -> {country: share of its area} in the original SVG"""
    return cached('share.pkl',[BASE,ORIG],_share)
if __name__=='__main__':
    P=shapes(); O=owner(); S=share(); own={n:max(v,key=v.get) for n,v in S.items() if v}
    print(len(P),'provinces,',len(O),'in the save; not in the save:',[n for n in P if n not in O])
    print('owner in the save differs from the original SVG:',sum(O[n]!=own.get(n) for n in P if n in O))
