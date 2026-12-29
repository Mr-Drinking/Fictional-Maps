"""control points measured on a reference map of Arabia, and the model that turns its pixels into lon/lat"""
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import RBFInterpolator
G=[('Istanbul',185,111,28.98,41.01),('Bursa',180,137,29.06,40.19),('Ankara',266.5,157,32.86,39.93),('Izmir',121,186,27.14,38.42),('Antalya',192,253,30.71,36.89),('Alexandria',134,435,29.92,31.2),('Riyadh',600.5,707.5,46.72,24.69),('Madinah',380,701,39.6,24.47),('Jeddah',359.5,800.5,39.17,21.54),('Makkah',380,805.5,39.83,21.42),('Abha',461.5,920,42.5,18.22),('Khartoum',149,965,32.53,15.5),('Sanaa',514.5,1019,44.2,15.35),('Tehran',744,325,51.39,35.69),('Tbilisi',574,122,44.79,41.72),('BabM',490,1099,43.35,12.65),('Rafah',248.5,451,34.25,31.3),('RasMoh',238,568,34.25,27.73)]
A=np.array([g[1:3] for g in G],float); L=np.array([g[3:5] for g in G],float)
merc=lambda la: np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
def fwd(v,lo,la):
    x=np.asarray(lo,float)-40; y=merc(np.asarray(la,float))-28; w=1+v[6]*x+v[7]*y; return np.c_[(v[0]+v[1]*x+v[2]*y)/w,(v[3]+v[4]*x+v[5]*y)/w]
r=least_squares(lambda v:(fwd(v,L[:,0],L[:,1])-A).ravel(),[400,30,0,600,0,-30,0,0],loss='soft_l1',f_scale=4,x_scale=[100,10,1,100,1,10,.01,.01],max_nfev=5000); V=r.x
res=A-fwd(V,L[:,0],L[:,1]); F=RBFInterpolator(fwd(V,L[:,0],L[:,1]),res,kernel='thin_plate_spline',smoothing=30.)
def ll2ref(lo,la): q=fwd(V,lo,la); return q+F(q)
def ref2ll(P):
    P=np.atleast_2d(np.asarray(P,float)); q=np.c_[np.interp(P[:,0],[120,744],[27,51]),np.interp(P[:,1],[111,1099],[41,12.6])]
    for _ in range(40):
        f=ll2ref(q[:,0],q[:,1])-P; e=.05; jx=(ll2ref(q[:,0]+e,q[:,1])-ll2ref(q[:,0]-e,q[:,1]))/(2*e); jy=(ll2ref(q[:,0],q[:,1]+e)-ll2ref(q[:,0],q[:,1]-e))/(2*e); det=jx[:,0]*jy[:,1]-jx[:,1]*jy[:,0]
        d=np.c_[(jy[:,1]*f[:,0]-jy[:,0]*f[:,1])/det,(-jx[:,1]*f[:,0]+jx[:,0]*f[:,1])/det]; q-=np.clip(d,-3,3)
        if np.abs(d).max()<1e-6: break
    return q
