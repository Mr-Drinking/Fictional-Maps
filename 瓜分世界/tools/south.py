"""the south drawn where it lies. The base map squeezes South America more and more south of about 36°S, so that Cape Horn stands some 6 degrees too far north; it sets New
Zealand some 8 degrees north of its place; it draws Australia too narrow, with the south coast 3 to 4 degrees too high; and it puts Kerguelen 12 degrees north and 6 east of where
it is. All are taken anew from Natural Earth: South America from 36.5°S with the Falklands and South Georgia, and the whole of Australia, New Zealand and Kerguelen (towns go by the
same rule, geoall.geo). The frontier between La Plata and Chile follows the new ground. Writes back data/geometry.json"""
import numpy as np
from shapely.geometry import Polygon,MultiPolygon,Point,box,LineString
from shapely import affinity
from shapely.ops import unary_union,nearest_points
from shapely import make_valid
import geomio
from geoall import PJ,base,rbf,geo,apply,cone,south_pacific,CONE
from lib import polys,lines
from ne import c0,shared
# where Natural Earth takes over in South America, as a height on the base map; the region reaches east to take in South Georgia
EDGE=float(base(PJ['SAmerica'],[-62],[CONE[0]])[0][1])
CONE_BOX=box(300,EDGE,620,700)
NZ_BOX=box(1340,440,1405,600)          # the New Zealand of the base map lies wholly in here, and nothing else does
# Australia and Kerguelen, old places and new: a polygon lying wholly in one of these boxes belongs to it (New Guinea and its islands all reach further north)
# (the north-east corner is left out, Misima and its neighbours being Papuan; the small box adds the islets of Torres Strait, north of the rest)
AU_BOX=box(1132,389.5,1302,540).difference(box(1270,389,1302,402)).union(box(1246,387.5,1255,390))
KG_OLD,KG_NEW=box(984,495,999,508),box(955,548,985,568)
CHILE_LINE='拉普拉塔|智利'
def south_america(lo,la):
    d=np.array([rbf('SAmerica',a,b) for a,b in zip(lo,la)]); return base(PJ['SAmerica'],lo,la)+d*cone(la)[:,None]
def shapes(a3,at,within=lambda r:True):
    """the islands and mainlands of one Natural Earth country as map polygons, placed by at()"""
    out=[]
    for p in polys(c0()[a3]):
        rings=[np.array(r.coords)[:,:2] for r in [p.exterior,*p.interiors]]
        if within(rings[0]): out.append(make_valid(Polygon(at(rings[0][:,0],rings[0][:,1]),[at(c[:,0],c[:,1]) for c in rings[1:]])))
    return out
WATER=.32                    # the least water left between two pieces of land: two coast strokes are .29 wide together
def coasts(L,thin=.12,r=.12,least=.6,grow=1.0):
    """the land of several countries as one, evened like the base map's own coasts, the straits and sounds kept open: hairline inlets are closed and the pools that
    leaves inland filled, each piece for itself; then, the largest first, every piece is held off those before it, so that no channel closes under the coast strokes"""
    P=[]
    for p in polys(unary_union(L).buffer(.02).buffer(-.02)):
        if p.area*grow**2<=least: continue
        q=p.simplify(thin).buffer(r,quad_segs=4).buffer(-r,quad_segs=4).simplify(.05)
        for u in polys(q):
            u=Polygon(u.exterior,[h for h in u.interiors if Polygon(h).area>3])
            P.append(u if grow==1 else affinity.scale(u,grow,grow,origin='centroid'))
    done=[]; held=Polygon()
    for p in sorted(P,key=lambda p:-p.area):
        new=[u for u in polys(p.difference(held)) if u.area>least]
        done+=new; held=unary_union([held]+[u.buffer(WATER,quad_segs=4) for u in new])
    return done
# islands the base map showed that coasts() is too coarse to keep: Natural Earth country -> (lon, lat, size on the map as the base map drew it)
SMALL=dict(
 AUS=[(142.19,-10.68,.13),(142.27,-10.20,.09),(136.64,-11.25,.95),(136.36,-11.58,.11),(136.19,-13.76,.28),(137.03,-15.72,.31),(139.50,-17.06,.16),
      (125.16,-14.55,.28),(115.40,-20.77,.46),(153.39,-27.20,.28),(147.30,-43.38,.30)],
 NZL=[(175.44,-36.21,.75)],                                                                   # Great Barrier
 CHL=[(-74.70,-43.61,.19),(-74.06,-43.85,.57),(-73.69,-44.03,.23),(-73.95,-44.15,.20),(-74.00,-44.23,.33),(-74.00,-44.39,.22)],      # Guafo and the Guaitecas
 FLK=[(-60.11,-51.33,.15)])                                                                   # Saunders
