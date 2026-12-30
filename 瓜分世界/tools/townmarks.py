"""joint and divided cities, then all other towns (runs inside build2.py)"""
# all towns: true positions, automatic lettering
from place import run
from towns import SUB_DX
P1=lambda lo,la,r='EAsia': tuple(round(float(v),2) for v in ll2xy(lo,la,r))
BJ,TJ=F['jingjin'][0],F['jingjin'][-1]
q=nearest_points(G['GB'].boundary.intersection(G['JP'].buffer(.02)),Point(P1(121.47,31.23)))[0]; SHA=(round(q.x,2),round(q.y,2)); CT=tuple(round(v,2) for v in F['EA']['CANTON']); q=nearest_points(G['FR'].boundary,Point(P1(100.5,13.75)))[0]; BK=(round(q.x,2),round(q.y,2))
SPEC=[dict(t='北京',m=(*BJ,1.34),s=.0027,w='Bold',sub='五国共管',fix=(BJ[0]+8.25,BJ[1]-.75),five=JINGJIN_POWERS),
 dict(t='天津',m=(*TJ,1.12),s=.0024,w='Bold',fix=(BJ[0]+8.25,TJ[1]+1.24),five=JINGJIN_POWERS),
 dict(t='上海',m=(*SHA,1.12),s=.0025,w='Bold',sub='英日分治',duo=('GB','JP')),dict(t='广州',m=(*CT,1.12),s=.0025,w='Bold',sub='英法分治',duo=('GB','FR')),dict(t='曼谷',m=(*BK,1.12),s=.0025,w='Bold',sub='英法共管',duo=('GB','FR','v')),
 dict(t='苏伊士',m=(round(SUEZ_CITY[0],2),round(SUEZ_CITY[1],2),1.05),s=.0023,w='Bold',sub='英奥共管',duo=('GB','OT','v')),dict(t='巴拿马运河区',m=(384.6,254.9,1.05),s=.0023,w='Bold',sub='美西共管',duo=('US','ES'))]
HYD=HYDBOX(S)
GN_=[(float(a),float(b)) for a,b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="2.32"',S)]
# Of some 220 seeds tried, this one moves the fewest town labels of the earlier sheet: only Kweilin and Hochih, besides the towns changed here and Calcutta.
RES=run(G,F,LAB,CF,HYD,SPEC,path_pos,extra=[LineString(sx),F['jingjin_zone'].exterior],nodes=GN_,seed=17829)
for c in RES: city(c['t'],c['k'],*c['m'],c['x'],c['y'],c['s'],round(c['s']*1030,3),c.get('sub'),tuple(c['duo']) if c.get('duo') else None,leader=c['leader'],w=c['w'],now=c.get('now'),lo=c.get('lo'),five=c.get('five'),dx=SUB_DX.get(c['sid'],0))
