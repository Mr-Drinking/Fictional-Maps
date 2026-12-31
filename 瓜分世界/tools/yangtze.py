"""geometry, last stage: the exchange between Japan and Britain on the lower Yangtze, and their border at Shanghai (run.py yangtze). Works on data/geometry.json itself and may be run again; ground that has changed hands is left alone, so after a change to the exchange run geometry.
Japan gets Kiangsu north of the Yangtze, which joins its North China to the river, all but Kiangpu and Luho, the two districts of Nanking on the far bank: with them the seat of the Yangtze provinces does not lie on the border, and the railway from Tientsin crosses it only once, below Suchow. Britain gets Ningpo with Chusan, and the far south of Kiangsi, which goes to Hong Kong (geom5.py), and keeps Tsungming.
No line is set by hand:
  Kiangsu | Anhwei   the provinces of 1911 (CHGIS V5), like the other provincial borders of China (china.py)
  Kiangpu and Luho   the prefecture of Kiangning (Nanking), 1911 (CHGIS V6), as far as it borders on Yangchow
  the Yangtze        mid-stream, from Natural Earth: its river line as far as Chinkiang, below that the points equally far from both banks, down to the head of the estuary as the base map draws it
  southern Kiangsi   the prefectures of Kanchow, Nan-an and Ningtu, 1911 (CHGIS V6). They were sold the salt of Canton, Kian to the north of them that of the Hwai: the line is the one between the two salt districts. Kian stays with Japan, whose hold on Chekiang and Kiangsi goes back to the railways it claimed in 1915 (Wuchang - Kiukiang - Nanchang, Nanchang - Hangchow, Nanchang - Chaochow)
  Ningpo             the prefecture of 1911 (CHGIS V6), from Hangchow Bay to Sanmen Bay; Ninghai, beyond it, belonged to Taichow and stays Japanese. Chusan was a subprefecture of its own (Tinghai)
  Shanghai           the course of the Whangpoo (OpenStreetMap), Pootung Japanese as before
Of Chusan China had promised in 1846 never to cede it to another power, and Britain to defend it (convention of the Bogue, 4 April 1846, articles 3 and 4)."""
from midasia import *
from cnproj import pj
from islands import owner,put,follow
from shapely.ops import split
import numpy as np
at=lambda s:{n:pj(float(lo),float(la)) for n,lo,la in(e.split() for e in s.split(';'))}
# towns that must lie where the exchange puts them: run.py check
TOWNS={'JP':at('川沙 121.70 31.19;南汇 121.72 31.05;奉贤 121.5 30.92;徐州 117.2 34.26;海州 119.1 34.55;淮安 119.14 33.5;盐城 120.13 33.38;仪征 119.18 32.27;扬州 119.43 32.45;泰州 119.92 32.49;如皋 120.56 32.39;宁海 121.35 29.29;余姚 121.1 30.0;台州 121.12 28.85;杭州 120.16 30.27;南昌 115.86 28.68;广昌 116.4 26.88;乐安 115.83 27.45;萍乡 113.85 27.62;吉安 114.98 27.11;永丰 115.42 27.3;龙泉 114.5 26.33;万安 114.78 26.46;汀州 116.45 25.9'),
       'GB':at('浦口 118.66 32.1;江浦 118.62 32.06;六合 118.84 32.38;嘉定 121.25 31.38;青浦 121.11 31.15;松江 121.24 31.05;镇江 119.45 32.1;江阴 120.27 31.85;常熟 120.74 31.6;苏州 120.62 31.3;凤阳 117.55 32.87;滁州 118.3 32.3;宁波 121.55 29.87;奉化 121.41 29.66;象山 121.8 29.5;赣州 114.93 25.85;宁都 116.0 26.47;瑞金 116.0 25.88;石城 116.34 26.33;兴国 115.35 26.34;上犹 114.54 25.79;大庾 114.36 25.45;龙南 114.79 24.95')}
