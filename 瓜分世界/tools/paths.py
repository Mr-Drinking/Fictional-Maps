"""every path is written relative to the folder of the map; work/ holds what can be made again"""
import os,pickle
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def repo(p):
    q=os.path.join(ROOT,*p.split('/')); os.makedirs(os.path.dirname(q),exist_ok=True); return q
def cached(name,sources,make):
    """result of make(), kept in work/ until one of the source files is newer"""
    f=repo('work/'+name)
    if os.path.exists(f) and all(os.path.getmtime(f)>=os.path.getmtime(repo(s)) for s in sources):
        with open(f,'rb') as h: return pickle.load(h)
    r=make()
    with open(f,'wb') as h: pickle.dump(r,h)
    return r
