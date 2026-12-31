"""lettering of the seas: positions moved clear of the towns; the small italic English names of the old sheet are left out.
  Water is lettered as on Chinese maps: left-slanting Song (左斜宋体) in deep blue, every character standing on its own along the line of the name;
  the English under the oceans is small, pale and upright (a Latin italic would lean against the Chinese), so that the Chinese comes first"""
import re,html
MV={'日本海':(1214.1,182),'几内亚湾':(693,350.3),'白令海':(1399,90)}
SLANT=14                                    # degrees the top of a character leans to the left
WATER='#1f5474'
HALO=('#e3ece6',.55,.8)                     # colour, opacity, width in map units
OCEAN=('SemiBold',.88,1)                    # weight, opacity, size against the base map
SEA=('Medium',.92,1.08)
LATIN=('#3b6478',.72,.72,-1.2)              # ink, opacity, size, raised by
GROUP=re.compile(r'^<g transform="translate\(([-\d.]+) ([-\d.]+)\)(?: rotate\(([-\d.]+)\))?"[^>\n]*aria-label="([^"]*)"[^>\n]*>(.*)</g>$',re.M)
USE=re.compile(r'<use xlink:href="#([^"]+)" transform="translate\(([-\d.]+) ([-\d.]+)\)(?: rotate\([-\d.]+\))? scale\(([\d.]+)\)"/>')
def letter_sea(H,glyph,name,note):
    """set every name of the layer anew; glyph(ch,weight), name() and note() are those of the other lettering"""
    def one(m):
        x,y,th,t,body=m[1],m[2],float(m[3] or 0),html.unescape(m[4]),m[5]
        U=USE.findall(body.split('</g>')[-1])                   # the inked letters, after the halo
        if re.search('[\u4e00-\u9fff]',t):
            n=name(t); assert len(n)==len(t)==len(U),(t,n,len(U))
            w,op,k=OCEAN if t.endswith('洋') else SEA; ink=WATER
            up=' rotate(%g)'%-th if th else ''                  # the line turns, the characters do not
            us=''.join('<use xlink:href="#%s" transform="translate(%s %s)%s scale(%.6g) skewX(%g)"/>'%(glyph(c,w),u,v,up,float(s)*k,SLANT) for c,(_,u,v,s) in zip(n,U))
            title=n+('（%s）'%note(t) if note(t) else '')
        else:
            n=title=t; ink,op,k,rise=LATIN
            us=''.join('<use xlink:href="#%s" transform="translate(%.2f %.2f) scale(%.6g)"/>'%(i,float(u)*k,float(v)+rise,float(s)*k) for i,u,v,s in U)
        return '<g transform="translate(%s %s)%s" fill="%s" opacity="%g" aria-label="%s"><title>%s</title><g fill="none" stroke="%s" opacity="%g" stroke-width="%.1f" stroke-linejoin="round">%s</g>%s</g>'%(
            x,y,' rotate(%g)'%th if th else '',ink,op,html.escape(n),html.escape(title),HALO[0],HALO[1],HALO[2]/(float(U[0][3])*k),us,us)
    H,k=GROUP.subn(one,H); assert k==H.count('aria-label='),k
    print('sea names lettered',k); return H
def plain_sea(S):
    """drop the English names of islands and capes (Kerguelen Is., Cape Horn ...); the oceans keep the capitals under their Chinese names"""
    a=S.index('<g id="hydronyms"'); b=S.index('<g id="territory-labels"')
    H,k=re.subn(r'<g transform="[^"]*"[^>]*aria-label="[^"]*[a-z][^"]*"[^>]*>(?:(?!<g transform).)*?</g>(?:<use [^>]*/>)*</g>\s*',lambda m:'' if re.search('aria-label="[^"]*[\u4e00-\u9fff]',m.group(0)) is None else m.group(0),S[a:b],flags=re.S)
    print('English island names left out',k); return S[:a]+H+S[b:]
