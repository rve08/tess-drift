from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
dirs=['contact_scan4','detached_scan1','contact_qprobe','detached_qprobe','contact_refine','marginal_refine']
rows=[]
for d in dirs:
    sp=ROOT/(d+'_spots.json')
    if not sp.exists(): continue
    for rec in json.loads(sp.read_text()):
        name=rec['name']
        js=ROOT/d/(name+'.json')
        if not js.exists(): continue
        meta=json.loads(js.read_text())
        fam='contact' if name.startswith('contact') else ('nontouch' if name.startswith('nontouch') else 'marginal')
        r=dict(name=name,family=fam,dir=d,meta=meta,**{k:v for k,v in rec.items() if k!='name'})
        rows.append(r)
summary={}
for label in ['none','odd13','h12']:
    for share in ['free','01175','013','015']:
        key=label+'_'+share
        for fam in ['contact','marginal','nontouch']:
            cand=sorted([r for r in rows if r['family']==fam], key=lambda r:r[key]['chi2'])
            summary.setdefault(key,{})[fam]=cand[:8]
for key in ['none_free','none_01175','none_013','none_015','odd13_free','odd13_01175','odd13_013','odd13_015','h12_free','h12_01175','h12_013','h12_015']:
    print('\n'+key)
    for fam in ['contact','marginal','nontouch']:
        r=summary[key][fam][0]; s=r[key]; m=r['meta'];
        print(f"{fam:9s} {r['name']} chi2={s['chi2']:.1f} red={s['chi2red']:.3f} beta={s['beta']:.4f} q={m.get('q')} i={m.get('incl')} fill={m.get('fillout',m.get('fill1'))} T={m.get('teff1')}/{m.get('teff2')}")
(ROOT/'final_best.json').write_text(json.dumps({k:{fam:[{kk:vv for kk,vv in rr.items() if kk!='meta'} | {'meta':rr['meta']} for rr in v] for fam,v in d.items()} for k,d in summary.items()},indent=2))
