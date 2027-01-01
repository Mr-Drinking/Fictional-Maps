"""country colours as Victoria 3 (1.15.3) shows them on the map for each government of this world. Defaults: common/country_definitions/00_countries.txt (GBR is written there as hsv, hue 0-1; SPA and NET as hsv360, hue in degrees). Government colours, common/dynamic_country_map_colors: FR is the republic (revolutionary_blue; default 20,50,210); AH is the United States of Greater Austria, tag KUK formed from AUS under a monarchy (usga_grey, hsv360 221 12 84; AUS is 211,220,240). JP is a constitutional empire and keeps the default: white is only for an emperor ruling as autocrat, or a military or fascist government"""
import re,math
V3=dict(GB=(230,69,78),US=(66,94,193),RU=(47,91,18),FR=(38,99,156),JP=(194,53,60),SC=(62,122,189),DE=(147,130,110),OT=(170,206,162),AH=(188,197,214),IT=(125,171,84),ES=(212,136,6),PT=(28,82,148),NL=(204,95,41),BE=(235,200,127),CH=(165,45,38))
TAG=dict(GB='GBR',US='USA',RU='RUS',FR='FRA',JP='JAP',SC='SCA',DE='GER',OT='TUR',AH='KUK',IT='ITA',ES='SPA',PT='POR',NL='NET',BE='BEL',CH='SWI')
def lin(v): v/=255; return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def unl(v): v=max(0,min(1,v)); return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
def lab(c):
    r,g,b=map(lin,c); l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3); m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3); s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    return .2104542553*l+.793617785*m-.0040720468*s,1.9779984951*l-2.428592205*m+.4505937099*s,.0259040371*l+.7827717662*m-.808675766*s
def rgb(L,a,b):
    l=(L+.3963377774*a+.2158037573*b)**3; m=(L-.1055613458*a-.0638541728*b)**3; s=(L-.0894841775*a-1.291485548*b)**3
    return unl(4.0767416621*l-3.3077115913*m+.2309699292*s),unl(-1.2684380046*l+2.6097574011*m-.3413193965*s),unl(-.0041960863*l-.7034186147*m+1.707614701*s)
hx=lambda c:'#%02x%02x%02x'%tuple(c)
def shade(c,dl=0,kc=1.0,L=None):
    l,a,b=lab(c); return rgb((L if L is not None else l+dl),a*kc,b*kc)
def mix(c,d,t): return tuple(round(a*(1-t)+b*t) for a,b in zip(c,d))
def lum(c): r,g,b=map(lin,c); return .2126*r+.7152*g+.0722*b
CREAMY=(247,236,208)
def mul(c,f): return tuple(max(0,min(255,round(v*f))) for v in c)
def palette(t=.10):
    P={}
    for o,c in V3.items():
        f=mix(c,CREAMY,t); y=lum(f); dark=y<.205 or o in('CH',)
        P[o]=dict(fill=f,stops=[mul(f,.93),f,mix(f,(255,250,235),.06),f,mul(f,.965)],glow=mul(c,.70 if y>.2 else .62),key=mul(c,.30 if y>.45 else .36),
                  label=(255,247,226) if dark else mul(c,.17 if y>.45 else .2),halo=mul(c,.42) if dark else mix(f,(255,246,224),.62),dark=dark,duo=c)
    return P
def recolor(S,P):
    for o,p in P.items():
        m=re.search(r'<linearGradient id="tint-%s".*?</linearGradient>'%o,S,re.S); g=m.group(0); old=re.findall(r'stop-color="(#[0-9A-Fa-f]+)"',g); it=iter(p['stops'])
        S=S.replace(g,re.sub(r'stop-color="#[0-9A-Fa-f]+"',lambda _:'stop-color="%s"'%hx(next(it)),g))
        m=re.search(r'<g id="country-%s".*?</g></g>'%o,S,re.S); G=m.group(0); gl=re.search(r'fill="none" stroke="(#[0-9a-fA-F]+)"',G).group(1)
        G2=G.replace(gl,hx(p['glow'])).replace('<g id="country-%s"'%o,'<g id="country-%s" data-v3-tag="%s" data-v3-color="%s"'%(o,TAG[o],hx(V3[o]))); S=S.replace(G,G2); p['oldglow']=gl; p['oldfill']=old[1]
    return S
if __name__=='__main__':
    for o,p in palette().items(): print(o,{k:(hx(v) if isinstance(v,tuple) else v) for k,v in p.items() if k!='stops'},round(lum(p['fill']),3))
