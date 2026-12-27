"""Eclipse-clock O-C measurement for the eight new hidden-star targets.

TESS sectors: harmonic-template delay per sector, as clock_nine.md.
ASAS-SN: 150-day blocks, g/V templates (used if cache/new_hidden/asassn_<tic>.csv exists).
Writes knh_clock_oc.csv (all rows) and knh_tess_oc.csv.
"""
from __future__ import annotations

import sys
import time

import numpy as np
import pandas as pd
import new_hidden_clock_lib as L
import new_hidden_clock_timing as T

TEAM = L.TEAM
CACHE = TEAM / "cache" / "kill_next_hidden"
TGT = pd.read_csv(TEAM / "cache" / "kill_next_hidden" / "targets.csv", dtype={"ID": str, "gaia_id": str})
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]
TESS_FILES = CACHE / "tess"


def prep_asassn(tic):
    a = L.add_relflux(L.read_asassn(tic))
    a = a[a.band.isin(["g", "V"])].copy()
    used = [b for b in ["g", "V"] if (a.band == b).sum() >= 100]
    a = a[a.band.isin(used)].copy()
    kb = np.floor((a.t + 365) / 150).astype(int)
    a["kb"] = kb
    keep = []
    for k, g in a.groupby("kb"):
        if len(g) >= 25 and g.band.value_counts().max() >= 10:
            keep.append(k)
    a = a[a.kb.isin(keep)].copy()
    blocks = sorted(a.kb.unique())
    a["block"] = a.kb.map({b: i for i, b in enumerate(blocks)})
    a["bi"] = a.band.map({b: i for i, b in enumerate(used)}).astype(int)
    return a, blocks, used


def prep_tess(tic, minpts=200):
    files = sorted(TESS_FILES.glob(f"{tic}_*.npz"))
    ts, ys, ss, secs, provs = [], [], [], [], []
    for p in files:
        z = np.load(p)
        t = z["t"].astype(float)
        f = z["f"].astype(float)
        e = z["e"].astype(float)
        med = np.nanmedian(f[np.isfinite(f)])
        y = f / med - 1.0
        sig = e.copy()
        # QLP / PDCSAP flux-error columns are not on a consistent scale across
        # sectors (and some are clearly mis-scaled).  Keep their point-to-point
        # shape, normalise the median to 1, then set the absolute scale from
        # the actual scatter about a flexible K=10 harmonic fit of this sector.
        # That makes chi2 ~ dof and the delay error physical.
        ok = np.isfinite(sig) & (sig > 0)
        if ok.any():
            sig = sig / np.median(sig[ok])
        good = np.isfinite(t) & np.isfinite(y) & np.isfinite(sig) & (sig > 0)
        if good.sum() < 200:
            print("  skip TESS", p.name, "n", int(good.sum()), flush=True)
            continue
        yy = y[good]; tt = t[good]; ss_n = sig[good]
        Pin = float(TGT.set_index("ID").loc[tic, "P_in"])
        Xcols = [np.ones(len(tt))]
        for k in range(1, 11):
            a = 2 * np.pi * k * tt / Pin
            Xcols += [np.cos(a), np.sin(a)]
        X = np.column_stack(Xcols)
        w = 1.0 / ss_n
        co, *_ = np.linalg.lstsq(X * w[:, None], yy * w, rcond=None)
        r0 = yy - X @ co
        sc = 1.4826 * np.median(np.abs(r0 - np.median(r0)))
        if not np.isfinite(sc) or sc <= 0:
            sc = float(np.std(r0))
        ss.append(ss_n * sc)
        ts.append(tt); ys.append(yy)
        secs.append(np.full(good.sum(), int(p.stem.split("_")[-1])))
        provs.append(str(z["provenance"]))
    if not ts:
        return None, [], ""
    t = np.concatenate(ts); y = np.concatenate(ys); sig = np.concatenate(ss); sec = np.concatenate(secs)
    blocks = sorted(set(sec))
    a = pd.DataFrame(dict(t=t, y=y, sig=sig, sec=sec))
    a["block"] = a.sec.map({s: i for i, s in enumerate(blocks)}).astype(int)
    a["bi"] = 0
    prov = "+".join(sorted(set(provs)))
    return a, blocks, prov


def clipped_residuals(t, y, sig, band, nband, block, nblock, D, harm, Ks, P):
    phase = t / P - D[block] / (P * 86400.0)
    w = T.template_eval(harm, phase, band, nband, Ks)
    model = w.copy()
    for b in range(nband):
        for m in range(nblock):
            sel = (band == b) & (block == m)
            if sel.any():
                wt = 1.0 / sig[sel] ** 2
                c = np.sum(wt * (y[sel] - w[sel])) / np.sum(wt)
                model[sel] += c
    return (y - model) / sig, model


