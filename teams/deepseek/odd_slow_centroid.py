"""68-ds-a: SPOC/TESS-SPOC flux-weighted centroid shift in vs out of the slow eclipse."""
from __future__ import annotations
import glob, pathlib, re, sys
import numpy as np, pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
TICS = [76764109, 258973039, 382672776, 121310961, 239574473, 150398573, 380501281, 357031563, 283270571]


def wrap(a):
    return (a + 0.5) % 1.0 - 0.5


def main():
    a = pd.read_csv(OUT / "odd_slow_recheck.csv")
    rows = []
    for tic in TICS:
        r = a[a.tic == tic].iloc[0]
        P = r.P_slow
        for f in sorted(glob.glob(str(OUT / "lc" / str(tic) / "*.fits"))):
            name = pathlib.Path(f).name
            try:
                with fits.open(f, memmap=False) as h:
                    d = h[1].data
                    names = d.columns.names
                    if "MOM_CENTR1" not in names or "MOM_CENTR2" not in names:
                        continue
                    t = np.asarray(d["TIME"], float)
                    q = np.asarray(d["QUALITY"]).astype(int)
                    c1 = np.asarray(d["MOM_CENTR1"], float)
                    c2 = np.asarray(d["MOM_CENTR2"], float)
                    fl = None
                    for fc in ("PDCSAP_FLUX", "SAP_FLUX"):
                        if fc in names:
                            fl = np.asarray(d[fc], float); break
            except Exception:
                continue
            good = (q == 0) & np.isfinite(t) & np.isfinite(c1) & np.isfinite(c2)
            if fl is not None:
                good &= np.isfinite(fl) & (fl > 0)
            if good.sum() < 100:
                continue
            t = t[good]; c1 = c1[good]; c2 = c2[good]
            ph = (t / P) % 1.0
            dphi = wrap(ph - r.s_phase)
            inw = np.abs(dphi) < max(r.s_width, 1) / 200.0 / 2.0
            out = (np.abs(dphi) > max(2 * r.s_width, 2) / 200.0) & (np.abs(dphi) < 0.25)
            if inw.sum() < 5 or out.sum() < 20:
                continue
            for j, c in enumerate((c1, c2)):
                mi = np.median(c[inw]); mo = np.median(c[out])
                si = 1.4826 * np.median(np.abs(c[out] - mo))
                err = np.sqrt(si * si / inw.sum() + si * si / out.sum())
                rows.append(dict(tic=int(tic), file=name, coord=j + 1, n_in=int(inw.sum()),
                                 n_out=int(out.sum()), in_med=mi, out_med=mo,
                                 diff=mi - mo, err=err, sig=(mi - mo) / err if err > 0 else np.nan))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "odd_slow_centroid.csv", index=False)
    if len(df):
        agg = df.groupby("tic").apply(lambda g: pd.Series({
            "dx_pix": g[g.coord == 1]["diff"].mean(),
            "dy_pix": g[g.coord == 2]["diff"].mean(),
            "sep_arcsec": 21.0 * np.hypot(g[g.coord == 1]["diff"].mean(),
                                          g[g.coord == 2]["diff"].mean()),
            "max_sig": g["sig"].abs().max(),
            "n_sectors": g["file"].nunique()})).reset_index()
        agg.to_csv(OUT / "odd_slow_centroid_summary.csv", index=False)
        print(agg.round(3).to_string())
        print("per candidate:")
        print(df.groupby(["tic", "coord"]).agg(diff=("diff", "mean"), err=("err", "mean"),
                                               sig=("sig", "mean")).round(3).to_string())
    else:
        print("no centroid data")


if __name__ == "__main__":
    main()
