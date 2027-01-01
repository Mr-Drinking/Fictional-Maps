"""geometry, last stage: the border between the dominion of Ireland and the north of the island (run.py ireland). Works on data/geometry.json itself and may be run again and again.
The act of 1914 was not put off by a war. The Ulster Volunteers would not lay down their arms, and after some years of fighting Dublin left the six counties of the north-east to the United Kingdom and was given the standing of a dominion (世界观与分歧点.md, 七).
The six counties (Antrim, Armagh, Down, Fermanagh, Londonderry, Tyrone) were on the table before August 1914: Asquith proposed to leave them out, and the conference at Buckingham Palace that July broke up over two of them, Fermanagh and Tyrone.
The line is the border of today (Natural Earth 1:10m), which has followed the limits of these counties since 1920. Only the line is new: the ground is British on both sides, a dominion to the south and west, homeland without a name of its own in the north."""
from midasia import *
from midasia import _t
from ne import c0,shared
NAME='爱尔兰|北爱尔兰'
# an inland town first; then one or more on either side of every stretch of the line, at least one for each of the six counties and for the three of Ulster that go with Dublin (Donegal, Cavan, Monaghan)
SEAT={'爱尔兰自治领':'阿斯隆 -7.94 53.42;基尔肯尼 -7.25 52.65;莱特肯尼 -7.73 54.95;卡文 -7.36 53.99;莫纳汉 -6.97 54.25;克朗斯 -7.23 54.18;卡里克马克罗斯 -6.72 53.98',
      '北爱尔兰':'奥马 -7.3 54.6;斯特拉班 -7.46 54.83;恩尼斯基林 -7.64 54.34;马拉费尔特 -6.61 54.75;安特里姆 -6.21 54.72;阿马 -6.65 54.35;班布里奇 -6.27 54.35;纽里 -6.34 54.18'}
def ireland(F):
    gb=F['G']['GB']; C=c0(); L=mp([p[:2] for p in shared(C['IRL'],C['GBR'])[0].coords]); isle=next(p for p in polys(gb) if p.contains(Point(L[len(L)//2]))); new=line(L)
    def over(p):
        """from the end of the line, in Lough Foyle or Carlingford Lough, to the coast of the base map, which cuts both less deep, and a little beyond"""
        q=onto(p,isle.exterior); d=math.dist(p,q); assert d<.7,('离岸太远',p,round(d,2)); return (q[0]+(q[0]-p[0])/d*.3,q[1]+(q[1]-p[1])/d*.3)
    new=[over(new[0])]+new+[over(new[-1])]; assert ls(new).is_simple,'界线自交'
    got=clip(new,isle); assert len(got)==1,('界线断成几截',[round(ls(l).length,1) for l in got])
    old=[i for i,e in enumerate(F['dep']) if e[0]==NAME]; at=old[0] if old else len(F['dep']); F['dep']=[e for e in F['dep'] if e[0]!=NAME]; F['dep'][at:at]=[(NAME,'GB',got[0])]; return got[0]
def check(F):
    """every town on its own side of the line"""
    gb=F['G']['GB'].intersection(box(652,98,676,124)); L=[ls(l) for n,o,l in F['dep'] if o=='GB']; FA=[f for f in polygonize(shapely.union_all([gb.boundary]+L,grid_size=.001)) if gb.contains(f.representative_point())]
    seat={k:next(f for f in FA if f.contains(_t(v)[0][1])) for k,v in SEAT.items()}; bad=[(n,k) for k,v in SEAT.items() for n,p in _t(v) if not seat[k].contains(p)]
    assert seat['爱尔兰自治领'] is not seat['北爱尔兰'],'爱尔兰与北爱尔兰之间没有界线'; assert not bad,('城镇落在界线的另一侧',bad); return {k:round(f.area,1) for k,f in seat.items()}
if __name__=='__main__':
    F=geomio.load(); L=ireland(F); print(NAME,len(L),round(ls(L).length,1),L[0],L[-1]); print(check(F)); geomio.save(F); print('written')
