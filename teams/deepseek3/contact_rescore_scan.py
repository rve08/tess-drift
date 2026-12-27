from pathlib import Path
import json
import numpy as np
from contact_fit_core import load_segments, score

ROOT=Path(__file__).resolve().parent
segs=load_segments()
rows=[]
for fn in sorted((ROOT/'contact_scan').glob('*.csv')):
    a=np.loadtxt(fn,delimiter=',',skiprows=1)
    flux=a[:,1]
    meta=json.loads((ROOT/'contact_scan'/(fn.stem+'.json')).read_text())
    s=score(flux,segs=segs,free_beta=True)
    meta.update(s)
    for b in (0.1175,0.13,0.15):
        sb=score(flux,segs=segs,free_beta=False,fixed_beta=b)
        meta[f'chi2_{b}']=sb['chi2']; meta[f'beta_{b}']=b
    rows.append(meta)
rows.sort(key=lambda r:r['chi2'])
for r in rows[:20]:
    print(f"q{r['q']:.2f} i{r['incl']:.0f} f{r['fillout']:.2f} beta {r['beta']:.4f} chi2 {r['chi2']:.1f} red {r['chi2red']:.2f} s19 {r['s19_chi2']:.0f} s59 {r['s59_chi2']:.0f} | fix .1175 {r['chi2_0.1175']:.0f} .13 {r['chi2_0.13']:.0f} .15 {r['chi2_0.15']:.0f}")
(ROOT/'contact_rescore_scan.json').write_text(json.dumps(rows,indent=2))
