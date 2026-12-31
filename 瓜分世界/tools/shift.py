"""The base map, after the game it is drawn from, sets the New World some 14 degrees north of where it is, so that Cape Horn fits on a sheet which would otherwise need a strip of
empty sea at the foot. Here, last of all, the finished drawing is taken apart and the New World is lowered to its latitudes; the sheet grows at the foot by as much, and the equator
is one straight line. The sheet is also cut anew, through Bering Strait instead of along the 180th meridian, so that Chukotka is whole. Everything else - data, hand-set positions, the other tools - stays in the coordinates of the base map.
  lower(svg, land) -> svg          land: owner -> polygons as painted (arctic.drawn)"""
import re,math
import xml.etree.ElementTree as ET
from shapely.geometry import Point,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from svgpath import parse
from lib import polys
DY=54.8              # the New World: its equator was at 294.2, that of the Old World is at 349
GREENLAND=24.8       # drawn 30 units lower than the rest of the New World, so it has less far to go
ST_LAWRENCE=59.2     # beside Chukotka, which lies at its true latitude, the island must too: the others that far north stand some 4 units high
EASTER=29.6          # set by the base map some way off; this puts it in its latitude
LEFT,RIGHT,H=32,1446,605     # the sheet: it was 0..1400 by 550. Alaska ends a few units inside the left edge, Chukotka inside the right one
CUT,ROUND=40,1401.6          # what lies west of CUT goes round to the right edge, by the 360 degrees of the Old World's projection
# how far round the title, the year, the legend and the credit go: with the foot of the sheet
FOOT=('cartouche-glow','cartouche','key','colophon')
# Lowered by as much as its side of the ocean, a few names and ships would come to lie across the lanes or on the Azores; these are moved on from there, (east, south)
SEA_MOVE={'北太平洋':(0,-6),'北大西洋':(0,-24)}
ENGLISH={'北太平洋':'NORTH PACIFIC OCEAN','北大西洋':'NORTH ATLANTIC OCEAN'}
SHIP_MOVE={(169,246):(0,28),(544,243):(3,-15)}
def drop(o,p):
    '''how far the piece of land p of owner o has to come down'''
    x,y=p.representative_point().coords[0]
    if o=='SC' and (p.bounds[0]<590 and y<60 or x<660 and y<0): return GREENLAND
    if o=='US' and 26<x<43 and y<15: return ST_LAWRENCE
    if x>=583: return 0                                                  # the Old World, with Iceland, the Azores and Cape Verde
    if o=='ES' and 330<x<362 and 410<y<440: return EASTER
    if (x<200 and y>200) or (250<x<270 and 420<y<440): return 0         # the base map has the islands of the central Pacific (and Pitcairn) at their latitudes already
    return DY
def turn(x):
    '''how far something standing at x goes round'''
    return ROUND if x<CUT else 0
