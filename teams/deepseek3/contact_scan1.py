from pathlib import Path
import os, sys, json, time, itertools
import numpy as np
import phoebe_env
import phoebe
from phoebe.constraints.builtin import fillout_factor_to_pot, pot_to_requiv_contact

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "contact_scan"
OUT.mkdir(exist_ok=True)
P = 0.25804628
NPHASE = 256
phases = np.arange(NPHASE) / NPHASE
times = phases * P

def make_contact(q, incl, fillout, teff1, teff2, ntri=3000):
    b = phoebe.default_binary(contact_binary=True)
    b['period@binary@orbit@component'].set_value(P)
    b['q@binary@orbit@component'].set_value(q)
    b['incl@binary@orbit@component'].set_value(incl)
    b['teff@primary@star@component'].set_value(teff1)
    b['teff@secondary@star@component'].set_value(teff2)
    sma = float(b.get_value('sma@binary@component'))
    pot = float(fillout_factor_to_pot(q, fillout))
    requiv = float(pot_to_requiv_contact(pot, q, sma, compno=1))
    b['requiv@primary@star@component'].set_value(requiv)
    b['ntriangles@contact_envelope@phoebe01@phoebe@compute'].set_value(ntri)
    b.add_dataset('lc', times=times, passband='TESS:T', dataset='obs')
    b.run_compute(model='mod1', irrad_method='none')
    flux = np.asarray(b.get_value('fluxes', dataset='obs', model='mod1'), float)
    fill = float(b.get_value('fillout_factor@contact_envelope@envelope@component'))
    return flux / np.mean(flux), fill

models = []
# Coarse but informative grid; q fixed near prior solution first, plus incl/fillout variants.
for q in [0.84]:
    for incl in [55.0, 62.0, 68.0, 74.0, 82.0]:
        for fillout in [0.01, 0.10, 0.35, 0.70]:
            models.append(dict(q=q, incl=incl, fillout=fillout, teff1=4500.0, teff2=4300.0))
# A few q values at the central geometry
for q in [0.5, 0.65, 1.0, 1.2]:
    models.append(dict(q=q, incl=68.0, fillout=0.10, teff1=4500.0, teff2=4300.0))

for i, m in enumerate(models):
    name = f"q{m['q']:.3f}_i{m['incl']:.1f}_f{m['fillout']:.2f}_t{m['teff1']:.0f}_{m['teff2']:.0f}"
    fn = OUT / (name + ".csv")
    if fn.exists():
        continue
    t0 = time.time()
    try:
        flux, fill = make_contact(m['q'], m['incl'], m['fillout'], m['teff1'], m['teff2'])
        np.savetxt(fn, np.column_stack([phases, flux]), delimiter=",", header="phase,flux_norm_mean", comments="")
        rec = dict(m, name=name, actual_fillout=fill, ptp=float(np.ptp(flux)), min=float(flux.min()), max=float(flux.max()), seconds=time.time()-t0)
        (OUT / (name + ".json")).write_text(json.dumps(rec, indent=2))
        print(i+1, name, "OK fill", round(fill,4), "ptp", round(rec['ptp'],4), "min", round(rec['min'],4), "max", round(rec['max'],4), "sec", round(rec['seconds'],1), flush=True)
    except Exception as exc:
        print(i+1, name, "FAILED", type(exc).__name__, exc, flush=True)
