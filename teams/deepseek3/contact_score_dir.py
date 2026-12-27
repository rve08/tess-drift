from pathlib import Path
import json, sys
import numpy as np
from contact_fit_core import load_segments, score

ROOT=Path(__file__).resolve().parent
dirname=sys.argv[1] if len(sys.argv)>1 else 'contact_scan2'
topn=int(sys.argv[2]) if len(sys.argv)>2 else 20
segs=load_segments()
rows=[]
for fn in sorted((ROOT/dirname).glob('*.csv')):
    a=np.loadtxt(fn,delimiter=',',skiprows=1)
    flux=a[:,1]
    js=ROOT/dirname/(fn.stem+'.json')
    if not js.exists(): continue
    meta=json.loads(js.read_text())
    meta['name']=fn.stem
    meta['score_free']=score(flux,segs=segs,free_beta=True)
    for b in (0.1175,0.13,0.15):
        meta[f'score_{b}']=score(flux,segs=segs,free_beta=False,fixed_beta=b)
    rows.append(meta)
for key in ['free','0.1175','0.13','0.15']:
    rows.sort(key=lambda r:r['score_free']['chi2'] if key=='free' else r[f'score_{key}']['chi2'])
    print('\nBEST by',key)
    for r in rows[:topn]:
        s=r['score_free'] if key=='free' else r[f'score_{key}']
        par=' '.join(f'{k}={r[k]:.4g}' for k in ['q','incl','fillout','fill1','fill2','teff1','teff2','mtotal','actual_fillout'] if k in r)
        print(f"{r['name']} {par} beta={s['beta']:.4f} chi2={s['chi2']:.1f} red={s['chi2red']:.3f} s19={s['s19_chi2']:.0f} s59={s['s59_chi2']:.0f}")
out=ROOT/(dirname+'_scored.json'); out.write_text(json.dumps(rows,indent=2)); print('\nwrote',out)
