"""CHGIS: provinces (V5) and prefectures (V6) of 1911, lon/lat"""
from paths import repo
import re,struct,zipfile
import numpy as np
from shapely.geometry import Polygon
from shapely import make_valid
from shapely.ops import unary_union
def crd(s): return [tuple(float(v) for v in p.split(',')[:2]) for p in s.split()]
def polyg(b):
    out=[]
    for p in re.findall(r'<Polygon>(.*?)</Polygon>',b,re.S):
        o=re.search(r'<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>',p,re.S); inn=re.findall(r'<innerBoundaryIs>(.*?)</innerBoundaryIs>',p,re.S); H_=[]
        for i in inn: H_+=[crd(c) for c in re.findall(r'<coordinates>(.*?)</coordinates>',i,re.S)]
        c=crd(o.group(1))
        if len(c)>=4: g=Polygon(c,[h for h in H_ if len(h)>=4]); out.append(g if g.is_valid else make_valid(g))
    return out
def provinces():
    t=open(repo('work/chgis/1911_province_polygons.kml'),encoding='utf-8',errors='replace').read(); R={}
    for b in re.findall(r'<Placemark.*?</Placemark>',t,re.S):
        n=re.search(r'<name>([^<]*)</name>',b).group(1); g=polyg(b)
        if g: R.setdefault(n,[]).extend(g)
    return {k:unary_union(v) for k,v in R.items()}
def prefectures(province):
    """the prefectures of one province, name -> shape. The shapefile is in metres (Xian 1980, Gauss-Krueger, central meridian 111 E) and read straight from the archive.
    It puts Suchow under Anhwei by mistake: the outer border of Kiangsu comes from provinces(), and only the line between Kiangning and Yangchow from here"""
    z=zipfile.ZipFile(repo('work/chgis/pref1911/v6_1911_pref_pgn_utf.zip')); d,s=[z.read('v6_1911_pref_pgn_utf.'+e) for e in('dbf','shp')]
    n,head,size=struct.unpack('<IHH',d[4:12]); at=1; field={}
    for p in range(32,head-1,32): field[d[p:p+11].split(b'\0')[0].decode()]=(at,at+d[p+16]); at+=d[p+16]
    row=[[d[head+i*size:][a:b].decode().strip() for a,b in(field['LEV1_CH'],field['NAME_CH'])] for i in range(n)]; R={}; p=100
    for of,name in row:
        k=struct.unpack('>i',s[p+4:p+8])[0]*2; r=s[p+8:p+8+k]; p+=8+k
        if of!=province: continue
        assert name not in R,name+'有两处'
        m,q=struct.unpack('<2i',r[36:44]); cut=[*struct.unpack('<%di'%m,r[44:44+4*m]),q]; xy=np.frombuffer(r,'<f8',2*q,44+4*m).reshape(q,2); ring=[Polygon(lonlat(xy[i:j])) for i,j in zip(cut,cut[1:]) if j-i>3]
        g=Polygon()
        for h in sorted((v if v.is_valid else make_valid(v) for v in ring),key=lambda v:-v.area): g=g.symmetric_difference(h)          # even-odd: outlines and holes alike
        R[name]=g
    return R
def lonlat(xy,a=6378140.0,f=1/298.257,mid=111.0,east=19.5e6):
    """metres of the Gauss-Krueger grid -> degrees (series of Krueger, good to a metre this far from the meridian)"""
    n=f/(2-f); A=a/(1+n)*(1+n*n/4+n**4/64); u=xy[:,1]/A; v=(xy[:,0]-east)/A
    B=(n/2-2*n**2/3+37*n**3/96,n**2/48+n**3/15,17*n**3/480); D=(2*n-2*n**2/3-2*n**3,7*n**2/3-8*n**3/5,56*n**3/15)
    x=u-sum(b*np.sin(2*k*u)*np.cosh(2*k*v) for k,b in enumerate(B,1)); y=v-sum(b*np.cos(2*k*u)*np.sinh(2*k*v) for k,b in enumerate(B,1))
    c=np.arcsin(np.sin(x)/np.cosh(y)); return np.c_[mid+np.degrees(np.arctan2(np.sinh(y),np.cos(x))),np.degrees(c+sum(e*np.sin(2*k*c) for k,e in enumerate(D,1)))]
