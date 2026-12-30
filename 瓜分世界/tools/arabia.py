"""geometry, last stage: Arabia between the Porte and Britain (run.py arabia). Works on data/geometry.json itself and may be run again and again: every line named below is drawn anew.
The two empires part along the lines they agreed on in 1913 and 1914: the interior is Ottoman, with Kuwait, Hail, Nejd and the highlands of Yemen as states of their own; Bahrain, Qatar, the Trucial States, Oman and Aden are British.
Lines are in lon/lat, but for WEST, the older border of the map, which is kept in map units."""
from midasia import *
from midasia import _t
# the blue line of the convention of 29 July 1913, from the shore opposite Zakhnuniya due south to 20 N, and the violet line of the convention of 9 March 1914, from there south-west to the frontier of Yemen and Aden
BLUE=[(50.75,25.75),(50.37,25.45),(50.37,23.0),(50.37,20.0)]; VIOLET=[(49.5,19.04),(48.5,17.94),(47.5,16.85),(46.5,15.75),(45.75,14.93)]
# Kuwait as the convention of 1913 has it, an autonomous kaza with the country of its tribes: up the Batin to Hafar, then by the wells of Safa, Garaa, Haba, Wabra and Antaa to the sea at Jabal Munifa
KUWAIT=[(46.9,29.52),(46.53,29.1),(46.43,28.97),(46.2,28.72),(45.95,28.43),(46.3,27.95),(46.62,27.55),(46.98,27.2),(47.4,27.1),(47.95,27.08),(48.43,27.17),(48.75,27.37),(48.96,27.6),(49.4,27.8)]
BASRA_LINE=mp([(46.9,29.52),(46.98,29.67),(47.11,29.96)])+[(881.68,225.836)]; SHORE=[(881.68,225.836),(881.839,225.68),(882.466,225.428),(883.697,225.401),(884.763,225.855),(884.9,225.885)]
# Hail as Lorimer describes it (1908), before the loss of Jauf. South: the Rummah with the district beyond it towards Medina, between Kahfah and Quseiba, then the edge of the Dahna to Hafar.
HOUSES=[(40.6,25.2),(41.2,25.2),(41.8,25.38),(42.35,25.72),(42.85,26.12),(43.2,26.55),(43.32,26.95),(43.75,27.25),(44.35,27.52),(45.05,27.88),(45.95,28.43)]
# North: the Hamad beyond Jauf and Wadi Sirhan (Kaf and Ithra stay outside), then the pastures of the Shammar with the wells of Loqah and Lina
HAMAD=[(37.39,31.15),(37.78,31.2),(38.2,31.32),(38.8,31.33),(39.5,31.2),(40.3,31.08),(41.2,30.98),(42.1,30.78),(43.0,30.47),(43.9,30.12),(44.8,29.84),(45.8,29.62),(46.9,29.52)]
# West: towards Syria, the Hijaz, Asir and Yemen; past Taima (Hail) and Madain Salih (Hijaz)
TAIMA=[(38.27,28.93),(38.14,28.45),(38.07,27.95),(38.12,27.5),(38.38,27.14),(38.84,27.0)]
WEST1=[(843.58,221.04),(843.35,223.34),(843.47,224.18),(843.39,225.7),(843.5,226.58),(844.2,227.14),(844.61,227.7),(845.12,228.1)]
WEST2=[(849.2,238.55),(849.75,239.86),(850.29,240.54),(851.44,241.69),(854.49,243.65),(855.07,244.29),(856.18,246.03),(856.43,247.11),(856.59,249.05)]
WEST3=[(856.59,249.05),(856.5,250.54),(856.83,254.46),(856.68,256.1),(857.37,257.28),(858.38,257.55),(859.16,258.08),(859.96,258.1),(861.26,258.46),(862.27,258.47),(862.88,259.11),(863.82,260.46),(864.24,261.4),(865.11,261.77),(865.4,262.34),(866.77,263.65),(868.32,264.15),(869.28,265.6),(868.99,266.38),(869.02,267.14),(869.31,267.71),(869.48,268.63),(871.11,270.34),(870.96,271.88),
       (868.87,274.81),(868.48,275.96),(867.68,276.77),(867.46,278.03),(867.85,278.8),(868.71,279.09),(870.32,278.98),(870.98,279.05),(871.4,279.1),(872.37,279.48),(872.87,279.54),(873.36,279.81),(873.87,280.32),(874.38,280.48),(874.83,280.81),(875.35,281.42),(876.17,282.09),(876.72,282.88),(877.26,283.32),(877.75,284.3),(877.95,285.3)]
