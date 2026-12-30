"""lettering of the seas: positions moved clear of the towns; the small italic English names of the old sheet are left out"""
import re
MV={'日本海':(1214.1,182),'几内亚湾':(693,350.3),'白令海':(31,28)}
def plain_sea(S):
    """drop the English names of islands and capes (Kerguelen Is., Cape Horn ...); the oceans keep the capitals under their Chinese names"""
    a=S.index('<g id="hydronyms"'); b=S.index('<g id="territory-labels"')
    H,k=re.subn(r'<g transform="[^"]*"[^>]*aria-label="[^"]*[a-z][^"]*"[^>]*>(?:(?!<g transform).)*?</g>(?:<use [^>]*/>)*</g>\s*',lambda m:'' if re.search('aria-label="[^"]*[\u4e00-\u9fff]',m.group(0)) is None else m.group(0),S[a:b],flags=re.S)
    print('English island names left out',k); return S[:a]+H+S[b:]
