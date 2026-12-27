import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, load_tess, info
INFO = info(); tic = "279563154"; pin = float(INFO[tic]["P_in"]); p2 = float(INFO[tic]["second_period"])

def get_oot(rec):
    t, y = rec["t"], rec["y"]; nb = 200; ph = ((t - t.min()) / pin) % 1.0; bi = np.minimum((ph * nb).astype(int), nb - 1)
    cnt = np.bincount(bi, minlength=nb); med = np.array([np.median(y[bi == k]) if cnt[k] > 0 else np.nan for k in range(nb)])
    valid = cnt >= max(3, 0.3 * np.median(cnt[cnt > 0])); maxdef = np.nanmax(1 - med[valid]); sig = 1.4826 * np.median(np.abs(y - np.median(y)))
    thr = np.maximum(5 * sig / np.sqrt(np.maximum(cnt, 1)), 0.18 * maxdef); bad = valid & ((1 - med) > thr); bad = np.convolve(bad.astype(int), np.ones(3, int), mode="same") > 0
    keep = ~bad[bi]
    return t[keep], y[keep], bad, med

# print raw inner profile
for rec in primary_tess(tic):
    t,y,bad,med=get_oot(rec)
    print("SECTOR", rec["sector"], "masked fraction", 1-len(t)/rec["n"], "raw deficit % by inner bin:")
    print("  "+" ".join("%5.2f"%((1-m)*100) for m in med))
for rec in primary_tess(tic):
    t, y, bad, med = get_oot(rec); y = y - np.median(y); ph = ((t - t.min()) / p2) % 1.0; nb = 40; bi = np.minimum((ph*nb).astype(int),nb-1)
    cnt=np.bincount(bi,minlength=nb); mean=np.bincount(bi,weights=y,minlength=nb)/np.maximum(cnt,1); sig=1.4826*np.median(np.abs(y-np.median(y)))
    print("S", rec["sector"], "OOT P2 40-bin deficit% (0..1): "+" ".join("%+5.2f"%(-m*100) for m in mean))
    print("   z: "+" ".join("%+5.1f"%(-m*np.sqrt(n)/sig) for m,n in zip(mean,cnt)))
print("--- test in QLP SAP same P2 at phase bin ~0.275 (0.25-0.30), and other phases")
for rec in load_tess(tic):
    t,y=rec["t"],rec["y"]
    # reuse mask computed by get_oot only for same prov? compute mask copy with modified rec y okay
    keep_rec=dict(rec); t0,y0,bad,med=get_oot(rec); keep=~bad[((t - t.min()) / pin % 1.0 * 200).astype(int)%200]
    # note y0 corresponds kept; use t0,y0, but primary_tess selected different prov than load_tess rec; rec may QLP vs TESS-SPOC same sector; do generic mask with its own y
    yt=y-np.median(y); ph=((t-t.min())/p2)%1; c=0.275; m=np.abs(((ph-c+.5)%1)-.5)<0.05; mo=np.abs(((ph-c-.5+.5)%1)-.5)<0.05
    d=-(np.mean(yt[m])+0.5*np.mean(yt[mo])) if m.sum()>5 else np.nan
    print("   ",rec["prov"],rec["sector"],rec["flux_kind"],"rawbox depth %.4f n=%d (not inner masked)"%(d,m.sum()))
