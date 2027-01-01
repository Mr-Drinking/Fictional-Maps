"""Japan's small southern islands drawn where they lie. The base map makes Okinawa more than ten times its size, stretching it to the south-west, leaves out the Sakishima
group and the Senkaku altogether, and shows the Bonin and Volcano islands as one slab that is none of them. All are taken anew from Natural Earth (Sekibi, which it lacks,
is a dot), each somewhat larger than life about its own centre so that it can be seen; those that would then run together are eased apart. Tanegashima and Yakushima stay as the
base map has them, beside its Kyushu, which reaches further south than the true one. Writes back data/geometry.json"""
import math
from shapely.geometry import Polygon,MultiPolygon,Point,box
from shapely import affinity,make_valid
import geomio
from geoall import geo,apply,base,rbf,region,PJ,AFF
from lib import polys
from ne import c0
WATER=.32                       # the least water between two pieces of land (south.py)
# name: (box on the map in which every island of the group lies wholly, and nothing else of Japan; linear enlargement; lon, lat, least size on the map)
GROUPS=dict(
 南西=(box(1170,229,1210,254),1.6,{'奄美大岛':(129.43,28.31,0),'德之岛':(128.95,27.79,0),'冲永良部岛':(128.60,27.40,.45),'冲绳岛':(127.97,26.50,0),
        '久米岛':(126.76,26.35,.45),'宫古岛':(125.33,24.78,0),'石垣岛':(124.20,24.43,0),'西表岛':(123.82,24.33,0),'与那国岛':(122.98,24.46,.25),
        '鱼钓岛':(123.527,25.766,.3),'久场岛':(123.672,25.929,.18),'大正岛':(124.56,25.92,.18)}),
 小笠原=(box(1238,228,1264,258),1.6,{'父岛':(142.22,27.07,1.4),'母岛':(142.15,26.67,.8),'北硫黄岛':(141.29,25.44,.25),'硫黄岛':(141.32,24.77,.8)}))
def at(lo,la):
    """geo() without its rounding to hundredths, which flattens an islet to a line"""
    r=region(lo,la)
    if r in AFF: return apply(r,lo,la)
    p=base(PJ[r],[lo],[la])[0]; dx,dy=rbf(r,lo,la); return p[0]+dx,p[1]+dy
def outline(N,lo,la,least):
    """the Natural Earth island at that place on the map; a round dot where it has none"""
    q=min(N,key=lambda p:p.distance(Point(lo,la)))
    if q.distance(Point(lo,la))>.02: return Point(geo(lo,la)).buffer((least/math.pi)**.5,quad_segs=3)
    return max(polys(make_valid(Polygon([at(a,b) for a,b in q.exterior.coords]))),key=lambda u:u.area)
def apart(P):
    """ease apart the islands that lie closer than WATER, the smaller of each pair giving more way"""
    for _ in range(500):
        still=True
        for i in range(len(P)):
            for j in range(i+1,len(P)):
                if P[i].distance(P[j])>=WATER: continue
                a,b=P[i].centroid,P[j].centroid; d=math.dist(a.coords[0],b.coords[0]); ux,uy=(b.x-a.x)/d,(b.y-a.y)/d; w=P[j].area/(P[i].area+P[j].area); still=False
                P[i]=affinity.translate(P[i],-.06*w*ux,-.06*w*uy); P[j]=affinity.translate(P[j],.06*(1-w)*ux,.06*(1-w)*uy)
        if still: return P
    raise AssertionError('岛分不开')
def islands(grow,isles):
    N=polys(c0()['JPN']); P=[]
    for lo,la,least in isles.values():
        p=outline(N,lo,la,least); k=max(grow,(least/p.area)**.5); p=affinity.scale(p,k,k,origin='centroid')
        p=p.buffer(.12,quad_segs=4).buffer(-.12,quad_segs=4).simplify(.05); P.append(Polygon(max(polys(p),key=lambda u:u.area).exterior))
    return apart(P)
def redraw(F):
    for n,(B,grow,isles) in GROUPS.items():
        P=polys(F['G']['JP']); old=[i for i,p in enumerate(P) if B.contains(p)]; assert old,n
        new=islands(grow,isles); assert all(B.contains(p) for p in new),(n,'出框')
        keep=[p for i,p in enumerate(P) if i not in old]; k=old[0]
        F['G']['JP']=MultiPolygon(keep[:k]+new+keep[k:])
def check(G):
    out={}
    for n,(B,_,isles) in GROUPS.items():
        P=[p for p in polys(G['JP']) if B.contains(p)]; assert len(P)==len(isles),(n,len(P),len(isles))
        for t,(lo,la,_) in isles.items(): assert min(p.centroid.distance(Point(geo(lo,la))) for p in P)<2,(t,'应在原位置')
        out[n]=len(P)
    assert G['JP'].distance(Point(geo(127.68,26.21)))<.1,'那霸应在冲绳岛上'
    return out
if __name__=='__main__':
    F=geomio.load(); redraw(F); print("Japan's small islands drawn:",check(F['G'])); geomio.save(F)
