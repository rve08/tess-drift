"""Per-band ASAS-SN block timing, alias unwrap and V-to-g offset.

Replaces the joint g+V ASAS-SN delays from clock_nine_oc.csv (kept as
clock_nine_oc_jointband_attempt.csv) while keeping the TESS rows.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
import clock_nine_lib as L
import clock_nine_timing_run as TR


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
    tgt = pd.read_csv(L.CACHE / "targets_input.csv").set_index("tic")
    oc_path = L.TEAM / "clock_nine_oc.csv"
    old = pd.read_csv(oc_path)
    old.to_csv(L.CACHE / "clock_nine_oc_jointband_attempt.csv", index=False)
    tess_rows = old[old.instrument == "TESS"].copy()
    tess_rows["band"] = "TESS"
    tess_rows["sector"] = tess_rows["sector"].astype(int)
    rows = []
    offs = []
    for tic in TR.TICS:
        P = float(tgt.loc[tic, "P_in"])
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
                             z.block.values, len(blocks), P, Ks0=(6,), verbose=False, labels=z.kb.values)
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
                               n=int(r["n"][m]), chi2red=float(r["chi2"][m] / max(1, r["n"][m] - 2)),
                               span=float(tt.max() - tt.min())))
            t = pd.DataFrame(rr).sort_values("tmid").reset_index(drop=True)
            t = t[t.err < P * 86400.0 / 8.0].reset_index(drop=True)
            t["D_unwrapped"] = unwrap_continuity(t.tmid.values, t.D.values, h)
            # report jumps between adjacent blocks
            d = np.diff(t.D_unwrapped.values)
            print("   delays", np.round(t.D_unwrapped.values, 0).tolist(), flush=True)
            print("   adjacent jumps", np.round(d, 0).tolist(), flush=True)
            tab[b] = t
        # offset V -> g from common blocks
        g, v = tab["g"], tab["V"]
        common = g.merge(v, on="kb", suffixes=("_g", "_V"))
        diff = (common.D_unwrapped_g - common.D_unwrapped_V).values
        w = 1.0 / (common.err_g.values ** 2 + common.err_V.values ** 2)
        off = float(np.sum(w * diff) / np.sum(w))
        offerr = float(1.0 / np.sqrt(np.sum(w)))
        chisq = float(np.sum(w * (diff - off) ** 2))
        dof = max(1, len(diff) - 1)
        print(" OVERLAP blocks", common.kb.tolist(), "diff", np.round(diff, 1).tolist(),
              "offset", round(off, 1), "+-", round(offerr, 1), "chi2", round(chisq, 1), "dof", dof, flush=True)
        offs.append(dict(tic=tic, n_overlap=len(common), overlap_blocks=";".join(map(str, common.kb.tolist())),
                         offset_s=off, offset_err_s=offerr, chi2=chisq, dof=dof))
        for b, t in tab.items():
            for _, r0 in t.iterrows():
                D = r0.D_unwrapped
                err = r0.err
                if b == "V":
                    D += off
                    err = float(np.sqrt(err * err + offerr * offerr))
                rows.append(dict(tic=tic, instrument="ASASSN", band=b, label=f"block{int(r0.kb)}",
                                 sector=int(r0.kb), t_centre=r0.tmid, delay_s=D, delay_err_s=err,
                                 n_points=int(r0.n), span_days=r0.span,
                                 n_cycles=float(r0.span / P), chi2red=r0.chi2red,
                                 note="150-d block; alias-unwrapped mod P/2; V offset to g "
                                      f"{off:.1f}+-{offerr:.1f} s" if b == "V" else
                                      "150-d block; alias-unwrapped mod P/2"))
        pd.DataFrame(rows).to_csv(L.CACHE / "clock_nine_oc_bands_partial.csv", index=False)
    out = pd.concat([pd.DataFrame(rows), tess_rows], ignore_index=True, sort=False)
    # order columns
    cols = ["tic", "instrument", "band", "label", "sector", "t_centre", "delay_s", "delay_err_s",
            "n_points", "span_days", "n_cycles", "chi2red", "note"]
    out = out[cols].sort_values(["tic", "t_centre"]).reset_index(drop=True)
    out.to_csv(L.TEAM / "clock_nine_oc.csv", index=False)
    pd.DataFrame(offs).to_csv(L.TEAM / "clock_nine_band_offsets.csv", index=False)
    print("\nWROTE", len(out), "rows;", out.groupby(["tic", "instrument"]).size().unstack(fill_value=0).to_string())
    print(pd.DataFrame(offs).to_string(index=False))


if __name__ == "__main__":
    main()
