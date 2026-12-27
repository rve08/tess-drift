"""Per-band ASAS-SN block timing for the eight new targets (clock_nine.md).

Separate g and V harmonic-template fits, 150-day blocks, continuity
unwrap modulo P/2, then V put on g using overlapping blocks.  Replaces the
TESS-only rows of new_hidden_clock_oc_unwrapped.csv by a combined table
with band and TESS rows.  TESS rows are taken from the already unwrapped
TESS clock.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import new_hidden_clock_lib as L
import new_hidden_clock_run as TR

TEAM = L.TEAM
CACHE = L.CACHE
TGT = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str}).set_index("ID")
TICS = list(TGT.index)


def unwrap_continuity(t, D, h):
    order = np.argsort(t)
    out = D.copy()
    prev_idx = order[0]
    for idx in order[1:]:
        k = np.round((out[prev_idx] - D[idx]) / h)
        out[idx] = D[idx] + k * h
        prev_idx = idx
    return out


def main():
    tess_path = TEAM / "new_hidden_clock_oc_unwrapped.csv"
    old = pd.read_csv(tess_path, dtype={"tic": str})
    tess = old[old.instrument == "TESS"].copy()
    tess["band"] = "TESS"
    rows = []
    offs = []
    diagnostics = []
    for tic in TICS:
        P = float(TGT.loc[tic, "P_in"])
        h = P * 86400.0 / 2.0
        print("\n===", tic, "P", P, "h", round(h, 1), flush=True)
        a = L.add_relflux(L.read_asassn(tic))
        a = a[a.band.isin(["g", "V"])].copy()
        a["kb"] = np.floor((a.t + 365) / 150).astype(int)
        tab = {}
        for b in ("g", "V"):
            z = a[a.band == b].copy()
            if len(z) < 100:
                continue
            cnt = z.groupby("kb").size()
            keep = cnt[cnt >= 25].index
            z = z[z.kb.isin(keep)].copy()
            blocks = sorted(z.kb.unique())
            z["block"] = z.kb.map({k: i for i, k in enumerate(blocks)}).astype(int)
            r = TR.align_one(z.t.values, z.y.values, z.sig.values, np.zeros(len(z), int), 1,
                             z.block.values, len(blocks), P, Ks0=(6,), verbose=False,
                             labels=z.kb.values)
            print(" band", b, "N", len(z), "blocks", len(blocks), "->", r["nblock"],
                  "K", r["Ks"], "clip", r["clipped"], flush=True)
            rr = []
            for m in range(r["nblock"]):
                sel = r["block"] == m
                if not sel.any():
                    continue
                tt = r["t"][sel]
                rr.append(dict(kb=int(np.median(r["labels"][sel])), tmid=float(np.mean(tt)),
                               D=float(r["D"][m]), err=float(r["err"][m]),
                               n=int(r["n"][m]),
                               chi2red=float(r["chi2"][m] / max(1, r["n"][m] - 2)),
                               span=float(tt.max() - tt.min())))
            t = pd.DataFrame(rr).sort_values("tmid").reset_index(drop=True)
            n_before = len(t)
            t = t[t.err < P * 86400.0 / 8.0].reset_index(drop=True)
            if len(t) == 0:
                print("  band", b, "no usable blocks after error cut", flush=True)
                continue
            t["D_unwrapped"] = unwrap_continuity(t.tmid.values, t.D.values, h)
            dd = np.diff(t.D_unwrapped.values)
            print("   nkept", len(t), "of", n_before, "delays", np.round(t.D_unwrapped.values, 0).tolist(), flush=True)
            print("   adjacent jumps", np.round(dd, 0).tolist(), flush=True)
            print("   err median", round(float(np.median(t.err.values)), 1), flush=True)
            tab[b] = t
            diagnostics.append(dict(tic=tic, band=b, nblocks=len(t), K=r["Ks"][0],
                                    clipped=int(r["clipped"]),
                                    max_adj_jump=float(np.max(np.abs(dd))) if len(dd) else 0.0))
        g = tab.get("g")
        v = tab.get("V")
        if g is not None and v is not None and len(g) and len(v):
            common = g.merge(v, on="kb", suffixes=("_g", "_V"))
        else:
            common = pd.DataFrame()
        if len(common):
            diff = (common.D_unwrapped_g - common.D_unwrapped_V).values
            w = 1.0 / (common.err_g.values ** 2 + common.err_V.values ** 2)
            off = float(np.sum(w * diff) / np.sum(w))
            offerr = float(1.0 / np.sqrt(np.sum(w)))
            chisq = float(np.sum(w * (diff - off) ** 2))
            dof = max(1, len(diff) - 1)
            print(" overlap", len(common), "offset", round(off, 1), "+-", round(offerr, 1),
                  "chi2", round(chisq, 1), "dof", dof, flush=True)
        else:
            off, offerr = 0.0, 0.0
            dof = 0
            chisq = 0.0
            print(" no overlap blocks between g and V", flush=True)
        offs.append(dict(tic=tic, n_overlap=len(common), offset_s=off,
                         offset_err_s=offerr, chi2=chisq, dof=dof))
        for b, t in tab.items():
            for _, r0 in t.iterrows():
                D = r0.D_unwrapped
                err = r0.err
                if b == "V" and len(common):
                    D += off
                    err = float(np.sqrt(err * err + offerr * offerr))
                rows.append(dict(tic=tic, instrument="ASASSN", band=b, label=f"block{int(r0.kb)}",
                                 sector=int(r0.kb), t_centre=r0.tmid, delay_s=float(D),
                                 delay_err_s=float(err), n_points=int(r0.n), span_days=r0.span,
                                 n_cycles=float(r0.span / P), chi2red=r0.chi2red,
                                 note="150-d block; per-band; alias-unwrapped mod P/2"
                                      + (f"; V offset to g {off:.1f}+-{offerr:.1f} s" if b == "V" else "")))
        pd.DataFrame(rows).to_csv(CACHE / "asassn_oc_partial.csv", index=False)

    out = pd.concat([pd.DataFrame(rows), tess], ignore_index=True, sort=False)
    cols = ["tic", "instrument", "band", "label", "sector", "t_centre", "delay_s", "delay_err_s",
            "n_points", "span_days", "n_cycles", "chi2red", "note"]
    for c in cols:
        if c not in out.columns:
            out[c] = np.nan
    out = out[cols].sort_values(["tic", "t_centre"]).reset_index(drop=True)
    out.to_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", index=False)
    pd.DataFrame(offs).to_csv(TEAM / "new_hidden_asassn_offsets.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(TEAM / "new_hidden_asassn_diagnostics.csv", index=False)
    print("\nWROTE", len(out), "rows")
    print(out.groupby(["tic", "instrument"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main()
