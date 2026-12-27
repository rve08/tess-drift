import json,sys
from joint3 import *
I=json.load(open('/home/claude/work/gd/ids13.json'));S={'255921197':('2274766275128228352',900,1200),'202490797':('1616781928241415936',1500,8000)}
for t,(sid,a,b_) in S.items():
    d=pickle.load(open(f'joint3_{t}.pkl','rb'));k=pickle.load(open(f'tri_{t}.pkl','rb'))['k'];out=[]
    for n,g in [('itself',sid)]+[(q,r['source_id']) for q,r in I.items()]+[('102929927','1121970222222273280')]+[(q,v[0]) for q,v in S.items() if q!=t]:
        s=G3(t,g);s.wa=1.;s.ea=np.hypot(s.W[:,4],.05);s.eo*=k[0];s.ep*=k[1];r=s.fit(grid(s,np.geomspace(a,b_,6))[:8],50);r1,c1,r2,c=s.res(r.x,True);A=np.c_[np.sin(s.W[:,1]),np.cos(s.W[:,1]),s.W[:,2],s.W[:,0]*np.sin(s.W[:,1])/1e3,s.W[:,0]*np.cos(s.W[:,1])/1e3];z=np.linalg.lstsq(A,s.W[:,3],rcond=None)[0];l=np.std(s.W[:,3]-A@z);p=s.phys(r.x);out.append((n,round((r1**2).sum(),1),round((r2**2).sum()/len(r2),1),round(float(l),2)))
    print(t,'(star, clock chi2, position chi2 per visit, scatter without orbit mas)');[print('   ',o) for o in out]