# Yemen: the mountains that the agreement of Daan (20 October 1911) left to the Imam: San'a, Amran, Hajja, Kawkaban, Haraz, Anis, Dhamar and Yarim, the Zaydi districts of the sanjak of Taizz, and the north he held himself.
# West: from Zahran the later frontier of Taif to Razih, then the foot of the scarp east of Haradh and round Jabal Milhan, across the road from Hodeida just above al-Hujayla; Bura, Raima and Wusab, which the agreement does not name, stay with the Porte
ESCARP=[(43.512,17.653),(43.4,17.55),(43.23,17.45),(43.21,17.25),(43.17,17.08),(43.15,16.9),(43.23,16.74),(43.22,16.54),(43.27,16.33),(43.36,16.14),(43.31,15.9),(43.43,15.77),(43.42,15.58),(43.25,15.47),(43.27,15.27),(43.42,15.1),(43.66,14.985),(43.72,14.87),(43.92,14.66),(43.84,14.48),(43.93,14.37),(43.92,14.24)]
# South: the pass of Sumara between Yarim and Ibb, then south of Nadira and Damt to the frontier of Aden where the Bana crosses it, east of Qataba
SUMARA=[(43.92,14.24),(44.08,14.205),(44.278,14.195),(44.3,14.08),(44.45,14.035),(44.61,14.025),(44.8,13.96),(44.83,13.882),(44.85,13.8)]
# Qatar: the neck of the peninsula from the head of the bay of Salwa to Khor al-Udaid. The rest of the British side is parted as before, the lines carried on to the blue and the violet line
QATAR=[(895.55,247.15),(895.98,247.4),(896.05,248.53),(896.47,249.4),(896.72,249.93),(897.4,250.0),(898.15,249.95)]
TRUCIAL=[(918.2,247.93),(917.1,248.2),(915.9,247.7),(915.4,248.0),(915.6,250.6),(916.5,251.4),(914.8,251.5),(914.6,253.3),(913.3,255.7),(913.3,257.3),(908.5,259.6),(902.0,261.0),(893.0,261.5)]; DHOFAR=[(905.0,282.0),(900.8,272.7),(897.5,270.0),(893.0,267.4)]
DOHA=(51.53,25.29); SHARJAH=(55.39,25.2)
GULF=box(890,234,906,254)          # Qatar and the islands of Bahrain
OLD=('科威特|内志','内志|阿曼','内志|特鲁西尔','内志|南也门','南也门|阿曼','阿曼|特鲁西尔'); LINES=('科威特|奥斯曼','科威特|哈伊勒','科威特|内志','哈伊勒|内志','哈伊勒|奥斯曼','内志|奥斯曼','内志|也门','也门|奥斯曼','卡塔尔|特鲁西尔')
def arabia(F):
    G=F['G']; B=line(mp(BLUE+VIOLET))
    inner=Polygon(B+[(866.5,298),(858,284),(848,264),(838,246),(831,233),(831,200),(889.0,200),(889.0,226.2),(893.5,236.0)]); outer=Polygon(B+[(884,289),(906,284),(920,270),(922,246),(900,234)]); assert inner.is_valid and outer.is_valid,'界线自交'
    # Bahrain and Qatar change hands whole; Qatar is joined to the shore it grows from
    P=polys(G['OT']); S=[q for q in P if GULF.contains(q)]
    if S:
        G['OT']=MultiPolygon([q for q in P if not GULF.contains(q)]); Q=polys(G['GB']); j=next(j for j,q in enumerate(Q) if q.contains(Point(geo(*SHARJAH)))); q=next(q for q in S if q.contains(Point(geo(*DOHA)))); S.remove(q)
        new=unary_union([Q[j],q.buffer(.03,join_style='mitre').difference(unary_union([g for k,g in G.items() if k!='GB']))]); Q[j]=max(polys(new),key=lambda g:g.area); G['GB']=MultiPolygon(Q+S)
    print('GB→OT',round(hand_over(G,'GB','OT',inner,BASRA),1),'OT→GB',round(hand_over(G,'OT','GB',outer,SHARJAH),1),'Bahrain, Qatar',len(S))
    at=min(i for i,e in enumerate(F['dep']) if e[0] in OLD+LINES); dep=[]
    def d(n,o,L): dep.extend((n,o,l) for l in clip(L,G[o]))
    kw=line(mp(KUWAIT)); k=min(range(len(kw)),key=lambda i:math.dist(kw[i],geo(*HOUSES[-1])))
    west=line(WEST1+mp(TAIMA)+WEST2)
    d('科威特|奥斯曼','OT',SHORE); d('科威特|奥斯曼','OT',BASRA_LINE); d('科威特|哈伊勒','OT',kw[:k+1]); d('科威特|内志','OT',kw[k:])
    d('哈伊勒|内志','OT',line([WEST2[-1]]+mp(HOUSES[1:-1])+[kw[k]])); d('哈伊勒|奥斯曼','OT',line([WEST1[0]]+mp(HAMAD[1:-1])+[kw[0]])); d('哈伊勒|奥斯曼','OT',west)
    south=line(WEST3); south.append(onto(south[-1],ls(B))); hill=line(mp(ESCARP+SUMARA[1:])); y=min(range(len(south)),key=lambda i:math.dist(south[i],hill[0])); hill[0]=south[y]
    d('内志|奥斯曼','OT',south[:y+1]); d('内志|也门','OT',south[y:]); d('也门|奥斯曼','OT',hill)
    d('卡塔尔|特鲁西尔','GB',line(QATAR)); d('阿曼|特鲁西尔','GB',TRUCIAL); d('南也门|阿曼','GB',DHOFAR)
    F['dep']=[e for e in F['dep'] if e[0] not in OLD+LINES]; F['dep'][at:at]=dep
