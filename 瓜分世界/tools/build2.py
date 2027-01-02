"""drawing, stage 2: lettering of the territories, marks and names of the towns"""
from paths import repo
from build1 import *
# ------------------------------------------------------------------ glyphs
import fonts
FONT={}
def face(w):
    if w not in FONT:
        f=fonts.face(w); FONT[w]=(f,f.getBestCmap(),f.getGlyphSet())
    return FONT[w]
class SP(BasePen):
    def __init__(s,gs): super().__init__(gs); s.o=[]
    def q(s,p): return '%d %d'%(round(p[0]-500),round(381-p[1]))
    def _moveTo(s,p): s.o.append('M'+s.q(p))
    def _lineTo(s,p): s.o.append('L'+s.q(p))
    def _curveToOne(s,a,b,c): s.o.append('C'+s.q(a)+' '+s.q(b)+' '+s.q(c))
    def _closePath(s): s.o.append('Z')
CODE={'Medium':'zm','SemiBold':'zs','Bold':'zb2','Regular':'zr2'}; USED={}
def gl(ch,w):
    k=(ch,w)
    if k not in USED:
        f,cm,gs=face(w); g=gs[cm[ord(ch)]]; p=SP(gs); g.draw(p); USED[k]=('glyph-%s-%d'%(CODE[w],ord(ch)),''.join(p.o),g.width)
    return USED[k][0]
def rot_(a): return '' if abs(a)<.05 else ' rotate(%s)'%n2(a)
def text(t,pos,s,w,fill,halo,hw=89,ho=.47,op=.94,x=0,y=0,th=0,cls='',scale_y=None,now=None):
    """pos: local glyph centres (u,v,deg)"""
    us=''.join('<use xlink:href="#%s" transform="translate(%s)%s scale(%s)"/>'%(gl(c,w),fp((u,v)),rot_(r),n2(s,5)) for c,(u,v,r) in zip(t,pos) if c!=' ')
    e=html.escape(t); ti=e+('（%s）'%html.escape(now) if now else '')
    return '<g transform="translate(%s)%s" fill="%s" opacity="%s" aria-label="%s"%s><title>%s</title><g fill="none" stroke="%s" opacity="%s" stroke-width="%s" stroke-linejoin="round">%s</g>%s</g>'%(fp((x,y)),rot_(th),fill,n2(op),e,cls,ti,halo,n2(ho),n2(hw,1),us,us)
def path_pos(n,sp,k,mode,th):
    out=[]
    for i in range(n):
        u=(i-(n-1)/2)*sp; v=k*u*u; r=math.degrees(math.atan(2*k*u)) if mode=='a' else -th
        out.append((u,v,r))
    return out
OWN=lambda x,y: next((o for o,g in G.items() if g.contains(Point(x,y))),None)
# ------------------------------------------------------------------ territory labels
LF=json.load(open(repo('data/label_fit.json'),encoding='utf-8')); LAB=[]
def add(t,o,x,y,th,s,sp,k=0,mode='a',w='SemiBold',pts=None): LAB.append(dict(t=t,o=o,x=x,y=y,th=th,s=s,sp=sp,k=k,mode=mode,w=w,pts=pts))
DROP={'海地','圣多明各','葡属帝汶','日属台湾','法属印度支那联邦','南非联邦','美利坚合众国','云南','塞拉利昂','厄立特里亚','英属波斯','英属广西','巴林','瑞士','奥匈帝国','英属也门','科威特','美索不达米亚','西南军政监','中华民国维新政府','华北防共自治政府','大满洲帝国','英属马来亚','文莱保护国','汉志','荷兰','意大利','大日本帝国','美属菲律宾','尼亚萨兰','卡塔尔','阿西尔','特鲁西尔诸邦','贵州','英属广东','巴尔干','斯堪的纳维亚联邦','罗德西亚',
      '古巴','利比里亚','关岛','萨摩亚','新赫布里底','摩洛哥','葡属安哥拉','英属尼日利亚','意属利比亚','日属朝鲜','英属索科特拉','英属新几内亚','巴布亚','西属几内亚',
      '斐济','毛里求斯','冈比亚','留尼汪','塔希提','百慕大','巴哈马','英属埃及','英属内志','锡金','阿富汗',
      '巴西王国','新格拉纳达','拉普拉塔','西属中美洲','布哈拉埃米尔国','希瓦汗国','荷属东印度','突尼斯','西属秘鲁','西属智利','德属多哥','德属喀麦隆','尼泊尔','不丹','阿曼',
      '西属撒哈拉','马耳他','阿尔及利亚','贝专纳','莫桑比克','马达加斯加','英属圭亚那','苏里南','法属圭亚那','加拿大自治领','格陵兰','爱尔兰',
      '法兰西','西班牙','意大利','葡萄牙','英属印度','新西兰自治领','比利时','冰岛'}
