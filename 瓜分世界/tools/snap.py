"""snap traced polylines to real features (borders, rivers) by least-cost path"""
import numpy as np,pickle,json,heapq,math
from geo import *
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Point,box,shape
from shapely.ops import unary_union,linemerge
class Net:
    def __init__(s): s.xy=[]; s.src=[]; s.adj=[]; s.key={}
    def node(s,p,src,uniq=False):
        k=(round(p[0],3),round(p[1],3),src)
        if k in s.key: return s.key[k]
        i=len(s.xy); s.xy.append((float(p[0]),float(p[1]))); s.src.append(src); s.adj.append([]); s.key[k]=i; return i
    def line(s,C,src,step=.3):
        C=np.asarray(C,float); prev=None
        for a,b in zip(C[:-1],C[1:]):
            d=np.hypot(*(b-a)); n=max(1,int(math.ceil(d/step)))
            for t in range(n+1):
                q=a+(b-a)*t/n; i=s.node(q,src)
                if prev is not None and prev!=i:
                    L=math.dist(s.xy[prev],s.xy[i]); s.adj[prev].append((i,L,0)); s.adj[i].append((prev,L,0))
                prev=i
    def connect(s,r=.4,pen=.25):
        X=np.array(s.xy); T=cKDTree(X)
        for i,j in T.query_pairs(r):
            if s.src[i]!=s.src[j] or True:
                d=math.dist(s.xy[i],s.xy[j])
                if d<1e-9 or s.src[i]!=s.src[j]: s.adj[i].append((j,d,pen if d>1e-6 else 0)); s.adj[j].append((i,d,pen if d>1e-6 else 0))
        s.X=X; s.T=T
    def path(s,trace,sigma=.6,fac=None,start=None,end=None,maxd=3.0):
        fac=fac or {}; tl=LineString(trace); from shapely import distance,points
        D=distance(points(s.X),tl); 
        a=start or trace[0]; b=end or trace[-1]
        ia=int(np.argmin(np.hypot(*(s.X-np.array(a)).T)+np.where(D<maxd,0,99))); ib=int(np.argmin(np.hypot(*(s.X-np.array(b)).T)+np.where(D<maxd,0,99)))
        dist={ia:0.0}; pv={}; H=[(0.0,ia)]; seen=set()
        while H:
            d,u=heapq.heappop(H)
            if u in seen: continue
            seen.add(u)
            if u==ib: break
            for v,L,pen in s.adj[u]:
                if v in seen or D[v]>maxd: continue
                m=.5*(D[u]+D[v]); f=.5*(fac.get(s.src[u],1)+fac.get(s.src[v],1)); c=L*(1+(m/sigma)**2)*f+pen
                if d+c<dist.get(v,1e18): dist[v]=d+c; pv[v]=u; heapq.heappush(H,(d+c,v))
        P=[ib]; 
        while P[-1]!=ia: P.append(pv[P[-1]])
        P=P[::-1]; return [s.xy[i] for i in P],[s.src[i] for i in P]
