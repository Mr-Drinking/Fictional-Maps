"""geometry, stage 2: East Asia, Arabia, Africa, the Americas"""
from geom1 import *
from ne import *
import re
def lm(g): return g if g.geom_type=='LineString' else linemerge(g)
def names(*pre):
    r=[]
    for p in pre:
        if re.search(r'_\d+$',p) and p in PV: r.append(p)
        else: r+=[k for k in PV if re.sub(r'_\d+$','',k)==p]
    return r
def wig(P,seed,amp=.13,step=.45): return roughen(P,amp=amp,seed=seed,step=step)
def simp(P,t=.07): return list(ls(P).simplify(t).coords)
LOG={}
def near_on(g,p): q=nearest_points(g.boundary,Point(p))[0]; return (q.x,q.y)
if __name__!='__main__': pass
A0={k:g.area for k,g in G.items()}
# ---------------------------------------------------------------- 1 East Asia
J0=(1095.75,192.25)
b0=G['RU'].boundary; q=nearest_points(b0,Point(J0))[0]; J0=(q.x,q.y)
q=nearest_points(b0,Point(1162.75,159.12))[0]; JM=(q.x,q.y)
J1=join(route('RU-HB'))[0]; J10=join(route('RU-HB'))[-1]
rg=join(route('RU-GB')); rg=[p for p in rg if p[0]>J0[0]+.5]
LA=pin(rg,J0,J1); LB=join(route('RU-HB')); LC=pin(join(route('RU-MZ',seed=11)),J10,JM)
gh=route('GB-HB',seed=5); LD=pin(join(gh),J1,None); J3=LD[-1]
xn=route('GB-XN',seed=7); LE=pin(join(xn),J3,None); J4=LE[-1]
LF=pin(join(route('WX-GX')),J4,None); J5=LF[-1]; LG=extend(pin(join(route('WX-GDg')),J5,None),2.0)
fg=route('FR-GB',seed=3); LH=join(fg); J7=LH[0]
fl=route('FR-GB-Laos'); LI=extend(pin(join(fl),J7,None),2.0)
print('J0',J0,'JM',JM,'J1',J1,'J3',J3,'J4',J4,'J5',J5,'J7',J7,'end',LG[-1],LH[-1],LI[-1])
W1=Polygon([J0,(1088,200),(1080,215),(1074,235),(1072,262),(1078,282),(1084,287),(1086.2,292),(1088.8,296.4),(1094,304),(1100,316.5),(1112,318),(1122,308),(1130,300),(1138,285),(1145,268),(1160,258),(1166,245),(1174,232),(1177,222),(1172,212),(1178,200),(1180,192),(1176,187.2),(1170,188.6),(1163.5,187),(1165.6,182),(1166.5,179),(1168,172),(1166,164),JM,(1155,154),(1130,163),(1110,174),(1098,184)])
print('W1 valid',W1.is_valid)
f,o=recut(W1,[LA,LB,LC,LD,LE,LF,LG,LH,LI],[(1115,182,'RU'),(1150,172,'RU'),(1140,215,'JP'),(1165,175,'JP'),(1085,215,'GB'),(1090,245,'GB'),(1116,243,'GB'),(1143,251,'GB'),(1105,262,'FR'),(1100,285,'FR'),(1078.5,275,'GB')],owners=['GB','JP','FR','RU'],log='EA')
print('EA faces',[(round(a.area,1),w) for a,w in zip(f,o)])
EA=dict(J0=J0,JM=JM,J1=J1,J3=J3,J4=J4,J5=J5,J7=J7,J10=J10,RU_HB=route('RU-HB'),RU_MZ=LC,GB_HB=gh,GB_XN=xn,FR_GB=fg,FR_LAO=fl)
# ---------------------------------------------------------------- 2 Arabia
S={n:g for n,g in a1('SAU')}; C=c0(); rA='SAsia_Arabia'
kw=tomap(shared(C['SAU'],C['KWT'])[0],rA); iq=tomap(shared(C['SAU'],C['IRQ'])[0],rA); jo=tomap(shared(C['SAU'],C['JOR'])[0],rA); ye=tomap(shared(C['SAU'],C['YEM'])[0],rA)
def bnd(a,b): L=shared(S[a],S[b]); return [tomap(l,rA) for l in L]
corner=pt(37.98,30.50,rA)                                   # eastern corner of the Jordan border
tri=pt(38.93,29.0-.35,rA)
hw=bnd("Ha'il",'Tabuk')+bnd("Ha'il",'Al Madinah'); 
for n,L in(('Hail-Tabuk',bnd("Ha'il",'Tabuk')),('Hail-Mad',bnd("Ha'il",'Al Madinah')),('Qas-Mad',bnd('Al Quassim','Al Madinah')),('Riy-Mad',bnd('Ar Riyad','Al Madinah')),('Riy-Mak',bnd('Ar Riyad','Makkah')),('Riy-Asir',bnd('Ar Riyad','`Asir')),('Naj-Asir',bnd('Najran','`Asir')),('Jawf-Tabuk',bnd('Al Jawf','Tabuk')),('Jawf-Hail',bnd('Al Jawf',"Ha'il"))):
    print(n,[(len(l),tuple(round(v,1) for v in l[0]),tuple(round(v,1) for v in l[-1])) for l in L[:3]])