# Hong Kong is one colony, from Kweilin to Kanchow and Chaochow; Hunan and Kweichow are not in it
HONGKONG=at('桂林 110.29 25.27;庆远 108.65 24.49;韶州 113.6 24.8;惠州 114.42 23.11;潮州 116.63 23.66;赣州 114.93 25.85;宁都 116.0 26.47'); BEYOND=at('长沙 112.94 28.23;衡州 112.6 26.9;郴州 113.02 25.79;贵阳 106.71 26.58')
# The Whangpoo, lon/lat: from Lake Tienshan by the Lanlu, Mao and Henglao, its upper course, past Minhang and the Bund to Woosung. OpenStreetMap contributors (ODbL), eight ways thinned out to .0035 degrees
WHANGPOO=[(120.976,31.091),(121.053,31.050),(121.102,31.009),(121.123,31.007),(121.162,30.958),(121.211,30.948),(121.216,30.949),(121.218,30.963),(121.284,30.958),(121.325,30.983),(121.346,30.978),(121.418,30.996),(121.440,31.009),(121.484,31.017),(121.468,31.085),(121.457,31.105),(121.466,31.127),(121.452,31.146),
          (121.465,31.163),(121.461,31.183),(121.493,31.196),(121.505,31.215),(121.489,31.243),(121.535,31.253),(121.564,31.278),(121.552,31.336),(121.505,31.358),(121.499,31.368),(121.505,31.386)]
# the corners of the border it runs between, map units: the northern tip of Chekiang, and the mouth of the river on the shore of the base map
TIP=(1169.0,221.47); WOOSUNG=(1171.2,219.4)
TSUNGMING=(1171.17,218.32); CHUSAN=((1173.64,225.38),(1173.78,224.32)); NANKING=(118.8,31.98); PAOTING=(115.48,38.87)
def chain(L,start,gap=.12):
    """pieces of a border, end to end from the one that starts nearest to start"""
    L=[list(l.coords) for l in L]; out=[]; p=start
    while L:
        d,i,r=min((math.dist(p,q[-1] if r else q[0]),i,r) for i,q in enumerate(L) for r in(0,1))
        if out and d>gap: break
        q=L.pop(i); out+=q[::-1] if r else q; p=out[-1]
    return out
def common(a,b,tol): x=a.boundary.intersection(b.buffer(tol)); x=linemerge(x) if x.geom_type=='MultiLineString' else x; return [l for l in lines(x) if l.length>4*tol]
even=lambda L:smooth(despur([pj(*p[:2]) for p in L]),.17,tol=TOL)          # as in geom5.py
def river():
    """the Yangtze below Wuhu, lon/lat"""
    from ne import rivers,a1
    c=[p[:2] for p in max(rivers('Yangtze'),key=lambda l:l.length).coords]; c=c if c[0][0]<c[-1][0] else c[::-1]
    land=max(polys(unary_union([g for n,g in a1('CHN') if n in('Jiangsu','Shanghai')])),key=lambda g:g.area); r=[p[:2] for p in land.exterior.coords[:-1]]; i=min(range(len(r)),key=lambda k:math.dist(r[k],c[-1])); r=r[i:]+r[:i]
    def bank(r):
        k=next(k for k,p in enumerate(r) if p[0]>121.2); return ls(r[:k+1])
    a,b=bank(r),bank(r[:1]+r[:0:-1]); north,south=(a,b) if a.centroid.y>b.centroid.y else (b,a); mid=[]
    for x in np.arange(c[-1][0]+.02,121.05,.02):
        v=ls([(x,31),(x,33)]); n,s=v.intersection(north),v.intersection(south)
        if n.is_empty or s.is_empty or s.bounds[3]>=n.bounds[1]: continue
        y=np.linspace(s.bounds[3],n.bounds[1],80); mid.append((float(x),float(min(y,key=lambda y:abs(north.distance(Point(x,y))-south.distance(Point(x,y)))))))
    return [p for p in c if p[0]>117.6]+mid
