"""Minimal SVG path -> polygon rings flattener."""
import re, math
TOK=re.compile(r'([MmZzLlHhVvCcSsQqTtAa])|([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)')
def _tokens(d):
    # arc flags may be glued together ("a.3.3 0 0010 5"); handled in parser for A
    out=[]; 
    for m in TOK.finditer(d): out.append(m.group(1) or m.group(2))
    return out
ARGN={'M':2,'L':2,'H':1,'V':1,'C':6,'S':4,'Q':4,'T':2,'A':7,'Z':0}
NUM=re.compile(r'\s*,?\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)')
FLAG=re.compile(r'\s*,?\s*([01])')
CMD=re.compile(r'\s*,?\s*([MmZzLlHhVvCcSsQqTtAa])')
def parse(d):
    i=0; n=len(d); cmd=None; res=[]
    while i<n:
        m=CMD.match(d,i)
        if m: cmd=m.group(1); i=m.end(); 
        else:
            if d[i:].strip()=='' : break
            if cmd is None: raise ValueError(d[i:i+40])
        u=cmd.upper()
        if u=='Z': res.append((cmd,[])); cmd=None if not CMD.match(d,i) and d[i:].strip()=='' else cmd; 
        else:
            first=True
            while True:
                a=[]; j=i; ok=True
                for k in range(ARGN[u]):
                    mm=(FLAG if (u=='A' and k in(3,4)) else NUM).match(d,j)
                    if not mm: ok=False; break
                    a.append(float(mm.group(1))); j=mm.end()
                if not ok:
                    if first: raise ValueError((cmd,d[i:i+60]))
                    break
                i=j; res.append((cmd,a)); first=False
                if cmd=='M': cmd='L'
                elif cmd=='m': cmd='l'
                if CMD.match(d,i) or i>=n: break
    return res
def _arc(x1,y1,rx,ry,phi,fa,fs,x2,y2,steps):
    if rx==0 or ry==0 or (x1==x2 and y1==y2): return [(x2,y2)]
    rx=abs(rx); ry=abs(ry); ph=math.radians(phi); c=math.cos(ph); s=math.sin(ph)
    dx=(x1-x2)/2; dy=(y1-y2)/2; xp=c*dx+s*dy; yp=-s*dx+c*dy
    L=xp*xp/(rx*rx)+yp*yp/(ry*ry)
    if L>1: q=math.sqrt(L); rx*=q; ry*=q
    num=rx*rx*ry*ry-rx*rx*yp*yp-ry*ry*xp*xp; den=rx*rx*yp*yp+ry*ry*xp*xp
    k=math.sqrt(max(0,num/den)) if den else 0
    if fa==fs: k=-k
    cxp=k*rx*yp/ry; cyp=-k*ry*xp/rx
    cx=c*cxp-s*cyp+(x1+x2)/2; cy=s*cxp+c*cyp+(y1+y2)/2
    t1=math.atan2((yp-cyp)/ry,(xp-cxp)/rx); t2=math.atan2((-yp-cyp)/ry,(-xp-cxp)/rx); dt=t2-t1
    if fs and dt<0: dt+=2*math.pi
    if not fs and dt>0: dt-=2*math.pi
    m=max(2,int(steps)); return [(cx+c*rx*math.cos(t1+dt*i/m)-s*ry*math.sin(t1+dt*i/m), cy+s*rx*math.cos(t1+dt*i/m)+c*ry*math.sin(t1+dt*i/m)) for i in range(1,m)]+[(x2,y2)]
def rings(d,steps=4,controls=False):
    """controls=True: return the pre-rounding corner polygon, i.e. use Q control points as vertices."""
    R=[]; cur=[]; x=y=sx=sy=0.0; pc=None; pq=None
    for cmd,a in parse(d):
        u=cmd.upper(); rel=cmd.islower()
        if u=='M':
            if len(cur)>1: R.append(cur)
            x,y=(x+a[0],y+a[1]) if rel else a; sx,sy=x,y; cur=[] if controls else [(x,y)]; pc=pq=None
        elif u=='Z':
            if cur: R.append(cur)
            cur=[]; x,y=sx,sy; pc=pq=None
        elif u in 'LHV':
            if u=='L': nx,ny=(x+a[0],y+a[1]) if rel else a
            elif u=='H': nx,ny=(x+a[0] if rel else a[0]),y
            else: nx,ny=x,(y+a[0] if rel else a[0])
            x,y=nx,ny
            if not cur and not controls: cur=[(sx,sy)]
            if not controls: cur.append((x,y))
            pc=pq=None
        elif u in 'QT':
            if u=='Q':
                v=[a[i]+(x if i%2==0 else y) for i in range(4)] if rel else a
                cx,cy,ex,ey=v
            else:
                ex,ey=(x+a[0],y+a[1]) if rel else a
                cx,cy=(2*x-pq[0],2*y-pq[1]) if pq else (x,y)
            if controls: cur.append((cx,cy))
            else:
                if not cur: cur=[(x,y)]
                for i in range(1,steps+1):
                    t=i/steps; cur.append(((1-t)**2*x+2*t*(1-t)*cx+t*t*ex,(1-t)**2*y+2*t*(1-t)*cy+t*t*ey))
            x,y=ex,ey; pq=(cx,cy); pc=None
        elif u in 'CS':
            v=[a[i]+(x if i%2==0 else y) for i in range(len(a))] if rel else a
            if u=='C': c1x,c1y,c2x,c2y,ex,ey=v
            else:
                c2x,c2y,ex,ey=v; c1x,c1y=(2*x-pc[0],2*y-pc[1]) if pc else (x,y)
            if not cur: cur=[(x,y)]
            for i in range(1,steps+1):
                t=i/steps; m=1-t
                cur.append((m**3*x+3*m*m*t*c1x+3*m*t*t*c2x+t**3*ex, m**3*y+3*m*m*t*c1y+3*m*t*t*c2y+t**3*ey))
            x,y=ex,ey; pc=(c2x,c2y); pq=None
        elif u=='A':
            ex,ey=(x+a[5],y+a[6]) if rel else (a[5],a[6])
            if not cur: cur=[(x,y)]
            cur+=_arc(x,y,a[0],a[1],a[2],int(a[3]),int(a[4]),ex,ey,steps*2); x,y=ex,ey; pc=pq=None
    if len(cur)>2: R.append(cur)
    return R
