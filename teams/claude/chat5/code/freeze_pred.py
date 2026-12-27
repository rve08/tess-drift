# TESS-only predictions for the Gaia years, made and hashed before any flagged star's Gaia file is opened
import sys,json,time,hashlib;sys.path.insert(0,'code')
from glight import *
YM=[(YE[i]+YE[i+1])/2 for i in range(6)];O={};t0=time.time()
for r in FL.itertuples():
    if r.tic==32000625:continue
    use='ps' if (r._3 if hasattr(r,'_3') else getattr(r,'class_',None))=='T' else 'p'
    use='ps' if dict(zip(FL.tic,FL['class']))[r.tic]=='T' else 'p'
    T=tess(r.tic,use)
    if len(T[0])<7:O[str(r.tic)]=dict(note='fewer than 7 TESS times');continue
    o=dict(use=use,n_tess=len(T[0]))
    for m in 'SDW':
        s=smc(T,None,m,np_=6000,sw=6,seed=1);C=curves(s,np.array(YM));q=np.percentile(C,[16,50,84],0).round(1).tolist();o[{'S':'straight','D':'drift','W':'wave'}[m]]=dict(lnZ=round(float(s['Z'][0]),2),p16=q[0],p50=q[1],p84=q[2],scatter_s=round(float(np.exp(np.median(s['X'][:,3]))),1),**({'P_out_d':[round(float(x),1) for x in np.percentile(np.exp(s['X'][:,0]),[16,50,84])]} if m=='W' else {}))
    O[str(r.tic)]=o
J=dict(note='Delays in seconds relative to the clock T0+N*P in shared/templates.csv, at the middle of Gaia years 1-6',year_mid_btjd=YM,stars=O);s=json.dumps(J,indent=0);open('out/gaia_light_predictions.json','w').write(s);print(len(O),'stars',round(time.time()-t0),'s sha256',hashlib.sha256(s.encode()).hexdigest())
