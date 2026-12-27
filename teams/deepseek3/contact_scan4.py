from pathlib import Path
import time, json, itertools
import numpy as np
from phoebe_contact_lib import contact_curve
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'contact_scan4'; OUT.mkdir(exist_ok=True); P=0.25804628
for i,fill,t2 in itertools.product([72.0,75.0,78.0,81.0],[0.05,0.08,0.12,0.18],[4400.0,4500.0,4600.0]):
    name=f'contact_q0p840_i{i:.1f}_f{fill:.2f}_t4500_{int(t2)}'.replace('.','p')
    csv=OUT/(name+'.csv'); js=OUT/(name+'.json')
    if csv.exists() and js.exists(): continue
    t0=time.time()
    try:
        flux,meta=contact_curve(period=P,q=.84,incl=i,fillout=fill,teff1=4500,teff2=t2,mtotal=1.4,nphase=192,ntriangles=4000 if fill<=.05 else 3000)
        np.savetxt(csv,np.column_stack([np.arange(len(flux))/len(flux),flux]),delimiter=',',header='phase,flux_norm_mean',comments='')
        meta.update(name=name,ptp=float(np.ptp(flux)),min=float(flux.min()),max=float(flux.max()),seconds=time.time()-t0); js.write_text(json.dumps(meta,indent=2))
        print(name,'OK ptp',round(meta['ptp'],4),'min',round(meta['min'],4),'sec',round(meta['seconds'],1),flush=True)
    except Exception as exc: print(name,'FAILED',type(exc).__name__,exc,flush=True)
