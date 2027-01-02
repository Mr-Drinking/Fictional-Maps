"""drawing, stage 3: legend, year, sea names, shipping lanes, description; writes the SVG"""
from paths import repo
import shift
from build2 import *
OUT=repo('瓜分世界.svg')
# ------------------------------------------------------------------ legend
a=S.index('<g id="key"'); b=S.index('<g id="colophon"'); K=S[a:b]
# legend swatches take the new fill and rim
for o_,p_ in PAL.items():
    K=K.replace('fill="%s" stroke="%s"'%(p_['oldfill'],KEYC[o_]),'fill="%s" stroke="%s"'%(hx(p_['duo']),KEYC[o_])).replace('fill="none" stroke="%s" stroke-width=".75"'%p_['oldglow'],'fill="none" stroke="%s" stroke-width=".75"'%hx(p_['glow']))
KT={'大不列颠及爱尔兰联合王国':'大不列颠及北爱尔兰联合王国','奥匈帝国':'大奥地利合众国','荷兰王国':'尼德兰王国','瑞士':'瑞士联邦','葡萄牙王国':'葡萄牙与巴西联合王国'}
# The fifteen powers by strength, the strongest first, five to a column, read down the columns. From Austria down to Portugal the order was set by the author; the five above and the three below follow what each
# can make and the people and land under its flag on this map, and Britain is first for its empire. Industry in 1913, Britain in 1900 = 100: US 298, DE 138, GB 127, RU 77, FR 57, AH 41, JP 25, IT 23
# (Kennedy, The Rise and Fall of the Great Powers, table 17); by 1938 Japan had passed France, 88 to 74, but only after a war that did not happen here
KEYORDER='GB US DE RU FR AH JP IT OT SC ES PT NL BE CH'.split()
# the block keeps its outer edges; a column is as wide as its longest title, and there is the same space on either side of both rules
KLEFT,KRIGHT=71,298.96; KTOP,KSTEP=467.2,10.34; KSP,KIN=5.59,11.625          # edges; first row, from row to row; letter spacing, from the middle of a swatch to the first letter
KITEM=re.compile(r'<g transform="translate\([^)]+\)"><title>([^<]+)</title>((?:<path [^>]*/>)+)</g><g [^>]*aria-label="\1" >.*?</g><use.*?</g>\s*',re.S)
KEY={next(o for o,c in KEYC.items() if 'stroke="%s" stroke-width=".36"'%c in m.group(2)):(tr(KT.get(m.group(1),m.group(1))),m.group(2)) for m in KITEM.finditer(K)}
assert sorted(KEY)==sorted(KEYORDER),('图例上的国家与名单对不上',set(KEY)^set(KEYORDER))
K=KITEM.sub('',K); KCOL=[KEYORDER[i:i+5] for i in(0,5,10)]
KWIDE=[5+KIN+(max(len(KEY[o][0]) for o in c)-1)*KSP+2.625 for c in KCOL]; KGAP=(KRIGHT-KLEFT-sum(KWIDE))/4; x_=KLEFT; items=[]
for c,w_,rule in zip(KCOL,KWIDE,(157,227,None)):
    for r_,o in enumerate(c):
        t,swatch=KEY[o]; p=(x_+5,KTOP+KSTEP*r_)
        items.append('<g transform="translate(%s)"><title>%s</title>%s</g>'%(fp(p),t,swatch)+text(t,path_pos(len(t),KSP,0,'a',0),.00525,'SemiBold','#1b2f33','#f6edcc',hw=60,ho=.5,op=1,x=p[0]+KIN+(len(t)-1)/2*KSP,y=p[1]))
    x_+=w_+KGAP
    if rule: assert K.count('M%d '%rule)==3; K=K.replace('M%d '%rule,'M%s '%n2(x_)); x_+=KGAP
