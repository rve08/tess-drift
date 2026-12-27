"""Null checks for the Gaia sweep (run after gaia_sweep_results.csv is populated).

1. Wrong-date/phase-rotation null: keep every star's fitted box (coherent dips) but
   rotate its phase uniformly at random relative to the Gaia conjunctions.  Count how
   many would still pass all criteria including ondate.
2. Flux-shuffle null (optional): randomly permute the epochs of each star (G,BP,RP
   together, keeping the same times) and rerun the full box search; this destroys
   real periodic dips while keeping the sampling and the star's scatter.
"""
import os, sys
import numpy as np, pandas as pd
import gaia_sweep as gs

TEAM=os.path.dirname(os.path.abspath(__file__))
R=pd.read_csv(os.path.join(TEAM,'gaia_sweep_results.csv'))
ok=R[R.status=='ok'].copy()
obs=int(ok['find'].astype(str).str.lower().eq('true').sum())
print('ok stars',len(ok),'observed find',obs)

# --- 1. phase rotation null ---
pool=ok[(ok.sn>8)&(ok.D>=.04)&(ok.repeat.astype(str).str.lower()=='true')&
        (ok.color_ok.astype(str).str.lower()=='true')&(ok['long'].astype(str).str.lower()=='true')].copy()
print('phase-rotation pool (all but ondate):',len(pool))
rng=np.random.default_rng(20261225)
S=pd.read_csv(os.path.join(TEAM,'..','claude','code','dark_disc_sweep','sample.csv')).drop_duplicates('source_id')
q=gs.make_queue()
byid=q.set_index('source_id')
counts=np.zeros(500,dtype=int)
obs=0
for k in range(500):
    nf=0
    for _,row in pool.iterrows():
        r=byid.loc[int(row.source_id)].to_dict()
        # new random absolute phase shift for the dip centre
        shift=rng.uniform(0,float(row['P']))
        Tnew=float(row['T'])+shift
        ccs=[]
        for nu in (90.,270.):
            cc=gs.nu_t(r,np.radians(nu-float(r['arg_periastron'])))
            c0=Tnew+np.round((cc-Tnew)/float(row['P']))*float(row['P'])
            ccs.append((c0-cc)/float(row['P']))
        j=int(np.argmin(np.abs(ccs))); mj=float(ccs[j])
        try: _,lim=gs.limit(r,j)
        except Exception: lim=np.nan
        ratio=float(row['L'])/lim if np.isfinite(lim) and lim>0 else 0
        on=abs(mj)<=0.04+0.25*float(row['L'])/float(row['P'])
        if row['sn']>8 and row['D']>=.04 and on and ratio>2.5:
            nf+=1
    counts[k]=nf
if len(pool):
    print('phase-rotation null: mean %.2f finds, 5-95%% %.0f-%.0f, p(>=obs)=%.4f' %
          (counts.mean(),np.percentile(counts,5),np.percentile(counts,95),
           (np.sum(counts>=obs)+1)/len(counts)))
else:
    print('phase-rotation null: pool empty')

# --- 2. flux-shuffle null (random 300 stars or all if --all) ---
if '--shuffle' in sys.argv:
    N=int(sys.argv[sys.argv.index('--shuffle')+1]) if sys.argv.index('--shuffle')+1<len(sys.argv) else 300
    ids=list(ok.source_id.astype(int))
    rng.shuffle(ids); ids=ids[:N]
    nf=0; reasons={}
    for sid in ids:
        path=os.path.join(TEAM,'cache','darkdisc','gaia_sweep','raw','%d.csv'%sid)
        d=pd.read_csv(path)
        # permute all flux columns together across rows
        perm=rng.permutation(len(d))
        for c in ['g_flux','g_flux_error','bp_flux','bp_flux_error','rp_flux','rp_flux_error']:
            if c in d.columns: d[c]=d[c].to_numpy()[perm]
        tmp=path+'.null.csv'; d.to_csv(tmp,index=False)
        row=byid.loc[int(sid)].to_dict()
        try: res=gs.analyze_file(tmp,row)
        except Exception as e: res={}
        try: os.remove(tmp)
        except Exception: pass
        if res.get('find'): nf+=1
    print('flux-shuffle null: %d stars, finds %d (%.2f%%)'%(N,nf,100*nf/max(N,1)))
