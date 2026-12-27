import sys,json;sys.path.insert(0,'code')
from common import *
R=json.load(open('out/flagged_run.json'));g=R[0]['_grid'];g=np.array(g);print(len(R))
jd=[r for r in R if r.get('cls') not in ('no early eclipses','no data','Gaia unreliable')];print('judged',len(jd),'S alive',sum('S' in (r['alive'] or '') for r in jd),'S out',sum('S' not in (r['alive'] or '') for r in jd))
print('R alive',sum('R' in r['alive'] for r in jd),'D alive',sum('D' in r['alive'] for r in jd),'W alive',sum('W' in r['alive'] for r in jd))
# yearly delays that count, against the curves fitted to TESS only: straight (S) and wave (W)
rows=[]
for r in jd:
    c=r.get('_curves')
    if not c:continue
    for k in range(1,7):
        if r.get(f'good{k}')!=1 or not r.get(f'n{k}'):continue
        t,d,e=r[f't{k}'],r[f'delay{k}_s'],r[f'err{k}_s'];o={'tic':r['tic'],'k':k,'t':t,'d':d,'e':e,'cls':r['cls'],'strong':r['strong']}
        for m in 'SDW':
            q=np.array([np.interp(t,g,x) for x in c[m]]);o[m]=q[2];o[m+'s']=(q[3]-q[1])/2;o[m+'z']=(d-q[2])/np.hypot(e,o[m+'s'])
        rows.append(o)
q=pd.DataFrame(rows);q.to_csv('out/year_vs_curves.csv',index=False);print(len(q),'yearly delays that count, in',q.tic.nunique(),'stars')
for lab,s in (('before TESS (years 1-4)',q[q.k<=4]),('during TESS (years 5-6)',q[q.k>4])):
    print(lab,len(s),'median err %.0f'%s.e.median(),' | within 3 sigma: straight %d, wave %d'%((abs(s.Sz)<3).sum(),(abs(s.Wz)<3).sum()),'| median |z| S %.2f W %.2f'%(abs(s.Sz).median(),abs(s.Wz).median()),'| median |d| %.0f s'%abs(s.d-s.S).median())
