from pathlib import Path
import time, json
import numpy as np
from phoebe_contact_lib import contact_curve
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'contact_t2probe'; OUT.mkdir(exist_ok=True)
P=0.25804628
for t2 in [4300.0,4400.0,4500.0,4600.0,4700.0,4800.0]:
    name=f'contact_q0p840_i72p0_f0p05_t4500_{int(t2)}'
    if (OUT/(name+'.csv')).exists(): continue
    t0=time.time()
    try:
        flux,meta=contact_curve(period=P,q=.84,incl=72,fillout=.05,teff1=4500,teff2=t2,mtotal=1.4,nphase=192,ntriangles=4000)
        np.savetxt(OUT/(name+'.csv'),np.column_stack([np.arange(len(flux))/len(flux),flux]),delimiter=',',header='phase,flux_norm_mean',comments='')
        meta.update(name=name,ptp=float(np.ptp(flux)),min=float(flux.min()),max=float(flux.max()),seconds=time.time()-t0); (OUT/(name+'.json')).write_text(json.dumps(meta,indent=2))
        print(name,'OK ptp',round(meta['ptp'],4),'min',round(meta['min'],4),'sec',round(meta['seconds'],1),flush=True)
    except Exception as exc: print(name,'FAILED',type(exc).__name__,exc,flush=True)
