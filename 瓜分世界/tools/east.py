"""network of borders and rivers of East Asia that the traced lines are snapped to"""
from paths import repo
from snap import *
from photo import px2ll
from traced import TR
from lib import lines
j=lambda f: json.load(open(repo('work/geo/')+f))['features']
BX=box(92,-1,136,48)
def feats():
    out=[]
    for x in j('ne_10m_admin_1_states_provinces.geojson'):
        if x['properties'].get('adm0_a3') in('CHN',) and x['geometry']: out.append(('A1',shape(x['geometry'])))
    for x in j('ne_10m_admin_0_countries.geojson'):
        if x['geometry']:
            g=shape(x['geometry'])
            if g.intersects(BX) : out.append(('C0',g))
    for x in j('ne_10m_rivers_lake_centerlines.geojson'):
        if x['geometry']:
            g=shape(x['geometry'])
            if g.intersects(BX): out.append(('RV:'+(x['properties'].get('name') or '?'),g))
    return out
def build():
    N=Net()
    for src,g in feats():
        for l in lines(g):
            c=np.array(l.coords)[:,:2]; m=(c[:,0]>92)&(c[:,0]<136)&(c[:,1]>-1)&(c[:,1]<48)
            idx=np.where(m)[0]
            for q in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
                if len(q)<2: continue
                X,Y=ll2xy(c[q,0],c[q,1]); N.line(np.c_[X,Y],src)
    return N
