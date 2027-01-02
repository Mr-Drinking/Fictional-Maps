"""does the map keep the rules of polities.py: one star to every dependency and none to spare, no names inside a homeland, "X-owned" only where there is a reason. Prints dependency -> seat, distance of the star from the name"""
import io,contextlib,math
with contextlib.redirect_stdout(io.StringIO()):
    import build2 as B
from shapely.geometry import Point
# The joint ground follows the railway of the Boxer Protocol from Peking and has the whole shore from Taku to Shanhaikwan; its three towns stand on it, the two cities in the five colours.
import jingjin
print('京津共管区，海岸长',jingjin.check(B.F))
for city,five in (('北京',B.JINGJIN_POWERS),('天津',B.JINGJIN_POWERS),('山海关',None)):
    marker=next(c for c in B.RES if c['sid']==city)
    assert tuple(marker['m'][:2])==jingjin.at(city) and marker.get('five')==five, city
R=B.RES
L={l['sid']:l for l in B.LAB}
l=L['五国共管']; a=math.radians(l['th']); zone=B.F['jingjin_zone']
words=[Point(l['x']+u*math.cos(a)-v*math.sin(a),l['y']+u*math.sin(a)+v*math.cos(a)) for u,v,r in B.path_pos(len(l['t']),l['sp'],l['k'],l['mode'],l['th'])]
assert all(B.OWN(p.x,p.y) is None and not zone.contains(p) for p in words) and zone.distance(words[0])<2,'“五国共管”应题在共管区旁的海面上'
# Every state seat has a star like the other dependencies; Vienna is the federal capital.
groups=B.austria.province_groups(B.PV)
assert sum(map(len,groups.values()))==B.CNT['AH']
from polities import SEAT
assert set(B.AH_AREAS)=={s for s,l in L.items() if l['o']=='AH' and s not in SEAT}          # the six states, and apart from them Austrian East Asia
for state,(title,seat) in B.austria.STATES.items():
    g=B.AH_AREAS[state]
    c=next(c for c in R if c['sid']==seat)
    assert L[state]['o']=='AH' and g.contains(Point(c['m'][:2])), state
    assert c['k']==('C' if seat=='维也纳' else 'P'), seat
    assert all(g.covers(B.PV[k].representative_point()) for k in groups[state]), state
    print(title,'→',c['t'],len(groups[state]))
# The outposts of Portuguese and French India lie on their own soil and wear its colour.
from towns import INDIA,HANDSET
for t,lo,la,o in INDIA:
    c=next(c for c in R if c['sid']==t); assert c['k']=='N' and c['lo']==o==B.OWN(*c['m'][:2]), t
import islands
print('islands checked',islands.check(B.G))
import midasia
print('Persia, Khiva, Bukhara, Kalat checked',midasia.check(B.F))
import arabia
print('Arabia checked',arabia.check(B.F))
import yangtze
print('Yangtze checked',yangtze.check(B.F))
import malaya
print('Malaya and Sarawak checked',malaya.check(B.F))
import ladakh
print('India and Tibet checked',ladakh.check(B.F))
import ireland
print('Ireland checked',ireland.check(B.F))
import fareast
print('Far east checked, Chukotka reaches',fareast.check(B.G))
import south
print('South checked, South America ends at',south.check(B.G))
import jpisles
print("Japan's small islands checked",jpisles.check(B.G))
for t,k,*_ in HANDSET: assert any(c['sid']==t and c['k']==k for c in R),t
assert (B.POW['Goa_1'],B.POW['French_India_1'])==('PT','FR')
# every town wears the marker and the lettering of its rank; the small stars are those of SMALL_AT and no others
from towns import rank,SMALL_AT
odd=[(c['t'],c['k'],c['m'][2],c['s'],c['w']) for c in R if (c['m'][2],c['s'],c['w'])!=rank(c['sid'],c['k'])]; assert not odd,('符号或字号与等级不符',odd)
assert SMALL_AT<={c['sid'] for c in R if c['k']=='P'},'小号只用于星标'
# --- the rules of polities.py
from polities import COUNTRY,SEAT,APART,JOINT,STATE,TITLE,PREFIX,OWNED,INDOCHINA
ground=lambda l:[p[:2] for p in l['pts']] if l['pts'] else [(l['x'],l['y'])]
gone=[t for t in [*COUNTRY,*SEAT,*APART,*JOINT] if t not in L]; assert not gone,('没有标出',gone)
known={*COUNTRY,*SEAT,*APART,*JOINT,*B.austria.STATES,*(t for t,*_ in B.ISLES),'自治政府'}
loose=[t for t in L if t not in known]; assert not loose,('不是政权，也不是岛或飞地，不该上图',loose)
used=[]
for t,seat in SEAT.items():
    c=[c for c in R if c['sid']==seat and (c['own'] if c['k']=='P' else c['lo'] if c['k']=='E' else None)==L[t]['o']]; assert len(c)==1,(t,seat,'应有一颗星',len(c)); used.append(id(c[0]))
    print(t,'→',c[0]['t'],round(min(math.dist(c[0]['m'][:2],p) for p in ground(L[t])),1),end='; ')
assert len(set(used))==len(used),'两个政权共用一个首府'
spare=[c['sid'] for c in R if c['k']=='P' and id(c) not in used and c['sid'] not in [s for _,s in B.austria.STATES.values()]]; assert not spare,('有星而无政权',spare)
dots={c['sid'] for c in R if c['k']=='S' and c['own']=='FR' and c['m'][0]>1050}; seats=set(INDOCHINA.values())-{SEAT['法属印度支那联邦']}; assert dots==seats,('印度支那的一级圆点应恰为联邦各主体的首府',dots^seats)
assert set(STATE)<=set(SEAT) and all(t.endswith(tuple(TITLE)) for t in STATE),('有君主或政府的附属国要写国号',[t for t in STATE if t not in SEAT or not t.endswith(tuple(TITLE))])
owned={t for t in L if t[1:2]=='属' and t[0] in OWNED}; assert len(PREFIX)==len(set(PREFIX)) and owned==set(PREFIX),('“某属”与名单对不上',owned^set(PREFIX))
print(); print('stars',sum(c['k'] in('P','E') for c in R),'dots',sum(c['k']=='S' for c in R),'towns',sum(c['k']=='T' for c in R),'capitals',sum(c['k']=='C' for c in R),'joint',sum(c['k']=='D' for c in R),'outposts',sum(c['k']=='N' for c in R))
print('leaders',[c['t'] for c in R if c['leader']])
