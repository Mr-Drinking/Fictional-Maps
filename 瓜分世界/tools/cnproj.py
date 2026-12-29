"""lon/lat -> map units for East Asia"""
import numpy as np
from geo import ll2xy
from geoall import geo
def pj(lo,la):
    """lon/lat -> map for East Asia; eases into the Siberian correction north of 42 N so that borders and towns agree"""
    x,y=ll2xy(lo,la,'EAsia'); x=float(x); y=float(y); w=min(1,max(0,(la-41.6)/3.0))
    if w>0 and lo>=100: a,b=geo(lo,max(la,42.01),'Siberia') if False else geo(lo,max(la,42.01)); x=x*(1-w)+a*w; y=y*(1-w)+b*w
    return x,y
def pl(L): return [pj(a,b) for a,b in L]
