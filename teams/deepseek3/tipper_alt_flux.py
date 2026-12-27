"""51-ds3-b: alternative-aperture / alternative-flux-column check for the
per-sector FWHM and depth results (same TESS telescope, different pipeline
column).  Downloads the raw FITS again and stores only the needed columns in
cache/kill_four_tippers/alt/.
"""
from __future__ import annotations

import io
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import requests
from astropy.io import fits

import tipper_widths as tw

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "kill_four_tippers"
ALT = D / "alt"
ALT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(TEAM / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

BAD = {14, 15, 80, 85, 100, 101, 102, 103, 104}
TIC_INFO = pd.read_csv(D / "tic_info.csv", dtype={"ID": str}).set_index("ID")
GAIA = tw.GAIA
PHASES = tw.PHASES
EB = pd.read_csv(D / "gaia_eb.csv", dtype={"source_id": str}).set_index("source_id")

PLAN = [
    ("386212252", "QLP", ["SAP_FLUX", "DET_FLUX", "DET_FLUX_SML", "DET_FLUX_LAG", "SYS_RM_FLUX"]),
    ("311730600", "TESS-SPOC", ["PDCSAP_FLUX", "SAP_FLUX"]),
    ("343482122", "TESS-SPOC", ["PDCSAP_FLUX", "SAP_FLUX"]),
]


def get_fits(url):
    for k in range(4):
        try:
            r = requests.get("https://mast.stsci.edu/api/v0.1/Download/file",
                             params={"uri": url}, timeout=240)
            if r.status_code == 200 and r.content[:6] == b"SIMPLE":
                return fits.open(io.BytesIO(r.content))
        except Exception as exc:
            print("retry", repr(exc)[:120], flush=True)
        time.sleep(3 * (k + 1))
    return None


def main():
    rows = []
    for tic, prov, cols in PLAN:
        g = EB.loc[GAIA[tic]]
        P, freq, tref = 1.0 / float(g.frequency), float(g.frequency), float(g.reference_time)
        durp, durs = float(g.derived_primary_ecl_duration), float(g.derived_secondary_ecl_duration)
        prods = pd.read_csv(D / f"tess_products_{tic}.csv")
        prods = prods[prods.provenance == prov].sort_values("sector")
        for _, pr in prods.iterrows():
            sec = int(pr.sector)
            cache = ALT / f"{tic}_{sec}_{prov}.npz"
            if cache.exists():
                z = np.load(cache)
                arrays = {c: z[c] for c in z.files if c.startswith("f_")}
                tt = z["t"]
                ok = np.isfinite(tt)
            else:
                hd = get_fits(pr.dataURL)
                if hd is None:
                    print("FAILED download", tic, sec, prov, flush=True)
                    continue
                h = hd[1].data
                names = h.columns.names
                tt = np.asarray(h["TIME"], float)
                q = np.asarray(h["QUALITY"]).astype(np.int64)
                if prov == "QLP":
                    mq = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096)) == 0
                    if sec in BAD:
                        cad = np.asarray(h["CADENCENO"], float)
                        ra, dec = float(TIC_INFO.loc[tic, "ra"]), float(TIC_INFO.loc[tic, "dec"])
                        tt = np.asarray(true_time(sec, cad, ra, dec), float)
                else:
                    mq = q == 0
                save = dict(t=tt, quality=mq.astype(np.int8))
                arrays = {}
                for c in cols:
                    if c in names:
                        ff = np.asarray(h[c], float)
                        save["f_" + c] = ff
                        arrays[c] = ff
                np.savez(cache, **save)
                hd.close()
            for c, ff in arrays.items():
                ok = np.isfinite(tt) & np.isfinite(ff) & (ff > 0)
                # use the same quality mask by storing it; rebuild from file if cached
                if cache.exists():
                    zz = np.load(cache)
                    if "quality" in zz.files:
                        ok &= zz["quality"].astype(bool)
                if ok.sum() < 200:
                    continue
                x = dict(t=tt[ok], f=ff[ok], e=np.full(ok.sum(), np.nan),
                         provenance=prov, exptime=float(pr.exptime))
                # make a small DataFrame because fit_sector uses .iloc[0]
                d = pd.DataFrame(dict(t=x["t"], f=x["f"], e=x["e"], provenance=prov,
                                      exptime=np.full(ok.sum(), float(pr.exptime))))
                rec = tw.fit_sector(tic, sec, {"t": x["t"], "f": x["f"], "e": x["e"],
                                               "provenance": prov, "exptime": x["exptime"]},
                                    P, PHASES[tic][0], PHASES[tic][1], tref, freq,
                                    durp, durs, K=(3 if P < 10 else 2))
                rec["flux_column"] = c
                rows.append(rec)
                print(tic, sec, c, "p %.3f h %.3f | s %.3f h %.3f | rms %.4f %.4f" % (
                    rec.get("depth_p", np.nan), rec.get("fwhm_p_h", np.nan),
                    rec.get("depth_s", np.nan), rec.get("fwhm_s_h", np.nan),
                    rec.get("fit_rms_p", np.nan), rec.get("fit_rms_s", np.nan))
                    if "error" not in rec else "SKIP " + rec["error"], flush=True)
                pd.DataFrame(rows).to_csv(TEAM / "tipper_alt_flux.csv", index=False)
    pd.DataFrame(rows).to_csv(TEAM / "tipper_alt_flux.csv", index=False)


if __name__ == "__main__":
    main()
