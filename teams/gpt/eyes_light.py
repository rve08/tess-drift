import numpy as np,csv
from pathlib import Path
C=Path('../claude/chat2/data')
def read(p):return list(csv.DictReader(open(p)))
for r in read(C/'slide_search.csv'):
    if not r['verdict'].startswith('REAL'):continue
    p=Path('cache/slide')/(r['gaia_dr4']+'_EPOCH_PHOTOMETRY.csv')
    if not p.exists():print('no file',r['tic']);continue
    data=read(p)
    t,y,s=np.array([[float(i[h]) for h in ('g_obs_time','g_flux','g_flux_error')] for i in data if i['g_flux'] and i['g_flux_error'] and i['g_obs_time']]).T
    frac=float(r['third_light'])
    z=np.argsort(y)
    print(r['tic'],len(y),frac,np.round([y[z[0]]/np.mean(y),y[z[0]]/np.percentile(y,90),y[z[0]]/np.max(y)],5))
    if r['tic']!='353265013':continue
    for level in (np.mean(y),np.percentile(y,90),max(y)):
        print('level',level,'minimum',y[z[0]],'nominal flux',frac*level,'fraction of pair hidden',(1-y[z[:6]]/level)/(1-frac))
    print('faintest',np.c_[t,y,s][z[:6]])
    # Conservative check on unequal eclipses: find visits half a cycle apart in the same week
    P=.25971696361
    pairs=[]
    for j in range(len(t)):
        for u in range(j):
            a=abs(t[j]-t[u])/P
            if a*P<7 and abs(a%1-.5)<.04:
                pairs.append([y[j]+y[u],t[j],t[u],y[j],y[u],a])
    print('opposite same-week pairs',len(pairs),np.array(sorted(pairs)[:6]))
    print('sum limits',[(lev,(1-frac)*lev,2*lev-min(pairs)[0],min(pairs)[0]/lev-1) for lev in [np.mean(y),np.percentile(y,90),max(y)]])
def num(i,k):return float(i[k] or 'nan')
a=read(C/'next_hidden.csv')
counts=np.zeros(6,int)
for i in a:
    (p,amp,rms,m,score,h,g,pc,q,ns,pt,qt,size,blend)=map(lambda k:num(i,k),'t1_chance t1_swing t1_scatter t1b_match t2_score t2_chance clock_gain clock_chance clock_ratio tess_seasons tess_chance tess_ratio size_misfit blend_misfit'.split())
    speed=p<=.005 and amp>=1.5*rms
    shift=score>=25 and h<=.005
    clock=g>=25 and pc<=.05 and .2<=q<=5
    tess=ns>=5 and pt<=.05 and .2<=qt<=5
    real=speed and shift and clock
    counts+=np.array([speed,speed and shift,real,real and size<9,real and size<9 and blend<20,real and tess],int)
    if real or i['verdict'] in ['REAL','LIKELY'] or tess:
        print(i['tic'],i['verdict'],real,'match',m,'G',q,pc,'T',ns,qt,pt,tess,'chi',size,blend)
print('200 rows',len(a),counts)
