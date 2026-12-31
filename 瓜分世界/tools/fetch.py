"""downloads what is not kept in the repository, into work/.
  geo     Natural Earth 1:10m, v5.1.2 (public domain)
  chgis   provinces (CHGIS V5) and prefectures (V6) of 1911 (academic, non-commercial use; may not be passed on, which is why they are not in the repository)
  fonts   Shanggu Serif 1.028 (SIL OFL)"""
import sys,os,hashlib,shutil,subprocess,urllib.request,urllib.error
from paths import repo
NE='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/'
SHANGGU_URL='https://github.com/GuiWonder/Shanggu/releases/download/1.028/ShangguSerifOTFs.7z'
SHANGGU_SHA='8cd85597a4a9801fb182eaaaae2b5c75133299d51a9f2a127cebc23d5cd25490'
SHANGGU_FILES=(
 ('Regular','70ca6f8aa1b3e12b06c1a4dbbea1a4fd974c89471bc7d5c40cd7fd43ea8d8e8d'),
 ('Medium','9b849dc38f3510a4e8aafa7beec9b321281615c191e975f3ac8dfc29a1812777'),
 ('SemiBold','c3a89ee52e4c35fac3df3ba19cdcb3f99d61f6462f0ba8c9f6c7b04b3d4fe1b7'),
 ('Bold','9dece6c3f02312e14f5788c4c9eac61c89d99dbfc58435a929f359514225546d'))
SETS=dict(
 geo=[('work/geo/'+n,NE+n,h) for n,h in(
  ('ne_10m_admin_0_countries.geojson','239eec57ac17f100a11e2536cffc56752c318b50ae765b0918ff7aab4ce8f255'),
  ('ne_10m_admin_1_states_provinces.geojson','22d0e3ad85eb3e27f17cabf8ba2d50e554fbc27a87796ff891d958185da62fb5'),
  ('ne_10m_rivers_lake_centerlines.geojson','bb854a900ecbd3b408df46d5e16e3e0f974ba55993f9d8b5c26e855273c0905a'))],
 chgis=[('work/chgis/1911_province_polygons.kml','https://raw.githubusercontent.com/fusiwei339/chgis-1911-topojson/37143856b2f7274450febcd5f691a596e3cc39b5/dataprocessing/1911_province_polygons.kml','cd22c72e3d1bc0f26c36295d478f233977269fc31f6b5c8122b9d62ee748ec1e'),
  ('work/chgis/pref1911/v6_1911_pref_pgn_utf.zip','https://dataverse.harvard.edu/api/access/datafile/:persistentId?persistentId=doi:10.7910/DVN/HHVVHX/WRT149','93fc7652ea8595fe64076a1c70373b9a4ef4dfc4b8698037ff9f61319067ed2e')])
def sha(f):
    h=hashlib.sha256()
    with open(f,'rb') as s:
        for b in iter(lambda:s.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def get_fonts():
    d=repo('work/fonts'); os.makedirs(d,exist_ok=True)
    need=[(w,h) for w,h in SHANGGU_FILES if not (os.path.exists(os.path.join(d,'ShangguSerif-%s.otf'%w)) and sha(os.path.join(d,'ShangguSerif-%s.otf'%w))==h)]
    if not need:
        for w,_ in SHANGGU_FILES: print('have work/fonts/ShangguSerif-%s.otf'%w)
        return
    arc=os.path.join(d,'ShangguSerifOTFs.7z.part')
    print('get  work/fonts/ShangguSerifOTFs.7z',flush=True); urllib.request.urlretrieve(SHANGGU_URL,arc)
    if sha(arc)!=SHANGGU_SHA: os.remove(arc); raise SystemExit('checksum differs: '+SHANGGU_URL)
    members=['ShangguSerif/ShangguSerif-%s.otf'%w for w,_ in need]
    try:
        if shutil.which('tar'):
            subprocess.run(['tar','-xf',arc,'-C',d,'--strip-components=1',*members],check=True)
        else:
            tool=shutil.which('7z') or shutil.which('7zz')
            if not tool: raise SystemExit('need tar (libarchive) or 7z to extract ShangguSerifOTFs.7z')
            subprocess.run([tool,'e','-y','-o'+d,arc,*members],check=True)
    finally:
        if os.path.exists(arc): os.remove(arc)
    for w,h in SHANGGU_FILES:
        f=os.path.join(d,'ShangguSerif-%s.otf'%w)
        if not os.path.exists(f) or sha(f)!=h: raise SystemExit('checksum differs: '+f)
        print('have work/fonts/ShangguSerif-%s.otf'%w)
def get(sets):
    for k in sets:
        if k=='fonts': get_fonts(); continue
        for p,u,h in SETS[k]:
            f=repo(p); os.makedirs(os.path.dirname(f),exist_ok=True)
            if os.path.exists(f) and sha(f)==h: print('have',p); continue
            print('get ',p,flush=True)
            try: urllib.request.urlretrieve(u,f+'.part')
            except urllib.error.HTTPError as e: raise SystemExit('%s 回应 %d。请用浏览器打开下面的地址，把文件存为 %s，再跑一次：\n%s'%(u.split('/')[2],e.code,p,u))          # Harvard turns scripts away, not browsers
            if sha(f+'.part')!=h: os.remove(f+'.part'); raise SystemExit('checksum differs: '+u)
            os.replace(f+'.part',f)
if __name__=='__main__': get(sys.argv[1:] or ['geo','chgis'])
