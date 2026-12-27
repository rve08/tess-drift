"""TESS sector-folded eclipse timings for the five dark-third candidates."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits

import timing_core as tc
from dark_five_gaia_clock import predicted_delay

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "dark_five"
DER = TEAM / "cache" / "gaia_194"


def read_tess(fp):
    with fits.open(fp, memmap=False) as h:
        d = h[1].data
        names = d.names
        if "PDCSAP_FLUX" in names:
            fcol, ecol = "PDCSAP_FLUX", "PDCSAP_FLUX_ERR"
        elif "DET_FLUX" in names and "DET_FLUX_ERR" in names:
            fcol, ecol = "DET_FLUX", "DET_FLUX_ERR"
        else:
            fcol, ecol = "SAP_FLUX", "SAP_FLUX_ERR"
        t = np.array(d["TIME"], float)
        f = np.array(d[fcol], float)
        e = np.array(d[ecol], float)
        q = np.array(d["QUALITY"], int)
        sec = int(h[0].header.get("SECTOR", -1))
    m = (q == 0) & np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (f > 0) & (e > 0)
    if m.sum() < 100:
        return sec, None, None, None, f"only {m.sum()} finite quality-zero points"
    med = np.median(f[m])
    y = f[m] / med - 1
    if fcol == "DET_FLUX":
        # QLP's DET_FLUX_ERR is a constant 0.15 fractional placeholder; use
        # the robust point-to-point scatter instead (the total MAD includes
        # the eclipses and is also ~0.15).
        ts = t[m]
        yy = y
        dt = np.diff(ts)
        good_dt = np.isfinite(dt) & (dt > 0.5 * np.median(dt)) & (dt < 1.5 * np.median(dt))
        scatter = 1.4826 * np.median(np.abs(np.diff(yy)[good_dt])) / np.sqrt(2.0)
        ee = np.full(len(y), scatter)
        ee = np.maximum(ee, 0.002)
    else:
        ee = e[m] / med
    return sec, t[m], y, ee, ""


def measure_star(row, files):
    sid = str(row.source_id)
    P = float(row.eb_pair_period_d)
    # Convert Gaia reference epoch (days since J2010.0) to BTJD.
    t0 = float(row.eb_reference_time) + float(row.eb_primary_phase) * P - 1802.5
    half = float(np.clip(0.55 * max(float(row.eb_primary_duration),
                                    float(row.eb_secondary_duration) if np.isfinite(row.eb_secondary_duration) else 0),
                         0.05, 0.20))
    R = tc.search_radius(half)
    nphase = tc.n_phase_bins(half)
    data, dets, diag = {}, {}, []
    for fp in files:
        try:
            sec, t, y, e, msg = read_tess(fp)
        except Exception as exc:
            diag.append(dict(tic=row.tic, sector=-1, ok=False, reason=f"read {exc}")); continue
        if t is None:
            diag.append(dict(tic=row.tic, sector=sec, ok=False, reason=msg)); continue
        if len(t) < 200:
            diag.append(dict(tic=row.tic, sector=sec, ok=False, reason=f"only {len(t)} points")); continue
        det = tc.detect_dips(t, y, t0, P, half, nphase)
        if det is None:
            diag.append(dict(tic=row.tic, sector=sec, ok=False, reason="no dip")); continue
        data[sec] = (t, y, e)
        dets[sec] = det
        diag.append(dict(tic=row.tic, sector=sec, ok=True, p_phase=det["p_phase"],
                         p_prom=det["p_prom"], s_phase=det.get("s_phase"),
                         primary_snr=det.get("primary_snr"), secondary_snr=det.get("secondary_snr"),
                         sec_detected=det.get("sec_detected")))
    if not data:
        return dict(status="no usable TESS sectors", diag=diag), []
    sec_ds = [float(tc.wrap(dets[s]["s_phase"] - dets[s]["p_phase"])) for s in data
              if dets[s].get("sec_detected")]
    qglobal = tc.circular_median_phase(sec_ds) if len(sec_ds) >= 2 else None
    profiles = {}
    for s in data:
        t, y, e = data[s]; det = dets[s]
        p_phase = det["p_phase"]
        s_mask = float(tc.wrap(p_phase + (qglobal if qglobal is not None else 0.5)))
        try:
            yd, _ = tc.time_detrend(t, y, e, t0, P, [p_phase, s_mask], half, degree=3, gap=0.5)
            prof = tc.phase_bins(t, yd, e, t0, P, nphase)
            if len(prof) < 30:
                raise ValueError(f"only {len(prof)} bins")
            ph, rr, ww, base, rms = tc.subtract_fourier(prof, [p_phase, s_mask], half, order=3)
            profiles[s] = (ph, rr, ww)
        except Exception as exc:
            diag.append(dict(tic=row.tic, sector=s, ok=False, reason=f"prepare {exc}"))
    if not profiles:
        return dict(status="no usable TESS profiles", diag=diag), []
    p_init = {s: dets[s]["p_phase"] for s in profiles}
    try:
        pres, _ = tc.measure_type(profiles, 0.0, p_init, half, R)
    except Exception as exc:
        return dict(status=f"measure_type failed {exc}", diag=diag), []
    sres = None
    if qglobal is not None and len(sec_ds) >= 2:
        s_init = {}
        for s in profiles:
            det = dets[s]
            if det.get("sec_detected"):
                s_init[s] = float(tc.wrap(det["s_phase"] - qglobal))
            else:
                s_init[s] = float(det["p_phase"])
        try:
            sres, _ = tc.measure_type(profiles, float(qglobal), s_init, half, R)
        except Exception as exc:
            diag.append(dict(tic=row.tic, sector=-1, ok=False, reason=f"secondary {exc}"))
    rows = []
    for kind, results in (("p", pres), ("s", sres)):
        if not results:
            continue
        for s, rr in results.items():
            if not rr.get("ok"):
                continue
            err_s = float(rr["err_phase"] * P * 86400.0)
            if not np.isfinite(err_s) or err_s <= 0:
                continue
            total_phase = float(rr["total_phase"])
            t = data[s][0]
            tmid = float(np.median(t))
            n = int(round((tmid - t0) / P - total_phase))
            tm = float(t0 + (n + total_phase) * P)
            if not (t.min() - P < tm < t.max() + P):
                continue
            # measured O-C in seconds relative to t0 (a constant offset is allowed
            # later); use integer cycle n from the observed representative epoch.
            oc = (tm - (t0 + n * P)) * 86400.0
            rows.append(dict(source_id=sid, tic=int(row.tic), sector=int(s),
                             kind=kind, t_btjd=tm, cycle=n, oc_s=oc, err_s=err_s,
                             n_eclipses=int(rr.get("ndata", 0)), total_phase=total_phase,
                             chi2=float(rr.get("chi2", np.nan)), ndata=int(rr.get("ndata", 0))))
    return dict(status="ok", n_sectors=len(data), n_sec_detected=len(sec_ds),
                half=half, qglobal=qglobal, n_primary=len(rows), diag=diag), rows


def main():
    d = pd.read_csv(DER / "gaia_194_derived.csv", dtype={"source_id": str})
    ticmap = pd.read_csv(DER / "dark_five_tic.csv", dtype={"source_id": str})
    d = d[d.rank_new.isin([2, 4, 5, 6, 9])].merge(ticmap[["source_id", "tic"]], on="source_id", how="left")
    orb = pd.read_csv(DER / "vimo_orbits.csv", dtype={"source_id": str})
    d = d.merge(orb[["source_id", "t_periastron"]], on="source_id", how="left")
    sel = pd.read_csv(CACHE / "tess_selected.csv")
    allrows, statuses, diags = [], [], []
    for _, row in d.iterrows():
        files = [CACHE / "tess" / fn for fn in sel.loc[sel.tic == int(row.tic), "filename"]]
        files = [f for f in files if f.exists()]
        if not files:
            statuses.append(dict(source_id=row.source_id, tic=int(row.tic), status="no TESS files"))
            continue
        st, rows = measure_star(row, files)
        st["source_id"] = row.source_id; st["tic"] = int(row.tic)
        statuses.append(st); diags.extend(st.get("diag", []))
        allrows.extend(rows)
        print(row.source_id, row.tic, st.get("status"), st.get("n_sectors"), st.get("n_primary"), flush=True)
    pd.DataFrame(statuses).to_csv(CACHE / "tess_clock_status.csv", index=False)
    pd.DataFrame(allrows).to_csv(CACHE / "tess_clock_times.csv", index=False)
    pd.DataFrame(diags).to_csv(CACHE / "tess_clock_diagnostics.csv", index=False)
    print("rows", len(allrows), "statuses", statuses)


if __name__ == "__main__":
    main()