i=K.index('<path '); K=K[:i]+'\n'.join(items)+'\n'+K[i:]
K=re.sub(r'<title>([^<]*国[^<]*|[^<]*联邦)</title>',lambda m:'<title>%s</title>'%tr(m.group(1)),K)
Y=531.6; SPC=3.77
def ktx(t,x): t=tr(t); return text(t,path_pos(len(t),SPC,0,'a',0),.00368,'SemiBold','#1b2f33','#f6edcc',hw=70,ho=.55,op=1,x=x,y=Y)
# items are spread evenly over the width of the rule above
g_=4.74; X_=72.0; row=['<g id="key-symbols" inkscape:label="符号图例"><title>符号图例</title>']
def item(use,r,t,gap):
    global X_
    x=X_+r; w=len(t)*SPC; row.append('<g inkscape:label="%s"><use xlink:href="#%s" transform="translate(%s) scale(%s)"/>%s</g>'%(t,use,fp((x,Y)),n2(r),ktx(t,x+r+gap+w/2))); X_=x+r+gap+w+g_
item('mark-capital',2.85,'首都',2.4); item('mark-puppet',2.25,'附属国、邦、属地及租借地首府',2.3); item('mark-seat',1.85,'一级行政中心',2.3); item('mark-town',1.35,'城市',2.2); item(duo('GB','FR'),2.6,'分治、共管',2.4)
X_+=1.2; row.append('<g inkscape:label="邦界、属地界"><path d="M%s %sh9.2" fill="none" stroke="%s" stroke-width="2.95"/><path d="M%s %sh9.2" fill="none" stroke="#ffe3bd" stroke-width="1.6" stroke-opacity=".45"/><path d="M%s %sh8.4" fill="none" stroke="%s" stroke-width=".62"/>%s</g>'%(n2(X_),n2(Y),hx(PAL['GB']['duo']),n2(X_),n2(Y),n2(X_+.4),n2(Y),KEYC['GB'],ktx('邦界、属地界',X_+9.2+3.4+SPC*3))); X_+=9.2+3.4+SPC*6+g_
X_+=1.2; wv='M%s %sc1.75 -2.4 3.6 -2.05 5.1 -.4s3.1 2.25 4.8 -.4'%(n2(X_),n2(Y+.3))
row.append('<g inkscape:label="河界"><path d="%s" fill="none" stroke="#ffe3bd" stroke-width="2.5"/><path d="%s" fill="none" stroke="#1f6d72" stroke-width="1.05"/>%s</g></g>'%(wv,wv,ktx('河界',X_+9.9+3.2+SPC))); print('legend row ends at',round(X_+9.9+3.2+SPC*2,1))
i=K.rindex('</g>'); K=K[:i]+''.join(row)+K[i:]
S2=S[:a]+K+S[b:]
for name in ('大不列颠及爱尔兰联合王国','奥匈帝国','荷兰王国','葡萄牙王国'): S2=S2.replace(name,KT[name])
# ------------------------------------------------------------------ labels, cities
a=S2.index('<g id="territory-labels"'); b=S2.index('<g id="cartouche"'); S2=S2[:a]+LABELS+'\n'+CITIES+'\n'+S2[b:]
# the year, set as a column beside the title
YEAR=text('一九三八年',[(0,-10,0),(0,-5,0),(0,0,0),(0,5,0),(0,10,0)],.0044,'SemiBold','#273939','#fff3ce',hw=60,ho=.5,op=1,x=252.9,y=430.4)
i_=S2.index('aria-label="THE PARTITION OF THE WORLD"'); i_=S2.rindex('<g ',0,i_); S2=S2[:i_]+'<g id="year" inkscape:label="年份 1938">'+YEAR+'</g>\n'+S2[i_:]
# ------------------------------------------------------------------ lines above the keyline
a=S2.index('<g id="grid"'); S2=S2[:a]+FED+'\n'+DEP+'\n'+RIV+'\n'+CAN+'\n'+JINGJIN+'\n\n'+S2[a:]
# ------------------------------------------------------------------ sea names moved clear of the new lettering
from seanames import MV,letter_sea
h=S2.index('<g id="hydronyms"'); e=S2.index('<g id="territory-labels"'); H=S2[h:e]
for t,p in MV.items():
    H,k=re.subn(r'<g transform="translate\([-\d.]+ [-\d.]+\)([^>]*aria-label="%s")'%re.escape(t),lambda m:'<g transform="translate(%s)%s'%(fp(p),m.group(1)),H); assert k==1,(t,k)
