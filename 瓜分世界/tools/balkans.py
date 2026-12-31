"""Ottoman Europe as the treaty of Adrianople (1829) left it: Greece (Arta - Volo, protocol of 22 March 1829), Serbia (six districts returned, 1833), Wallachia, Moldavia"""
from gt import *
from geoall import geo
from ne import rivers
from china import wig
# Greece, lon/lat, from the Gulf of Arta to the Bay of Sourpi on the Gulf of Volo. The frontier of the protocol of 22 March 1829, taken up again in 1831 and marked out in 1832, became a boundary between districts when Thessaly was ceded in 1881, and today's municipalities still keep to it:
# north of Menidi, the hills of Agrafa, the crest of the Othrys south of Domokos, then the stream of Sourpi. Agrafa and Fourna are Greek, Petrilo, Domokos and Almyros Ottoman. Checked against Baker, Memoir on the Northern Frontier of Greece (JRGS 7, 1837):
# within 3 km of his Menidi, Bugikaki, Zacharachi Vrisi and Jeracovouni, 4 of Janitzou, which has since moved, 6 of Mount Itamos; the last stretch is as long as he gives it. OpenStreetMap contributors (ODbL): the north side of Aetolia-Acarnania, Evrytania, Makrakomi, Lamia, Stylida and Sourpi, thinned out to .006 degrees
GREECE=[(21.106,39.054),(21.087,39.081),(21.109,39.086),(21.094,39.100),(21.125,39.124),(21.179,39.127),(21.192,39.137),(21.201,39.124),(21.234,39.132),(21.271,39.117),(21.324,39.146),(21.323,39.161),(21.373,39.174),(21.396,39.165),(21.426,39.177),
        (21.449,39.190),(21.445,39.205),(21.461,39.202),(21.506,39.236),(21.539,39.216),(21.560,39.218),(21.577,39.239),(21.609,39.241),(21.636,39.257),(21.646,39.245),(21.686,39.252),(21.693,39.233),(21.706,39.228),(21.689,39.219),(21.699,39.182),
        (21.744,39.179),(21.734,39.152),(21.723,39.149),(21.730,39.114),(21.767,39.113),(21.771,39.102),(21.811,39.119),(21.818,39.127),(21.813,39.138),(21.835,39.154),(21.857,39.152),(21.874,39.123),(21.895,39.123),(21.901,39.107),(21.931,39.102),
        (21.954,39.024),(21.989,39.038),(22.008,39.030),(22.020,39.045),(22.063,39.052),(22.050,39.060),(22.043,39.082),(22.067,39.086),(22.079,39.108),(22.101,39.079),(22.100,39.064),(22.127,39.064),(22.123,39.043),(22.152,39.052),(22.144,39.024),
        (22.199,39.010),(22.202,39.023),(22.240,39.009),(22.279,39.019),(22.299,39.001),(22.339,39.001),(22.347,39.027),(22.339,39.055),(22.376,39.029),(22.378,39.010),(22.389,39.002),(22.401,39.010),(22.453,39.001),(22.472,39.010),(22.538,39.001),
        (22.595,39.018),(22.611,39.047),(22.664,39.055),(22.687,39.048),(22.686,39.034),(22.707,39.019),(22.733,39.013),(22.746,39.018),(22.756,39.049),(22.772,39.046),(22.786,39.058),(22.791,39.095),(22.778,39.108),(22.854,39.143),(22.855,39.153)]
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
    mil=[(26.38,45.86),(26.62,45.86),(26.88,45.78),(27.18,45.70),(27.36,45.64),(27.48,45.58)]; sir=[(27.48,45.58),(27.62,45.52),(27.80,45.47),(28.01,45.41)]
    pr=rv('Prut',(28.20,45.47),(28.26,46.45)); wall=[(28.26,46.45),(28.55,46.55),(28.90,46.62),(29.25,46.68),(29.62,46.73)]
    return dict(dan=D,timok=g_(wig(timok,41)),ser=g_(wig(ser,42)),drina=g_(drina),grc=g_(GREECE),mil=g_(wig(mil,44)),sir=g_(wig(sir,45)),prut=g_(pr),wall=g_(wig(wall,46,amp=.08)))