# regions inside a homeland or a dependency, without a border of their own, are not lettered (the rule is in polities.py)
DROP|={'巴塔哥尼亚','哈萨','穆桑代姆','北海道'}
SHIFT={'英属印度支那':(-2.6,.2),'英属索马里兰':(2.0,-.4),'波多黎各':(-6.6,2.0),'德属西南非':(-1.6,0),'巴拿马':(0,0)}
SIZE={}
OV={'英属印度':'GB','纽芬兰':'GB','牙买加':'GB','波多黎各':'US','法属索马里':'FR'}
for e in LF:
    if e['t'] in DROP: continue
    x,y,th,s,sp,k=e['p']; th=round(math.degrees(th)); dx_,dy_=SHIFT.get(e['t'],(0,0)); n=len(e['t']); c=collections.Counter()
    for u,v,r in path_pos(n,sp,k,e['mode'],th):
        a=math.radians(th); q=(x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v); c[OWN(*q)]+=1
    c.pop(None,None); o=OV.get(e['t']) or (c.most_common(1)[0][0] if c else None)
    if o is None: o=min(G,key=lambda o:min(p.distance(Point(x,y)) for p in polys(G[o])))
    x+=dx_; y+=dy_; s*=SIZE.get(e['t'],1); sp*=SIZE.get(e['t'],1)
    add(e['t'],o,round(x,1),round(y,1),th,round(s,5),round(sp,2),round(k,5),e['mode'],e['w'] if e['w']!='Medium' else 'SemiBold')
# leading: the centres of two lines of a name stand LEAD times their letter size apart, everywhere on the map (the mean size, where the lines differ)
LEAD=1.2
def stack(y,s,sp,*rows,k=0,th=0,town=0):
    '''letter centres of a name in several lines, the block centred on y: rows are (x of the middle of the line, letters in it); with k every line is an arch, as in add(), th tilts the block, and the letters turn with both.
    town: letter size of a town name that stands between the lines and counts as a line itself, so that the leading is kept from line to town and from town to line'''
    P=[(x,(i-(n-1)/2)*sp,(j-(len(rows)-1)/2)*LEAD*(s+town)*1000) for j,(x,n) in enumerate(rows) for i in range(n)]; m=k*sum(u*u for x,u,v in P)/len(P); c,d=math.cos(math.radians(th)),math.sin(math.radians(th))
    return [(round(x+c*u-d*(v+k*u*u-m),2),round(y+d*u+c*(v+k*u*u-m),2))+((round(th+math.degrees(math.atan(2*k*u)),1),) if k or th else ()) for x,u,v in P]
GLP=lambda t,o,pts,s,w='SemiBold',mode='u': add(t,o,0,0,0,s,0,0,mode,w,pts)
exec(open(repo('tools/labels.py')).read())
from oldnames import tr,plain,note
def respace(l):
    '''old name in, same line, same length'''
    o=l['t'].split(' ')[0]; l['key']=l['t'].replace(' ','-'); n=tr(o); l['sid']=o; l['t']=n; a,b_=len(o),len(n)
    if a==b_: return
    if l['pts']:
        P=[p[:2] for p in l['pts']]; Q=[]
        for i in range(b_):
            u=i/(b_-1)*(a-1); k=min(int(u),a-2); f=u-k; Q.append((round(P[k][0]*(1-f)+P[k+1][0]*f,2),round(P[k][1]*(1-f)+P[k+1][1]*f,2)))
        l['pts']=Q
    elif b_>a: l['sp']=max(l['sp']*(a-1)/(b_-1),l['s']*1030)
