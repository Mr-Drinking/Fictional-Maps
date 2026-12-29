"""geometry, stage 3: cleaning; which provinces make up each dependency; dependency lines"""
from geom2 import *          # runs all re-cuts, leaves G, EA, helpers
import itertools
# ------------------------------------------------------------------ cleaning
def clean(g,o):
    out=[]
    for p in polys(g):
        if p.area<.02: continue
        hs=[h for h in p.interiors if Polygon(h).area>.06 and Polygon(h).area/h.length>.02]
        out.append(Polygon(p.exterior,hs))
    return uu(out)
for o in('GB','OT','FR','DE','JP','RU','BE'): G[o]=clean(G[o],o)
# Bahrain (with its islets) goes to the Ottomans; lake triangle in the Gold Coast filled
bh=[p for p in polys(G['GB']) if p.area<8 and p.distance(Point(895.0,243.0))<2.6 and p.centroid.y<246.5 and p.centroid.x<896.2]; print('Bahrain',[(round(p.centroid.x,1),round(p.centroid.y,1),round(p.area,2)) for p in bh])
G['GB']=uu([p for p in polys(G['GB']) if not any(p.equals(q) for q in bh)]); G['OT']=uu([G['OT']]+bh)
tri_=Polygon([(698.0,320.6),(699.5,320.6),(699.5,323.4),(698.0,323.4)]).difference(uu([G['DE'],G['FR']])); G['GB']=uu([G['GB'],tri_]); G['GB']=clean(G['GB'],'GB')
# ------------------------------------------------------------------ dependency groups
GR={'GB':{
'加拿大':'Alberta British_Columbia Cote_Nord Districts_of_Ontario Haida_Gwaii Manitoba Maurice New_Brunswick Nord_du_Quebec Northern_Manitoba Northern_Ontario Northern_Saskatchewan Northwest_Territories Nova_Scotia Nunavut Ouest_du_Quebec Saguenay Saint_Lawrence Saskatchewan Southern_Ontario Upper_British_Columbia Vancouver_Island Yukon_Territory',
'纽芬兰':'Newfoundland Labrador',
'印度':'Hyderabad Central_Provinces Mysore Northern_Kashmir Kashmir West_Punjab East_Punjab Rajahsthan Central_India Bombay Kolhapur_and_Deccan Southern_Madras Peshawar Waziristan North_Baluchistan Sibi Bahawalpur Kalat South_Baluchistan Sind Gujarat Goa United_Provinces Delhi Arunachal_Pradesh Manipur Assam Bihar Gwalior West_Bengal East_Bengal Orissa Bastar Northern_Madras French_India Madras_States',
'阿富汗':'Farah Herat Kabul Maymanah Qandahar Qataghan Khyber_Pass',
'波斯':'Fars Hamadan Isfahan Kerman Khuzestan_3 Semnan_7 Sistan South_Khorasan Yazd',
'内志':'Al_Qassim Jawf Najiran Nejd Rub_al_Khali Dammam','南也门':'South_Yemen Province_of_Aden','阿曼':'Dhofar Muscat Oman','特鲁西尔':'Abu_Dhabi Musandam',
'埃及':'Alexandria Aswan Cairo Eastern_Desert Matrouh Suez Sinai Western_Desert','苏丹':'Bahr_al_Ghazal Blue_Nile Kassala Khartoum Kurdufan North_Darfur South_Darfur Upper_Nile','乌干达':'Uganda','东非':'Garissa Mombasa Nairobi Nyanza_Rift_Valley',
'罗德西亚':'Rhodesia Northeast_Rhodesia Barotziland','尼亚萨兰':'Malawi','贝专纳':'Bechuanaland','南非':'Cape Natal Transvaal',
'尼泊尔':'Nepal','锡金':'Sikkim','不丹':'Bhutan',
'甘丹颇章':'Chamdo Gannan Ganzi Golog Haixi Nagqu Ngari Qinghai Shigatse Gansu_6 Gansu_7 Gansu_8 Gansu_9 Gansu_10',
'印支':'Arakan Central_Siam_2 Bangkok_2 Dali Federated_Shan_States Irrawaddy Kentung_and_Yawnghwe Lanna Liangshan Magwe Mandalay Pegu Sagaing Siam Tenasserim Yunnan',
'新几内亚':'Kaiser-Wilhelmsland','巴布亚':'Interior_Papua Papua'},
'FR':{'西非':'Bamako Dahomey Gao Guinea Ivory_Coast Kayes_Koulikoro Mauritania Mauritanian_Desert Niger Portuguese_Guinea Senegal Southern_Sahara Tombouctou Upper_Volta','赤道非洲':'Borkou_Ennedi_Tibesti Chad Equatorial_Africa Gabon Middle_Congo','阿尔及利亚':'Algerian_Desert Algiers Constantine Tlemcen','摩洛哥':'Casablanca Marrakech Sidi_Ifni','海地':'Haiti','圣多明各':'Dominican_Republic'},
'ES':{'墨西哥':'Baja_California Chiapas Chihuahua Coahuila Durango Guerrero Jalisco Mexico_City Oaxaca Sonora Tamaulipas Veracruz Yucatan','中美洲':'British_Honduras Costa_Rica El_Salvador Guatemala Honduras Nicaragua',
'新格拉纳达':'Panamá Panamá_Canal La_Libertad Zulia Miranda Bolivar Cundinamarca Meta Ecuador Pastaza','秘鲁':'Loreto Lima Ucayali Santa_Cruz Arequipa La_Paz Tacna_Moquegua',
'拉普拉塔':'Chaco_Boreal Los_Andes Formosa Paraguay Chaco_Austral Tucumán Región_Mesopotámica San_Juan_y_La_Rioja San_Luis_y_La_Pampa Santa_Fe Mendoza Buenos_Aires Río_Negro Chubut Santa_Cruz_AR','智利':'Arica_y_Tarapacá Antofagasta Atacama Santiago Araucanía Aysén Magallanes Tierra_del_Fuego'},
'IT':{'利比亚':'Tripoli Derna Benghasi Cyrenaica Tripolitania El_Agheila Libyan_Desert Sirte','突尼斯':'Tunisia Gabès','东非':'Tigray Begemder Afar Wello Gojjam Welega Hararghe Shewa Illubabor_Kaffa Bale Sidamo','厄立特里亚':'Eritrea','索马里':'Somaliland Jubaland'},
'RU':{'希瓦':'Khiva Tashauz','布哈拉':'Bukhara Stalinabad','俄':'*'},
'JP':{'满洲':'Dalian Jehol Kirin Liaobei Liaoning Sungkiang','朝鲜':'Chungcheong-Jeolla Gangwon Gyeonggi Gyeongsang Hamgyong Pyongan-Hwanghae'},
'AH':{'匈牙利':'Eastern_Slovakia Western_Slovakia Southern_Slovakia Podkarpatská_Rus Northern_Hungary Tiszántúl North_Transdanubia South_Transdanubia Bács_Kiskun North_Transylvania Transylvania Crisana Banat West_Banat Backa Croatia Burgenland','奥地利':'*'}}
shr=provinces.share(); own={k:(max(v,key=v.get) if v else None) for k,v in shr.items()}
MB={}
for o,gs in GR.items():
    MB[o]={}; used=set()
    for n,t in gs.items():
        if t=='*': continue
        L=[k for p in t.split() for k in names(p)]
        if not L: print('EMPTY',o,n)
        bad=[p for p in t.split() if not names(p)]
        if bad: print('no provinces for',o,n,bad)
        MB[o][n]=L; used|=set(L)
    for n,t in gs.items():
        if t=='*': MB[o][n]=[k for k,w in own.items() if w==o and k not in used]