H=letter_sea(H,gl,tr,note)
assert 'xlink:href="#glyph-zh-' not in H
S2=S2[:h]+H+S2[e:]
# cartouche title (瓜分世界) also switches from the legacy base glyphs to the current Bold face
S2=re.sub(r'xlink:href="#glyph-zb-(\d+)"',lambda m:'xlink:href="#%s"'%gl(chr(int(m.group(1))),'Bold'),S2)
# ------------------------------------------------------------------ lanes: smaller nodes, Panama passage through the canal itself
h=S2.index('<g id="lanes"'); e=S2.index('<g id="political"'); L_=S2[h:e]
L_=re.sub(r'(<circle [^>]*?)r="1\.39"',r'\1r=".97"',L_); L_=re.sub(r'(<circle [^>]*?)r="\.5"',r'\1r=".36"',L_)
p1='395.11 253L394.39 253Q392.5 253 391.35 254.16L390.9 254.59Q389.75 255.75 389.66 258.75L389.5 264.5'; assert p1 in L_
L_=L_.replace(p1,'394 253L390.6 253Q387.8 253 386.7 254.4L386.3 254.95Q385.8 255.7 386.05 256.7L386.4 257.35L387.35 258.35L387.8 259.3L389.5 264.5')
p2='M389.5 264.5L389.72 241Q389.75 238 388 235.56'; assert p2 in L_
L_=L_.replace(p2,'M389.5 264.5L387.8 259.3L387.35 258.35L386.4 257.35L386.05 256.7L386.6 252.9L388.95 243.4Q389.75 240.4 388.5 236.6Q388.3 236 388 235.56')
# south.py takes Cape Horn and New Zealand to their latitudes: the passage round the Horn and the run south of New Zealand keep clear of them
def reroute(old,new):
    global L_; assert L_.count(old)==1,old; L_=L_.replace(old,new)
reroute('L399.54 497.87Q401.52 500.12 403.77 502.1L415 512L472 520L496.86 522.82','L399.54 497.87L401 523Q402 531 409 537Q416 543 428 543.4L440 543.4Q451 543 458 538.5L478 526L496.86 522.82')
reroute('L477.75 511.25Q477.75 514.25 475.63 516.37L472 520','L477.75 511.25L478 526')
reroute('L1364 519Q1367 519 1369.12 516.88L1393 493','L1339 545Q1346 555.5 1359 552L1392 526Q1399.5 519.5 1398 510L1393 493')
# south.py also sets Australia where it lies: wider, and its south coast lower. The run out of Java passes west of Steep Point and Cape Leeuwin, that from the west runs
# on across the Bight and south of Tasmania, and the steamer off the west coast stands further out
reroute('L1124 400L1153 495','L1124 400L1136 500')
reroute('L1058 496L1153 495L1241 513L1322 519','L1058 496L1136 500L1241 522Q1254 542 1270 542Q1290 542 1322 519')
# Torres Strait: a little further off the point of Cape York
reroute('Q1243 389.75 1245.41 389.75L1246.34 389.75Q1248.75 389.75 1249.69 390.27L1250.06 390.48Q1251 391 1253.98 391.35L1259.5 392.01','Q1243.4 387.3 1249 387.3Q1256 387.4 1259.5 392.01')
# jpisles.py draws the Sakishima group: the node east of Taiwan moves up into the strait between Miyako and Okinawa
reroute('L1155 280L1184 246L1195 218','L1155 280L1188.5 244.5L1195 218')
reroute('M1184 246L1184 247.01Q1184 247.75 1186.12 249.87L1192.13 255.88Q1194.25 258 1197.25 258','M1188.5 244.5L1188.5 245.5Q1188.5 246.25 1190.62 248.37L1198.13 255.88Q1200.25 258 1203.25 258')
# the port of Sydney goes with the town, off ground that is now land
reroute('L1321 461L1284 478','L1321 461L1291.8 490')
for was,now in(('cx="1284" cy="478"','cx="1291.8" cy="490"'),('cx="1283.6" cy="477.55"','cx="1291.4" cy="489.55"')):
    assert was in L_,was; L_=L_.replace(was,now)
