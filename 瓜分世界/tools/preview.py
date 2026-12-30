"""quick look at data/geometry.json without building the map: owners, dependency lines (dark), river borders (blue).
  preview.py x0 y0 x1 y1 scale [out.png]        window in map units, e.g. 1060 150 1200 270 10"""
import sys
from PIL import Image,ImageDraw
from shapely.geometry import box
from geomio import load,polys
from colors import V3
from paths import repo
def draw(F,x0,y0,x1,y1,k,out):
    im=Image.new('RGB',(int((x1-x0)*k),int((y1-y0)*k)),(225,238,240)); d=ImageDraw.Draw(im); T=lambda p:((p[0]-x0)*k,(p[1]-y0)*k); B=box(x0-2,y0-2,x1+2,y1+2)
    for o,g in F['G'].items():
        c=tuple((v+2*235)//3 for v in V3[o])
        for p in polys(g):
            if not p.intersects(B): continue
            q=(p if p.is_valid else p.buffer(0)).intersection(B)
            for r in(polys(q) if hasattr(q,'geoms') or q.geom_type=='Polygon' else []):
                d.polygon([T(v) for v in r.exterior.coords],fill=c,outline=(90,90,90))
                for h in r.interiors: d.polygon([T(v) for v in h.coords],fill=(225,238,240),outline=(90,90,90))
    for L,c,w in[(l,(60,20,20),2) for n,o,l in F['dep']]+[(l,(0,110,140),3) for n,o,l in F['riv']]: d.line([T(v) for v in L],fill=c,width=w)
    if F['jingjin_zone'].intersects(B):
        d.polygon([T(v) for v in F['jingjin_zone'].exterior.coords],fill=(255,238,197),outline=(60,20,20))
        d.line([T(v) for v in F['jingjin']],fill=(60,20,20),width=max(1,round(.15*k)))
    im.save(out); print(out,im.size)
if __name__=='__main__': a=sys.argv; draw(load(),*map(float,a[1:6]),a[6] if len(a)>6 else repo('out/preview.png'))
