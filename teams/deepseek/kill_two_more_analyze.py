"""60-ds-a: extra-dip search on the TESSCut FFI light curves.

For each target build two residuals (R=0.8 px and R=1.5 px apertures):
  (i) inner-pair mean curve removed: phase median in 400 bins per sector;
  (ii) a running-median baseline (1.2 day window) removed.
Then scan boxcar windows and list events that appear in both apertures.
Random-time fakes give the empirical false-alarm rate.
"""
from __future__ import annotations
import json, pathlib
import numpy as np, pandas as pd
from scipy.ndimage import median_filter

TEAM = pathlib.Path(__file__).resolve().parent
LC = TEAM / "cache" / "kill_two_more" / "lc" / "aperture_lc_multiradius.csv"
TARGETS = {
    396654438: dict(P=1.57099, hlist=(0.05, 0.08, 0.12),
                    claimed=(2372.25, 3089.39, 4093.25)),
    170740143: dict(P=2.1513777, hlist=(0.05, 0.08, 0.12),
                    claimed=(1711.89,)),
}
AP1, AP2 = "f08", "f15"


def residuals(d, tic, P, nb=400, med_half=0.6):
    z = d[(d.tic == tic) & d.good].copy().reset_index(drop=True)
    out = {}
    for col in (AP1, AP2):
        z["n" + col] = z[col] / z.groupby("sector")[col].transform("median")
        y = z["n" + col].values.copy()
        ph = ((z.t.values / P) % 1.0)
        bi = np.clip((ph * nb).astype(int), 0, nb - 1)
        for s in z.sector.unique():
            m = z.sector.values == s
            med = np.array([np.median(y[m & (bi == b)])
                            if (m & (bi == b)).any() else np.nan for b in range(nb)])
            ok = np.isfinite(med)
            med = np.interp(np.arange(nb), np.where(ok)[0], med[ok], period=nb)
            y[m] -= med[bi[m]]
            y[m] -= np.median(y[m])
            tt = z.t.values[m]
            o = np.argsort(tt)
            yy = y[m]
            cad = np.median(np.diff(np.sort(tt)))
            size = int(round(2 * med_half / cad)) | 1
            base = median_filter(yy[o], size=max(size, 3), mode="nearest")
            yy2 = yy.copy(); yy2[o] = yy[o] - base; y[m] = yy2
        out[col] = y
    return z, out


def box_stats(z, y, hs):
    """best z/depth across widths at each sample; same-sector windows only."""
    n = len(z)
    bz = np.full(n, np.nan); bd = np.full(n, np.nan); bh = np.full(n, np.nan)
    t = z.t.values; sec = z.sector.values
    for s in z.sector.unique():
        ii = np.where(sec == s)[0]
        ts = t[ii]; ys = y[ii]
        sig = 1.4826 * np.median(np.abs(ys - np.median(ys))) + 1e-12
        cs = np.concatenate([[0.0], np.cumsum(ys)])
        for h in hs:
            lo = np.searchsorted(ts, ts - h, side="left")
            hi = np.searchsorted(ts, ts + h, side="right")
            cnt = (hi - lo).astype(float)
            summ = cs[hi] - cs[lo]
            dep = -summ / np.maximum(cnt, 1)
            zz = dep * np.sqrt(cnt) / sig
            take = (cnt >= 2) & (~np.isfinite(bz[ii]) | (zz > bz[ii]))
            bz[ii[take]] = zz[take]; bd[ii[take]] = dep[take]; bh[ii[take]] = h
    return bz, bd, bh


