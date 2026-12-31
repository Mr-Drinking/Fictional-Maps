"""geometry, last stage: the northern frontier of Malaya (run.py malaya). Works on data/geometry.json itself and may be run again and again.
Siam was divided along the Menam after the death of Chulalongkorn in October 1910 (世界观与分歧点.md, 七). The western half was joined to Burma, renamed British Indochina for it; its Malay provinces went to Malaya:
Patani, Yala, Narathiwat and Setul. Sir John Anderson, governor in Singapore, had asked for them in 1907, Siam refused, and the treaty of Bangkok (10 March 1909) left them to her.
The line is therefore not that of 1909 but the one between these four provinces and Songkhla, Phatthalung and Trang (Natural Earth 1:10m), from the Andaman Sea to the Gulf of Siam, in place of the tracing in geom4.py.
Northern Borneo is one state, the kingdom of Sarawak, and so has no line in it."""
from midasia import *
from midasia import _t
from ne import a1,shared
NAME='印支|马来亚'
SEAT={'英属印度支那':'宋卡 100.6 7.1;合艾 100.47 7.0;沙道 100.45 6.72;博他仑 100.05 7.6',
      '马来亚':'北大年 101.25 6.75;也拉 101.28 6.54;沙敦 100.1 6.72;那拉提瓦 101.75 6.35;亚罗士打 100.45 6.12;哥打巴鲁 102.2 6.0;大山脚 100.46 5.36;怡保 101.08 4.6;吉隆坡 101.69 3.14;马六甲 102.25 2.19;居銮 103.32 2.03;新加坡 103.85 1.29',
      '砂拉越王国':'古晋 110.34 1.5;诗巫 111.82 2.3;加帛 112.94 2.02;马鲁帝 114.33 4.18;都东 114.65 4.7;林梦 114.97 4.6;老越 115.4 4.75;丹南 115.94 5.13;亚庇 116.15 5.95;根地咬 116.16 5.34;斗湖 117.89 4.35;山打根 118.0 5.8'}
def ends(L,by):
    """both ends of a line led on straight, over the coast of the base map, which lies up to .9 beside the true one"""
    return ext(ext(L,by),by,end=False)
def malaya(F):
    gb=F['G']['GB']; T=dict(a1('THA')); at=min(i for i,e in enumerate(F['dep']) if e[0]==NAME)
    south=unary_union([T[n] for n in('Satun','Yala','Pattani','Narathiwat')]+[g for n,g in a1('MYS') if n not in('Sabah','Sarawak','Labuan')]); north=unary_union([T[n] for n in('Songkhla','Phatthalung','Trang')])
    L=ends(line(mp([p[:2] for p in shared(south,north)[0].coords])),1.0); F['dep']=[e for e in F['dep'] if e[0]!=NAME]; F['dep'][at:at]=[(NAME,'GB',l) for l in clip(L,gb)]
def check(F):
    """every town in a unit of its own side; returns the ground of each"""
    gb=F['G']['GB'].intersection(box(1080,312,1166,350)); L=[ls(l) for n,o,l in F['dep'] if o=='GB']; FA=[f for f in polygonize(shapely.union_all([gb.boundary]+L,grid_size=.001)) if gb.contains(f.representative_point())]; got={}; bad=[]
    for k,v in SEAT.items():
        for n,p in _t(v):
            f=min(range(len(FA)),key=lambda i:FA[i].distance(p))
            if FA[f].distance(p)>.9: bad.append((n,k,'离岸 %.2f'%FA[f].distance(p)))
            got.setdefault(f,set()).add(k)
    bad+=[sorted(k) for k in got.values() if len(k)>1]; assert not bad,('城镇落在界线的另一侧',bad)
    return {k:round(sum(FA[f].area for f,s in got.items() if s=={k}),1) for k in SEAT}
if __name__=='__main__':
    F=geomio.load(); malaya(F); print([(n,len(l),round(ls(l).length,1)) for n,o,l in F['dep'] if n==NAME]); print(check(F)); geomio.save(F); print('written')
