import sys, pathlib, json
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info, ROOT
INFO=info()
def run(tic, pin):
    p2=float(INFO[tic]["second_period"]); print("\n########",tic,"TRUE inner P",pin,"P2",p2,"Pin/P2",pin/p2)
    oot=[]
    for r in primary_tess(tic):
        t=r["t"]; y=r["y"]; nb=200; ph=((t-t.min())/pin)%1.0; bi=np.minimum((ph*nb).astype(int),nb-1); cnt=np.bincount(bi,minlength=nb)
        med=np.array([np.median(y[bi==k]) if cnt[k]>0 else np.nan for k in range(nb)]); valid=cnt>=max(3,.3*np.median(cnt[cnt>0])); maxdef=np.nanmax(1-med[valid]); sig=1.4826*np.median(np.abs(y-np.median(y)))
        thr=np.maximum(5*sig/np.sqrt(np.maximum(cnt,1)),.18*maxdef); bad=valid&((1-med)>thr); bad=np.convolve(bad.astype(int),np.ones(3,int),mode='same')>0; keep=~bad[bi]; scat=1.4826*np.median(np.abs(y[keep]-np.median(y[keep])))
        print(" S%-3d %-9s masked %.1f%% maxdef %.3f OOTsig %.4f"%(r["sector"],r["prov"],100*(1-keep.mean()),maxdef,scat))
        oot.append(dict(t=t[keep],y=y[keep]-np.median(y[keep]),sector=r["sector"],sig=scat))
    t=np.concatenate([q["t"] for q in oot]); y=np.concatenate([q["y"] for q in oot]); sid=np.concatenate([np.full(len(q["t"]),q["sector"]) for q in oot]); sig=1.4826*np.median(np.abs(y-np.median(y)))
    for nb in [20,40]:
        ph=((t-t.min())/p2)%1; bi=np.minimum((ph*nb).astype(int),nb-1); cnt=np.bincount(bi,minlength=nb); mean=np.bincount(bi,weights=y,minlength=nb)/np.maximum(cnt,1); z=-mean*np.sqrt(cnt)/sig; k=int(np.argmax(z))
        print(" ALL OOT P2 nb%d best bin%d ph%.3f depth%.3f%% z%.1f"%(nb,k,(k+.5)/nb,-mean[k]*100,z[k])); print("   deficit%: "+" ".join("%+5.2f"%(-m*100) for m in mean)); print("   z:       "+" ".join("%+5.1f"%q for q in z))
    t0=t.min(); w=2*np.pi/p2; X=np.column_stack([np.cos(w*(t-t0)),np.sin(w*(t-t0))]); coef,*_=np.linalg.lstsq(X,y,rcond=None); print(" global sinusoid amp %.4f (%.2f%%) phase %.2f"%(np.hypot(*coef),100*np.hypot(*coef),np.arctan2(coef[1],coef[0])))
    for q in oot:
        tt=q["t"]; yy=q["y"]; Xs=np.column_stack([np.ones(len(tt)),np.cos(w*(tt-t0)),np.sin(w*(tt-t0))]); c,*_=np.linalg.lstsq(Xs,yy,rcond=None); rr=yy-Xs@c; es=1.4826*np.median(np.abs(rr-np.median(rr))); amp=np.hypot(c[1],c[2])
        ph=((tt-t0)/p2)%1; c0=(k+.5)/nb; m=np.abs(((ph-c0+.5)%1)-.5)<.05; mo=np.abs(((ph-c0+.5)%1)-.5-.5)<.05
        depth=-(np.mean(yy[m])+.5*np.mean(yy[mo])) if m.sum()>3 else np.nan; err=es*np.sqrt(1/max(m.sum(),1)+.25/max(mo.sum(),1)) if m.sum()>3 else np.nan
        print("  S%-3d n=%5d sin_amp %.4f+-%.4f phase %+5.2f | box %.4f+-%.4f z%+.1f nbox%d"%(q["sector"],len(tt),amp,es*np.sqrt(2/len(tt)),np.arctan2(c[2],c[1]),depth,err,depth/err if err else np.nan,m.sum()))

run("279563154",22.7505)
run("66033395",4.3495)