for was,now in(((415,512),(409,537)),((472,520),(478,526)),((1153,495),(1136,500)),((1241,513),(1241,522)),((1184,246),(1188.5,244.5))):
    pat=r'(<circle [^>]*?)cx="%d"( [^>]*?)?cy="%d"'%was; assert re.search(pat,L_),was
    L_=re.sub(pat,lambda m:'%scx="%g"%scy="%g"'%(m.group(1),now[0],m.group(2) or ' ',now[1]),L_)
S2=S2[:h]+L_+S2[e:]
was='translate(1106 474) scale(-0.49 0.49)'; assert S2.count(was)==1; S2=S2.replace(was,'translate(1096 475) scale(-0.45 0.45)')
# ------------------------------------------------------------------ defs
G_='\n'.join('<path id="%s" d="%s"/>'%(i,d) for i,d,w in USED.values())
S2=S2.replace('</defs>','\n'.join(DEFS)+'\n'+'\n'.join(MD)+'\n'+G_+'\n</defs>',1)
# drop glyph definitions nobody uses any more
ref=set(re.findall(r'xlink:href="#([^"]+)"',S2))
dead=[m for m in re.finditer(r'<path[^>]*?id="(glyph-[^"]+)"[^>]*?/>\s?',S2) if m.group(1) not in ref]
for m in reversed(dead): S2=S2[:m.start()]+S2[m.end():]
print('glyph defs removed',len(dead))
# ------------------------------------------------------------------ description
S2=re.sub(r'<desc id="description">.*?</desc>','<desc id="description">架空世界，一九三八年。世界大战从未发生，图上的主权国家只剩十五个，其余的土地都已经分完。分歧点有八处，按年代排。一，1808 年拿破仑没有废掉西班牙国王，西班牙一直是他的盟国，1814 年同他一起战败，加利西亚、乌拉圭和奥利文萨因此判给葡萄牙；王位没有空过，1821 年国王又准各地自设议会、先用港税还本地的债，美洲大陆没有独立，葡萄牙与巴西也没有分家；1848 年西班牙败给美国，得克萨斯、新墨西哥、加利福尼亚和古巴归了美国，墨西哥北界退到希拉河。二，1856 年俄国拒绝奥地利的最后通牒，克里米亚战争多打了一年，芬兰、比萨拉比亚、克里米亚的归属都是这场战争的结果；瑞典得回芬兰，后来与丹麦、挪威合成联邦。三，俄国转向远东，“黄俄罗斯”成为国策，辛亥以后北满、外蒙古、新疆陆续并入本土。四，1866 年意大利没有参加普奥战争，威尼西亚留在奥地利。五，1877 年苏丹准波斯尼亚、保加利亚设省议会，俄土战争没有打，奥斯曼比史实强，巴尔干停在 1829 年的样子，它又参与瓜分波斯，与英国共管苏伊士。六，德国没有进太平洋，1899 年日本买下西班牙的太平洋岛屿，又另得马绍尔、瑙鲁和威克岛，比史实更早成为海上强国。七，波斯尼亚一直属奥斯曼，皇储没有在萨拉热窝遇刺，也就没有大战；暹罗、埃塞俄比亚先后被分掉。八，没有大战就没有苏联，北伐少了外援，没有成；各省军阀分头向外国借债抵权，中国没有了中央政府，各省沦为各国的傀儡。没有提到的地方照史实，全文见《世界观与分歧点》。以 MapChart 存档的 10159 块陆地省份为底，按 15 个国家合并。底图沿用游戏地图的画法，把新大陆画得偏北约 14 度；本图已把美洲和格陵兰下移到原纬度，图幅向下加高，赤道遂是一条直线；中太平洋诸岛在底图上本来就在原纬度，未动。图幅的切口由 180° 经线改在白令海峡。底图在东经 150 度以东把俄国远东画得向西北歪去，越往东越甚，楚科奇的尖端又切到图的另一边；这一带连同千岛群岛按 Natural Earth 在原位置重画。底图又把南美南端压短了约六度，把新西兰画得偏北约八九度；南纬 36.5 度以南的南美、福克兰、南乔治亚和整个新西兰同样按 Natural Earth 在原位置重画。澳大利亚在底图上东西压窄了约一成半，南岸抬高了三四度，凯尔盖朗偏北十二度、偏东六度，两处也一样重画。南西诸岛自奄美以南与小笠原、硫黄诸岛，底图画走了样（冲绳大了十几倍，漏掉先岛群岛与尖阁列岛，小笠原并作一块），也按 Natural Earth 在原位置重画，小岛放大以便辨认。底图在北缘切掉的加拿大、阿拉斯加和格陵兰，以及画走样的阿拉斯加西端，同样补画到图幅上缘，湖泊未挖出。中国部分依作者 2026 年 12 月 30 日的图重画：省界取宣统三年（1911），俄日界取外长城、北京经线、大兴安岭与 1907、1912 年日俄密约线，英俄界取昆仑山、阿尔金山、祁连山与青甘旧界，印藏界自尼泊尔以西至昆仑山取西藏旧界，川藏界取岷山、大金川以西与大渡河，金川、马尔康归四川，打箭炉归甘丹颇章；英法界取红河、金沙江、牛栏江、南盘江、红水河与西江；北京、天津及其至海一带由英、法、德、俄、日五国共管，依据是这个世界里 1928 年的临时章程；五国即 1913 年善后大借款的五国银行团，借款以盐税为抵押，期限四十七年，至 1960 年止；范围参照 1901 年《辛丑条约》第九款的驻兵各处，沿北京至山海关的铁路取黄村、廊坊、杨村、天津、军粮城、塘沽、芦台、唐山、滦州、昌黎、秦皇岛、山海关十二处，连同铁路以南至海的长芦盐滩，东止于长城，1901 年 8 月 2 日各国照会定驻兵权限为铁路两侧各二英里，图上加宽，为示意；上海英日分治，广州英法分治，威海卫为英国租借地，首府爱德华港，1938 年 6 月 25 日期满，山东其余地方为德属东亚，首府济南；三门湾为意属东亚，首府健跳；沙埕港为奥属东亚，首府沙埕，圆盘代表港口全境，不另画界：奥匈 1899 年派舰勘察过这里，史实里没有租成，这个世界里 1928 年以天津租界和承认共管换得。各国租界都已撤并，图上不标：二十世纪初最多时有专管租界二十二处、公共租界两处，天津八处中意、奥、比三处交出，五国五处并入共管市区；汉口五处合为一区，归长江联省；日本交出苏州、重庆，英国交出九江、厦门，鼓浪屿由日本主持；上海公共租界与法租界并为浦西一市，归英国；镇江归长江联省，杭州归浙赣联省；只有广州沙面仍由英、法各占一头。英日两国在长江下游换地：江苏的长江以北归日本，并入华北联省，唯南京对岸的江浦、六合两县（清代同属江宁府）仍归英国，仪征以下以江心为界；宁波府与定海厅（舟山）、江西南部的赣州、南安两府与宁都州归英国，吉安府仍属日本。界线取宣统三年（1911）府界，象山港取港心；江西一段也是清代淮盐、粤盐行销的分界。崇明仍属英国。香港殖民地由口岸扩入内地，含广东东北部、广西北部与赣州、南安、宁都，首府仍在香港。清朝曾于 1846 年《英军退还舟山条约》允诺永不将舟山让与他国。上海以黄浦江为界，浦东属日本。长江口各国自由航行，德国货物得由津浦铁路经徐州过境。大奥地利合众国由奥地利大公国、匈牙利王国、波希米亚王国、加利西亚与洛多梅里亚王国、克罗地亚王国和威尼西亚王国（威尼托与特伦蒂诺）组成。维也纳兼为联邦首都，其他五个邦府以小星标示。葡属印度有果阿、达曼、第乌，法属印度有本地治里、加里加尔、亚南、马埃、金德讷格尔；果阿与本地治里依底图省份，其余飞地范围为示意。葡萄牙以澳门与法国的卡萨曼萨对换：卡萨曼萨依底图省份，北界冈比亚，并入葡属几内亚；澳门归法国，为法属印度支那联邦的一个主体。奥利文萨连同塔利加属葡萄牙，取今两市镇辖界（OpenStreetMap）。卡宾达单列为殖民地：史实里 1938 年它归安哥拉管辖，1933 年葡萄牙宪法只在领土条文里把两者分开列出。桑给巴尔苏丹国（含奔巴岛）为英国保护国，马菲亚岛仍属德属东非。洪都拉斯依底图省份；西属美洲依西班牙殖民末期（约一八一〇年）的总督区与都督区：恰帕斯与索科努斯科归中美洲，界线取新西班牙与危地马拉的旧界；委内瑞拉自成一区，上秘鲁与阿塔卡马归拉普拉塔，迈纳斯、基霍斯、阿里卡与塔拉帕卡归秘鲁；巴西西南以一七七七年西葡条约线为界，自马代拉河中段西至雅瓦里河，阿克里属西班牙；美国与墨西哥以 1848 年和约划界：自墨西哥湾沿格兰德河上溯至北纬 32°22′（1851 年双方勘界员议定），向西三度，折向北接希拉河，顺流至科罗拉多河，再直抵太平洋岸；古巴 1850 年建州，属美国本土；圣多明各（多米尼加）属美国，圣多曼格（海地）属法国。米斯基托王国为英国保护国，自格拉西亚斯-阿迪奥斯角至布卢菲尔兹，西界依 1860 年《马那瓜条约》取西经 84°15′。西印度群岛：圣托马斯、圣约翰、圣克罗伊与圣巴泰勒米属斯堪的纳维亚，库拉索、阿鲁巴、博奈尔、萨巴、圣尤斯特歇斯与圣马丁南部属尼德兰，圣马丁北部属法国，托托拉一带与安圭拉属英国；安圭拉、圣巴泰勒米、萨巴、圣尤斯特歇斯为底图所无，按真实轮廓放大补画，位置略有移动。葡萄牙的帝汶与索洛包括帝汶全岛、弗洛勒斯、索洛与阿洛诸岛，龙目、松巴哇、松巴以及韦塔等岛属荷属东印度。奥斯曼欧洲部分依 1829 年《亚得里亚堡条约》：希腊（阿尔塔湾至沃洛斯湾，走向取 1832 年勘定的界线）、塞尔维亚、瓦拉几亚、摩尔达维亚为附属国。芬兰东界为 1743 年界线，南端走屈米河。高加索的巴统一带属奥斯曼，北界取今格鲁吉亚阿扎尔的北界与东界（Natural Earth），约当 1829 至 1878 年的俄土界。伊德尔一带（沙俄的苏尔马卢县，1828 年起属俄）仍属俄国，取今伊德尔省界（Natural Earth）。伊奥尼亚群岛仍属英国，首府科孚。爱尔兰为自治领，首府都柏林：没有大战，1914 年的自治法当年就要施行，阿尔斯特不从，打了几年，都柏林不再争北部六郡（安特里姆、阿马、唐、弗马纳、伦敦德里、蒂龙），换来自治领的地位；六郡仍是联合王国本土，不另题名，分界取今天的国界（Natural Earth）。波斯由俄、英、奥斯曼三家瓜分：英俄界订于 1924 年，画法照史实里 1907 年的协约与 1915 年三月的密约（密约是大战里订的，这里没有），伊斯法罕、亚兹德两城连同所属各县归俄国，界线自扎格罗斯山经两地南境至卡赫克，再接阿富汗边界；奥斯曼东界取扎格罗斯山主脊。吉兰、马赞德兰与阿斯特拉巴德并入俄国本土，以塔里什山、厄尔布尔士山分水岭与俄属波斯分界。希瓦依 1873 年俄希条约，东界阿姆河，西界乌斯秋尔特陡崖，沙漠一段照 1914 年《亚俄地图集》；布哈拉依 1868、1873 年两约，撒马尔罕、苦盏与泽拉夫尚河上游属俄国，阿姆河左岸的查尔朱、克尔基与西帕米尔属布哈拉，东帕米尔属俄国。阿拉伯依 1913 年 7 月、1914 年 3 月两次英奥协定分界：蓝线自扎赫努尼耶岛对岸沿东经 50°22′ 南至北纬 20°，紫线再折向西南，至也门与亚丁交界；以西的内陆属奥斯曼，巴林、卡塔尔、特鲁西尔诸邦、阿曼与亚丁属英国。英国正式保护科威特、内志都在大战期间，这里没有发生，只有 1899 年同科威特订的密约照旧：科威特依 1913 年协定为奥斯曼属下的自治县，范围取协定的绿线，连同部落牧地；哈伊勒为拉希德家之地，取洛里默《波斯湾地名辞典》（1908 年）所记，北至叙利亚沙漠，含焦夫、锡尔汉谷地与泰马，南至鲁马谷地；内志为沙特家之地，含哈萨；也门高地依 1911 年《达安条约》归栽德派伊玛目，取条约所列“山地”各县，自萨达至亚里姆，沿海的帖哈麦与赖马、塔伊兹、伊卜仍为奥斯曼本土。卡拉特汗国领有全部俾路支：东界为英属俾路支省与信德、旁遮普、西北边省的省界；西界为波斯俾路支的旧界，自马利克锡亚山沿萨尔哈德山地西麓，经赛义夫丁山口与贾兹穆里安洼地东部，至萨代奇河口，锡斯坦、巴什卡尔德与贾斯克仍归英属波斯；瓜达尔在内。苏伊士运河为英奥界；赤道非洲依 1911—1914 年界线。世界大战从未发生，意大利没有得到战争补偿：英埃苏丹北界为北纬 22°，东段取 1902 年行政界，哈拉伊卜归苏丹、比尔泰维勒归埃及，西北以 1899 年英法协定线与法属赤道非洲为界，萨拉三角在内；埃及西界为东经 24°，至北纬 30° 折向塞卢姆，贾格布卜在内；利比亚与法属赤道非洲同以 1899 年线为界，奥祖地带属法国；英属东非与意属索马里以朱巴河为界。突尼斯属意大利，法国的撒哈拉腹地只从阿尔及利亚伸出，古达米斯以南又从未勘界，利比亚西界不变；阿富汗东界取杜兰线。小星为附属国、邦及属地的首府，圆点为一级行政中心，小黑点为普通城市，素色盘为租借地，盘色表示租借国；带小星或圆点的色盘为飞地，盘色表示所属国。城镇按真实经纬度落点。国家配色取自《维多利亚 3》各国地图色。本土与属地内部的地区名一律不标，只标自成一块的土地。附属国与属地各有一座首府；1938 年实有的属地，是否单列、首府何处照当年建制，卡宾达与马来半岛、婆罗洲北部除外。有自己君主或政府的附属国写国号，直辖的殖民地只写地名；地名在图上为数国所共用或本是泛称的，才加写“某属”；由口岸扩入内地的殖民地沿用口岸之名，如香港。日本以朝鲜、桦太为本土，台湾为殖民地。吉尔伯特及埃利斯群岛首府大洋岛（巴纳巴岛）为底图所无，放大补画。马来半岛与婆罗洲北部各为一家，与 1938 年的建制不同，来由见《世界观与分歧点》：马来亚由海峡殖民地与马来各邦合成，首府新加坡；北大年、也拉、那拉提瓦、沙敦四府，1909 年《曼谷条约》留给暹罗，瓜分暹罗时划归马来亚，北界取四府与宋卡、博他仑、董里的府界（Natural Earth），暹罗西半的其余部分并入缅甸，缅甸改称英属印度支那；砂拉越王国并有北婆罗洲与文莱，首府古晋。地名用繁体与民国时期旧译，今名写在各题字的 title 里。俄国本土上原属中国的地方题俄国的叫法，中文旧名也写在 title 里。1911 年省界数据：CHGIS V5，哈佛大学与复旦大学，限学术与非商业用途。</desc>',S2,count=1,flags=re.S)
S2=S2.replace('Borders consolidated and amended, map recoloured and relettered.','Borders consolidated and amended, map recoloured and relettered. Corrected frontiers follow Natural Earth 1:10m data (public domain); Chinese provinces and prefectures of 1911 after CHGIS V5 and V6 (Harvard and Fudan, academic and non-commercial use); course of the Huangpu, northern frontier of Greece and limits of Olivenza © OpenStreetMap contributors.',1)
old_='Type outlines from Noto Serif CJK SC,'; assert old_ in S2; S2=S2.replace(old_,'Type outlines from Shanggu Serif,',1)          # all Chinese lettering is set anew (fonts.py); the Latin faces are those of the base map
# one line, where the Old World has it; the New World comes down to it at the end (shift.py)
EQ=lambda d,dd:('<path d="%s" fill="none" stroke="#fcf1ce" stroke-width="1.14" opacity=".55"/><path d="%s" fill="none" stroke="#8b6033" stroke-width=".65" stroke-dasharray="6 6" opacity=".54"/><path d="%s" opacity=".54" stroke="#886644" stroke-width=".11"/>'%(d,d,dd))
old_=EQ('M0 350H1400','M0 349.45H1400M0 350.55H1400'); assert old_ in S2
S2=S2.replace(old_,EQ('M0 349H1400','M0 348.45H1400M0 349.55H1400'),1)
# ------------------------------------------------------------------ stacking order, from the bottom: tints, grid, lines, pictures and lettering, the paper itself
def lift(i,j):
    '''cut out of the drawing everything from <g id="i"> up to <g id="j">'''
    global S2; a=S2.index('<g id="%s"'%i); b=S2.index('<g id="%s"'%j); part=S2[a:b]; S2=S2[:a]+S2[b:]; return part
