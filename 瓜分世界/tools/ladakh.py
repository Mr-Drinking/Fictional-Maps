"""geometry, last stage: India and Tibet between Nepal and the Kunlun (run.py ladakh). Works on data/geometry.json itself and may be run again and again.
The base map has this line up to fifty kilometres too far east and cuts off the corner of Spiti. It is drawn anew along the western border of Tibet in 1911 (CHGIS V5), the source of all other borders of China here:
Garhwal, Spiti, the bulge of Hanle, the lake of Pangong, and from there the border of Tibet and Sinkiang to the Kunlun, where Russia begins.
Only the line moves. The ground is British on both sides, and the frontier of Russia on the Kunlun, with the Aksai Chin and Raskam south of it, is left as it was.
The corner with Nepal stays where the base map has it, .7 off: the lines round Nepal are off by as much."""
from midasia import *
from midasia import _t
from chgis import provinces
NAME='印度|甘丹颇章'
LAST=(80.61,30.47); KUNLUN=(80.3,35.37)          # on the border of Tibet: the last point followed before the corner with Nepal, and the crest of the Kunlun
SEAT={'英属印度':'列城 77.58 34.16;汉勒 78.97 32.78;卡扎 78.07 32.22;西姆拉 77.17 31.1;巴德里纳特 79.49 30.74;斯利那加 74.8 34.08','甘丹颇章':'罗多克 79.7 33.4;噶大克 80.36 31.75;托林 79.8 31.48;普兰 81.18 30.29;什布奇 78.95 31.82'}
def ladakh(F):
    gb=F['G']['GB']; old=[l for n,o,l in F['dep'] if n==NAME]; west=min(old,key=lambda l:ls(l).distance(Point(geo(79.7,33.4)))); at=min(i for i,e in enumerate(F['dep']) if e[2] is west)
    top,corner=sorted((west[0],west[-1]),key=lambda p:p[1])          # where Russia begins, and where Nepal does: both stay
    ring=[p[:2] for p in max(polys(provinces()['西藏']),key=lambda p:p.area).exterior.coords]; near=lambda q:min(range(len(ring)),key=lambda i:math.dist(ring[i],q))
    a,b=near(LAST),near(KUNLUN); L=ring[min(a,b):max(a,b)+1]; L=L if a<b else L[::-1]; assert len(L)<2500,len(L)          # the short way round
    new=line([corner]+mp(L)+[top]); assert ls(new).is_simple,'界线自交'; assert ls(new).difference(gb.buffer(.05)).length<.01,'界线出了英国的地面'
    F['dep'][at]=(NAME,'GB',new); return new
def check(F):
    """every town on its own side of the line"""
    gb=F['G']['GB'].intersection(box(960,185,1052,262)); L=[ls(l) for n,o,l in F['dep'] if o=='GB']; FA=[f for f in polygonize(shapely.union_all([gb.boundary]+L,grid_size=.001)) if gb.contains(f.representative_point())]
    seat={k:next(f for f in FA if f.contains(_t(v)[0][1])) for k,v in SEAT.items()}; bad=[(n,k) for k,v in SEAT.items() for n,p in _t(v) if not seat[k].contains(p)]
    assert seat['英属印度'] is not seat['甘丹颇章'],'印藏之间没有界线'; assert not bad,('城镇落在界线的另一侧',bad); return {k:round(f.area,1) for k,f in seat.items()}
if __name__=='__main__':
    F=geomio.load(); L=ladakh(F); print(NAME,len(L),round(ls(L).length,1),L[0],L[-1]); print(check(F)); geomio.save(F); print('written')
