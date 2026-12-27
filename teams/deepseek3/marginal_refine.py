from pathlib import Path
import time, json
import numpy as np
from phoebe_contact_lib import detached_curve
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'marginal_refine'; OUT.mkdir(exist_ok=True); P=0.25804628
for q in [0.35,0.50,0.65,1.05,1.30]:
    name=f'marginal_q{q:.3f}_i76p0_f0p985_t4500_4500'.replace('.','p')
    csv=OUT/(name+'.csv'); js=OUT/(name+'.json')
    if csv.exists() and js.exists(): continue
    t0=time.time()
    try:
        flux,meta=detached_curve(period=P,q=q,incl=76,fill1=.985,fill2=.985,teff1=4500,teff2=4500,mtotal=1.4,nphase=192,ntriangles=1500)
        np.savetxt(csv,np.column_stack([np.arange(len(flux))/len(flux),flux]),delimiter=',',header='phase,flux_norm_mean',comments='')
        meta.update(name=name,family='marginal',ptp=float(np.ptp(flux)),min=float(flux.min()),max=float(flux.max()),seconds=time.time()-t0); js.write_text(json.dumps(meta,indent=2))
        print(name,'OK ptp',round(meta['ptp'],4),'sec',round(meta['seconds'],1),flush=True)
    except Exception as exc: print(name,'FAILED',type(exc).__name__,exc,flush=True)
