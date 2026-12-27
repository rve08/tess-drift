from pathlib import Path
import time, json, itertools
import numpy as np
from phoebe_contact_lib import detached_curve
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'detached_scan1'; OUT.mkdir(exist_ok=True); P=0.25804628
for family, fills in [('marginal',[0.97,0.985,0.995]),('nontouch',[0.80,0.88,0.93,0.95])]:
    for i,fill in itertools.product([68.0,72.0,76.0,80.0,84.0],fills):
        name=f'{family}_q0p840_i{i:.1f}_f{fill:.3f}_t4500_4500'.replace('.','p')
        csv=OUT/(name+'.csv'); js=OUT/(name+'.json')
        if csv.exists() and js.exists(): continue
        t0=time.time()
        try:
            flux,meta=detached_curve(period=P,q=.84,incl=i,fill1=fill,fill2=fill,teff1=4500,teff2=4500,mtotal=1.4,nphase=192,ntriangles=1500)
            np.savetxt(csv,np.column_stack([np.arange(len(flux))/len(flux),flux]),delimiter=',',header='phase,flux_norm_mean',comments='')
            meta.update(name=name,family=family,ptp=float(np.ptp(flux)),min=float(flux.min()),max=float(flux.max()),seconds=time.time()-t0); js.write_text(json.dumps(meta,indent=2))
            print(name,'OK ptp',round(meta['ptp'],4),'min',round(meta['min'],4),'sec',round(meta['seconds'],1),flush=True)
        except Exception as exc: print(name,'FAILED',type(exc).__name__,exc,flush=True)
