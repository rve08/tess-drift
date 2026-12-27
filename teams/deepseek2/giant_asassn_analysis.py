"""37-ds2-a-giant-candidate: pre-registered ASAS-SN tests.

Implements RULE_giant_candidate.md exactly (no thresholds changed after data).
"""
import json
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant"
RNG = np.random.default_rng(20261226)

STARS = {
    "C": dict(source_id="5593826360487373696", P=299.1096473811832,
              T=1066.9315845819356, w=0.0594, fade_mag=0.03, amp_min=0.03),
    "W": dict(source_id="3051609624280753664", P=308.42112979300754,
              T=944.38583502702, w=0.0328, fade_mag=0.015, amp_min=0.015),
}
NB = 2000


def boot_median_diff(a, b, rng=RNG, nboot=NB):
    """median(a) - median(b) and bootstrap standard error."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    if len(a) == 0 or len(b) == 0:
        return np.nan, np.nan
    d = np.median(a) - np.median(b)
    ia = rng.integers(0, len(a), size=(nboot, len(a)))
    ib = rng.integers(0, len(b), size=(nboot, len(b)))
    dd = np.median(a[ia], axis=1) - np.median(b[ib], axis=1)
    return float(d), float(np.std(dd, ddof=1))


def get_band(d, band):
    z = d[(d.band == band) & (d.detected == 1) & np.isfinite(d.mag)].copy()
    z["t"] = z.bjd.to_numpy(float) - 2457000.0
    return z.reset_index(drop=True)


def stats_for_band(z, P, T, w):
    t = z.t.to_numpy(); m = z.mag.to_numpy(); e = z.mag_err.to_numpy()
    ph = ((t - T) / P + 0.5) % 1 - 0.5
    iw = np.abs(ph) <= w
    ow = np.abs(ph) > 2 * w
    res = dict(n=len(z), n_in=int(iw.sum()), n_out=int(ow.sum()),
               tmin=float(t.min()), tmax=float(t.max()))
    d, se = boot_median_diff(m[iw], m[ow])
    res.update(delta=d, se=se, sn=float(d / se) if se > 0 else np.nan,
               med_in=float(np.median(m[iw])) if iw.sum() else np.nan,
               med_out=float(np.median(m[ow])) if ow.sum() else np.nan,
               std_out=float(np.std(m[ow])) if ow.sum() else np.nan,
               mad_out=float(1.4826 * np.median(np.abs(m[ow] - np.median(m[ow])))) if ow.sum() else np.nan)
    # sensitivity with mag_err < 0.15
    g = e < 0.15
    d2, se2 = boot_median_diff(m[iw & g], m[ow & g])
    res.update(delta_errlt015=d2, se_errlt015=se2,
               n_in_errlt015=int((iw & g).sum()), n_out_errlt015=int((ow & g).sum()))
    return ph, iw, ow, res


def per_lap(z, ph, P, T, w, fade_mag, min_in):
    t = z.t.to_numpy(); m = z.mag.to_numpy()
    k = np.round((t - T) / P).astype(int)
    rows = []
    for kk in sorted(set(k)):
        s = k == kk
        iw = s & (np.abs(ph) <= w)
        ow = s & (np.abs(ph) > 2 * w)
        if iw.sum() < min_in or ow.sum() < 5:
            continue
        d, se = boot_median_diff(m[iw], m[ow])
        rows.append(dict(lap=int(kk), n_in=int(iw.sum()), n_out=int(ow.sum()),
                         delta=float(d), se=float(se), sn=float(d / se) if se > 0 else np.nan,
                         t_in_mid=float(np.median(t[iw])),
                         faded=bool(d > fade_mag and d / se >= 1 if se > 0 else False)))
    return rows


def per_camera(z, ph, w, min_in=2):
    rows = []
    for cam, q in z.groupby("camera"):
        m = q.mag.to_numpy()
        p = ph[q.index.to_numpy()]
        iw = np.abs(p) <= w
        ow = np.abs(p) > 2 * w
        if iw.sum() < min_in or ow.sum() < 3:
            continue
        d, se = boot_median_diff(m[iw], m[ow])
        rows.append(dict(camera=str(cam), n=len(q), n_in=int(iw.sum()), n_out=int(ow.sum()),
                         delta=float(d), se=float(se), sn=float(d / se) if se > 0 else np.nan))
    return rows


def wrong_lap(t, m, P, T, w, n_trials=1000, n_centres=200):
    """1000 wrong periods, each scanning n_centres box phases; return maxima and best periods."""
    trials = []
    while len(trials) < n_trials:
        p = float(np.exp(RNG.uniform(np.log(50.0), np.log(2000.0))))
        bad = min(abs(p - P), abs(p - P / 2), abs(p - 2 * P)) / P < 0.05
        if not bad:
            trials.append(p)
    centres = (np.arange(n_centres) + 0.5) / n_centres - 0.5
    maxd = np.empty(n_trials); maxsn = np.empty(n_trials); bestc = np.empty(n_trials)
    for j, p in enumerate(trials):
        ph = ((t - T) / p + 0.5) % 1 - 0.5
        best = (-np.inf, np.nan)
        for c in centres:
            iw = np.abs(((ph - c + 0.5) % 1) - 0.5) <= w
            ow = np.abs(((ph - c + 0.5) % 1) - 0.5) > 2 * w
            if iw.sum() < 3 or ow.sum() < 10:
                continue
            d = np.median(m[iw]) - np.median(m[ow])
            if d > best[0]:
                best = (d, c)
        maxd[j] = best[0]; bestc[j] = best[1]
    return np.array(trials), maxd, bestc


def phase_rotation(t, m, P, T, w, n_trials=1000):
    ph = ((t - T) / P + 0.5) % 1 - 0.5
    out = np.empty(n_trials)
    for j in range(n_trials):
        c = RNG.uniform(-0.5, 0.5)
        u = ((ph - c + 0.5) % 1) - 0.5
        iw = np.abs(u) <= w
        ow = np.abs(u) > 2 * w
        if iw.sum() < 3 or ow.sum() < 10:
            out[j] = np.nan
        else:
            out[j] = np.median(m[iw]) - np.median(m[ow])
    return out


def rhythm(t, m, e, P, ow, amp_min):
    """Lomb-Scargle all and out-of-window; sinusoid at P on out-of-window; amplitudes."""
    try:
        from astropy.timeseries import LombScargle
    except Exception as ex:
        return {"error": repr(ex)}
    out = {}
    for label, sel in [("all", np.isfinite(t)), ("out", ow)]:
        tt, yy, ee = t[sel], m[sel], e[sel]
        if len(tt) < 10:
            continue
        good = np.isfinite(ee) & (ee > 0)
        ls = LombScargle(tt[good], yy[good], ee[good])
        freq, power = ls.autopower(minimum_frequency=1 / 2000.0, maximum_frequency=1 / 10.0,
                                   samples_per_peak=5)
        order = np.argsort(power)[::-1]
        peaks = []
        used = []
        for i in order:
            if any(abs(freq[i] - f) < 0.002 for f in used):
                continue
            used.append(freq[i])
            try:
                fap = float(ls.false_alarm_probability(power[i], method="baluev"))
            except Exception:
                fap = np.nan
            peaks.append(dict(period=float(1 / freq[i]), power=float(power[i]), fap=fap))
            if len(peaks) >= 5:
                break
        out[label] = dict(n=int(len(tt)), peaks=peaks)
    # sinusoid at P on out-of-window points
    tt, yy, ee = t[ow], m[ow], e[ow]
    good = np.isfinite(ee) & (ee > 0)
    tt, yy, ee = tt[good], yy[good], ee[good]
    if len(tt) > 10:
        A = np.c_[np.ones_like(tt), np.cos(2 * np.pi * tt / P), np.sin(2 * np.pi * tt / P)]
        wgt = 1 / ee
        q, *_ = np.linalg.lstsq(A * wgt[:, None], yy * wgt, rcond=None)
        r = yy - A @ q
        chi2 = float(np.sum((r / ee) ** 2)); n = len(yy)
        cov = np.linalg.pinv((A * wgt[:, None]).T @ (A * wgt[:, None])) * (chi2 / (n - 3))
        amp = float(np.hypot(q[1], q[2]))
        # sigma of amplitude from the two linear coefficients
        va = cov[1, 1]; vb = cov[2, 2]; cab = cov[1, 2]
        sig = np.sqrt((q[1] ** 2 * va + q[2] ** 2 * vb + 2 * q[1] * q[2] * cab) / max(q[1] ** 2 + q[2] ** 2, 1e-30))
        # constant-only chi2
        wm = np.average(yy, weights=1 / ee ** 2)
        chi20 = float(np.sum(((yy - wm) / ee) ** 2))
        out["sin_at_P_out"] = dict(n=int(n), amp=amp, sigma=float(sig), sn=float(amp / sig),
                                   chi2=chi2, chi2_const=chi20, dchi2=float(chi20 - chi2))
        ls = LombScargle(tt, yy, ee)
        pw = float(ls.power(1 / P))
        try:
            out["sin_at_P_out"]["ls_fap"] = float(ls.false_alarm_probability(pw, method="baluev"))
        except Exception:
            out["sin_at_P_out"]["ls_fap"] = np.nan
        out["sin_at_P_out"]["ls_power"] = pw
        out["out_rms"] = float(np.std(yy))
    out["amp_min"] = amp_min
    return out


def main():
    for tag, s in STARS.items():
        f = OUT / f"asassn_{tag}.csv"
        if not f.exists():
            print("MISSING", f)
            continue
        d = pd.read_csv(f, comment="#", low_memory=False)
        print("\n" + "=" * 70)
        print(tag, s["source_id"], "file", f.name, "rows", len(d))
        print("bands", d.band.value_counts().to_dict(), "detected", d.detected.value_counts().to_dict())
        allres = dict(source_id=s["source_id"], P=s["P"], T=s["T"], w=s["w"],
                      bands={}, per_lap={}, per_camera={}, nulls={}, rhythm={})
        t_all = None
        for band in sorted(d.band.dropna().unique()):
            z = get_band(d, band)
            if len(z) < 10:
                print("band", band, "too few", len(z)); continue
            ph, iw, ow, res = stats_for_band(z, s["P"], s["T"], s["w"])
            print(f"\n-- band {band}: n={res['n']} in={res['n_in']} out={res['n_out']} "
                  f"t {res['tmin']:.0f}-{res['tmax']:.0f}")
            print(f"   median_in {res['med_in']:.3f} median_out {res['med_out']:.3f} "
                  f"DELTA {res['delta']:+.4f} +- {res['se']:.4f}  SN {res['sn']:+.2f}")
            print(f"   out std {res['std_out']:.4f} mad {res['mad_out']:.4f}; "
                  f"err<.15: n_in {res['n_in_errlt015']} n_out {res['n_out_errlt015']} delta {res['delta_errlt015']:+.4f}+-{res['se_errlt015']:.4f}")
            allres["bands"][str(band)] = res
            min_in = 2 if tag == "C" else 1
            pl = per_lap(z, ph, s["P"], s["T"], s["w"], s["fade_mag"], min_in)
            allres["per_lap"][str(band)] = pl
            print(f"   per-lap covered {len(pl)}:")
            for r in pl:
                print(f"     lap {r['lap']:4d} nin {r['n_in']:2d} nout {r['n_out']:3d} "
                      f"delta {r['delta']:+.4f}+-{r['se']:.4f} sn {r['sn']:+.2f} "
                      f"{'FADED' if r['faded'] else ''}")
            pc = per_camera(z, ph, s["w"], min_in)
            allres["per_camera"][str(band)] = pc
            print("   per-camera:", [(r["camera"], r["n_in"], round(r["delta"], 4),
                                       round(r["sn"], 2)) for r in pc])
            wr = wrong_lap(z.t.to_numpy(), z.mag.to_numpy(), s["P"], s["T"], s["w"])
            trials, maxd, bestc = wr
            p_wrong = float(np.mean(maxd >= res["delta"]))
            pr = phase_rotation(z.t.to_numpy(), z.mag.to_numpy(), s["P"], s["T"], s["w"])
            p_rot = float(np.nanmean(pr >= res["delta"]))
            i_best = int(np.argmax(maxd))
            allres["nulls"][str(band)] = dict(p_wrong=p_wrong, p_rot=p_rot,
                                               maxd_p50=float(np.median(maxd)),
                                               maxd_p95=float(np.percentile(maxd, 95)),
                                               maxd_max=float(np.max(maxd)),
                                               best_wrong_period=float(trials[i_best]),
                                               best_wrong_Delta=float(maxd[i_best]),
                                               n_trials=len(trials),
                                               rot_p95=float(np.nanpercentile(pr, 95)),
                                               rot_max=float(np.nanmax(pr)))
            print(f"   NULL wrong-lap p={p_wrong:.3f} (maxD p50 {np.median(maxd):.4f} p95 {np.percentile(maxd,95):.4f} "
                  f"max {np.max(maxd):.4f}; best P {trials[i_best]:.1f} d D {maxd[i_best]:.4f}); "
                  f"phase-rotation p={p_rot:.3f} (p95 {np.nanpercentile(pr,95):.4f} max {np.nanmax(pr):.4f})")
            rh = rhythm(z.t.to_numpy(), z.mag.to_numpy(), z.mag_err.to_numpy(), s["P"], ow, s["amp_min"])
            allres["rhythm"][str(band)] = rh
            if "all" in rh:
                print("   LS all top:", [(round(p["period"], 1), round(p["power"], 4), round(p["fap"], 4))
                                         for p in rh["all"]["peaks"]])
            if "out" in rh:
                print("   LS out top:", [(round(p["period"], 1), round(p["power"], 4), round(p["fap"], 4))
                                         for p in rh["out"]["peaks"]])
            sa = rh.get("sin_at_P_out")
            if sa:
                print(f"   sinusoid at P on out: amp {sa['amp']:.4f} +- {sa['sigma']:.4f} "
                      f"SN {sa['sn']:.2f} dchi2 {sa['dchi2']:.1f} ls_power {sa.get('ls_power', np.nan):.4f}")
        # colour V vs g
        if allres["bands"].get("g") and allres["bands"].get("V"):
            dg = allres["bands"]["g"]["delta"]; dv = allres["bands"]["V"]["delta"]
            allres["colour"] = dict(delta_g=dg, delta_V=dv, diff=dg - dv,
                                    ratio=dv / dg if dg else np.nan)
            print(f"\nCOLOUR: Delta_g {dg:+.4f}, Delta_V {dv:+.4f}, g-V change {dg-dv:+.4f}, V/g {dv/dg if dg else np.nan:.2f}")
        (OUT / f"asassn_analysis_{tag}.json").write_text(json.dumps(allres, indent=1, default=float))
        print("saved", OUT / f"asassn_analysis_{tag}.json")


if __name__ == "__main__":
    main()