def meet(L,q,back=3.5):
    """line L led to the point q: the last stretch moves over bit by bit (the base map draws the estuary a third of a unit north of its true place)"""
    l=ls(L); e=l.project(Point(q)); n=l.interpolate(e); dx,dy=q[0]-n.x,q[1]-n.y; out=[]
    for p in L:
        s=l.project(Point(p))
        if s>=e-.3: break
        u=min(1,max(0,(s-e+back)/back)); u=u*u*(3-2*u); out.append((p[0]+dx*u,p[1]+dy*u))
    return out+[tuple(q)]
def clear(L,lake,by=.55):
    """line L led past a lake at least so far from its shore (the base map draws Lake Tai a unit and a half too far north, right up to the river)"""
    z=lake.buffer(by); l=ls(L); x=l.intersection(z)
    if x.is_empty: return L
    a,b=l.project(Point(x.geoms[0].coords[0] if hasattr(x,'geoms') else x.coords[0])),l.project(Point(x.geoms[-1].coords[-1] if hasattr(x,'geoms') else x.coords[-1])); r=z.exterior; u,v=r.project(l.interpolate(a)),r.project(l.interpolate(b)); n=r.length
    way=[[r.interpolate((u+s*k/24*((s*(v-u))%n))%n).coords[0] for k in range(25)] for s in(1,-1)]; way=min(way,key=lambda w:ls(w).centroid.y)          # on the northern side
    return smooth([p for p in L if l.project(Point(p))<a]+way+[p for p in L if l.project(Point(p))>b],.17,tol=TOL)
def head(p):
    """the innermost point of the estuary on the base map, on the shore of polygon p"""
    return min((q[:2] for q in p.exterior.coords if 1166<q[0]<1169 and 215<q[1]<218),key=lambda q:q[0])
def parted(a,b,win,step=.05):
    """the line between two shapes in map units: their common border, and where water lies between them the points equally far from both; it runs from edge to edge of the window"""
    a,b=a.intersection(win),b.intersection(win).difference(a); A=[q for g in lines(a.boundary) for q in ls(g.coords).segmentize(step).coords]; B=[q for g in lines(b.boundary) for q in ls(g.coords).segmentize(step).coords]; own={q[:2]:1 for q in B}; own.update({q[:2]:0 for q in A})
    water=win.difference(unary_union([a,b])); cells=shapely.voronoi_polygons(shapely.MultiPoint(list(own)),extend_to=win); T=STRtree([Point(q) for q in own]); K=list(own.values()); sea=[]
    for c in cells.geoms:
        if K[T.query(c,predicate='contains')[0]]==0 and c.intersects(water): sea.append(c.intersection(water))
    a=unary_union([a,*sea]).buffer(.0005).buffer(-.0005); edge=win.exterior.buffer(.01); m=linemerge([l for l in lines(max(polys(a),key=lambda g:g.area).boundary.difference(edge)) if l.length>.05])
    return list(max(lines(m),key=lambda l:l.length).coords)
def cut(p,L,home):
    """(the part of polygon p beyond line L that holds the point home, the rest)"""
    S=sorted(polys(split(p,ls(L))),key=lambda q:-q.area); a=next(q for q in S if q.contains(Point(home))); b=next(q for q in S if q is not a)
    for q in S:          # crumbs where the line grazes a border go to the side they touch most
        if q is a or q is b: continue
        assert q.area<.6,('碎块过大',round(q.area,2),q.representative_point()); t=[q.exterior.intersection(g.buffer(.01)).length for g in(a,b)]
        if t[0]>t[1]: a=unary_union([a,q.buffer(.0005)]).difference(b)
        else: b=unary_union([b,q.buffer(.0005)]).difference(a)
    return tuple(max(polys(g),key=lambda q:q.area) for g in(a,b))
