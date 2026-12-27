from pathlib import Path
import json, sys
import numpy as np
from contact_fit_core import load_segments, model_components, periodic_interp, P, align_model, weighted_fit

ROOT=Path(__file__).resolve().parent

def design_with_spots(segs, grid_flux, harmonics=(1,3), smooth=True):
    ws=model_components(segs,grid_flux,smooth=smooth)
    Y=[]; blocks=[]; Ws=[]; weights=[]
    for seg,w in zip(segs,ws):
        n=len(seg['y']); cols=[seg['B']]
        other=[]
        for k in harmonics:
            ang=2*np.pi*k*seg['ph']; other += [np.cos(ang),np.sin(ang)]
        other=np.column_stack(other) if other else np.empty((n,0))
        cols.append(other)
        # Store per-sector block with B+spot columns; later build blockdiag plus common W
        blocks.append(cols[0]); Ws.append(w); weights.append(np.full(n,seg['weight']))
        Y.append(seg['y'])
    Y=np.concatenate(Y); W=np.concatenate(Ws); weight=np.concatenate(weights)
    nsec=len(segs)
    # global B plus per-sector spot
    B=[np.zeros((len(Y),0))]
    off=0
    for seg in segs:
        n=len(seg['y']); C=np.zeros((len(Y),seg['B'].shape[1]+2*len(harmonics)))
        C[off:off+n,:4]=seg['B']
        for j,k in enumerate(harmonics):
            ang=2*np.pi*k*seg['ph']; C[off:off+n,4+2*j]=np.cos(ang); C[off:off+n,5+2*j]=np.sin(ang)
        B.append(C); off+=n
    B=np.hstack(B)
    return Y,B,W,weight

def score_model(grid_flux, segs, harmonics=(1,3), fixed_beta=None):
    Y,B,W,weight=design_with_spots(segs,grid_flux,harmonics=harmonics)
    if fixed_beta is None:
        X=np.column_stack([B,W]); c,chi2,r=weighted_fit(X,Y,weight); beta=float(c[-1])
        dof=len(Y)-X.shape[1]
    else:
        beta=float(fixed_beta); c,chi2,r=weighted_fit(B,Y-beta*W,weight); dof=len(Y)-B.shape[1]
    return dict(beta=beta,chi2=float(chi2),dof=int(dof),chi2red=float(chi2/dof),rms=float(np.sqrt(np.mean(r**2))))

if __name__=='__main__':
    segs=load_segments()
    dirs=['contact_scan4','detached_scan1','contact_qprobe','detached_qprobe','contact_refine','marginal_refine']
    for d in dirs:
        rows=[]
        for fn in sorted((ROOT/d).glob('*.csv')):
            a=np.loadtxt(fn,delimiter=',',skiprows=1); flux=a[:,1]
            rec={'name':fn.stem}
            for label,h in [('none',()),('odd13',(1,3)),('h12',(1,2))]:
                rec[label+'_free']=score_model(flux,segs,harmonics=h,fixed_beta=None)
                rec[label+'_01175']=score_model(flux,segs,harmonics=h,fixed_beta=.1175)
                rec[label+'_013']=score_model(flux,segs,harmonics=h,fixed_beta=.13)
                rec[label+'_015']=score_model(flux,segs,harmonics=h,fixed_beta=.15)
            rows.append(rec)
        (ROOT/(d+'_spots.json')).write_text(json.dumps(rows,indent=2))
        for label in ['none','odd13','h12']:
            for share in ['free','01175','013','015']:
                rows2=sorted(rows,key=lambda r:r[label+'_'+share]['chi2'])
                r=rows2[0]; s=r[label+'_'+share]
                print(d,label,share,'best',r['name'],'chi2',round(s['chi2'],1),'red',round(s['chi2red'],3),'beta',round(s['beta'],4))