for l in LAB: respace(l)
# the West Indies are too crowded for wide letter spacing: small names are set close, and stay by the island they stood next to
for l in LAB:
    if l['pts'] or not(378<l['x']<480 and 195<l['y']<262) or G[l['o']].distance(Point(l['x'],l['y']))<.2: continue
    sp=l['s']*1020; d=(len(l['t'])-1)*(l['sp']-sp)/2
    if d<=0: continue
    q=nearest_points(G[l['o']],Point(l['x'],l['y']))[0]; l['sp']=round(sp,2); l['k']=0; l['th']=0 if l['mode']=='a' and abs(l['th'])<9 else l['th']
    if abs(q.x-l['x'])>1.2*l['s']*1000: l['x']=round(l['x']+math.copysign(d,q.x-l['x']),2)
LABG=[]
# The joint ground of Peking and Tientsin belongs to five powers: its name is inked like the second lines of the other joint towns.
# ink, colour of the rim, its width and opacity
# Austria's colour is pale, and so is the third of it that a name at sea is inked with: Austrian East Asia is darker by a shade, to stand as clear as the Italian one.
INKED={'五国共管':('#3a2224','#fdf3d8',215,.8),'奥属东亚':('#303339','#f4f2e2',89,.47)}
order=sorted(LAB,key=lambda l:-l['s'])
for l in order:
    pts_=[(a_,b_) for a_,b_,*c_ in l['pts']] if l['pts'] else [(l['x']+u*math.cos(math.radians(l['th']))-v*math.sin(math.radians(l['th'])),l['y']+u*math.sin(math.radians(l['th']))+v*math.cos(math.radians(l['th']))) for u,v,r in path_pos(len(l['t']),l['sp'],l['k'],l['mode'],l['th'])]
    onland=sum(DRAW[l['o']].distance(Point(p_))<.35 for p_ in pts_)/len(pts_); LC,HC,HW,HO=INKED[l['sid']] if l['sid'] in INKED else (LABC[l['o']],HALC[l['o']],89,.47) if onland>=.5 else (hx(mul(PAL[l['o']]['duo'],.62 if PAL[l['o']]['dark'] else .34)),'#f4f2e2',89,.47)
    if l['pts']: LABG.append(text(l['t'],[(a,b,(c[0] if c else 0)) for a,b,*c in l['pts']],l['s'],l['w'],LC,HC,hw=HW,ho=HO,now=note(l['sid'])))
    else: LABG.append(text(l['t'],path_pos(len(l['t']),l['sp'],l['k'],l['mode'],l['th']),l['s'],l['w'],LC,HC,hw=HW,ho=HO,x=l['x'],y=l['y'],th=l['th'],now=note(l['sid'])))
LABELS='<g id="territory-labels" inkscape:groupmode="layer" inkscape:label="国名与属地" >\n<title>国名与属地</title>\n'+'\n'.join(LABG)+'</g>\n'
# ------------------------------------------------------------------ cities
CREAM='#fdf1d3'; INK='#41261f'; PLUM='#4a1a26'
def star(R,r=None,rot=-90):
    r=r or R*.4; P=[]
    for i in range(10): a=math.radians(rot+36*i); q=R if i%2==0 else r; P.append((q*math.cos(a),q*math.sin(a)))
    return 'M'+'L'.join(fp(p,3) for p in P)+'Z'
