"""Ottoman Europe as the treaty of Adrianople (1829) left it: Greece (Arta - Volo, protocol of 22 March 1829), Serbia (six districts returned, 1833), Wallachia, Moldavia"""
from gt import *
from geoall import geo
from ne import rivers
from china import wig
g_=lambda L:[tuple(map(float,geo(*p[:2]))) for p in L]
def rv(name,a,b):
    best=None
    for l in rivers(name):
        d=l.distance(Point(a))+l.distance(Point(b))
        if best is None or d<best[0]: best=(d,l)
    l=best[1]; s,t=l.project(Point(a)),l.project(Point(b)); c=[p[:2] for p in substring(l,min(s,t),max(s,t)).coords]; print(name,round(best[0],3),len(c)); return c if s<=t else c[::-1]
def hav(L): return L
def balkans(G):
    ot=G['OT']; dep=[];riv=[]
    # the Danube from the Iron Gate to the mouth of the Pruth
    P_=[l for l in rivers('Danube') if len(l.coords)>20]; c=(23.32,43.89); up=min(P_,key=lambda l:l.distance(Point(20,45))); lo=min(P_,key=lambda l:l.distance(Point(27,44.1)))
    def part(l,a,b):
        s,t=l.project(Point(a)),l.project(Point(b)); q=[p[:2] for p in substring(l,min(s,t),max(s,t)).coords]; return q if s<=t else q[::-1]
    D=g_(part(up,(22.42,44.66),c)+part(lo,c,(28.20,45.46))[1:])
    timok=[(22.67,44.21),(22.58,44.08),(22.44,43.99),(22.37,43.84)]
    ser=[(22.37,43.84),(22.42,43.68),(22.52,43.52),(22.40,43.40),(22.10,43.42),(21.88,43.48),(21.70,43.46),(21.45,43.44),(21.22,43.37),(20.98,43.32),(20.82,43.27),(20.62,43.29),(20.44,43.30),(20.24,43.35),(20.05,43.44),(19.86,43.53),(19.64,43.62),(19.50,43.78),(19.42,43.94),(19.55,44.05)]
    drina=rv('Drina',(19.55,44.05),(19.33,44.90))
    grc=[(21.06,39.03),(21.25,39.05),(21.48,39.10),(21.75,39.05),(22.00,39.08),(22.25,39.03),(22.50,39.07),(22.72,39.06),(22.90,39.10)]
    mil=[(26.38,45.86),(26.62,45.86),(26.88,45.78),(27.18,45.70),(27.36,45.64),(27.48,45.58)]; sir=[(27.48,45.58),(27.62,45.52),(27.80,45.47),(28.01,45.41)]
    pr=rv('Prut',(28.20,45.47),(28.26,46.45)); wall=[(28.26,46.45),(28.55,46.55),(28.90,46.62),(29.25,46.68),(29.62,46.73)]
    return dict(dan=D,timok=g_(wig(timok,41)),ser=g_(wig(ser,42)),drina=g_(drina),grc=g_(wig(grc,43)),mil=g_(wig(mil,44)),sir=g_(wig(sir,45)),prut=g_(pr),wall=g_(wig(wall,46,amp=.08)))
