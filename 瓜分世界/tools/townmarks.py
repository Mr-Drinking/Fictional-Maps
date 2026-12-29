"""joint and divided cities, then all other towns (runs inside build2.py)"""
# all towns: true positions, automatic lettering
from place import run
P1=lambda lo,la,r='EAsia': tuple(round(float(v),2) for v in ll2xy(lo,la,r))
rb=G['RU'].boundary; q=nearest_points(rb,Point(P1(116.4,39.9)))[0]; BJ=(round(q.x,2),round(q.y,2)); CT=tuple(round(v,2) for v in F['EA']['CANTON']); q=nearest_points(G['FR'].boundary,Point(P1(100.5,13.75)))[0]; BK=(round(q.x,2),round(q.y,2))
SPEC=[dict(t='北京',m=(*BJ,1.3),s=.0028,w='Bold',sub='日俄分治',duo=('RU','JP')),dict(t='广州',m=(*CT,1.12),s=.0025,w='Bold',sub='英法分治',duo=('GB','FR')),dict(t='曼谷',m=(*BK,1.12),s=.0025,w='Bold',sub='英法共管',duo=('GB','FR','v')),
 dict(t='苏伊士',m=(round(SUEZ_CITY[0],2),round(SUEZ_CITY[1],2),1.05),s=.0023,w='Bold',sub='英奥共管',duo=('GB','OT','v')),dict(t='巴拿马运河区',m=(384.6,254.9,1.05),s=.0023,w='Bold',sub='美西共管',duo=('US','ES'))]
HYD=HYDBOX(S)
GN_=[(float(a),float(b)) for a,b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="2.32"',S)]
RES=run(G,F,LAB,CF,HYD,SPEC,path_pos,extra=[LineString(sx)],nodes=GN_)
for c in RES: city(c['t'],c['k'],*c['m'],c['x'],c['y'],c['s'],round(c['s']*1030,3),c.get('sub'),tuple(c['duo']) if c.get('duo') else None,leader=c['leader'],w=c['w'],now=c.get('now'))
