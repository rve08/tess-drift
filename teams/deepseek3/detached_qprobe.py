from pathlib import Path
import time, json, itertools
import numpy as np
from phoebe_contact_lib import detached_curve
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'detached_qprobe'; OUT.mkdir(exist_ok=True); P=0.25804628
cases=[('marginal',[76.0,0.97]),('marginal',[72.0,0.985]),('nontouch',[72.0,0.93])]
for (family,(i,fill)),q in itertools.product(cases,[0.35,0.50,0.65,0.84,1.05,1.30]):
    name=f'{family}_q{q:.3f}_i{i:.1f}_f{fill:.3f}_t4500_4500'.replace('.','p')
    csv=OUT/(name+'.csv'); js=OUT/(name+'.json')
    if csv.exists() and js.exists(): continue
    t0=time.time()
    try:
        flux,meta=detached_curve(period=P,q=q,incl=i,fill1=fill,fill2=fill,teff1=4500,teff2=4500,mtotal=1.4,nphase=192,ntriangles=1500)
        np.savetxt(csv,np.column_stack([np.arange(len(flux))/len(flux),flux]),delimiter=',',header='phase,flux_norm_mean',comments='')
        meta.update(name=name,family=family,ptp=float(np.ptp(flux)),min=float(flux.min()),max=float(flux.max()),seconds=time.time()-t0); js.write_text(json.dumps(meta,indent=2))
        print(name,'OK ptp',round(meta['ptp'],4),'min',round(meta['min'],4),'sec',round(meta['seconds'],1),flush=True)
    except Exception as exc: print(name,'FAILED',type(exc).__name__,exc,flush=True)
