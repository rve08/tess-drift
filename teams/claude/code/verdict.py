import json,csv,numpy as np
import sys;sys.path.insert(0,'claude')
PR=json.load(open('data/predictions.json'))
from predict import MID
for tic in('32000625','396486931'):
    N=json.load(open(f'ffi/{tic}_oc.json'));old={(r['type'],int(r['sector'])):(float(r['time_btjd']),float(r['oc_seconds']),float(r['err_seconds'])) for r in csv.DictReader(open('claude/times_extended.csv')) if r['tic']==tic};ct={}
    out=[]
    for ty in 'ps':
        A=[(v[1],v[2]-old[(ty,int(k[1:]))][1],np.hypot(v[3],old[(ty,int(k[1:]))][2])) for k,L in N.items() if k[0]==ty for v in L if (ty,int(k[1:])) in old]
        t,d,e=np.array(A).T;c,C=np.polyfit(t-2700,d,1,w=1/np.hypot(e,3),cov='unscaled');rms=np.sqrt(np.mean((d-np.polyval(c,t-2700))**2));print(tic,ty,'offset line from',len(t),'overlaps, leftover scatter %.0f s'%rms)
        for k,L in N.items():
            if k[0]!=ty or (ty,int(k[1:])) in old:continue
            v=np.array([(q[1],q[2]) for q in L]);er=np.mean([q[3] for q in L]);tt=v[:,0].mean();oc=v[:,1].mean()-np.polyval(c,tt-2700);ce=np.sqrt(np.array([tt-2700,1])@C@np.array([tt-2700,1]));out.append((ty,int(k[1:]),tt,oc,np.sqrt(er**2+rms**2+ce**2)))
    json.dump(out,open(f'ffi/{tic}_new.json','w'))
    for name,p in PR.items():
        if not name.startswith(tic):continue
        s=0;L=[]
        for ty,q,tt,oc,er in out:
            if ty=='p' and str(q) in p:
                m,sd=p[str(q)];z=(oc-m)/np.hypot(er,sd);s+=z*z;L.append(f's{q}: predicted {m}+-{sd}, measured {oc:.0f}+-{er:.0f}')
        print(' ',name,'chi2=%.1f for %d'%(s,len(L)));[print('     ',x) for x in L]