def main():
    d = pd.read_csv(LC)
    all_events = []
    summary = {}
    for tic, cfg in TARGETS.items():
        P = cfg["P"]; hs = cfg["hlist"]
        z, res = residuals(d, tic, P)
        st = {}
        for col in (AP1, AP2):
            st[col] = box_stats(z, res[col], hs)
        z["z1"], z["d1"], z["h1"] = st[AP1]
        z["z2"], z["d2"], z["h2"] = st[AP2]
        tmin = z.groupby("sector").t.transform("min")
        tmax = z.groupby("sector").t.transform("max")
        z["edge"] = (z.t - tmin < 0.15) | (tmax - z.t < 0.15)
        ok = (~z.edge)

        # event candidates: both apertures significant and each substantial
        cand = z[ok & (z.z1 >= 5) & (z.d1 >= 0.01) & (z.z2 >= 4) & (z.d2 >= 0.008)]
        cand = cand.sort_values("z1", ascending=False)
        used = np.zeros(len(z), bool); events = []
        for i, row in cand.iterrows():
            if used[i]:
                continue
            events.append(row)
            used |= np.abs(z.t.values - row.t) < 0.30
        ev = pd.DataFrame(events)
        ev["tic"] = tic
        for _, q in ev.iterrows():
            all_events.append(dict(tic=tic, t=float(q.t), sector=int(q.sector), nwindows=0,
                                   z_small=float(q.z1), z_medium=float(q.z2),
                                   depth_small=float(q.d1), depth_medium=float(q.d2),
                                   half_small=float(q.h1), half_medium=float(q.h2)))
        st["n_events"] = int(len(ev))

        # evaluate the claimed times (nearest sample)
        claimed_rows = []
        for tt in cfg["claimed"]:
            i = int(np.argmin(np.abs(z.t.values - tt)))
            claimed_rows.append(dict(tic=tic, t_claimed=float(tt), t_nearest=float(z.t.values[i]),
                                     z_small=float(z.z1[i]), z_medium=float(z.z2[i]),
                                     depth_small=float(z.d1[i]), depth_medium=float(z.d2[i]),
                                     half_small=float(z.h1[i]), half_medium=float(z.h2[i]),
                                     sector=int(z.sector.values[i])))
        st["claimed"] = claimed_rows

        # random-time fakes: same number of draws as events *500, sampled
        # uniformly over the good data points (so the incidence per unit
        # observing time is approximately honoured); joint statistic min(z1,z2)
        # random times away from the kept dip events (otherwise the fake
        # sample would include the events themselves)
        hitmask = np.zeros(len(z), bool)
        for _, q in ev.iterrows():
            hitmask |= np.abs(z.t.values - q.t) < 0.40
        pool = np.where(~hitmask)[0]
        rng = np.random.default_rng(20261226 + tic)
        M = 5000
        idx = rng.choice(pool, size=M, replace=True)
        zmin = np.minimum(z.z1.values[idx], z.z2.values[idx])
        dmin = np.minimum(z.d1.values[idx], z.d2.values[idx])
        fire = (zmin >= 5) & (dmin >= 0.01)
        # empirical p for the strongest event and for the claimed windows
        joint_ev = float(np.minimum(ev.z1.values, ev.z2.values).max()) if len(ev) else np.nan
        st["fake_fire_rate"] = float(fire.mean())
        st["fake_max_joint_z"] = float(np.nanmax(zmin))
        st["fake_q99_joint_z"] = float(np.nanquantile(zmin, 0.99))
        st["event_p"] = []
        for _, q in ev.iterrows():
            jz = float(min(q.z1, q.z2))
            p = (1 + int(np.sum(zmin >= jz))) / (1 + M)
            st["event_p"].append(dict(t=float(q.t), joint_z=jz, p=float(p)))
        for c in claimed_rows:
            jz = float(min(c["z_small"], c["z_medium"]))
            c["joint_z"] = jz
            c["p_random"] = float((1 + int(np.sum(zmin >= jz))) / (1 + M))
        summary[tic] = st
        print("\nTIC", tic, "n events", len(ev))
        print(ev[["t", "sector", "z1", "z2", "d1", "d2", "h1", "h2"]].round(3).to_string(index=False))
        print("fake fire rate", round(st["fake_fire_rate"], 4),
              "fake q99 joint z", round(st["fake_q99_joint_z"], 2),
              "fake max", round(st["fake_max_joint_z"], 2))
        print("claimed:")
        for c in claimed_rows:
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()})

    pd.DataFrame(all_events).to_csv(TEAM / "kill_two_more_events.csv", index=False)
    (TEAM / "kill_two_more_events_summary.json").write_text(
        json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print("WROTE kill_two_more_events.csv / summary.json")


if __name__ == "__main__":
    main()