# towns that must lie where history puts them: run.py check. The first of each list is the seat
SEATS={('哈伊勒','OT'):'哈伊勒 41.69 27.52;焦夫 39.87 29.81;萨卡卡 40.21 29.97;泰马 38.54 27.62;海特 40.47 25.98;穆斯塔吉达 41.54 26.67;利纳 43.74 28.76;洛盖 42.74 29.82;图拜 42.92 28.25',
       ('内志','OT'):'利雅得 46.72 24.69;布赖代 43.97 26.33;欧奈宰 43.99 26.08;古赛巴 43.64 26.89;胡富夫 49.59 25.38;盖提夫 49.95 26.55;苏莱伊勒 45.57 20.46;舍格拉 45.25 25.25;盖勒格 46.74 22.3',
       ('科威特','OT'):'科威特城 47.93 29.33;贾赫拉 47.68 29.33;沃夫拉 47.95 28.6;朱拜勒北 48.7 28.0',
       ('也门','OT'):'萨那 44.2 15.35;阿姆兰 43.94 15.66;萨达 43.76 16.94;沙哈拉 43.7 16.18;哈米尔 43.95 15.99;哈杰 43.61 15.69;考卡班 43.9 15.5;马赫维特 43.54 15.47;马纳哈 43.74 15.07;扎马尔 44.41 14.54;亚里姆 44.38 14.3;拉达 44.84 14.42;达姆特 44.67 14.09;马里卜 45.33 15.46;哈兹姆 44.78 16.16;哈里卜 45.5 14.93',
       ('卡塔尔','GB'):'多哈 51.4 25.29;祖巴拉 51.1 25.95;沃克拉 51.5 25.15',
       ('特鲁西尔','GB'):'沙迦 55.55 25.3;阿布扎比 54.6 24.2;艾因 55.6 24.2',
       ('阿曼','GB'):'尼兹瓦 57.53 22.93;马斯喀特 58.4 23.45;塞拉莱 54.1 17.15',
       ('南也门','GB'):'希巴姆 48.63 15.93;穆卡拉 49.1 14.7'}
HOMELAND='巴格达 44.37 33.31;巴士拉 47.7 30.5;纳杰夫 44.33 32.0;鲁特拜 40.28 33.04;大马士革 36.29 33.51;卡夫 37.5 31.39;塔布克 36.57 28.38;玛甸沙勒 37.955 26.806;海拜尔 39.28 25.71;麦地那 39.61 24.47;麦加 39.83 21.42;塔伊夫 40.42 21.27;艾卜哈 42.5 18.22;荷台达 43.0 14.8;巴吉勒 43.29 15.06;赖马 43.6 14.7;拜特费吉赫 43.32 14.52;宰比德 43.32 14.2;穆哈 43.3 13.35;塔伊兹 44.02 13.58;伊卜 44.18 13.97;哈拉德 43.06 16.41;阿布阿里什 42.83 16.97;吉赞 42.6 16.9'
def check(F):
    """every town inside its own state"""
    G=F['G']; W=box(828,196,934,302); r={}; bad=[]
    for o in('OT','GB'):
        g=G[o].intersection(W); L=[ls(l) for n,q,l in F['dep'] if q==o]; faces=[f for f in polygonize(shapely.union_all([g.boundary]+L,grid_size=.001)) if g.contains(f.representative_point())]
        own={k[0]:next((f for f in faces if f.contains(_t(v)[0][1])),None) for k,v in SEATS.items() if k[1]==o}; bad+=[(n,k[0]) for k,v in SEATS.items() if k[1]==o for n,p in _t(v) if own[k[0]] is None or not own[k[0]].contains(p)]
        assert len({id(f) for f in own.values()})==len(own),'两国之间没有界线'
        if o=='OT': bad+=[(n,'本土') for n,p in _t(HOMELAND) if not g.contains(p) or any(f.contains(p) for f in own.values())]
        r.update({k:round(f.area,1) for k,f in own.items() if f})
    assert not bad,('城镇落在界线的另一侧',bad); return r
if __name__=='__main__':
    F=geomio.load(); arabia(F); print(check(F)); geomio.save(F); print('written')