# --- Anglo-Ottoman border as it stood before 1914, Yemen excepted (British)
Pa=lambda L:[pt(p,q,rA) for p,q in L]
from refmap import ref2ll
def rpx(L): q=ref2ll([(200+x/2,300+y/2) for x,y in L]); return Pa([(float(u),float(v)) for u,v in q])     # points read off the author's reference map (2x crop)
yem=ye if ye[0][0]>ye[-1][0] else ye[::-1]                    # Yemen border, east -> west
inner=rpx([(838,447),(820,430),(770,415),(735,401),(700,385),(660,345),(640,310),(610,260),(590,220),(580,180),(565,165),(540,155),(510,140),(460,134),(410,138),(365,147),(340,155),(325,180),(312,210),(300,245),(286,280),(275,310),(262,370),(260,420),(290,460),(315,500),(322,540),(318,600),(335,640),(380,690),(410,720),(425,750),(428,800),(425,850),(422,915),(432,935),(460,950),(510,960),(525,980),(540,1010),(580,1050),(605,1060),(620,1085),(615,1110),(622,1135),(648,1165),(645,1190),(625,1215),(610,1235),(590,1265),(586,1285)])
idr=rpx([(450,1232),(464,1228),(490,1229),(520,1245),(540,1285),(553,1308),(560,1326)])   # Idrisi coast, outside Ottoman rule on the reference map
kwN=tomap(max(shared(C['KWT'],C['IRQ']),key=lambda l:l.length),rA); kwN=kwN if kwN[0][0]<kwN[-1][0] else kwN[::-1]
k=min(range(len(kwN)),key=lambda i:math.dist(kwN[i],inner[0])); kE=simp(kwN[k:],.06); kKW=k            # Kuwait - Iraq border down to the Gulf
i1=min(range(len(yem)),key=lambda i:math.dist(yem[i],inner[-1])); i2=min(range(len(yem)),key=lambda i:math.dist(yem[i],idr[-1])); yN=simp(yem[min(i1,i2):max(i1,i2)+1],.05); yN=yN if math.dist(yN[0],inner[-1])<math.dist(yN[-1],inner[-1]) else yN[::-1]
nye=rpx([(586,1285),(592,1298),(606,1304),(650,1308),(682,1322),(706,1340),(728,1362),(746,1383),(757,1404),(752,1424),(735,1446),(715,1470),(712,1498),(705,1521),(690,1527),(662,1534),(648,1552),(636,1564),(612,1583),(596,1592),(586,1600)])
L_OT=[(888.6,226.6)]+kE[::-1]+wig(inner[:-1],61,amp=.09,step=.7)+wig(nye,63,amp=.1,step=.7); L_OT=extend([p for i,p in enumerate(L_OT) if i==0 or math.dist(p,L_OT[i-1])>.03],1.6)
print('nye',nye[0],nye[-1]); NYE=nye
L_QA=[(895.6,247.0),(895.98,247.4),(896.05,248.53),(896.47,249.4),(896.72,249.93),(897.4,250.0),(898.6,249.92)]
print('kE',kE[0],kE[-1],'inner',inner[0],inner[-1],'yN',yN[0],yN[-1],'idr',idr[0],idr[-1],'QA',L_QA[0],L_QA[-1])
W2=Polygon([(886.6,225.6),(889.0,228.0),(893,234),(898,238.5),(904,241.5),(913,241.5),(916.5,238),(920,240),(921,247),(929,254),(934,261),(930,272),(918,285),(902,294),(884,297.8),(868,300),(866.3,298.4),(863.8,293),(861.4,287.5),(859.5,284),(856,274),(849,264),(846,254),(840,247),(833,237),(832.9,234.2),(834.0,229.2),(836,216),(844,203),(860,203),(872,209),(880,218),(883.5,222.5)])
f,o=recut(W2,[L_OT,L_QA],[(845,240,'OT'),(860,268,'OT'),(862,207,'OT'),(878,220.5,'OT'),(870,287,'OT'),(862.6,278.4,'OT'),(875,245,'GB'),(905,262,'GB'),(885,285,'GB'),(855,220,'GB'),(884.6,229.5,'GB'),(885.8,226.7,'GB'),(897.4,245,'OT')],owners=['GB','OT'],log='AR')
print('Arabia',[(round(a.area,1),w,tuple(round(v,1) for v in a.representative_point().coords[0])) for a,w in zip(f,o)])
# Sinai: Rafah - Aqaba line of 1906
rs=tomap(max(shared(C['EGY'],C['ISR']),key=lambda l:l.length),rA); rs=rs if rs[0][1]<rs[-1][1] else rs[::-1]; rs=extend(extend(simp(rs,.07),1.2),1.2,end=False); print('Rafah-Aqaba',rs[0],rs[-1])
W2b=Polygon([(818,212),(835.5,213.5),(836.5,221),(835.6,227.6),(834.2,230.2),(833.2,235),(831.5,238.5),(826,236.8),(821,232),(818,225)])
west_=Polygon([(rs[0][0]-14,rs[0][1])]+rs+[(rs[-1][0]+.4,238.8),(rs[0][0]-14,238.8)]) 
# Sinai stays Ottoman: the canal is the frontier
# ---------------------------------------------------------------- 3 Kamerun 1911-14
rF='Africa'; P=lambda L:[pt(a,b,rF) for a,b in L]
ng=shared(C['CMR'],C['NGA']); ng=max(ng,key=lambda l:l.length); ng=tomap(ng,rF)
west=cut(ng,ng[0],pt(10.6,7.06,rF))
gw=simp(west,.06)+wig(P([(10.62,7.08),(10.9,7.5),(11.2,7.9),(11.5,8.3),(11.88,8.7),(12.2,8.93),(12.52,8.92),(12.78,9.12),(12.88,9.36),(12.95,9.68),(13.02,10.02),(13.08,10.4),(13.2,10.8),(13.33,11.2),(13.48,11.6),(13.62,12.0),(13.9,12.3),(14.12,12.52),(14.4,12.75)]),31,amp=.2)
gw=[pt(8.45,4.3,rF)]+gw
fs=wig(P([(9.0,.5),(9.45,.58),(9.9,.68),(10.5,.8),(11.0,.92),(11.36,.96),(12.0,1.02),(12.6,1.1),(13.13,1.18),(13.5,1.3),(13.9,1.28),(14.3,1.36),(14.8,1.45),(15.3,1.56),(15.8,1.63),(16.06,1.62)]),32,amp=.13)+wig(P([(16.12,1.45),(15.95,1.08),(15.92,.7),(16.05,.3),(16.2,0),(16.34,-.4),(16.52,-.8),(16.7,-1.18),(16.8,-1.42),(17.0,-1.75)]),33,amp=.16)
lob=tomap(rivers('Lobaye')[0],rF); lob=cut(lob,pt(17.7,3.95,rF),lob[-1]) 
fm=wig(P([(17.2,-1.5),(16.95,-1.2),(16.98,-.8),(17.08,-.3),(17.2,.3),(17.34,.9),(17.44,1.45),(17.45,2.1),(17.5,2.7),(17.55,3.2),(17.62,3.6)]),34,amp=.16)+simp(lob,.06)+[pt(18.95,3.62,rF)]
log_=tomap(rivers('Logone')[0],rF); ch=tomap(rivers('Chari')[0],rF)
lg=cut(log_,pt(16.3,9.4,rF),log_[-1]); cc=cut(ch,lg[-1],ch[-1])
fn=wig(P([(18.95,3.8),(18.64,3.83),(18.36,4.15),(18.0,4.5),(17.7,4.9),(17.35,5.4),(17.02,6.0),(16.8,6.7),(16.66,7.4),(16.62,7.92),(16.8,8.35),(16.84,8.7),(16.6,9.05)]),35,amp=.16)+simp(lg,.06)+simp(cc,.06); fn=extend(fn,1.0)
print('gw end',gw[-1],'fs',fs[0],fs[-1],'fm',fm[0],fm[-1],'fn',fn[0],fn[-1],'lg',lg[0],lg[-1])
W3=Polygon([(727,337),(727.5,325),(735,315),(742,305),(745.5,299),(750.3,296.8),(752,295),(754.5,293.8),(758.5,295),(764,300),(770,312),(775,322),(774.5,328.3),(776,333),(774,345),(770,353),(766,359),(761.5,359.5),(755,358),(745,360),(737,361),(731,352),(730,340)])
f,o=recut(W3,[gw,fs,fm,fn],[(740.8,313.4,'GB'),(745,325,'DE'),(752,302,'DE'),(745,352,'FR'),(768,341,'FR'),(770,318,'FR')],owners=['GB','FR','DE'],log='KM')
print('Kamerun',[(round(a.area,1),w) for a,w in zip(f,o)])

