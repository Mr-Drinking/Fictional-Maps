"""Peking, Tientsin and the way from there to the sea, held jointly by five powers. Cut out of Japanese North China; works on data/geometry.json itself and may be run again and again (run.py jingjin).
Who: Britain, France, Germany, Russia and Japan, the five-power group of the Reorganization Loan of 26 April 1913 (the American group had withdrawn in March). Eleven powers signed the Boxer Protocol, so it is the loan that names these five.
  It is secured on the salt revenue of China (articles 4 and 5; MacMurray, Treaties and Agreements, no. 1913/5) and runs for 47 years (article 9), to 1960. It pledges revenue and gives no ground.
Where: the ground comes from the Boxer Protocol of 7 September 1901. By article 9, to keep "open communication between the capital and the sea", the powers occupy twelve points, all on the railway from Peking to Shanhaikwan,
  with authority "along the railway to the extent of 2 miles on either side" (note of the powers, 2 August 1901; FRUS 1901, Affairs in China, doc. 168).
So the strip follows the railway by Tientsin to the mouth of the Peiho and on to Shanhaikwan, where the Great Wall and Manchuria begin. The shore it cuts off, between the railway and the gulf, goes with it: these are the Changlu salt pans, part of what the loan is secured on."""
from shapely.geometry import Point,Polygon,MultiPolygon,LineString
from shapely.ops import split,unary_union,linemerge
import geomio
from geoall import geo
from geomio import polys
# the course of the railway, the axis of the joint ground: name, lon, lat, correction in map units (neither the line nor its stations are drawn, only 北京, 天津 and 山海关 as towns; the head of the gulf is drawn a little too far west on the base map, so places on the shore move inland)
LINE=[('北京',116.40,39.90,(0,0)),('黄村',116.34,39.75,(0,0)),('廊坊',116.68,39.52,(0,0)),('杨村',117.05,39.37,(0,0)),('天津',117.20,39.13,(0,0)),
      ('军粮城',117.44,39.05,(-.2,-.1)),('塘沽',117.65,39.02,(-.45,-.18)),('北塘',117.72,39.11,(-.45,-.12)),('芦台',117.83,39.33,(-.17,-.1)),('唐山',118.18,39.63,(0,0)),
      ('滦州',118.70,39.74,(0,0)),('昌黎',119.16,39.71,(0,0)),('北戴河',119.42,39.83,(-.35,-.12)),('秦皇岛',119.60,39.92,(-.22,-.25)),('山海关',119.78,40.01,(-.17,-.12))]
HALF=.6          # half the width in map units: about 14 km, where the treaty has 2 miles (.14), or nothing could be seen on a sheet of the world
WALL='华北|满洲'
def at(n): _,lo,la,(dx,dy)=next(p for p in LINE if p[0]==n); x,y=geo(lo,la); return round(x+dx,2),round(y+dy,2)
def jingjin(F):
    G=F['G']; line=[at(n) for n,*_ in LINE]; P=polys(G['JP'])
    if F.get('jingjin_zone') is not None:          # first give the old strip back; the mainland keeps its place in the list
        z=F['jingjin_zone']; back=[p for p in P if p.distance(z)<.001]; big=max(back,key=lambda p:p.area); whole=unary_union(back+[z]); assert whole.geom_type=='Polygon'
        P=[whole if p is big else p for p in P if p is big or not any(p is q for q in back)]
    i=next(i for i,p in enumerate(P) if p.contains(Point(line[0]))); land=P[i]; assert land.contains(LineString(line)),'通道有一段在海里'
    wall=next(L for n,o,L in F['dep'] if n==WALL); (a,b),(c,d)=wall[-2:]; wall=LineString([*wall,(c+(c-a)*2,d+(d-b)*2)])          # on past the shore, so that it cuts right through
    keep=lambda g:next(p for p in polys(g) if p.contains(Point(at('天津'))))
    zone=keep(split(LineString(line).buffer(HALF).simplify(.01),wall)); zone=keep(zone.intersection(land,grid_size=.000001))
    rest=sorted(polys(land.difference(zone,grid_size=.000001)),key=lambda p:-p.area); zone=unary_union([zone]+rest[1:]); assert zone.geom_type=='Polygon' and not zone.interiors          # with the salt coast south of the railway
    P[i]=rest[0].normalize(); G['JP']=MultiPolygon(P); F['jingjin']=line; F['jingjin_zone']=zone.normalize()
    print('京津共管区',round(zone.area,2),'盐滩',[round(p.area,2) for p in rest[1:]])
def shore(F):
    """where the joint ground lies on the sea"""
    s=F['jingjin_zone'].exterior.difference(unary_union([p.buffer(.02) for g in F['G'].values() for p in polys(g) if p.distance(F['jingjin_zone'])<.1]))
    s=linemerge(s) if s.geom_type.startswith('Multi') else s; return [list(l.coords) for l in getattr(s,'geoms',[s]) if l.length>.1]
def check(F):
    z=F['jingjin_zone']; line=F['jingjin']; sea=[LineString(l) for l in shore(F)]; wall=next(LineString(L) for n,o,L in F['dep'] if n==WALL)
    assert line==[at(n) for n,*_ in LINE],'通道的走向改过，要重跑 run.py jingjin'
    assert z.is_valid and z.contains(LineString(line))
    assert all(z.intersection(p).area<1e-6 for g in F['G'].values() for p in polys(g) if p.distance(z)<.01),'共管区与单一国家的领土重叠'
    assert len(sea)==1 and all(sea[0].distance(Point(at(n)))<HALF for n in('塘沽','秦皇岛','山海关')),'共管区没有从大沽口到山海关整段临海'
    assert z.distance(wall)<.05 and not z.buffer(-.02).intersects(wall),'通道越过长城，或没有到山海关'
    return round(sea[0].length,1)
if __name__=='__main__': F=geomio.load(); jingjin(F); print('海岸长',check(F)); geomio.save(F); print('written')
