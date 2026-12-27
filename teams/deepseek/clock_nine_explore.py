"""Quick look at the nine folded light curves (no final measurements)."""
from __future__ import annotations
import numpy as np
import pandas as pd
import clock_nine_lib as L

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]


def fit_harm(t, y, sig, P, K):
    ph = 2 * np.pi * (t - L.T0) / P
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        cols += [np.cos(k * ph), np.sin(k * ph)]
    X = np.column_stack(cols)
    w = 1 / sig
    co = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    r = y - X @ co
    chi2 = np.sum((r / sig) ** 2)
    return co, chi2, np.std(r)


def main():
    tgt = pd.read_csv(L.CACHE / "targets_input.csv")
    tgt = tgt.set_index("tic")
    lc = pd.read_csv(L.CACHE / "tess_lc_files.csv", dtype={"tic": int, "sector": int})
    for tic in TICS:
        P = float(tgt.loc[tic, "P_in"])
        print("\n===", tic, "P_in", P, "Tmag", tgt.loc[tic, "tmag"])
        a = L.add_relflux(L.read_asassn(tic))
        for b in ("g", "V"):
            z = a[a.band == b]
            print(" ASASSN", b, "N", len(z), "span", round(z.t.min(), 1), round(z.t.max(), 1),
                  "medsig", f"{np.median(z.sig):.4f}", "std", f"{np.std(z.y):.4f}")
            if len(z) > 50:
                for K in (4, 8):
                    co, chi2, rms = fit_harm(z.t.values, z.y.values, z.sig.values, P, K)
                    print("   K", K, "chi2red", round(chi2 / (len(z) - (2 * K + 1)), 2), "rms", round(rms, 4))
        # TESS preference TESS-SPOC
        row = lc[lc.tic == tic]
        prov = "TESS-SPOC" if (row.provenance == "TESS-SPOC").any() else "QLP"
        row = row[row.provenance == prov].sort_values("sector")
        for _, r in row.iterrows():
            tt, y, sig, fc = L.read_tess_row(r, tgt.loc[tic, "ra"], tgt.loc[tic, "dec"])
            ok = np.isfinite(sig) & (sig > 0)
            if ok.sum() > 100:
                zz = slice(None)
            else:
                zz = slice(None)
            print(" TESS", prov, int(r.sector), "N", len(tt), "span", round(tt.min(), 1), round(tt.max(), 1),
                  "std", f"{np.std(y):.4f}", "medsig", np.nanmedian(sig), fc)
            if len(tt) > 100:
                sig2 = np.where(np.isfinite(sig) & (sig > 0), sig, np.nanmedian(sig[sig > 0]) if (sig > 0).any() else 1e-4)
                co, chi2, rms = fit_harm(tt, y, sig2, P, 8)
                print("    K8 chi2red", round(chi2 / (len(tt) - 17), 2), "rms", round(rms, 4))


if __name__ == "__main__":
    main()