def islets(a3,at,land):
    """the islands of SMALL: each the Natural Earth island at that place, no smaller than the base map drew it; one that would close up with the land already there is set
    a little off it"""
    N=polys(c0()[a3]); out=[]; held=land.buffer(WATER,quad_segs=4)
    for lo,la,size in SMALL[a3]:
        q=min(N,key=lambda p:p.distance(Point(lo,la))); assert q.distance(Point(lo,la))<.05,('此处无岛',a3,lo,la)
        c=np.array(q.exterior.coords)[:,:2]; p=max(polys(make_valid(Polygon(at(c[:,0],c[:,1]))).simplify(.04)),key=lambda u:u.area)
        k=max(1,(size/p.area)**.5); p=affinity.scale(p,k,k,origin='centroid')
        for _ in range(12):
            if p.difference(held).area>.85*p.area: break
            m=p.centroid; n=nearest_points(land.boundary,m)[0]; s=-1 if land.contains(m) else 1; d=np.hypot(m.x-n.x,m.y-n.y) or 1
            p=affinity.translate(p,.1*s*(m.x-n.x)/d,.1*s*(m.y-n.y)/d)
        u=max(polys(p.difference(held)),key=lambda u:u.area); assert u.area>.05,('小岛被大陆盖住',a3,lo,la)
        out.append(u); held=held.union(u.buffer(WATER,quad_segs=4))
    return out
def evened(g):
    """the little steps where the base map's coast meets Natural Earth's, along the edge, smoothed away"""
    band=box(300,EDGE-2.2,620,EDGE+2.2); z=g.buffer(1.2,quad_segs=6).buffer(-1.2,quad_segs=6).buffer(-.5,quad_segs=6).buffer(.5,quad_segs=6)
    return unary_union([g.difference(band),z.intersection(band)]).buffer(0)
def replace(g,out,*new):
    """take everything inside the box out of country g and set the new land in; polygons that neither reach into the box stay exactly as they were"""
    P=polys(g); hit=[i for i,p in enumerate(P) if p.intersects(out)]; assert hit
    z=unary_union([P[i] for i in hit]).difference(out); z=[p for p in polys(unary_union([z,*new]).buffer(0)) if p.area>.05]
    keep=[p for i,p in enumerate(P) if i not in hit]; k=hit[0]
    return MultiPolygon(keep[:k]+z+keep[k:])
def frontier(F,land):
    """the line between La Plata and Chile: as before down to the edge, thence the frontier of Chile and Argentina (Natural Earth), down to the eastern mouth of the Strait"""
    k=next(i for i,d in enumerate(F['dep']) if d[0]==CHILE_LINE); n,o,old=F['dep'][k]
    C=c0()
    # Natural Earth holds the Southern Patagonian Ice Field (SPI) apart from both, so the frontier comes in two lengths, north and south of it
    part=[np.array(q.coords)[:,:2] for q in shared(C['CHL'],C['ARG'])[:2]]; part=[c if c[0,1]>c[-1,1] else c[::-1] for c in part]
    c=np.concatenate(sorted(part,key=lambda c:-c[0,1]))                      # north to south
    new=[tuple(p) for p in south_america(c[:,0],c[:,1]) if p[1]>EDGE+2]
    l=LineString([p for p in old if p[1]<EDGE-2]+new).simplify(.12)
    z=max(lines(l.intersection(land.buffer(.05))),key=lambda q:q.length)
    assert Point(z.coords[-1]).distance(Point(new[-1]))<1,('智利界应一直画到麦哲伦海峡东口',z.coords[-1],new[-1])
    F['dep'][k]=(n,o,[tuple(p) for p in z.coords])
def unwarp(pts):
    """lon, lat of points on the Australia of the base map, by undoing the local fit that used to place its towns (data/projection_local.json)"""
    out=[]
    for x,y in pts:
        q=np.array([135.,-25.])
        for _ in range(20):
            f=lambda v:np.array(apply('Australia',v[0],v[1])); r=f(q)-(x,y); J=np.c_[(f(q+(.01,0))-f(q))/.01,(f(q+(0,.01))-f(q))/.01]; q=q-np.linalg.solve(J,r)
        assert np.hypot(*(np.array(apply('Australia',*q))-(x,y)))<1e-3,(x,y); out.append(q)
    return np.array(out)
def australia(g,new):
    """put the new Australia in the place of the old. The salt lakes are those of the base map (Natural Earth's countries have none): carried along on the first run, kept after it"""
    P=polys(g); old=[p for p in P if AU_BOX.contains(p)]; main=max(old,key=lambda p:p.area); m=max(new,key=lambda p:p.area)
    moved=max(abs(a-b) for a,b in zip(main.bounds,m.bounds))<2.5
    lakes=[]
    for h in main.interiors:
        c=np.array(h.coords)
        if not moved: q=unwarp(c); c=south_pacific(q[:,0],q[:,1])
        lakes.append(Polygon(c).buffer(0))
    m2=m.difference(unary_union([l for l in lakes if m.buffer(-.3).contains(l)]))
    assert len(m2.interiors)>=len(lakes),('盐湖应都在内陆',len(m2.interiors),len(lakes))
    return MultiPolygon([p for p in P if not AU_BOX.contains(p)]+[m2]+[p for p in new if p is not m])
