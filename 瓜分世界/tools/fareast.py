"""the far east of Asia drawn where it lies. East of about 150 degrees the base map bends the land more and more to the north-west, by some 28 units at Bering Strait, where it
also cut the tip of Chukotka off and set it at the other edge of the sheet. From 147°E the land is taken anew from Natural Earth (geoall.far says where it lies, and towns go by the same
rule); the Arctic coast, which the base map leaves off the top of the sheet from the Lena eastwards, is drawn too. The Kurils are redrawn with it and stay Japanese. Writes back data/geometry.json"""
import numpy as np
from shapely.geometry import Polygon,Point,box
from shapely import affinity
from shapely.ops import unary_union
from shapely import make_valid
import geomio
from geoall import far,SEAM
from lib import polys
from ne import c0
X=lambda lo:float(far(lo,62)[0][0])
# where Natural Earth takes over: all the land from the seam eastwards, and the northern coast from 127°E (where it lies above the top of the sheet)
REGION=unary_union([box(X(SEAM),-60,1600,150),box(X(127),-60,1600,30)])
def land(a3,keep,beyond=False,within=None,least=.25):
    out=[]
    for p in polys(c0()[a3]):
        rings=[np.array(r.coords)[:,:2] for r in [p.exterior,*p.interiors]]
        if beyond and rings[0][:,0].max()<-160: rings=[c+[360,0] for c in rings]      # the tip of Chukotka lies beyond 180°
        if not keep(rings[0]): continue
        q=Polygon(far(rings[0][:,0],rings[0][:,1]),[far(c[:,0],c[:,1]) for c in rings[1:]])
        q=q.simplify(.12)
        if q.area>least: out.append(make_valid(q))
    return unary_union(out).intersection(within or REGION.buffer(.8,join_style=2))
def redraw(G):
    kuril=lambda c:144<c[:,0].mean()<157 and c[:,1].max()<51
    # from Iturup to Shumshu; Kunashiri, under the shoulder of Hokkaido, stays as drawn
    far_kurils=box(X(146.7),90,X(157.5),175)
    jp=land('RUS',lambda c:146.7<c[:,0].mean()<157 and c[:,1].max()<51,beyond=True,within=box(X(146.7)-1,90,X(157.5),175),least=.08)   # the middle Kurils are tiny
    ru=land('RUS',lambda c:c[:,0].max()>127 and not kuril(c),beyond=True)
    us=land('USA',lambda c:c[:,0].min()>160)                                           # Attu and its neighbours
    others=unary_union([g for o,g in G.items() if o not in('RU','US','JP')]+[G['JP'].difference(far_kurils)])
    attu=Point(far(173.2,52.87)[0])
    us=unary_union([affinity.scale(p,1.8,1.8,origin='centroid') if p.distance(attu)<1.5 and p.area>1 else p for p in polys(us)])
    ru=ru.difference(others.intersection(box(X(127),-60,1600,200)).buffer(.05))
    west=box(-60,-60,30,40)                                                           # the tip that was on the left edge
    tidy=lambda g:unary_union([p for p in polys(unary_union(g).buffer(0)) if p.area>.05])
    G['RU']=tidy([G['RU'].difference(unary_union([REGION,west])),ru])
    G['US']=tidy([G['US'].difference(box(X(160),-60,1600,150)),us])
    G['JP']=tidy([G['JP'].difference(far_kurils),jp])
def check(G):
    e=max(p.bounds[2] for p in polys(G['RU'])); assert 1436<e<1443,('楚科奇的东端应在图右缘',e)
    assert not any(p.bounds[0]<60 and p.bounds[1]<40 for p in polys(G['RU'])),'图左缘不应再有楚科奇'
    # American land east of 180° is kept in the coordinates of the left edge and goes round only in the drawing: there must be none of it here too
    assert not any(p.bounds[0]>X(180) for p in polys(G['US'])),'阿留申、圣劳伦斯在右缘另画了一份'
    assert G['US'].contains(Point(far(173.2,52.87)[0])),'阿图岛应在美国名下、原经纬度上'
    return round(e,1)
if __name__=='__main__':
    F=geomio.load(); redraw(F['G']); print('far east drawn, Chukotka reaches',check(F['G'])); geomio.save(F)