def yangtze(F):
    from chgis import provinces,prefectures
    G=F['G']; holds=lambda o,q:next(p for p in polys(G[o]) if p.contains(Point(q)))
    if owner(G,TOWNS['JP']['扬州'])=='JP': print('已经换过'); return
    # 1. Kiangsu north of the Yangtze joins Japanese North China. The border leaves Anhwei where Kiangning and Yangchow meet and goes between the two down to the river
    main=holds('GB',pj(*NANKING)); V={k:max(polys(v),key=lambda g:g.area) for k,v in provinces().items() if k in('江苏','安徽','河南')}
    west=chain(common(V['江苏'],V['安徽'],.004),nearest_points(V['江苏'].intersection(V['安徽'].buffer(.01)),V['河南'])[0].coords[0]); K=prefectures('江苏'); edge=common(K['江宁府'],K['扬州府'],.004); q=min((l.coords[e] for l in edge for e in(0,-1)),key=lambda q:ls(west).distance(Point(q))); assert ls(west).distance(Point(q))<.01,'江宁府界接不上苏皖省界'
    k=min(range(len(west)),key=lambda k:math.dist(west[k][:2],q[:2])); west=west[:k+1]+chain(edge,q); Y=river(); y=ls(Y); x=y.interpolate(y.project(Point(west[-1]))); assert x.distance(Point(west[-1]))<.05,'江宁府界到不了江边'
    west=even(west+[(x.x,x.y)]); H=head(main); tai=min((Polygon(h) for h in main.interiors),key=lambda g:g.distance(Point(H)))
    stream=clear(meet(even([(x.x,x.y)]+[p for p in Y if y.project(Point(p))>y.project(x)]),H),tai)
    north,_=cut(main,ext(west,.6,end=False)+stream[1:]+[(H[0]+.25,H[1]-.06)],TOWNS['JP']['淮安']); print('苏北',round(hand_over(G,'GB','JP',north,PAOTING),1))
    # 2. southern Kiangsi joins British China. Its border with Fukien was a line inside Japanese ground so far
    south=['赣州府','南安府','宁都州']; J=prefectures('江西'); L=even(chain(common(unary_union([J[k] for k in south]),unary_union([v for k,v in J.items() if k not in south]),.004),(114.0,26.0)))
    fk=next(L_ for n,o,L_ in F['dep'] if n=='福建|浙赣'); fk=fk if fk[0][1]<fk[-1][1] else fk[::-1]; f=ls(fk); q=nearest_points(f,Point(L[-1]))[0]; L=ext(meet(L,(q.x,q.y),1.5),.8,end=False); old=holds('GB',pj(*NANKING)); zg=holds('JP',TOWNS['JP']['杭州'])
    ki,_=cut(zg,L+[p for p in fk if f.project(Point(p))>f.project(q)+.02]+ext(fk,.6)[-1:],TOWNS['GB']['赣州'])
    hu=min((L_[e] for n,o,L_ in F['dep'] if n=='香港|湖南' for e in(0,-1)),key=lambda p:ki.distance(Point(p)))          # where Hunan, Kwangtung and Kiangsi meet
    rim=max(lines(linemerge([l for l in lines(ki.exterior.intersection(old.buffer(.02))) if l.length>.05])),key=lambda l:l.length); rim=list(rim.coords); rim=rim if rim[0][1]<rim[-1][1] else rim[::-1]; k=min(range(len(rim)),key=lambda i:math.dist(rim[i],hu))
    print('赣州、南安、宁都',round(hand_over(G,'JP','GB',ki,NANKING),1))
    # 3. Ningpo and Chusan, a possession by itself
    C=prefectures('浙江'); m=lambda *K:unary_union([shapely.transform(C[k],lambda c:np.array([pj(*p) for p in c])) for k in K])
    N=smooth(despur(parted(m('宁波府','定海厅'),m('绍兴府','台州府','杭州府','嘉兴府'),box(1166,223.2,1177,233))),.17,tol=TOL)
    zg=holds('JP',TOWNS['JP']['杭州']); ni,left=cut(zg,N,TOWNS['GB']['宁波']); isles=[p for p in polys(G['JP']) if any(p.contains(Point(c)) for c in CHUSAN)]; assert len(isles)==len(CHUSAN),'舟山'
    G['JP']=MultiPolygon([left if p.equals(zg) else p for p in polys(G['JP']) if not any(p.equals(q) for q in isles)]); put(G,'GB',[blunt(ni),*isles]); print('宁波、舟山',round(ni.area,1),[round(p.area,2) for p in isles])
    # lines inside the lands of one power, and the river that is now a border
    i=next(i for i,d in enumerate(F['dep']) if d[0]=='福建|浙赣'); F['dep'][i]=('福建|浙赣','JP',[p for p in fk if f.project(Point(p))<f.project(q)-.02]+[(q.x,q.y)])
    i=next(i for i,d in enumerate(F['dep']) if d[0]=='香港|湖南'); F['dep'].insert(i+1,('香港|湖南','GB',rim[:k+1])); F['riv'].append(('长江',None,stream))
