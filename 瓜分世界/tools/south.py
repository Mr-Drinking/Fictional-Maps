"""the south drawn where it lies. The base map squeezes South America more and more south of about 36°S, so that Cape Horn stands some 6 degrees too far north, and it sets New
Zealand some 8 degrees north of its place. Both are taken anew from Natural Earth: South America from 36.5°S with the Falklands and South Georgia (towns go by the same rule, geoall.geo),
and the whole of New Zealand. The frontier between La Plata and Chile follows the new ground. Writes back data/geometry.json"""
import numpy as np
from shapely.geometry import Polygon,MultiPolygon,Point,box,LineString
from shapely import affinity
from shapely.ops import unary_union
from shapely import make_valid
import geomio
from geoall import PJ,base,rbf,geo,cone,south_pacific,CONE
from lib import polys,lines
from ne import c0,shared
# where Natural Earth takes over in South America, as a height on the base map; the region reaches east to take in South Georgia
EDGE=float(base(PJ['SAmerica'],[-62],[CONE[0]])[0][1])
CONE_BOX=box(300,EDGE,620,700)
NZ_BOX=box(1340,440,1405,600)          # the New Zealand of the base map lies wholly in here, and nothing else does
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
def redraw(F):
    G=F['G']; near=lambda lo0,lo1,la0,la1:lambda r:lo0<r[:,0].mean()<lo1 and la0<r[:,1].mean()<la1
    es=unary_union(coasts(shapes('CHL',south_america,near(-80,-60,-57,-30))+shapes('ARG',south_america,near(-75,-50,-57,-30))+shapes('SPI',south_america)))
    gb=unary_union(coasts(shapes('FLK',south_america))+coasts(shapes('SGS',south_america,near(-39,-35,-56,-53)),grow=1.4))
    nz=unary_union(coasts(shapes('NZL',south_pacific,near(165,179,-48,-34)),.15))
    join=CONE_BOX.buffer(.8,join_style=2)
    G['ES']=replace(G['ES'],CONE_BOX,es.intersection(join))
    Q=polys(G['ES']); i=max(range(len(Q)),key=lambda k:Q[k].area); m=max(polys(evened(Q[i])),key=lambda p:p.area)
    G['ES']=MultiPolygon(Q[:i]+[m]+Q[i+1:])
    G['GB']=replace(G['GB'],unary_union([CONE_BOX,NZ_BOX]),gb.intersection(join),nz)
    frontier(F,max(polys(G['ES']),key=lambda p:p.area))
# a few places that must stand on their new ground: lon, lat, owner
ASHORE={'火地岛':(-68.0,-54.2,'ES'),'蓬塔阿雷纳斯':(-71.0,-53.2,'ES'),'巴塔哥尼亚':(-69.5,-48.0,'ES'),'潘帕斯':(-64.0,-37.0,'ES'),'西福克兰':(-60.0,-51.8,'GB'),'东福克兰':(-58.6,-51.7,'GB'),
        '南岛':(170.5,-44.2,'GB'),'北岛':(175.6,-38.8,'GB'),'斯图尔特岛':(167.9,-47.0,'GB')}
# the strait, the Beagle channel and the Chacao channel are open
ISLAND={'火地岛':(-68.0,-54.2),'奇洛埃':(-73.9,-42.6)}
PORTS={'乌斯怀亚':(-68.3,-54.8),'蓬塔阿雷纳斯':(-70.92,-53.16)}
def check(G):
    for n,(lo,la,o) in ASHORE.items():
        p=Point(geo(lo,la)); assert G[o].contains(p),(n,'应在',o,p.coords[0])
    foot=max(p.bounds[3] for p in polys(G['ES'])); want=geo(-67.3,-55.95)[1]
    assert abs(foot-want)<1.5,('南美南端应在合恩角的纬度',foot,want)
    assert not G['GB'].intersects(box(1340,440,1405,480)),'新西兰原来的位置上还有陆地'
    piece=lambda lo,la:next(i for i,p in enumerate(polys(G['ES'])) if p.contains(Point(geo(lo,la))))
    for n,(lo,la) in ISLAND.items(): assert piece(lo,la)!=piece(-69.5,-48.0),(n,'应与大陆隔开')
    for n,(lo,la) in PORTS.items(): assert min(p.exterior.distance(Point(geo(lo,la))) for p in polys(G['ES']))<.5,(n,'应在海边')
    return round(float(foot),1)
if __name__=='__main__':
    F=geomio.load(); redraw(F); print('south drawn, South America ends at',check(F['G'])); geomio.save(F)