MD=[]
MD.append('<g id="mark-capital"><circle r="1" fill="%s" stroke="#fff6dd" stroke-width=".3" stroke-opacity=".6"/><circle r="1" fill="%s" stroke="%s" stroke-width=".105"/><path d="%s" fill="%s"/><circle r=".14" fill="#e9b455"/></g>'%(CREAM,CREAM,INK,star(.93),PLUM))
MD.append('<g id="mark-puppet"><circle r="1" fill="%s" stroke="#fff6dd" stroke-width=".34" stroke-opacity=".6"/><circle r="1" fill="%s" stroke="%s" stroke-width=".13"/><path d="%s" fill="%s"/></g>'%(CREAM,CREAM,INK,star(.84,.36),PLUM))
MD.append('<g id="mark-town"><circle r="1.12" fill="%s"/><circle r=".74" fill="#2a1b1a"/></g>'%CREAM)
MD.append('<g id="mark-seat"><circle r="1.06" fill="%s"/><circle r=".83" fill="%s" stroke="#2a1b1a" stroke-width=".155"/><circle r=".43" fill="#241419"/></g>'%(CREAM,CREAM))
DUO={o:hx(p['duo']) for o,p in PAL.items()}
def duo(a,b,v=''): 
    # v='v': split left/right (west/east bank), otherwise top/bottom
    i='mark-duo-%s-%s'%(a,b)+('-v' if v else ''); m=('<g id="%s"'+(' transform="rotate(-90)"' if v else '')+'><circle r="1.02" fill="%s" stroke="%s" stroke-width=".12"/><path d="M-.8 0A.8 .8 0 0 1 .8 0Z" fill="%s"/><path d="M-.8 0A.8 .8 0 0 0 .8 0Z" fill="%s"/><path d="M-.84 0H.84" stroke="#2f1d1c" stroke-width=".105"/></g>')%(i,CREAM,INK,DUO[a],DUO[b])
    if m not in MD: MD.append(m)
    return i
CF=json.load(open(repo('data/town_fit.json'),encoding='utf-8')); CITY=[]
from seanames import MV
def HYDBOX(S):
    '''boxes of the sea names (after the moves in build3)'''
    h=S.index('<g id="hydronyms"'); e=S.index('<g id="territory-labels"'); H=S[h:e]; out=[]
    for m in re.finditer(r'<g transform="translate\(([-\d.]+) ([-\d.]+)\)(?: rotate\(([-\d.]+)\))?"[^>]*aria-label="([^"]*)"[^>]*>(.*?)</g>\s*(?=<g transform|</g>|$)',H,re.S):
        x,y,th,t,body=float(m.group(1)),float(m.group(2)),math.radians(float(m.group(3) or 0)),m.group(4),m.group(5)
        if t in MV: x,y=MV[t]
        for u in re.finditer(r'<use [^>]*transform="translate\(([-\d.]+) ([-\d.]+)\)(?: rotate\([-\d.]+\))? scale\(([\d.]+)\)',body):
            a,b_,s=float(u.group(1)),float(u.group(2)),float(u.group(3))*1000*.42; X=x+a*math.cos(th)-b_*math.sin(th); Y=y+a*math.sin(th)+b_*math.cos(th); out.append((X-s,Y-s,X+s,Y+s))
    return out
def enclave(o):
    i='mark-enclave-'+o; m='<g id="%s"><circle r="1.16" fill="%s"/><circle r="1" fill="%s" stroke="%s" stroke-width=".13"/><path d="%s" fill="%s"/></g>'%(i,CREAM,DUO[o],INK,star(.84,.36),PLUM if lum(PAL[o]['duo'])>.45 else CREAM)          # a dark star where the colour of the owner is pale, as Austria's is
    if m not in MD: MD.append(m)
    return i
def outpost(o):
    i='mark-outpost-'+o; m='<g id="%s"><circle r="1.16" fill="%s"/><circle r="1" fill="%s" stroke="%s" stroke-width=".15"/><circle r=".46" fill="%s"/></g>'%(i,CREAM,DUO[o],INK,CREAM)
    if m not in MD: MD.append(m)
    return i
def pie(os):
    i='mark-joint-'+'-'.join(os); n=len(os); P='<circle r="1.02" fill="%s" stroke="%s" stroke-width=".12"/>'%(CREAM,INK); C=''
    for k,o in enumerate(os):
        a,b=[math.radians(-90+360/n*q) for q in(k,k+1)]; P+='<path d="M0 0L%sA.8 .8 0 0 1 %sZ" fill="%s"/>'%(fp((.8*math.cos(a),.8*math.sin(a)),3),fp((.8*math.cos(b),.8*math.sin(b)),3),DUO[o]); C+='M0 0L'+fp((.8*math.cos(a),.8*math.sin(a)),3)
    m='<g id="%s">%s<path d="%s" stroke="%s" stroke-width=".07" fill="none"/></g>'%(i,P,C,CREAM)
    if m not in MD: MD.append(m)
    return i