def put(part,before):
    global S2; a=S2.index(before); S2=S2[:a]+part+S2[a:]
# grid and equator run over the colours of the countries, under every frontier and coast
put(lift('grid','paper'),'<g id="keyline"')
# the pale glow behind the title is a tint of the sea: under the islands and their names
m=re.search(r'<ellipse [^>]*fill="url\(#chalk\)"[^>]*/>\s*',S2[S2.index('<g id="cartouche"'):S2.index('<g id="key"')]); GLOW=m.group(0); assert S2.count(GLOW)==1
S2=S2.replace(GLOW,''); put('<g id="cartouche-glow">'+GLOW+'</g>\n','<g id="political"')
# folds, stains, grain and the darkened edges belong to the sheet, so they lie over everything printed on it
put(lift('paper','winds'),'</svg>')
# ------------------------------------------------------------------ the New World lowered to its latitudes (shift.py)
S2=shift.lower(S2,DRAW)
open(OUT,'w',encoding='utf-8').write(S2); print(OUT,len(S2.encode())/1e6,'MB')
import xml.dom.minidom,xml.etree.ElementTree as ET
T=ET.parse(OUT); ids=[e.get('id') for e in T.iter() if e.get('id')]; dup=[i for i,c in collections.Counter(ids).items() if c>1]; ref=set(re.findall(r'xlink:href="#([^"]+)"',S2))|set(re.findall(r'url\(#([^)]+)\)',S2)); print('duplicate ids',dup,'missing refs',[r for r in ref if r not in set(ids)])
