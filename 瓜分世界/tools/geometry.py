"""all borders from scratch (run.py geometry). The stages hand work/geometry.json from one to the next; it takes the place of data/geometry.json only when every one of them has passed"""
import os,subprocess,sys
from paths import ROOT,repo
STAGES=['east2','geom4','china','geom5','islands','midasia','arabia','yangtze','malaya','ladakh','ireland','fareast','south','jpisles']
if __name__=='__main__':
    new=repo('work/geometry.json'); env=dict(os.environ,GEOMETRY_JSON=new)
    if os.path.exists(new): os.remove(new)
    for s in STAGES:
        print('---',s,flush=True)
        if subprocess.run([sys.executable,os.path.join(ROOT,'tools',s+'.py')],env=env).returncode: sys.exit('停在 %s：data/geometry.json 没有改动，做到一半的数据在 work/geometry.json'%s)
    os.replace(new,repo('data/geometry.json')); print('data/geometry.json replaced')
