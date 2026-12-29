"""lon/lat -> map units for one region of the base map (coefficients in data/projection.json)"""
from paths import repo
import json,numpy as np
PJ=json.load(open(repo('data/projection.json'),encoding='utf-8'))
def mil(la): p=np.radians(np.asarray(la,float)); return 1.25*np.log(np.tan(np.pi/4+0.4*p))
def ll2xy(lo,la,reg='EAsia'):
    P=PJ[reg]; m=mil(la); return P[0]+P[1]*np.asarray(lo,float), P[2]-P[3]*m+P[4]*m**2+P[5]*m**3
def xy2ll(x,y,reg='EAsia'):
    P=PJ[reg]; lo=(np.asarray(x,float)-P[0])/P[1]; t=np.linspace(-60,80,14001); yy=ll2xy(0,t,reg)[1]; o=np.argsort(yy); return lo,np.interp(y,yy[o],t[o])
