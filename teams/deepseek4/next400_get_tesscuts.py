"""TESSCut 11x11 FFI cut-outs for the strongest surviving dip of each candidate star."""
import io
import os
import sys
import time
import zipfile
import requests
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
lo, hi = (int(sys.argv[1]), int(sys.argv[2]))
outdir = os.path.join(TEAM, "cache", "tpf_next400")
os.makedirs(outdir, exist_ok=True)
info = pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str}).set_index("tic")
P = pd.read_csv(os.path.join(TEAM, f"next_400_pairtrap_{lo}_{hi}.csv"), dtype={"tic": str})
C = pd.read_csv(os.path.join(TEAM, f"next_400_candidates_{lo}_{hi}.csv"), dtype={"tic": str})
surv = sorted(P[P.survives_pairtrap].tic.unique())
events = []
for tic in surv:
    ev = C[C.tic == tic].sort_values("z", ascending=False).iloc[0]
    events.append(dict(tic=tic, sector=int(ev.sector), t=float(ev.t), L_h=float(ev.L_h),
                       depth=float(ev.depth), z=float(ev.z)))
E = pd.DataFrame(events)
E.to_csv(os.path.join(TEAM, f"next400_pixel_events_{lo}_{hi}.csv"), index=False)
log = []
for i, ev in E.iterrows():
    tic, sec = str(ev.tic), int(ev.sector)
    dest = os.path.join(outdir, f"{tic}_s{sec:03d}_tesscut.fits")
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        print("cached", tic, sec, os.path.getsize(dest), flush=True)
        log.append(dict(tic=tic, sector=sec, status="cached", bytes=os.path.getsize(dest)))
        continue
    ra, dec = float(info.loc[tic, "ra"]), float(info.loc[tic, "dec"])
    ok = False
    for k in range(3):
        try:
            r = requests.get("https://mast.stsci.edu/tesscut/api/v0.1/astrocut",
                             params=dict(ra=ra, dec=dec, y=11, x=11, sector=sec),
                             timeout=(20, 180))
            if r.status_code != 200:
                raise RuntimeError("HTTP %d" % r.status_code)
            z = zipfile.ZipFile(io.BytesIO(r.content))
            names = [n for n in z.namelist() if n.endswith("_astrocut.fits")] or z.namelist()
            with open(dest, "wb") as f:
                f.write(z.read(names[0]))
            print("saved", tic, sec, len(r.content), os.path.getsize(dest), flush=True)
            log.append(dict(tic=tic, sector=sec, status="ok", bytes=len(r.content)))
            ok = True
            break
        except Exception as e:
            print("retry", tic, sec, repr(e)[:120], flush=True)
            time.sleep(3 * (k + 1))
    if not ok:
        log.append(dict(tic=tic, sector=sec, status="failed", bytes=0))
pd.DataFrame(log).to_csv(os.path.join(TEAM, f"next400_pixel_downloads_{lo}_{hi}.csv"), index=False)
