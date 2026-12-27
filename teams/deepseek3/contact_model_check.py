from pathlib import Path
import time, json
import numpy as np
from phoebe_contact_lib import contact_curve, detached_curve

ROOT = Path(__file__).resolve().parent
for family, kw in [
    ("contact", dict(q=.84, incl=68, fillout=.10, mtotal=1.4)),
    ("contact", dict(q=.84, incl=68, fillout=.05, mtotal=1.4, ntriangles=5000)),
    ("detached", dict(q=.84, incl=68, fill1=.98, fill2=.98, mtotal=1.4)),
    ("detached", dict(q=.84, incl=68, fill1=.90, fill2=.90, mtotal=1.4)),
]:
    t0=time.time()
    try:
        if family=="contact":
            flux, meta = contact_curve(**kw)
        else:
            flux, meta = detached_curve(**kw)
        print(family, kw, "OK ptp", round(float(np.ptp(flux)),4), "min",round(float(flux.min()),4),"max",round(float(flux.max()),4),"sec",round(time.time()-t0,1), "meta", meta)
    except Exception as exc:
        print(family, kw, "FAILED", type(exc).__name__, exc, flush=True)