def shanghai(F):
    """the border of Britain and Japan at Shanghai laid along the river, between two corners it had before; both take these very points (as on the Rio Grande, islands.py)"""
    G=F['G']; r=even(WHANGPOO); l=ls(r); k=l.project(Point(TIP)); q=l.interpolate(k); r=[(q.x,q.y)]+[p for p in r if l.project(Point(p))>k+.02]+[WOOSUNG]
    for o,home in(('GB',pj(*NANKING)),('JP',TOWNS['JP']['杭州'])):
        P=polys(G[o]); i=next(i for i,p in enumerate(P) if p.contains(Point(home))); n=follow(P[i],[TIP]+r); print('黄浦江',o,round(n.area-P[i].area,2)); P[i]=n; G[o]=MultiPolygon(P)
    F['riv']=[e for e in F['riv'] if e[0]!='黄浦江']+[('黄浦江',None,r)]
def check(F):
    """every town on its own side, the river on the border, Kiangsu one piece with North China"""
    G=F['G']; bad=[(n,o) for o,T_ in TOWNS.items() for n,p in T_.items() if owner(G,p)!=o]+[(n,'GB') for n,p in(('崇明',TSUNGMING),*zip(('定海','岱山'),CHUSAN)) if owner(G,p)!='GB']; assert not bad,('城镇落在界线的另一侧',bad)
    piece=lambda o,q:next(p for p in polys(G[o]) if p.contains(Point(q))); J,B=TOWNS['JP'],TOWNS['GB']
    assert piece('JP',J['扬州']).contains(Point(pj(*PAOTING))),'苏北没有和华北连成一片'; assert piece('GB',B['赣州']).contains(Point(pj(*NANKING))),'江西南部没有和英属各地连成一片'
    assert all(G[o].distance(Point(p))<.01 for n,_,L in F['riv'] if n in('长江','黄浦江') for o in('GB','JP') for p in L),'长江或黄浦江不在英日分界上'
    lone=piece('GB',B['宁波']); assert lone.area<20 and not lone.contains(Point(pj(*NANKING))),'宁波应自成一块'
    g=G['GB'].intersection(box(1100,215,1156,262)); faces=[f for f in polygonize(shapely.union_all([g.boundary]+[ls(l) for n,o,l in F['dep'] if o=='GB'],grid_size=.001)) if g.contains(f.representative_point())]; hk=next(f for f in faces if f.contains(Point(HONGKONG['赣州'])))
    odd=[n for n,p in HONGKONG.items() if not hk.contains(Point(p))]+[n for n,p in BEYOND.items() if hk.contains(Point(p))]; assert not odd,('香港应自成一块',odd)
    return {'香港':round(hk.area,1),'宁波':round(lone.area,1),'江口两岸相距':round(piece('JP',J['扬州']).distance(piece('JP',J['杭州'])),2)}
if __name__=='__main__':
    F=geomio.load(); yangtze(F); shanghai(F); print(check(F)); geomio.save(F); print('written')