def choose_K(t, y, sig, band, nband, block, D, P, Krange=range(2, 11)):
    phase = t / P - D[block] / (P * 86400.0)
    out = []
    for b in range(nband):
        m = band == b
        tt = phase[m]; yy = y[m]; ss = sig[m]; bb = block[m]
        uniq = np.unique(bb)
        best = None
        for K in Krange:
            cols = []
            for k in range(1, K + 1):
                cols += [np.cos(2 * np.pi * k * tt), np.sin(2 * np.pi * k * tt)]
            for u in uniq:
                cols.append((bb == u).astype(float))
            X = np.column_stack(cols)
            w = 1.0 / ss
            co, *_ = np.linalg.lstsq(X * w[:, None], yy * w, rcond=None)
            chi2 = np.sum(((yy - X @ co) / ss) ** 2)
            bic = chi2 + 2 * K * np.log(len(yy))
            if best is None or bic < best[1]:
                best = (K, bic, chi2)
        out.append(best[0])
    return tuple(out)


def align_one(t, y, sig, band, nband, block, nblock, P, Ks0=(6, 6), max_clip=5,
              verbose=True, labels=None, minpts=25):
    t = np.asarray(t); y = np.asarray(y); sig = np.asarray(sig)
    band = np.asarray(band); block = np.asarray(block)
    if labels is not None:
        labels = np.asarray(labels)
    Ks = tuple(Ks0[:nband])
    res = T.run_alignment(t, y, sig, band, block, nblock, Ks, P, iters=8, verbose=False)
    for _ in range(4):
        Knew = choose_K(t, y, sig, band, nband, block, res["D"], P)
        if verbose:
            print("   K", Ks, "->", Knew, flush=True)
        if Knew == Ks:
            break
        Ks = Knew
        res = T.run_alignment(t, y, sig, band, block, nblock, Ks, P, iters=8, verbose=False)
    total_clipped = 0
    for it in range(max_clip):
        rn, model = clipped_residuals(t, y, sig, band, nband, block, nblock, res["D"], res["harm"], Ks, P)
        keep = np.ones(len(t), bool)
        for b in range(nband):
            m = band == b
            rr = rn[m]
            med = np.median(rr)
            s = 1.4826 * np.median(np.abs(rr - med))
            thr = 5.0 * max(1.0, s)
            keep[m] &= np.abs(rr) < thr
        nclip = int((~keep).sum())
        if nclip == 0:
            break
        total_clipped += nclip
        if verbose:
            print("   clip", it, nclip, flush=True)
        t, y, sig, band, block = t[keep], y[keep], sig[keep], band[keep], block[keep]
        if labels is not None:
            labels = labels[keep]
        table = pd.DataFrame(dict(block=block, band=band))
        good_blocks = []
        for m in range(nblock):
            g = table[table.block == m]
            if len(g) >= minpts and (g.band.value_counts().max() if len(g) else 0) >= 10:
                good_blocks.append(m)
        remap = {m: i for i, m in enumerate(good_blocks)}
        if len(good_blocks) < nblock:
            sel = block.isin(good_blocks)
            t, y, sig, band, block = t[sel], y[sel], sig[sel], band[sel], np.array([remap[m] for m in block[sel]])
            if labels is not None:
                labels = labels[sel]
            nblock = len(good_blocks)
        res = T.run_alignment(t, y, sig, band, block, nblock, Ks, P, iters=8, verbose=False)
        Knew = choose_K(t, y, sig, band, nband, block, res["D"], P)
        if Knew != Ks:
            Ks = Knew
            res = T.run_alignment(t, y, sig, band, block, nblock, Ks, P, iters=8, verbose=False)
    D = res["D"].copy(); err = np.full(nblock, np.nan); chi2 = np.full(nblock, np.nan); ns = np.zeros(nblock, int)
    for m in range(nblock):
        sel = block == m
        if not sel.any():
            continue
        rr = T.block_delay_fit(t[sel], y[sel], sig[sel], band[sel], block[sel], res["harm"], Ks, P)
        D[m] = rr["D"]; err[m] = rr["err"]; chi2[m] = rr["chi2"]; ns[m] = rr["n"]
    return dict(t=t, y=y, sig=sig, band=band, block=block, nblock=nblock, D=D, err=err,
                chi2=chi2, n=ns, Ks=Ks, clipped=total_clipped, harm=res["harm"],
                phi_min=res.get("phi_min"), labels=labels)