def redraw(F):
    G=F['G']; near=lambda lo0,lo1,la0,la1:lambda r:lo0<r[:,0].mean()<lo1 and la0<r[:,1].mean()<la1
    es=unary_union(coasts(shapes('CHL',south_america,near(-80,-60,-57,-30))+shapes('ARG',south_america,near(-75,-50,-57,-30))+shapes('SPI',south_america)))
    gb=unary_union(coasts(shapes('FLK',south_america))+coasts(shapes('SGS',south_america,near(-39,-35,-56,-53)),grow=1.4))
    nz=unary_union(coasts(shapes('NZL',south_pacific,near(165,179,-48,-34)),.15))
    es=unary_union([es,*islets('CHL',south_america,es)]); gb=unary_union([gb,*islets('FLK',south_america,gb)]); nz=unary_union([nz,*islets('NZL',south_pacific,nz)])
    join=CONE_BOX.buffer(.8,join_style=2)
    G['ES']=replace(G['ES'],CONE_BOX,es.intersection(join))
    Q=polys(G['ES']); i=max(range(len(Q)),key=lambda k:Q[k].area); m=max(polys(evened(Q[i])),key=lambda p:p.area)
    G['ES']=MultiPolygon(Q[:i]+[m]+Q[i+1:])
    G['GB']=replace(G['GB'],unary_union([CONE_BOX,NZ_BOX]),gb.intersection(join),nz)
    frontier(F,max(polys(G['ES']),key=lambda p:p.area))
    au=coasts(shapes('AUS',south_pacific,near(112,154.5,-44.5,-10)))
    G['GB']=australia(G['GB'],au+islets('AUS',south_pacific,unary_union(au)))
    kg=coasts(shapes('ATF',south_pacific,near(67,72,-51,-47)))
    G['FR']=MultiPolygon([p for p in polys(G['FR']) if not(KG_OLD.contains(p) or KG_NEW.contains(p))]+kg)
# a few places that must stand on their new ground: lon, lat, owner
ASHORE={'火地岛':(-68.0,-54.2,'ES'),'蓬塔阿雷纳斯':(-71.0,-53.2,'ES'),'巴塔哥尼亚':(-69.5,-48.0,'ES'),'潘帕斯':(-64.0,-37.0,'ES'),'西福克兰':(-60.0,-51.8,'GB'),'东福克兰':(-58.6,-51.7,'GB'),
        '南岛':(170.5,-44.2,'GB'),'北岛':(175.6,-38.8,'GB'),'斯图尔特岛':(167.9,-47.0,'GB'),
        '珀斯':(116.3,-32.0,'GB'),'约克角半岛':(142.5,-12.0,'GB'),'悉尼':(150.8,-33.8,'GB'),'墨尔本':(145.0,-37.6,'GB'),'塔斯马尼亚':(146.5,-42.0,'GB'),'凯尔盖朗':(69.4,-49.3,'FR')}
# the strait, the Beagle channel and the Chacao channel are open
ISLAND={'火地岛':(-68.0,-54.2),'奇洛埃':(-73.9,-42.6)}
PORTS={'乌斯怀亚':(-68.3,-54.8),'蓬塔阿雷纳斯':(-70.92,-53.16)}
def check(G):
    for n,(lo,la,o) in ASHORE.items():
        p=Point(geo(lo,la)); assert G[o].contains(p),(n,'应在',o,p.coords[0])
    foot=max(p.bounds[3] for p in polys(G['ES'])); want=geo(-67.3,-55.95)[1]
    assert abs(foot-want)<1.5,('南美南端应在合恩角的纬度',foot,want)
    assert not G['GB'].intersects(box(1340,440,1405,480)),'新西兰原来的位置上还有陆地'
    assert not G['FR'].intersects(KG_OLD),'凯尔盖朗原来的位置上还有陆地'
    for a3,o,at in(('AUS','GB',south_pacific),('NZL','GB',south_pacific),('FLK','GB',south_america),('CHL','ES',south_america)):
        for lo,la,_ in SMALL[a3]: assert G[o].distance(Point(at([lo],[la])[0]))<.35,('原图上有的小岛不见了',a3,lo,la)
    au=max((p for p in polys(G['GB']) if AU_BOX.contains(p)),key=lambda p:p.area)
    for lo,la,i,want in((113.2,-26.0,0,'西'),(153.6,-28.6,2,'东')): assert abs(au.bounds[i]-geo(lo,la)[0])<1.5,('澳大利亚%s端应在原经度'%want,au.bounds[i],geo(lo,la)[0])
    assert not au.contains(Point(geo(146.5,-42.0))),'巴斯海峡应是通的'
    piece=lambda lo,la:next(i for i,p in enumerate(polys(G['ES'])) if p.contains(Point(geo(lo,la))))
    for n,(lo,la) in ISLAND.items(): assert piece(lo,la)!=piece(-69.5,-48.0),(n,'应与大陆隔开')
    for n,(lo,la) in PORTS.items(): assert min(p.exterior.distance(Point(geo(lo,la))) for p in polys(G['ES']))<.5,(n,'应在海边')
    return round(float(foot),1)
if __name__=='__main__':
    F=geomio.load(); redraw(F); print('south drawn, South America ends at',check(F['G'])); geomio.save(F)