# ---------------------------------------------------------------- 4 whole-province transfers
from shapely.strtree import STRtree
PN=list(PV); PG=[PV[n] for n in PN]; PT=STRtree(PG)
def region(ns,r=.9,tol=.13):
    """area nearest to provinces `ns`, borders with other provinces simplified"""
    A=uu([PV[n].buffer(.01) for n in ns]); 
    oth=[PN[i] for i in PT.query(A.buffer(r+.5)) if PN[i] not in ns]; B=uu([PV[n].buffer(.01) for n in oth])
    # province boundary between A and the others, simplified as one line set
    a=A.buffer(r).difference(B); a=uu([a,A.buffer(.02)]); 
    big=[p for p in polys(a) if p.area>.05]; return uu([Polygon(p.exterior.simplify(tol)) for p in big])
def transfer(ns,src,dst,extra=None,tol=.13):
    Rg=region(ns,tol=tol); Rg=Rg if extra is None else Rg.difference(extra)
    for s_ in src:
        pc=G[s_].intersection(Rg,grid_size=.001); pc=uu([p for p in polys(pc) if p.area>.02])
        if pc.is_empty: continue
        G[s_]=uu([p for p in polys(G[s_].difference(Rg,grid_size=.001)) if p.area>.012]); G[dst]=close_inner([G[dst],pc]) if G[dst].distance(pc)<.2 else uu([G[dst],pc])
    return Rg
