"""Noto Serif CJK (the KR faces keep the old character forms). Looked for in $NOTO_SERIF_CJK, work/fonts/ (run.py fetch fonts) and the usual system folders"""
import os,glob
from fontTools.ttLib import TTFont,TTCollection
from paths import ROOT
H=os.path.expanduser('~')
DIRS=[os.environ.get('NOTO_SERIF_CJK',''),os.path.join(ROOT,'work','fonts'),'/usr/share/fonts','/usr/local/share/fonts',H+'/.local/share/fonts',H+'/.fonts',H+'/Library/Fonts','/Library/Fonts',
      os.environ.get('LOCALAPPDATA','?')+'/Microsoft/Windows/Fonts',os.environ.get('WINDIR','?')+'/Fonts']
def files(w):
    for d in DIRS:
        if d and os.path.isdir(d):
            for n in('NotoSerifCJK-%s.ttc'%w,'NotoSerifCJK.ttc','NotoSerifCJKkr-%s.otf'%w): yield from sorted(glob.glob(os.path.join(glob.escape(d),'**',n),recursive=True))
def path(w):
    for f in files(w): return f
    raise SystemExit('Noto Serif CJK %s not found. Install it or run: python3 run.py fetch fonts'%w)
def face(w):
    for f in files(w):
        for t in(TTCollection(f).fonts if f.endswith('.ttc') else [TTFont(f)]):
            n=t['name'].getDebugName(4)
            if ' KR' in n and n.replace('Noto Serif CJK KR','').strip() in((w,'') if w=='Regular' else (w,)): return t
    path(w); raise SystemExit('no Korean face of weight '+w)
