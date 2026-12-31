"""data/geometry.json <-> shapely.
One ring or line per row, "x,y x,y ..." in map units, so that a changed border shows up as a few changed rows.
  G      owner -> polygons (first ring: outline, further rings: holes)
  dep    lines round dependencies: (names of both sides, owner, points)
  riv    borders that follow a river: (name, owner or None, points)
  zone, canal   Panama Canal Zone and the canal
  jingjin_zone, jingjin   the ground held jointly by five powers from Peking to the sea, and its axis, the railway, which is not drawn (jingjin.py)
  EA     named points used by townmarks.py
save() refuses outlines that cross themselves once rounded, and leaves the old file alone until the new one is complete. $GEOMETRY_JSON names another file to work on (geometry.py)."""
import json,os
from shapely.geometry import Polygon,MultiPolygon
from shapely.validation import explain_validity
from paths import repo
FILE=os.environ.get('GEOMETRY_JSON') or repo('data/geometry.json'); ND=6
SOURCES='Country outlines: MapChart (mapchart.net), CC BY-SA 4.0. Corrected frontiers: Natural Earth 1:10m (public domain). Chinese provinces and prefectures of 1911: CHGIS V5 and V6 (Harvard and Fudan), academic and non-commercial use. Course of the Whangpoo, northern frontier of Greece and limits of Olivenza: OpenStreetMap contributors (ODbL).'
polys=lambda g:[g] if g.geom_type=='Polygon' else [p for p in g.geoms if p.geom_type=='Polygon']
def num(v): t=('%.*f'%(ND,v)).rstrip('0').rstrip('.'); return '0' if t=='-0' else t
def pack(L): return ' '.join(num(p[0])+','+num(p[1]) for p in L)
def unpack(s): return [tuple(float(v) for v in p.split(',')) for p in s.split()]
def crossed(G):
    """outlines that are no longer valid when read back from the file: (owner, number, where)"""
    back=lambda r:unpack(pack(list(r.coords)[:-1])); P=[(k,i,Polygon(back(p.exterior),[back(h) for h in p.interiors])) for k,g in G.items() for i,p in enumerate(polys(g))]
    return [(k,i,explain_validity(p)) for k,i,p in P if not p.is_valid]
def save(F,f=FILE):
    bad=crossed(F['G']); assert not bad,('轮廓取整后自交',bad)
    J=lambda v:json.dumps(v,ensure_ascii=False); o=['{','"sources": %s,'%J(SOURCES),'"owners": {']; keys=list(F['G'])
    for k in keys:
        o.append('%s: ['%J(k)); P=polys(F['G'][k])
        for i,p in enumerate(P):
            R=[pack(list(r.coords)[:-1]) for r in [p.exterior]+list(p.interiors)]
            o.append(' ['+',\n  '.join(J(r) for r in R)+']'+(',' if i<len(P)-1 else ''))
        o.append(']'+(',' if k!=keys[-1] else ''))
    o.append('},')
    for name,key in(('dependency_lines','dep'),('river_lines','riv')):
        o.append('"%s": ['%name); o.append(',\n'.join(' [%s, %s, %s]'%(J(n),J(w),J(pack(L))) for n,w,L in F[key])); o.append('],')
    o.append('"canal_zone": %s,'%J(pack(list(F['zone'].exterior.coords)[:-1]))); o.append('"canal": %s,'%J(pack(F['canal'])))
    o.append('"jingjin_zone": %s,'%J(pack(list(F['jingjin_zone'].exterior.coords)[:-1])))
    o.append('"jingjin": %s,'%J(pack(F['jingjin'])))
    E={k:v for k,v in F['EA'].items() if isinstance(v,(tuple,list)) and len(v)==2 and all(isinstance(q,(int,float)) for q in v)}
    o.append('"points": {'+', '.join('%s: %s'%(J(k),J(pack([v]))) for k,v in E.items())+'}'); o.append('}')
    with open(f+'.tmp','w',encoding='utf-8',newline='\n') as h: h.write('\n'.join(o)+'\n')
    os.replace(f+'.tmp',f)
def load(f=FILE):
    with open(f,encoding='utf-8') as h: D=json.load(h)
    G={}
    for k,P in D['owners'].items():
        P=[Polygon(unpack(r[0]),[unpack(q) for q in r[1:]]) for r in P]; G[k]=P[0] if len(P)==1 else MultiPolygon(P)
    return dict(G=G,dep=[(n,o,unpack(L)) for n,o,L in D['dependency_lines']],riv=[(n,o,unpack(L)) for n,o,L in D['river_lines']],
                jingjin_zone=Polygon(unpack(D['jingjin_zone'])),jingjin=unpack(D['jingjin']),
                zone=Polygon(unpack(D['canal_zone'])),canal=unpack(D['canal']),EA={k:unpack(v)[0] for k,v in D['points'].items()})
