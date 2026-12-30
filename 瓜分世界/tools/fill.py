"""second pass of the lettering: missing seats and ordinary towns are set into the gaps the first pass left. Nothing placed before moves; what finds no clear place is left out and listed"""
import math
import numpy as np
from shapely.geometry import Point,box as Box
from shapely.strtree import STRtree
from towns import MORE,NUDGE,SIDE,TEXT_AT
from oldnames import tr,note
GAP=dict(S=5.2,T=6.4,G=3.3)      # least distance to the next marker, in map units. G: great cities, which may stand closer to others; drawn like T
SIZE=dict(S=.0019,T=.00178,G=.00178); RADIUS=dict(S=.6,T=.44,G=.44)
ANGLE=((0,0),(180,.25),(22,.15),(338,.12),(158,.35),(202,.35),(270,.35),(90,.45),(45,.4),(315,.35),(135,.55),(225,.5))
def fill(res,snap,geo,glyphs,sea,near_border,near_coast,LAND,nodes,verbose=True):
    """res: towns already set; glyphs, sea: boxes of the lettering; near_border, near_coast: boxes -> number of points of the lines inside"""
    def tbox(c,pad=.16):
        n=len(c['t']); s=c['s']*1000; w=((n-1)*c['s']*1030+s)/2+pad; h=s*.49+pad; b=[c['x']-w,c['y']-h,c['x']+w,c['y']+h]
        if c.get('sub'): b[3]+=s*.9; w=max(w,len(c['sub'])*s*.4); b[0]=c['x']-w; b[2]=c['x']+w
        return Box(*b)
    text=[tbox(c) for c in res]; mark=[(c['m'][0],c['m'][1],c['m'][2]) for c in res]+[(p[0],p[1],2.4) for p in nodes]
    T0=STRtree(glyphs); T1=STRtree(sea); out=[]; left=[]
    def clear(b,m,own_):
        g=Box(*b)
        if any(glyphs[j].intersection(g).area>.02 for j in T0.query(g)) or any(sea[j].intersection(g).area>.02 for j in T1.query(g)): return None
        if any(q.intersects(g) for q in text): return None
        if any(math.hypot(max(b[0]-x,0,x-b[2]),max(b[1]-y,0,y-b[3]))<r+.12 for x,y,r in mark): return None
        c=Point((b[0]+b[2])/2,(b[1]+b[3])/2); o=next((o for o,z in LAND.items() if z.contains(c)),None)
        return .17*near_border(b)+.055*near_coast(b)+(.9 if o and o!=own_ else 0)
    for kind,t,lo,la in MORE:
        p,d,o=snap(t,geo(lo,la)); p=(round(p[0]+NUDGE.get(t,(0,0))[0],2),round(p[1]+NUDGE.get(t,(0,0))[1],2)); r=RADIUS[kind]; s=SIZE[kind]*1000; n=tr(t)
        if d>1.2: left.append((t,'off the land %.1f'%d)); continue
        if not(1.5<p[0]<1398.5 and 1.5<p[1]<546): left.append((t,'off the sheet')); continue
        q=min(math.hypot(p[0]-x,p[1]-y)-(0 if r_<2 else 1) for x,y,r_ in mark)
        if q<GAP[kind]: left.append((t,'%.1f from the next town'%q)); continue
        if any(glyphs[j].intersection(Point(p).buffer(r+.15)).area>.01 for j in T0.query(Point(p).buffer(r+.15))): left.append((t,'marker under lettering')); continue
        if any(z.intersects(Point(p).buffer(r+.05)) for z in text): left.append((t,'marker under the name of a town')); continue
        w=(len(n)-1)*SIZE[kind]*1030+s; h=s*.98; best=None
        if t in TEXT_AT: best=(0,*TEXT_AT[t])
        for a,pen in ANGLE if best is None else ():
            if t in SIDE and a!=SIDE[t]: continue
            ca,sa=math.cos(math.radians(a)),-math.sin(math.radians(a)); R=r+.3
            if a in(0,180): bx,by=p[0]+math.copysign(w/2+R,ca),p[1]
            elif a in(90,270): bx,by=p[0],p[1]+math.copysign(h/2+R*.95,sa)
            elif a in(22,338,158,202): bx,by=p[0]+math.copysign(w/2+R*.93,ca),p[1]+math.copysign(h*.42,sa)
            else: bx,by=p[0]+math.copysign(w/2+R*.6,ca),p[1]+math.copysign(h/2+R*.55,sa)
            b=(bx-w/2,by-h/2,bx+w/2,by+h/2)
            if b[0]<1.5 or b[2]>1398.5 or b[1]<1.2 or b[3]>548: continue
            c=clear(b,p,o)
            if c is not None and (best is None or c+pen<best[0]): best=(c+pen,round(bx,2),round(by,2))
        if best is None or best[0]>2.6: left.append((t,'no room for the name' if best is None else 'name on a border %.1f'%best[0])); continue
        c=dict(t=n,sid=t,k='T' if kind=='G' else kind,m=(p[0],p[1],r),s=SIZE[kind],w='SemiBold',now=note(t),own=o,x=best[1],y=best[2],leader=False); out.append(c); text.append(tbox(c)); mark.append((p[0],p[1],r))
    if verbose: print('added',len(out),'of',len(MORE),'left out',left)
    return out
