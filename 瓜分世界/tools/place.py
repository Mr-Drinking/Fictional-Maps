"""town markers at true positions and automatic lettering placement"""
from paths import repo
import json,math,re,pickle,random,collections
import numpy as np
from shapely.geometry import Point,box as Box
from shapely.strtree import STRtree
from shapely.ops import nearest_points
from scipy.spatial import cKDTree
from towns import *
from oldnames import tr,plain,note
from geoall import geo
def run(G,F,LAB,CF,HYD,special,path_pos,extra=[],nodes=[],out=repo('work/place.json'),seed=5,verbose=True):
    """special: list of dict(t,m=(x,y,r),sub,duo,s)"""
    own=lambda p,o=None: min((g.distance(Point(p)),k) for k,g in G.items())
    CFd={e['t']:e for e in CF}; X=[]; moved=[]
    def snap(t,p):
        # keep a marker on its own land
        d,o=own(p)
        if d>0 and d<1.2:
            q=nearest_points(G[o],Point(p))[0]; v=(q.x-p[0],q.y-p[1]); n=math.hypot(*v) or 1; p=(q.x+v[0]/n*.12,q.y+v[1]/n*.12)
        return (round(p[0],2),round(p[1],2)),d,o
    for t,(lo,la) in LL.items():
        e=CFd.get(t); kind='C' if t in CAPS else 'S' if t in HOME or t in KIND_S else 'P'
        p=geo(lo,la); (q,d,o)=snap(t,p)
        if e:
            m=e['m']; dm,om=own(m[:2]); off=math.dist(q,m[:2])
            if d>1.2 or (o!=om and dm<.8) or off>14 or (d>.25 and dm<.05 and off<4): q=(m[0],m[1])      # the base map moved this island: trust the old marker
            elif off>.8: moved.append((round(off,1),t))
            s=e['p'][2]; r=m[2]
        else: s=.0023; r=.8
        if kind=='P': r=max(.94,min(1.06,r*1.2))
        if kind=='S': r=.68; s=min(s,.0022)
        if kind=='C': r=1.48; s=.0029
        q=(round(q[0]+ADJ.get(t,(0,0))[0],2),round(q[1]+ADJ.get(t,(0,0))[1],2))
        X.append(dict(t=t,k=kind,m=(q[0],q[1],.6 if kind=='S' else round(r,2)),s=.00192 if kind=='S' else round(s,5),w='SemiBold' if kind=='S' else 'Bold'))
    for t,(lo,la) in STAR_NEW.items():
        q,d,o=snap(t,geo(lo,la)); q=(round(q[0]+ADJ.get(t,(0,0))[0],2),round(q[1]+ADJ.get(t,(0,0))[1],2)); r,s=BIG.get(t,(.94,.0021)); X.append(dict(t=t,k='P',m=(*q,r),s=s,w='Bold'))
    for L in(HAND,WORLD):
        for t,lo,la in L:
            q,d,o=snap(t,geo(lo,la)); q=(round(q[0]+ADJ.get(t,(0,0))[0],2),round(q[1]+ADJ.get(t,(0,0))[1],2)); X.append(dict(t=t,k='P',m=(*q,.94),s=.0021,w='Bold') if t in KIND_P else dict(t=t,k='S',m=(*q,.6),s=.00192 if L is HAND else .0019,w='SemiBold'))
    for t,lo,la,o_ in LEASE: q,d,o=snap(t,geo(lo,la)); X.append(dict(t=t,k='L',lo=o_,m=(round(q[0]+ADJ.get(t,(0,0))[0],2),round(q[1]+ADJ.get(t,(0,0))[1],2),.8),s=.0020,w='SemiBold'))
    for t,lo,la,o_ in INDIA: q,d,o=snap(t,geo(lo,la)); X.append(dict(t=t,k='N',lo=o_,m=(round(q[0]+ADJ.get(t,(0,0))[0],2),round(q[1]+ADJ.get(t,(0,0))[1],2),.72),s=.0019,w='SemiBold'))
    for t,lo,la,o_ in ENCLAVE: q,d,o=snap(t,geo(lo,la)); X.append(dict(t=t,k='E',lo=o_,m=(round(q[0]+ADJ.get(t,(0,0))[0],2),round(q[1]+ADJ.get(t,(0,0))[1],2),.94),s=.0021,w='Bold'))
    for c in special: X.append(dict(c,k='D'))
    for c in X:
        if c['t'] in TEXT_AT: c['fix']=TEXT_AT[c['t']]
        c['sid']=c['t']; c['t']=tr(c['t']); c['now']=note(c['sid'])
        if c.get('sub'): c['sub']=tr(c['sub'])
    for c in X: c['own']=own(c['m'][:2])[1] if c['k']!='D' else None
    seen=collections.Counter()
    # obstacles
    GB_=[];GN=[]
    for l in LAB:
        th=math.radians(l['th']); pos=[(a,b) for a,b,*_ in l['pts']] if l['pts'] else [(l['x']+u*math.cos(th)-v*math.sin(th),l['y']+u*math.sin(th)+v*math.cos(th)) for u,v,r in path_pos(len(l['t']),l['sp'],l['k'],l['mode'],l['th'])]
        for (a,b),ch in zip(pos,l['t']): h=l['s']*1000*.5; GB_.append(Box(a-h,b-h*.96,a+h,b+h*.96)); GN.append(l['t']+'/'+ch)
    TG=STRtree(GB_); HB=[Box(*b) for b in HYD]; TH=STRtree(HB)
    def samp(gs,st=.3):
        P=[]
        for g in gs:
            n=max(1,int(g.length/st)); P+= [g.interpolate(i*st).coords[0] for i in range(n+1)]
        return np.array(P)
    from lib import lines,polys
    from shapely.geometry import LineString
    BD=[];os_=list(G)
    for i,a in enumerate(os_):
        for b in os_[i+1:]:
            if G[a].distance(G[b])<.05:
                x=G[a].boundary.intersection(G[b].buffer(.06)); BD+=[l for l in lines(x) if l.length>.05]
    BP=samp(BD+[LineString(L) for n,o,L in F['dep']]+[LineString(L) for n,o,L in F['riv']]+extra); CO=samp([l for g in G.values() for p in polys(g) if p.area>.8 for l in [p.exterior]]); kB=cKDTree(BP); kC=cKDTree(CO)
    MK=[Point(c['m'][0],c['m'][1]).buffer(c['m'][2]*(1 if c['k']!='S' else .95)) for c in X]+[Point(p).buffer(2.4) for p in nodes]; TM=STRtree(MK); LG=[(o,g) for o,g in G.items()]; TL=STRtree([g for o,g in LG])
    clash=[(c['t'],GN[j],round(GB_[j].intersection(MK[i]).area/MK[i].area,2)) for i,c in enumerate(X) for j in TG.query(MK[i]) if GB_[j].intersection(MK[i]).area>.06*MK[i].area]
    if verbose: print('towns',len(X),'moved',sorted(moved,reverse=True)[:12],len(moved)); print('markers under lettering',clash)
    for t,k,o_,m,p,*_ in HANDSET: n=len(tr(t)); h=.95; w=n*1.05; GB_.append(Box(p[0]-w,p[1]-h,p[0]+w,p[1]+h+(1.6 if _ and _[0] else 0))); GN.append(tr(t)); MK.append(Point(m[:2]).buffer(m[2]))          # the hand-set towns keep others away
    TG=STRtree(GB_); TM=STRtree(MK)
    # candidates
    def nin(k,b,pts):
        cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2; r=math.hypot(b[2]-b[0],b[3]-b[1])/2; I=k.query_ball_point((cx,cy),r); 
        if not I: return 0
        q=pts[I]; return int(((q[:,0]>b[0])&(q[:,0]<b[2])&(q[:,1]>b[1])&(q[:,1]<b[3])).sum())
    pref={0:0,180:.25,90:.45,270:.35,45:.4,315:.35,135:.55,225:.5,22:.15,338:.12,158:.35,202:.35}
    CA=[]
    for i,c in enumerate(X):
        n=len(c['t']); s=c['s']*1000; sp=s*1.03; w=(n-1)*sp+s; h=s*.98; sub=c.get('sub'); hh=h+(s*.86 if sub else 0); w=max(w,len(sub)*s*.8) if sub else w; x,y,r=c['m']; L=[]
        for ring,dd in enumerate((.32,1.1,2.1,3.3,4.6)):
            for a in range(0,360,22):
                a=round(a/22)*22 if a%45 else a
            for a in (0,22,45,90,135,158,180,202,225,270,315,338):
                ca,sa=math.cos(math.radians(a)),-math.sin(math.radians(a))
                # box centre so that the box touches a circle of radius r+dd in direction a
                R=r+dd; tx=(w/2+R)/abs(ca) if abs(ca)>1e-6 else 1e9; ty=(hh/2+R*.95)/abs(sa) if abs(sa)>1e-6 else 1e9; t=min(tx,ty)
                if a in(22,338,158,202): bx=x+math.copysign(w/2+R*.93,ca); by=y+sa/abs(sa)*(hh*.42)
                elif a in(45,315,135,225): bx=x+math.copysign(w/2+R*.6,ca); by=y+math.copysign(hh/2+R*.55,sa)
                else: bx=x+ca*t; by=y+sa*t
                b=(bx-w/2,by-hh/2,bx+w/2,by+hh/2)
                if b[0]<1.5 or b[2]>1398.5 or b[1]<1.2 or b[3]>548: continue
                g=Box(*b); co=pref[a]+(0 if ring==0 else 1.1+.55*ring)
                g2=Box(b[0]-.22,b[1]-.12,b[2]+.22,b[3]+.12)
                for j in TG.query(g2):
                    A=GB_[j].intersection(g2).area; co+= (2.4+3.2*A) if A>.05 else 0
                pc=Point(bx,by); lo_=[LG[j][0] for j in TL.query(pc) if LG[j][1].contains(pc)]; co+= .8 if lo_ and c.get('own') and lo_[0]!=c['own'] else 0
                for j in TH.query(g): co+=1.6+1.6*HB[j].intersection(g).area
                for j in TM.query(g):
                    if j!=i: A=MK[j].intersection(g).area; co+= 4+8*A if A>.02 else 0
                gw=Box(b[0]-.4,b[1]-.25,b[2]+.4,b[3]+.25)
                for j in TM.query(gw):
                    if j!=i and MK[j].intersection(gw).area>.02 and MK[j].intersection(g).area<=.02: co+=.9
                co+=.17*nin(kB,b,BP)+.055*nin(kC,b,CO)
                L.append((co,g,(round(bx,2),round(by-(hh-h)/2,2)),ring,a))
        if c.get('fix'):
            bx,by=c['fix']; L=[(0,Box(bx-w/2,by-h/2,bx+w/2,by-h/2+hh),(bx,by),0,0)]
        L.sort(key=lambda q:q[0]); CA.append(L[:26])
    # pairwise
    allc=[(i,j) for i,L in enumerate(CA) for j in range(len(L))]; gg=[CA[i][j][1].buffer(.12,cap_style=3,join_style=2) for i,j in allc]; T=STRtree(gg); idx={v:k for k,v in enumerate(allc)}; NB=[[] for _ in allc]
    for k,g in enumerate(gg):
        i,j=allc[k]
        for m in T.query(g):
            i2,j2=allc[m]
            if i2!=i:
                A=gg[m].intersection(g).area
                if A>.01: NB[k].append((i2,j2,3.0+4.5*A))
    rng=random.Random(seed); best=None
    for rs in range(14):
        cur=[0 if rs==0 else rng.randrange(min(4,len(L))) for L in CA]
        for it in range(60):
            ch=0; order=list(range(len(CA))); rng.shuffle(order)
            for i in order:
                bc=None
                for j in range(len(CA[i])):
                    c=CA[i][j][0]+sum(w for i2,j2,w in NB[idx[(i,j)]] if cur[i2]==j2)
                    if bc is None or c<bc[0]-1e-9: bc=(c,j)
                if bc[1]!=cur[i]: cur[i]=bc[1]; ch+=1
            if not ch: break
        tot=sum(CA[i][j][0] for i,j in enumerate(cur))+sum(w for i,j in enumerate(cur) for i2,j2,w in NB[idx[(i,j)]] if cur[i2]==j2)/2
        if best is None or tot<best[0]: best=(tot,cur[:])
    tot,cur=best; res=[];bad=[]
    for i,c in enumerate(X):
        co,g,p,ring,a=CA[i][cur[i]]; ov=[(X[i2]['t'],round(w,1)) for i2,j2,w in NB[idx[(i,cur[i])]] if cur[i2]==j2]
        if co>2.6 or ov: bad.append((round(co,1),c['t'],c['k'],ov))
        d=dict(c); d.update(x=p[0],y=p[1],leader=ring>0); res.append(d)
        if c['sid'] in TEXT_MOVE: d.update(x=TEXT_MOVE[c['sid']][0],y=TEXT_MOVE[c['sid']][1],leader=False)
    for t,k,o_,m,p,*v in HANDSET:
        d,o=own(m[:2]); assert o==o_ and d<.9 or k=='D' and G[v[1][0]].distance(Point(m[:2]))<.9>G[v[1][1]].distance(Point(m[:2])),(t,o,d)
        res.append(dict(t=tr(t),sid=t,k=k,lo=o_,m=m,s=.0019 if k!='T' else .00178,w='SemiBold' if k in('N','T') else 'Bold',now=note(t),own=o_,x=p[0],y=p[1],leader=True,**(dict(sub=v[0] and tr(v[0]),duo=v[1]) if v else {})))
    from fill import fill
    res+=fill(res,snap,geo,GB_,HB,lambda b:nin(kB,b,BP),lambda b:nin(kC,b,CO),G,nodes,verbose)
    if verbose: bad.sort(reverse=True,key=lambda b:b[0]+sum(w for _,w in b[3])); print('total cost',round(tot,1),'difficult',len(bad)); print(bad[:70])
    json.dump(res,open(out,'w'),ensure_ascii=False); return res
