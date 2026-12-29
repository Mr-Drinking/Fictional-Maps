"""traced lines of the hand-drawn map (traced.py), snapped to rivers and borders -> work/east2.pkl"""
from paths import repo
from east import *
from snap import *
N=Net()
for src,g in feats():
    for l in lines(g):
        c=np.array(l.coords)[:,:2]; m=(c[:,0]>92)&(c[:,0]<136)&(c[:,1]>-1)&(c[:,1]<48); idx=np.where(m)[0]
        for q in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
            if len(q)<2: continue
            X,Y=ll2xy(c[q,0],c[q,1]); N.line(np.c_[X,Y],src)
T={}
for n,L in TR.items():
    q=px2ll(L); X,Y=ll2xy(q[:,0],q[:,1]); T[n]=[tuple(v) for v in np.c_[X,Y]]; N.line(T[n],'TR',.3)
N.connect(.35,.3)
class FD(dict):
    pass
def seg(n,sub=None,tr=8,sigma=1.0,only=None,maxd=3.5,start=None,end=None):
    t=T[n] if sub is None else sub; f={'TR':tr}
    if only:
        for s in set(N.src):
            if s!='TR' and not any(s.startswith(o) for o in only): f[s]=30
    return N.path(t,sigma=sigma,fac=f,maxd=maxd,start=start,end=end)
CFG={
'RU-GB':dict(only=['A1'],tr=8),
'RU-HB':dict(only=['A1','RV:Huang'],tr=3,sigma=.7),
'GB-HB':dict(only=['RV:Wei'],tr=2,sigma=.8),
'GB-XN':dict(only=['A1','RV:Dadu','RV:Min','RV:Chang'],tr=3,sigma=.7),
'd-GD-YZ':dict(tr=.6,sigma=.5),
'd-HB-XN':dict(only=['RV:Wei','RV:Huang'],tr=8,sigma=1.5),
'd-XN-WX':dict(only=['A1'],tr=3,sigma=.7),
'WX-GX':dict(only=['A1'],tr=9,sigma=1.2),
'WX-GDg':dict(only=['A1'],tr=9,sigma=1.2),
'd-GX-GDg':dict(only=['A1'],tr=9,sigma=1.2),
'd-WX-HB':dict(only=['A1','RV:Huang'],tr=9,sigma=1.2),
'RU-MZ':dict(only=['A1'],tr=2.5,sigma=.6),
'd-MZ-HB':dict(only=['A1'],tr=9,sigma=1.2),
'd-YZ-GX':dict(only=['A1'],tr=9,sigma=1.2),
'FR-GB':dict(only=['RV:Da','RV:Nanpan','RV:Hongshui','RV:Quan','RV:Xun','RV:Xi'],tr=3,sigma=.8),
'FR-GB-Laos':dict(only=['C0','RV:Lancang','RV:Yom','RV:Chao'],tr=8,sigma=1.0),
'd-VN-KH':dict(only=['C0'],tr=1.2,sigma=.5),
'd-ML':dict(only=['C0'],tr=9,sigma=1.5),
}
R={}
for n,c in CFG.items():
    p,s=seg(n,**c); runs=[]
    for a in s:
        if not runs or runs[-1][0]!=a: runs.append([a,0])
        runs[-1][1]+=1
    R[n]=(p,s); d=max(LineString(T[n]).distance(Point(v)) for v in p); print(n,len(p),'maxdev %.2f'%d,[tuple(r) for r in runs if r[1]>1])
pickle.dump((T,R),open(repo('work/east2.pkl'),'wb'))