class Land:
    def __init__(s,land):
        s.of={}
        for o,g in land.items():
            P=polys(g); s.of[o]=(STRtree(P),P,[drop(o,p) for p in P])
        P=[p for t,L,D in s.of.values() for p in L]; s.all=(STRtree(P),P,[d for t,L,D in s.of.values() for d in D])
    def near(s,x,y,o=None):
        '''(drop, distance) of the nearest land, of owner o if given'''
        T,P,D=s.of[o] if o in s.of else s.all; q=Point(x,y); i=T.nearest(q); return D[i],P[i].distance(q)
    def dy(s,pts,o=None):
        '''drop of a line or ring: that of the land it lies closest to'''
        S=pts[::max(1,len(pts)//5)]; return min((s.near(x,y,o) for x,y in S),key=lambda v:v[1])[0]
    def afloat(s,x,y):
        '''for what floats (the lanes): the drop of that stretch of ocean, drawn towards that of any land within reach. The Pacific comes down in the north, with Alaska, and stays in the
        south, with its islands; both edges of the sheet alike, as the lanes run over from one to the other'''
        n=min(1,max(0,(210-y)/60))
        base=DY*n if x<200 else DY*(n+(1-n)*(x-200)/100) if x<300 else DY if x<560 else DY*(640-x)/80 if x<640 else 0 if x<1300 else DY*n*min(1,(x-1300)/90)
        if x<1 or x>1399: return base     # where a lane runs off one side and takes up at the other, land must not pull the two ends apart
        d,r=s.near(x,y); return base+(d-base)*max(0,1-r/25)
# ------------------------------------------------------------------ paths
def num(v):
    t=('%.2f'%v).rstrip('0').rstrip('.')
    if t in('-0',''): return '0'
    return t[1:] if t.startswith('0.') else '-'+t[2:] if t.startswith('-0.') else t
YS=dict(M=(1,),L=(1,),T=(1,),Q=(1,3),S=(1,3),C=(1,3,5),V=(0,),A=(6,),H=(),Z=())       # where the heights stand among the numbers of an absolute command
def subpaths(d):
    out=[]
    for c,a in parse(d):
        assert c!='m'
        if c=='M': out.append([])
        out[-1].append((c,list(a)))
    return out
def write(S): return ''.join(c+' '.join(map(num,a)) for p in S for c,a in p)
def ends(p): return [(a[-2],a[-1]) for c,a in p if c in 'MLTQSCA' and a]
def move(p,dx,dy):
    for c,a in p:
        for i in YS[c]:
            a[i]+=dy
            if c!='V': a[i-1]+=dx
        if c=='H': a[0]+=dx
def whole(d,f):
    '''every subpath moves as one piece: down by f(points), and round the world if it lies west of the cut'''
    S=subpaths(d)
    for p in S:
        pts=ends(p); move(p,turn(sum(x for x,y in pts)/len(pts)),f(pts))
    return write(S)
def pointwise(d,f):
    '''every point moves by itself: f(x,y) -> drop'''
    S=subpaths(d)
    for p in S:
        for c,a in p:
            assert c in 'MLQZ',c
            for i in range(0,len(a),2): a[i+1]+=f(a[i],a[i+1])
    return write(S)
# ------------------------------------------------------------------ the pale bands of shallow water: rings at fixed distances from the coasts, drawn anew round the land as it now lies
HALO=(8.2,5.3,3.34,2.0,1.07,.54)
def halos(L):
    T,P,D=L.all; frame=box(LEFT-2,-2,RIGHT+2,H+2)
    Q=[affinity.translate(p,turn(p.representative_point().x),d) for p,d in zip(P,D)]
    land=unary_union(Q)
    for r in HALO:
        b=land.buffer(r,quad_segs=6).simplify(.04).intersection(frame)
        yield ''.join('M'+'L'.join(num(x)+' '+num(y) for x,y in list(c.coords)[:-1])+'Z' for p in polys(b) for c in [p.exterior,*p.interiors])
# ------------------------------------------------------------------ groups of glyphs and markers
NS='{http://www.w3.org/2000/svg}'
AT=re.compile(r'translate\(\s*([-\d.]+)[ ,]+([-\d.]+)\s*\)(?:\s*rotate\(\s*([-\d.]+)\s*\))?')
def anchor(g):
    '''where a piece of lettering stands: the middle of its glyphs'''
    m=AT.match(g.get('transform','')); x,y,a=(float(m.group(1)),float(m.group(2)),math.radians(float(m.group(3) or 0))) if m else (0,0,0)
    U=[AT.match(u.get('transform','')) for u in g.iter(NS+'use')]; U=[(float(q.group(1)),float(q.group(2))) for q in U if q]
    u,v=(sum(q[0] for q in U)/len(U),sum(q[1] for q in U)/len(U)) if U else (0,0)
    return x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v
def down(e,dy,dx=0):
    if dx or dy: e.set('transform',('translate(%s %s) '%(num(dx),num(dy))+e.get('transform','')).strip())
def again(parent,e,**changed):
    '''a second copy of an element of parent, one turn of the world further east'''
    c=ET.Element(e.tag,dict(e.attrib)); c.attrib.pop('id',None)
    for k,v in changed.items(): c.set(k,v)
    parent.insert(list(parent).index(e)+1,c)
# ------------------------------------------------------------------ the drawing
def lower(S,land):
    for p,u in (('',NS[1:-1]),('xlink','http://www.w3.org/1999/xlink'),('inkscape','http://www.inkscape.org/namespaces/inkscape'),('dc','http://purl.org/dc/elements/1.1/'),
                ('cc','http://creativecommons.org/ns#'),('rdf','http://www.w3.org/1999/02/22-rdf-syntax-ns#')): ET.register_namespace(p,u)
    R=ET.fromstring(S.encode()); L=Land(land); layer={e.get('id'):e for e in R if e.get('id')}
    groups=lambda e:[g for g in e if g.tag==NS+'g']
    # outlines, lines inside countries, river borders: one definition, used by fill, rim, frontier and clip alike
    for e in R.find(NS+'defs').iter(NS+'path'):
        i=e.get('id','')
        m=re.match(r'(?:outline|dependency|river-lines)-(\w\w)$',i)
        if m or i in('river-lines','jingjin-outline'): o=m and m.group(1); e.set('d',whole(e.get('d'),lambda pts:L.dy(pts,o)))
    for k in('canals','austrian-states'):
        for e in layer[k].iter(NS+'path'): e.set('d',whole(e.get('d'),L.dy))
    B=[e for e in layer['coastal-waters'] if e.tag==NS+'path']; assert len(B)==len(HALO)
    for e,d in zip(B,halos(L)): e.set('d',d)
    # the lanes that set out from the west edge are drawn once more beyond the east one, where the sheet now goes on
    for parent in list(layer['lanes'].iter()):
        for e in list(parent):
            if e.tag==NS+'path':
                S=subpaths(pointwise(e.get('d'),L.afloat)); e.set('d',write(S))
                W=[p for p in S if min(x for x,y in ends(p))<CUT+10]
                if W:
                    for p in W: move(p,ROUND,0)
                    again(parent,e,d=write(W))
            elif e.tag==NS+'circle':
                x,y=float(e.get('cx')),float(e.get('cy')); e.set('cy',num(y+L.afloat(x,y)))
                if x<CUT+10: again(parent,e,cx=num(x+ROUND))
    heights=lambda at:{y for e in layer['lanes'].iter(NS+'path') for p in subpaths(e.get('d')) for x,y in ends(p) if abs(x-at)<.1}
    assert heights(ROUND-1) and heights(ROUND-1)==heights(1401),('航线在两缘没有接上',sorted(heights(ROUND-1)),sorted(heights(1401)))
    # ships and the names of the seas go by their side of the ocean
    for e in layer['vessels'].iter(NS+'use'):
        m=AT.match(e.get('transform')); x,y=float(m.group(1)),float(m.group(2))
        if x<600: dx,dy=SHIP_MOVE.get((round(x),round(y)),(0,0)); down(e,DY+dy,dx)
    moves={**SEA_MOVE,**{ENGLISH[k]:v for k,v in SEA_MOVE.items()}}
    for g in groups(layer['hydronyms']):
        x=anchor(g)[0]; dx,dy=moves.pop(g.get('aria-label'),(0,0)); down(g,(DY if x<600 else 0)+dy,turn(x)+dx)
    assert not moves,('要挪的海名不在图上',list(moves))
    # names of countries and towns go with their ground
    for g in groups(layer['territory-labels']): x,y=anchor(g); down(g,L.near(x,y)[0],turn(x))
    for e in layer['cities']:
        if e.tag==NS+'path': e.set('d',whole(e.get('d'),L.dy))
        elif e.tag==NS+'g':
            m=AT.match(next(e.iter(NS+'use')).get('transform')); x,y=float(m.group(1)),float(m.group(2)); down(e,L.near(x,y)[0],turn(x))
    for k in FOOT: assert not layer[k].get('transform'); down(layer[k],DY,RIGHT-1400 if k=='colophon' else 0)
    # the sheet itself; its seven upright folds are spaced anew over the new width
    fold=lambda x:LEFT+(RIGHT-LEFT)*round(x/175)/8
    for k in('sea','paper'):
        for e in layer[k].iter(NS+'rect'):
            if e.get('width')=='1400': e.set('x',str(LEFT)); e.set('width',str(RIGHT-LEFT)); e.set('height',str(H))
            elif e.get('x')=='273': e.set('x',num(H/2-2)); e.set('y',str(-RIGHT)); e.set('height',str(RIGHT-LEFT))      # the fold across the middle (a rect of a turned group)
            else: e.set('x',num(fold(float(e.get('x'))+2.25)-2.25)); e.set('height',str(H))
        for e in layer[k].iter(NS+'path'):
            m=re.fullmatch(r'M(\d+) 0v550',e.get('d')); e.set('d','M%s 0v%d'%(num(fold(int(m.group(1)))),H))
    for e in list(layer['grid']):
        d=e.get('d','')
        if d.endswith('V550'):
            e.set('d',d[:-3]+str(H))
            if d.startswith('M1341.67 '): again(layer['grid'],e,d='M1400 0V%d'%H)         # one more meridian towards Bering Strait
        elif d:
            if d=='M0 450H1400': again(layer['grid'],e,d='M%d 550H%d'%(LEFT,RIGHT))
            e.set('d',d.replace('M0 ','M%d '%LEFT).replace('H1400','H%d'%RIGHT))
    assert R.get('viewBox')=='0 0 1400 550'
    k=float(R.get('width'))/1400                                                      # pixels to the unit, as before
    R.set('viewBox','%d 0 %d %d'%(LEFT,RIGHT-LEFT,H)); R.set('width',str(round(k*(RIGHT-LEFT)))); R.set('height',str(round(k*H)))
    return '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'+ET.tostring(R,encoding='unicode')+'\n'
