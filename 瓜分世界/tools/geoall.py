"""lon/lat -> map position for the whole world, with local corrections where the base map moves land about"""
from paths import repo
import json,numpy as np
PJ=json.load(open(repo('data/projection.json'),encoding='utf-8'))
def mil(la): p=np.radians(np.asarray(la,float)); return 1.25*np.log(np.tan(np.pi/4+0.4*p))
def base(P,lo,la):
    m=mil(la); q=P[6] if len(P)>6 else 0; lo=np.asarray(lo,float)
    return np.c_[P[0]+P[1]*lo+q*lo**2*1e-4, P[2]-P[3]*m+P[4]*m**2+P[5]*m**3]
def apply(name,lo,la):
    reg,c0,W,deg=AFF[name]; X=base(PJ[reg],[lo],[la]); u=(X-np.array(c0))/20; f=[np.ones(1),u[:,0],u[:,1]]
    if deg>1: f+=[u[:,0]**2,u[:,0]*u[:,1],u[:,1]**2]
    return tuple((np.c_[tuple(f)]@np.array(W))[0])
AFF=json.load(open(repo('data/projection_local.json'),encoding='utf-8'))
# southern cone and north-east Asia: a few control points (lon,lat -> correction in map units)
CTRL={'SAmerica':[(-71,-18,0,0),(-48,-24,0,0),(-58,-20,0,0),(-70.6,-27,.3,.2),(-71.5,-33,1.1,0),(-49,-28.5,-1.6,.2),(-52,-32,-1.5,.6),(-58.4,-34.2,-1.7,2.6),(-55,-34.9,0,1.5),(-57.5,-38,-1.2,0),(-62,-39,0,-1),(-73.5,-37,5.8,0),(-73.8,-41.8,6.5,-1.5),(-65,-41,1,-2),(-67.5,-46,-2,-3),(-75,-46,11,-8),(-70,-50,7,-14),(-68.5,-54.5,10,-27)],
 'Siberia':[(135,55,0,0),(142,47,0,0),(150,59.5,0,0),(156.7,51,-3,1),(156,57,-4.3,-1.5),(163,58,-3,-3.5),(163,62.4,-1.5,-9),(170,60,1,-12),(177,65,3,-24)]}
def rbf(reg,lo,la):
    if reg not in CTRL: return 0,0
    K=np.array(CTRL[reg]); d=np.hypot((K[:,0]-lo),(K[:,1]-la)*1.25); w=1/(d**3+.4); return float((K[:,2]*w).sum()/w.sum()),float((K[:,3]*w).sum()/w.sum())
def region(lo,la):
    if lo<-30:
        if la>59 and lo>-60: return 'Greenland'
        if la<13: return 'SAmerica'
        if la>54 and lo<-115: return 'NWest'
        return 'NAmerica'
    if -25<lo<-13 and 63<la<67: return 'Iceland'
    if -8.3<lo<2 and 49.8<la<59 and not (lo>1.2 and la<51.1): return 'Ireland' if lo<-5.4 and la<55.4 else 'Britain'
    if la<-10 and 112<lo<155 or lo>165 and la<-34 or la<-45 and 60<lo<80: return 'South'      # Australia, New Zealand, Kerguelen
    if la>=52 and lo<100: return 'North'
    if lo>=100 and la>42 or (lo>=130 and la>30): return 'Siberia'
    if la>34 and lo<44.5: return 'Europe'
    if lo>=88 and la>-11.5: return 'EAsia'
    if lo>=55 and la>42 : return 'North'
    if lo>32 and la>12 or lo>52 and la>0: return 'SAsia_Arabia'
    if lo>110: return 'Oceania'
    return 'Africa'
# East of 147°E, and across 180°, the base map bends Asia off to the north-west; fareast.py draws that land where it lies, and towns there go by the same rule
SEAM,FADE,OFF=147,153,(0,-.6)          # the little by which the base map is off where the two meet, taken out again over a few degrees
def far(lo,la):
    lo=np.atleast_1d(np.asarray(lo,float))%360; w=np.clip((FADE-lo)/(FADE-SEAM),0,1)
    return base(PJ['EAsia'],lo,np.atleast_1d(np.asarray(la,float)))+np.c_[w*OFF[0],w*OFF[1]]
# South of 36.5°S the base map squeezes South America more and more (Cape Horn by some 28 units); it sets New Zealand some 40 units north, pinches Australia in from east and west
# and lifts its south coast, and puts Kerguelen far to the north-east. south.py draws all of them where they lie, and towns there go by the same rules. In South America the base map's corrections are taken out again from the first of these latitudes to the second
CONE=(-36.5,-45)
def cone(la): return np.clip((np.asarray(la,float)-CONE[1])/(CONE[0]-CONE[1]),0,1)
def south_pacific(lo,la):
    """Australia, New Zealand, Kerguelen: the plain Miller of the Old World, equator at 349, as many units to the degree north-south as east-west"""
    return np.c_[698.1+3.893*np.asarray(lo,float),349-3.893*180/np.pi*mil(la)]
def geo(lo,la,reg=None):
    if reg is None and la>45 and (lo>=SEAM or lo<-169 and la>60): return tuple(round(float(v),2) for v in far(lo,la)[0])
    r=reg or region(lo,la)
    if r=='South': return tuple(round(float(v),2) for v in south_pacific([lo],[la])[0])
    if r in AFF: return tuple(round(v,2) for v in apply(r,lo,la))
    if r=='Greenland': r='NAmerica'
    p=base(PJ[r],[lo],[la])[0]; dx,dy=rbf(r,lo,la)
    if r=='SAmerica': w=float(cone(la)); dx*=w; dy*=w
    return round(float(p[0]+dx),2),round(float(p[1]+dy),2)