# Croatian littoral (Fiume - Velebit) belongs to Croatia-Slavonia in 1914
lit=[k for k in names('Dalmatia') if xy2ll(PV[k].representative_point().x,PV[k].representative_point().y,'Europe')[1]>44.35 and PV[k].area>.8]
print('Croatian littoral provinces',lit); MB['AH']['匈牙利']+=lit; MB['AH']['奥地利']=[k for k in MB['AH']['奥地利'] if k not in lit]
pk=[k for k in MB['AH']['奥地利'] if PV[k].distance(Point(761.3,149.3))<.05]; print('Prekmurje',pk,[round(PV[k].area,2) for k in pk]); MB['AH']['匈牙利']+=pk; MB['AH']['奥地利']=[k for k in MB['AH']['奥地利'] if k not in pk]
def dep_lines(o,a,b,tol=.13):
    A=uu([PV[k].buffer(.012) for k in MB[o][a]]); Bz=uu([PV[k].buffer(.012) for k in MB[o][b]])
    x=A.boundary.intersection(Bz.buffer(.05)); m=linemerge(uu([x])) if x.geom_type!='LineString' else x
    L=[l for l in lines(m) if l.length>.25]
    if not L: return []
    # bridge small gaps
    L=[list(l.coords) for l in L]; ch=True
    while ch and len(L)>1:
        ch=False
        for i,j in itertools.combinations(range(len(L)),2):
            for p in(L[i],L[i][::-1]):
                for q in(L[j],L[j][::-1]):
                    if math.dist(p[-1],q[0])<.6: L[i]=p+q; del L[j]; ch=True; break
                if ch: break
            if ch: break
    return [simp(l,tol) for l in L if ls(l).length>.5]
DEP=[]
def add(n,o,L): DEP.append((n,o,[(float(a),float(b)) for a,b in L]))
skip={('GB','阿富汗','印度'),('GB','甘丹颇章','印支'),('GB','内志','南也门')}
for o in MB:
    for a,b in itertools.combinations(MB[o],2):
        if (o,a,b) in skip or (o,b,a) in skip: continue
        for l in dep_lines(o,a,b): add(a+'|'+b,o,l)
kb=[l for l in lines(ls(tomap(max(shared(C['SAU'],C['KWT']),key=lambda l:l.length),rA)))][0]; kw_=chain(simp(kb.coords,.06)); add('科威特|内志','GB',extend(extend(kw_,.9),.9,end=False)); kn=simp(kwN[:kKW+1],.06); add('科威特|内志','GB',extend(kn,.5))
ny=dep_lines('GB','内志','南也门')[0]; ny=ny if ny[0][0]<ny[-1][0] else ny[::-1]; tip=NYE[8]; st=rpx([(757,1404),(800,1368),(846,1328),(878,1303)]); k_=min(range(len(ny)),key=lambda i:math.dist(ny[i],st[-1])); k_=max(k_,next(i for i,p in enumerate(ny) if p[0]>st[-1][0]+.3)); add('内志|南也门','GB',extend(st,.6,end=False)+ny[k_:])
for n,o,L in DEP: print(n,len(L),round(ls(L).length,1),end='; ')
print()

