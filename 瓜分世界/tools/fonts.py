"""Shanggu Serif (traditional/old character forms, CFF/OTF outlines). Looked for in $SHANGGU_SERIF, work/fonts/ (run.py fetch fonts) and the usual system folders"""
import os,glob
from fontTools.ttLib import TTFont,TTCollection
from paths import ROOT
H=os.path.expanduser('~')
DIRS=[os.environ.get('SHANGGU_SERIF',''),os.path.join(ROOT,'work','fonts'),'/usr/share/fonts','/usr/local/share/fonts',H+'/.local/share/fonts',H+'/.fonts',H+'/Library/Fonts','/Library/Fonts',
      os.environ.get('LOCALAPPDATA','?')+'/Microsoft/Windows/Fonts',os.environ.get('WINDIR','?')+'/Fonts']
def files(w):
    for d in DIRS:
        if d and os.path.isdir(d):
            for n in('ShangguSerif-%s.otf'%w,'ShangguSerif.otc','ShangguSerif-%s.otc'%w): yield from sorted(glob.glob(os.path.join(glob.escape(d),'**',n),recursive=True))
def path(w):
    for f in files(w): return f
    raise SystemExit('Shanggu Serif %s not found. Install it or run: python3 run.py fetch fonts'%w)
def face(w):
    want=(('Shanggu Serif %s'%w,'Shanggu Serif') if w=='Regular' else ('Shanggu Serif %s'%w,))
    for f in files(w):
        for t in(TTCollection(f).fonts if f.endswith(('.ttc','.otc')) else [TTFont(f)]):
            n=t['name'].getDebugName(4)
            if n in want: return t
    path(w); raise SystemExit('no Shanggu Serif face of weight '+w)
