from gtest import *
import collections;import csv as _csv
out=pickle.load(open('gtest.pkl','rb'));A=set(plan['A']);O=set(plan['O'])
acc={r['tic']:r for r in json.load(open(GD+'acc.json')) };mul={r['tic']:r for r in json.load(open(GD+'multi.json')) if 'Accel' in r['solution_type'] or 'Jerk' in r['solution_type'] or 'Trend' in r['solution_type']}
theirs={int(r['source_id']) for r in _csv.DictReader(open(TT+'dr4_nss_acceleration_astro.csv'))};res=json.load(open(GD+'resolved.json'))['one']
good={t:r for t,r in out.items() if 'fail' not in r};print('timed',len(out),'usable',len(good),'| pulled usable',sum(t in A for t in good),'orbit usable',sum(t in O for t in good));print('failures',collections.Counter(r['fail'][:40] for r in out.values() if 'fail' in r))
def ratio(r):return max(r['depth'])/max(min(r['depth']),1e-4)
def sigG(t):return float((acc.get(t) or mul.get(t) or {}).get('significance') or 0)
rows=[]
for t,r in good.items():
    if t not in A:continue
    a=dict(t=t,r=r,ok=r['pbend']<.002 and r['drop'] and r['agree'] is not False and r['sapok'],new=int(res[t]['source_id']) not in theirs,ratio=ratio(r),sig=sigG(t));rows.append(a)
use=[a for a in rows if a['sig']>10];print('pulled, significance>10:',len(use),'pass bend test:',sum(a['ok'] for a in use),'| new to the match among passes',sum(a['ok'] and a['new'] for a in use))
c=list(_csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/chat3/small_wobbles.csv')));cc=[r for r in c if r['tic'] not in A and r['tic'] not in O];print('control, Gaia lists neither pull nor orbit: %d of %d pass the bend rule, %d with p<.002'%(sum(r['passes_bend_rule']=='yes' for r in cc),len(cc),sum(float(r['p_bend'])<.002 for r in cc)))
print('pulled with p<.002 regardless of other checks:',sum(a['r']['pbend']<.002 for a in use))
print('\nPULLED STARS THAT PASS');
for a in sorted(use,key=lambda a:-abs(a['r']['bend']/a['r']['ebend'])):
    r=a['r']
    if a['ok']:print(a['t'],'P %.3f n%d seas %d err %.1f bend %.1f+-%.1f p %.4f swing %.0f sap %.1f+-%.1f agree %s ratio %.1f Gaia sig %.0f %s %s'%(r['P'],r['n'],r['seasons'],r['err'],r['bend'],r['ebend'],r['pbend'],r['swing'],*r['sap'],r['agree'],a['ratio'],a['sig'],'NEW' if a['new'] else 'had','flagged' if a['t'] in flag else ''))
print('\nORBIT STARS')
k=0
for t,r in good.items():
    for g in r['orb']:
        j=np.array([[np.cos(np.radians(g['w'])),-np.sin(np.radians(g['w']))]])/max(g['A'],1e-9);sw=float(np.degrees(np.sqrt((j@g['V'][2:,2:]@j.T)[0,0])));d=None
        if g['wg'] is not None:d=min(abs((g['w']-g['wg']+180)%360-180),abs((g['w']-g['wg'])%360-180));g['d']=d;g['sw']=sw
        g['ok']=g['share']<=.02 and g['gain']>15 and (d is None or d<3*np.hypot(sw,g['ewg'] or 5));k+=g['ok']
print('orbit rows',sum(len(r['orb']) for r in good.values()),'pass',k)
for t,r in sorted(good.items(),key=lambda q:-max([g['gain'] for g in q[1]['orb']]+[0])):
    for g in r['orb']:
        if g['ok']:print(t,g['type'],'P %.0f+-%.0f e %.2f gain %.0f share %.3f A %.0f s w diff %.0f+-%.0f sig %.0f n%d %s'%(g['Pg'],g['ePg'],g['eg'],g['gain'],g['share'],g['A'],g.get('d',-1) or 0,g.get('sw',0),g['sig'],r['n'],'flagged' if t in flag else ''))
pickle.dump(dict(rows=rows,good=good),open('gsum.pkl','wb'))
