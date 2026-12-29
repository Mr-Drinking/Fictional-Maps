"""outlines of the original SVG, ring by ring: path text with its vertices, and the polygons they make"""
from lib import *
from paths import cached
def make():
    R={k:split_rings(d) for k,d in outlines().items()}
    return {k:dict(rings=r,polys=polyset([v for t,v in r])) for k,r in R.items()}
def load(): return cached('oldmap.pkl',['source/瓜分世界_原版.svg'],make)