def city(t,kind,mx,my,r,tx,ty,s=.0025,sp=2.5,sub=None,duo_=None,leader=True,w='Bold',at=None,now=None,lo=None,five=None,dx=0): CITY.append(dict(dx=dx,lo=lo,five=five,now=now,t=t,kind=kind,m=(mx,my,r),x=tx,y=ty,s=s,sp=sp,sub=sub,duo=duo_,leader=leader,w=w,at=at))
exec(open(repo('tools/townmarks.py')).read())
def mark(c):
    i={'C':'mark-capital','P':'mark-puppet','S':'mark-seat','T':'mark-town'}.get(c['kind']) or (enclave(c['lo']) if c['kind']=='E' else outpost(c['lo']) if c['kind']=='N' else pie(c['five']) if c['five'] else duo(*c['duo'])); x,y,r=c['m']; return '<use xlink:href="#%s" transform="translate(%s) scale(%s)"/>'%(i,fp((x,y)),n2(r,3))
CG=[]; LD=['M%sL%s'%(fp(a),fp(b)) for a,b in LABEL_LEADERS]; SEEN={}
for c in CITY:
    n=len(c['t']); x,y,r=c['m']; pos=[((i-(n-1)/2)*c['sp'],0,0) for i in range(n)]; hw=(n-1)/2*c['sp']+c['s']*1000*.5; hh=c['s']*1000*.5
    if c['leader']:
        # from the marker's rim to the nearest side of the lettering
        bx0,bx1,by0,by1=c['x']-hw-.25,c['x']+hw+.25,c['y']-hh*.92,c['y']+hh*.92+(c['s']*1000*.95 if c['sub'] else 0)
        px=min(max(x,bx0),bx1); py=min(max(y,by0),by1)
        if px in(bx0,bx1): py=min(max(y,c['y']-hh*.35),c['y']+hh*.35)
        a,b=c['at'] or (x,y); d=math.dist((px,py),(a,b)); gap=(r if not c['at'] else .1)
        if d>gap+.55:
            q=(a+(px-a)*gap/d,b+(py-b)*gap/d); LD.append('M%sL%s'%(fp(q),fp((px,py))))
    g=mark(c)+text(c['t'],pos,c['s'],c['w'],'#2b1719','#fdf3d8',hw=215,ho=.8,op=1,x=c['x'],y=c['y'],now=c['now'])
    if c['sub']:
        m=len(c['sub']); ss=c['s']*.76; g+=text(c['sub'],[((i-(m-1)/2)*c['sp']*.8,0,0) for i in range(m)],ss,'SemiBold','#3a2224','#fdf3d8',hw=215,ho=.75,op=1,x=c['x']+c['dx'],y=c['y']+LEAD*(c['s']*1000+ss*1000)/2)
    SEEN[c['t']]=SEEN.get(c['t'],0)+1; CG.append('<g id="city-%s" inkscape:label="%s">%s</g>'%(c['t']+('-%d'%SEEN[c['t']] if SEEN[c['t']]>1 else ''),c['t']+('（%s）'%c['sub'] if c['sub'] else ''),g))
CITIES='<g id="cities" inkscape:groupmode="layer" inkscape:label="首都，附属国、邦、属地及租借地首府，一级行政中心">\n<title>首都，附属国、邦、属地及租借地首府，一级行政中心</title>\n<path id="city-leaders" d="%s" fill="none" stroke="#fdf0cf" stroke-width=".34" stroke-opacity=".8"/><path d="%s" fill="none" stroke="#4d3429" stroke-width=".115" stroke-opacity=".9"/>\n%s</g>\n'%(''.join(LD),''.join(LD),'\n'.join(CG))
