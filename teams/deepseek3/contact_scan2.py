from pathlib import Path
import time, json, itertools
import numpy as np
from phoebe_contact_lib import contact_curve

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "contact_scan2"; OUT.mkdir(exist_ok=True)
P = 0.25804628
NPH = 192
for i,fill in itertools.product([66.0,69.0,72.0,75.0,78.0,81.0],[0.05,0.08,0.12,0.18,0.28,0.40]):
    name=f"contact_q0p840_i{i:.1f}_f{fill:.2f}_t4500_4300".replace('.','p')
    csv=OUT/(name+".csv"); js=OUT/(name+".json")
    if csv.exists() and js.exists(): continue
    t0=time.time()
    kw=dict(period=P,q=0.84,incl=i,fillout=fill,teff1=4500.0,teff2=4300.0,mtotal=1.4,nphase=NPH,ntriangles=4000 if fill<=.08 else 3000)
    try:
        flux,meta=contact_curve(**kw)
        phases=np.arange(len(flux))/len(flux)
        np.savetxt(csv,np.column_stack([phases,flux]),delimiter=",",header="phase,flux_norm_mean",comments="")
        meta.update(name=name,ptp=float(np.ptp(flux)),min=float(flux.min()),max=float(flux.max()),seconds=time.time()-t0)
        js.write_text(json.dumps(meta,indent=2))
        print(name,"OK ptp",round(meta['ptp'],4),"min",round(meta['min'],4),"sec",round(meta['seconds'],1),flush=True)
    except Exception as exc:
        print(name,"FAILED",type(exc).__name__,exc,flush=True)