togo=wig(P([(1.32,5.7),(1.2,6.12),(1.17,6.18),(.98,6.17),(.78,6.32),(.55,6.36),(.5,6.56),(.33,6.68),(.12,6.72),(.03,7.05),(-.02,7.4),(.03,7.75),(-.03,8.12),(-.14,8.45),(-.19,8.85),(-.13,9.2),(-.02,9.55),(-.06,10.0),(-.15,10.4),(-.3,10.8),(-.38,11.14),(-.42,11.35)]),41,amp=.2)
togo_strip=Polygon(togo+P([(1.0,11.35),(1.9,10.0),(1.9,5.7)]))
gh_=region(['Ghana_%d'%i for i in range(1,7)]); 
transfer(['Gambia_1','Gambia_2'],['FR'],'GB'); transfer(['Sierra_Leone_1','Sierra_Leone_2'],['FR'],'GB')
# Gold Coast first goes to Britain, the strip east of the 1914 line to Togo
Gs=G['FR'].intersection(gh_,grid_size=.001); G['FR']=uu([p for p in polys(G['FR'].difference(gh_,grid_size=.001)) if p.area>.012])
east_=uu([p for p in polys(Gs.intersection(togo_strip,grid_size=.001))]); westp=uu([p for p in polys(Gs.difference(togo_strip,grid_size=.001)) if p.area>.05])
G['GB']=uu([G['GB'],westp]); G['DE']=close_inner([G['DE'],east_])
transfer(['Rwanda_1','Rwanda_2','Burundi_1','Burundi_2'],['BE'],'DE')
# lake artefact in the Gold Coast (0.4-unit triangle left by the base map)
g=[]
for p in polys(G['GB']):
    if p.contains(Point(692,315)): p=Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>1.0])
    g.append(p)
G['GB']=uu(g)
for k in G:
    n0=len(polys(G[k])); print(k,'area %.1f -> %.1f'%(A0[k],G[k].area),'parts',n0,'tiny',sum(p.area<.02 for p in polys(G[k])),end=' | ')
print()

