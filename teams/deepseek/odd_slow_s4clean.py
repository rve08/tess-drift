"""68-ds-a: clean per-event eclipse depths allowing the eclipse centre to shift."""
from __future__ import annotations
import pathlib, sys
import numpy as np, pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
sys.path.insert(0, str(TEAM))
from odd_slow_lib import robust_sigma, load_star  # noqa: E402


def wrap(a):
    return (a + 0.5) % 1.0 - 0.5


def main():
    a = pd.read_csv(OUT / "odd_slow_recheck.csv", low_memory=False)
    sga = pd.read_csv(OUT / "sample_gaia.csv", low_memory=False).drop_duplicates("source_id")
    coords = sga.set_index("source_id")[["ra", "dec"]]
    slow = a[(a.status == "slow") & a.S4c.fillna(False)]
    rows = []
    for _, r in slow.iterrows():
        lc = load_star(int(r.tic), float(coords.loc[r.source_id, "ra"]),
                       float(coords.loc[r.source_id, "dec"]))
        if lc is None:
            continue
        t, y, sec = lc["t"], lc["y"], lc["sec"]
        P = r.P_slow; ph = (t / P) % 1.0; dphi = wrap(ph - r.s_phase)
        cyc = np.floor(t / P - r.s_phase + 0.5).astype("int64")
        evs = []
        for c in np.unique(cyc):
            m = (cyc == c) & (np.abs(dphi) < 0.12)
            if m.sum() < 30:
                continue
            tt, yy = t[m], y[m]
            # local binned profile: 120 bins across +-0.12 phase (0.002 phase each)
            rel = (dphi[m] + 0.12) / 0.24
            sb = np.minimum((rel * 120).astype(int), 119)
            ssum = np.bincount(sb, weights=yy, minlength=120)
            nn = np.bincount(sb, minlength=120)
            prof = np.where(nn > 0, ssum / np.maximum(nn, 1), np.nan)
            ok = np.where(np.isfinite(prof))[0]
            if len(ok) < 20:
                continue
            b0 = ok[np.argmin(prof[ok])]
            peak = -float(prof[b0])
            if peak <= 0:
                continue
            th = 0.10 * peak
            wl = 0; wr = 0
            while wl < 60:
                b = (b0 - wl - 1) % 120
                if np.isfinite(prof[b]) and -prof[b] >= th: wl += 1
                else: break
            while wr < 60:
                b = (b0 + wr + 1) % 120
                if np.isfinite(prof[b]) and -prof[b] >= th: wr += 1
                else: break
            w = wl + wr + 1
            binw = 0.24 / 120.0
            center_shift = (b0 - 59.5) / 120.0 * 0.24  # relative to s_phase in phase
            half = w * binw / 2.0
            # window relative to actual centre
            ce = r.s_phase + center_shift
            dp = wrap(ph[m] - ce)
            inm = np.abs(dp) < half
            nin = int(inm.sum())
            if nin < 10:
                continue
            rel2 = (dp[inm] + half) / (2 * half)
            sb2 = np.minimum((rel2 * 10).astype(int), 9)
            if len(np.unique(sb2)) < 10:
                continue
            tin = tt[inm]
            T14 = 2 * half * P
            if len(tin) > 1:
                if np.max(np.diff(np.sort(tin))) > max(.12 * T14, .03):
                    continue
            out = (~inm) & (np.abs(dp) < 0.12)
            if out.sum() < 20:
                continue
            ybase = float(np.median(yy[out]))
            depth = ybase - float(yy[inm].mean())
            sg = robust_sigma(yy[out])
            err = sg / np.sqrt(nin) if sg > 0 else np.nan
            evs.append(dict(cycle=int(c), depth=depth, err=err, z=depth / err if err else np.nan,
                            shift_d=center_shift * P, width_min=w * binw * P,
                            phase=float((ce % 1.0)), n=nin))
        if len(evs) >= 2:
            e = pd.DataFrame(evs).sort_values("cycle")
            dm = e.depth.mean()
            rng = (e.depth.max() - e.depth.min()) / dm if dm > 0 else np.nan
            rows.append(dict(rank_all=int(r.rank_all), tic=int(r.tic), P_slow=P,
                             n_qualified=len(e), depth_mean=dm, depth_range_rel=rng,
                             shift_range_d=e.shift_d.max() - e.shift_d.min(),
                             max_depth=e.depth.max(), min_depth=e.depth.min(),
                             events=e.to_dict("records")))
        else:
            rows.append(dict(rank_all=int(r.rank_all), tic=int(r.tic), P_slow=P,
                             n_qualified=len(evs), depth_mean=np.nan, depth_range_rel=np.nan,
                             shift_range_d=np.nan, max_depth=np.nan, min_depth=np.nan,
                             events=evs))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "odd_slow_s4clean.csv", index=False)
    print("stars", len(out))
    print(out.n_qualified.value_counts().to_string())
    print(out.sort_values("depth_range_rel", ascending=False)[
        ["rank_all", "tic", "P_slow", "n_qualified", "depth_mean", "depth_range_rel",
         "shift_range_d"]].head(25).to_string())


if __name__ == "__main__":
    main()