def main():
    allrows = []
    for tic in TICS:
        t0 = time.time()
        P = float(TGT.set_index("ID").loc[tic, "P_in"])
        print("\n=== TIC", tic, "P_in", P, flush=True)
        # ---------- TESS ----------
        at, tblocks, prov = prep_tess(tic)
        if at is not None:
            print(" TESS", prov, "N", len(at), "sectors", tblocks,
                  "counts", at.sec.value_counts().to_dict(), flush=True)
            rt = align_one(at.t.values, at.y.values, at.sig.values, at.bi.values, 1, at.block.values,
                           len(tblocks), P, Ks0=(8,), verbose=True, labels=at.sec.values, minpts=50)
            print("  TESS Ks", rt["Ks"], "clipped", rt["clipped"], "N after", len(rt["t"]), flush=True)
            for m in range(rt["nblock"]):
                sel = rt["block"] == m
                if not sel.any():
                    continue
                if not (rt["err"][m] < P * 86400.0 / 8.0):
                    print("  drop TESS sector (error too large)", m, rt["err"][m], flush=True)
                    continue
                tt = rt["t"][sel]
                sec = int(np.median(rt["labels"][sel]))
                row = dict(tic=tic, instrument="TESS", label=f"sector{sec}", sector=sec,
                           t_centre=float(np.mean(tt)), delay_s=float(rt["D"][m]),
                           delay_err_s=float(rt["err"][m]), n_points=int(rt["n"][m]),
                           span_days=float(tt.max() - tt.min()),
                           n_cycles=float((tt.max() - tt.min()) / P),
                           chi2red=float(rt["chi2"][m] / max(1, rt["n"][m] - 2)),
                           note=f"{prov}; K=" + str(rt["Ks"]))
                allrows.append(row)
                print("   ", row, flush=True)
        else:
            print(" TESS: no usable sectors", flush=True)
        # ---------- ASAS-SN (only if already downloaded) ----------
        ap = CACHE / f"asassn_{tic}.csv"
        if ap.exists() and ap.stat().st_size > 1000:
            a, blocks, used = prep_asassn(tic)
            print(" ASAS-SN N", len(a), "blocks", len(blocks), "bands", used,
                  "counts", a.band.value_counts().to_dict(), flush=True)
            if len(a):
                r = align_one(a.t.values, a.y.values, a.sig.values, a.bi.values, len(used),
                              a.block.values, len(blocks), P,
                              Ks0=tuple(6 for _ in used), verbose=True, labels=a.kb.values)
                print("  ASASSN Ks", r["Ks"], "clipped", r["clipped"], "N after", len(r["t"]), flush=True)
                for m in range(r["nblock"]):
                    sel = r["block"] == m
                    if not sel.any():
                        continue
                    if not (r["err"][m] < P * 86400.0 / 8.0):
                        print("  drop ASASSN block (error too large)", m, r["err"][m], flush=True)
                        continue
                    tt = r["t"][sel]
                    kb = int(np.median(r["labels"][sel]))
                    row = dict(tic=tic, instrument="ASASSN", label=f"block{kb}", sector=kb,
                               t_centre=float(np.mean(tt)), delay_s=float(r["D"][m]),
                               delay_err_s=float(r["err"][m]), n_points=int(r["n"][m]),
                               span_days=float(tt.max() - tt.min()),
                               n_cycles=float((tt.max() - tt.min()) / P),
                               chi2red=float(r["chi2"][m] / max(1, r["n"][m] - 3)),
                               note="g+V shared delay; bands " + "+".join(used))
                    allrows.append(row)
        else:
            print(" ASAS-SN: not downloaded yet", flush=True)
        oc = pd.DataFrame([x for x in allrows if x["tic"] == tic])
        oc.to_csv(CACHE / f"oc_{tic}.csv", index=False)
        pd.DataFrame(allrows).to_csv(TEAM / "knh_clock_oc.csv", index=False)
        pd.DataFrame([x for x in allrows if x["instrument"] == "TESS"]).to_csv(
            TEAM / "knh_tess_oc.csv", index=False)
        print("  saved", len(oc), "rows", round(time.time() - t0, 1), "s", flush=True)
    out = pd.DataFrame(allrows)
    out.to_csv(TEAM / "knh_clock_oc.csv", index=False)
    print("\nTOTAL rows", len(out))
    print(out.groupby(["tic", "instrument"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    only = sys.argv[1:]
    if only:
        TICS = only
    main()
