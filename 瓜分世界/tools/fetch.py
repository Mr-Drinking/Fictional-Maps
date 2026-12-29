"""downloads what is not kept in the repository, into work/.
  geo     Natural Earth 1:10m, v5.1.2 (public domain)
  chgis   provinces of 1911, CHGIS V5 (academic, non-commercial use; may not be passed on, which is why it is not in the repository)
  fonts   Noto Serif CJK 2.002 (SIL OFL)"""
import sys,os,hashlib,urllib.request
from paths import repo
NE='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/'; NO='https://raw.githubusercontent.com/notofonts/noto-cjk/Serif2.002/Serif/OTC/'
SETS=dict(
 geo=[('work/geo/'+n,NE+n,h) for n,h in(
  ('ne_10m_admin_0_countries.geojson','239eec57ac17f100a11e2536cffc56752c318b50ae765b0918ff7aab4ce8f255'),
  ('ne_10m_admin_1_states_provinces.geojson','22d0e3ad85eb3e27f17cabf8ba2d50e554fbc27a87796ff891d958185da62fb5'),
  ('ne_10m_rivers_lake_centerlines.geojson','bb854a900ecbd3b408df46d5e16e3e0f974ba55993f9d8b5c26e855273c0905a'))],
 chgis=[('work/chgis/1911_province_polygons.kml','https://raw.githubusercontent.com/fusiwei339/chgis-1911-topojson/37143856b2f7274450febcd5f691a596e3cc39b5/dataprocessing/1911_province_polygons.kml','cd22c72e3d1bc0f26c36295d478f233977269fc31f6b5c8122b9d62ee748ec1e')],
 fonts=[('work/fonts/NotoSerifCJK-%s.ttc'%w,NO+'NotoSerifCJK-%s.ttc'%w,h) for w,h in(
  ('Regular','93069d8e9e45d515cc421c971a79e6a5777704b348e36a9ef86578bf58adef77'),
  ('Medium','9a9bec9cdcbb187384748656fa8e63f3c29b30c84e20fb91ec0af944e2bc2a29'),
  ('SemiBold','b313b12c4ca6bffd67fced7ace2050bc70c9d6768327157636f8cef7d5aa2c8d'),
  ('Bold','9d3c0d769c703cfe41c49cbe2b14d4718e26545593dc247485486335b783fe94'))])
def sha(f):
    h=hashlib.sha256()
    with open(f,'rb') as s:
        for b in iter(lambda:s.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def get(sets):
    for k in sets:
        for p,u,h in SETS[k]:
            f=repo(p)
            if os.path.exists(f) and sha(f)==h: print('have',p); continue
            print('get ',p,flush=True); urllib.request.urlretrieve(u,f+'.part')
            if sha(f+'.part')!=h: raise SystemExit('checksum differs: '+u)
            os.replace(f+'.part',f)
if __name__=='__main__': get(sys.argv[1:] or ['geo','chgis'])
