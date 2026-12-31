"""PNG pictures of the finished map, drawn straight from the SVG with rsvg-convert, into out/ (not kept in the repository; the pictures go to the release).
  png.py                       all four
  png.py 美洲                  one of them
  png.py x y w h scale f.png   any window, in map units and pixels per unit"""
import sys,re,subprocess,os,time,threading
import numpy as np, oxipng
from PIL import Image
from paths import repo
Image.MAX_IMAGE_PIXELS=None
# name: window x y w h, pixels per unit, colour step (2: every second level, keeps the file small), crop
SHEETS={'':((32,0,1414,605),8000/1414,2,None),'_美洲':((32,0,568,605),80/7,3,None),'_欧洲非洲':((575,0,405,525),80/7,2,(4583,6000)),'_亚洲大洋洲':((934,0,512,605),80/7,2,None)}
def render(box,k,out):
    x,y,w,h=box; W,H=round(w*k),round(h*k); s=open(repo('瓜分世界.svg'),encoding='utf-8').read(); i=s.index('<svg'); j=s.index('>',i); t=s[i:j+1]
    for a,v in(('width','%d'%W),('height','%d'%H),('viewBox','%g %g %g %g'%(x,y,w,h))): t=re.sub(r'\b%s="[^"]*"'%a,'%s="%s"'%(a,v),t,count=1)
    tmp=out+'.tmp.svg'
    with open(tmp,'w',encoding='utf-8') as f: f.write(s[:i]+t+s[j+1:])
    try: subprocess.run(['rsvg-convert','--unlimited',tmp,'-o',out],check=True)
    finally: os.remove(tmp)
def slim(f,step=1,crop=None):
    im=Image.open(f).convert('RGB')
    if crop: im=im.crop((0,0)+crop)
    if step>1: im=Image.fromarray(np.clip((np.asarray(im,np.int16)+step//2)//step*step,0,255).astype(np.uint8))
    im.save(f,compress_level=1); oxipng.optimize(f,level=4); return im.size
def sheet(n):
    t=time.time(); box,k,step,crop=SHEETS[n]; f=repo('out/瓜分世界%s.png'%n); render(box,k,f); size=slim(f,step,crop); print(os.path.basename(f),size,'%.1f MiB'%(os.path.getsize(f)/2**20),'%.0f s'%(time.time()-t),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)==6: render(tuple(map(float,a[:4])),float(a[4]),a[5])
    else:
        T=[threading.Thread(target=sheet,args=(n,)) for n in(['' if q=='全图' else '_'+q for q in a] or SHEETS)]
        for t in T: t.start()
        for t in T: t.join()
