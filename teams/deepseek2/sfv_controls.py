"""64-ds2-a: controls (16 stars) — single faint Gaia visits and known-dip matching."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import sfv_lib as L

TEAM = L.TEAM
OUT = L.OUT


def build_controls():
    c = pd.read_csv(TEAM.parent / "claude" / "chat2" / "third_star_eclipses.csv")
    h = pd.read_csv(TEAM.parent / "claude" / "chat2" / "third_star_hits.csv")
    cn = {r.tic: r for _, r in c.iterrows()}
    hn = {r.tic: r for _, r in h.iterrows()}
    orb = pd.read_csv(OUT / "controls_orbit.csv")
    eb = pd.read_csv(OUT / "controls_eb.csv").set_index("source_id")
    rows = []
    for tic in L.CONTROLS:
        sid = L.GAIA[tic]
        g = orb[orb.source_id == sid].copy()
        if tic in hn:
            P0 = float(hn[tic].outer_lap_d); pp = float(hn[tic].pair_lap_d); otype = None
        elif tic in cn:
            P0 = float(cn[tic].outer_lap_d); pp = float(cn[tic].pair_lap_d); otype = cn[tic].orbit_type
        else:
            P0 = None; pp = None; otype = None
        if P0 is not None:
            gg = g[g.solution_type == otype] if otype is not None and (g.solution_type == otype).any() else g
            row = gg.iloc[np.argmin(np.abs(gg.period.values - P0))]
            if abs(row.period - P0) > 0.01 * P0 + 0.2:
                print("WARN period mismatch", tic, P0, row.period, row.solution_type)
        else:
            row = g.iloc[np.argmax(g.period.values)]
            P0 = float(row.period)
        if (row.solution_type in ("EclipsingBinary", "SB1")) and len(g) > 1 and g.period.max() > 5 * row.period:
            # picked a pair-period row by accident: use the longest-period row
            row = g.iloc[np.argmax(g.period.values)]
        pp_eb = 1.0 / float(eb.loc[sid, "frequency"]) if sid in eb.index else np.nan
        if pp is None:
            pp = pp_eb
        rows.append(dict(tic=tic, gaia_dr4=sid, P=float(row.period), e=float(row.eccentricity) if pd.notna(row.eccentricity) else 0.0,
                         omega_deg=float(row.arg_periastron) if pd.notna(row.arg_periastron) else 0.0,
                         Tp_btjd=float(row.t_periastron) + 936.875, orbit_type=row.solution_type,
                         period_error=row.period_error if "period_error" in row else np.nan,
                         t_periastron_error=row.t_periastron_error if "t_periastron_error" in row else np.nan,
                         eccentricity_error=row.eccentricity_error if "eccentricity_error" in row else np.nan,
                         arg_periastron_error=row.arg_periastron_error if "arg_periastron_error" in row else np.nan,
                         correlations=row.correlations if "correlations" in row else np.nan,
                         pair_lap_d=pp, pair_lap_eb_d=pp_eb, G=float(cn[tic].G) if tic in cn else np.nan))
    return pd.DataFrame(rows)


def known_dips():
    dips = json.load(open(TEAM.parent / "claude" / "chat2" / "data" / "third_star_dips.json"))
    h = pd.read_csv(TEAM.parent / "claude" / "chat2" / "third_star_hits.csv")
    out = {}
    for tic in L.CONTROLS:
        lst = []
        q = [x for x in dips if str(x["tic"]) == str(tic) and x["d"] >= 0.015 and x.get("crowd", 0) <= 2]
        for x in q:
            lst.append(dict(t=float(x["t"]), L=float(x["L"]), src="dips", d=float(x["d"]), z=float(x["z"])))
        if tic in set(h.tic):
            s = str(h.loc[h.tic == tic, "dip_times_btjd"].iloc[0])
            s = s.split("+")[0]
            tt = [float(v) for v in s.replace(",", " ").split() if v.replace(".", "", 1).replace("-", "", 1).isdigit()]
            for t in tt:
                near = [x for x in lst if abs(x["t"] - t) < 0.06]
                if near:
                    continue
                j = [x for x in dips if str(x["tic"]) == str(tic) and abs(x["t"] - t) < 0.06]
                Lh = float(j[0]["L"]) if j else None
                lst.append(dict(t=t, L=Lh, src="hits", d=np.nan, z=np.nan))
        # dedupe
        dd = {}
        for x in lst:
            dd.setdefault(round(x["t"], 2), x)
        out[tic] = sorted(dd.values(), key=lambda x: x["t"])
    return out


def main():
    meta = build_controls()
    meta.to_csv(OUT / "sfv_controls_meta.csv", index=False)
    print(meta.drop(columns=["correlations"]).round(3).to_string())
    kd = known_dips()
    rng = np.random.default_rng(20261226)
    summary = []
    allfaint = []
    for _, m in meta.iterrows():
        tic = int(m.tic); sid = int(m.gaia_dr4)
        st = L.load_epoch(sid)
        df, f = L.faint_visits(st, float(m.pair_lap_d), float(m.Tp_btjd))
        if df is None:
            print("SKIP", tic, "too few visits", len(st["t"]), flush=True)
            summary.append(dict(tic=tic, n_vis=len(st["t"]), n_faint=0, n_clean=0, n_flagged=0,
                                n_on_dip=0, n_on_dip_clean=0, n_in_lineup=0))
            continue
        orow = pd.Series(dict(period=m.P, eccentricity=m.e, arg_periastron=m.omega_deg,
                              t_periastron=m.Tp_btjd - 936.875, period_error=m.period_error,
                              t_periastron_error=m.t_periastron_error, eccentricity_error=m.eccentricity_error,
                              arg_periastron_error=m.arg_periastron_error, correlations=m.correlations,
                              solution_type=m.orbit_type))
        P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
        dips = kd[tic]
        ud = np.array([np.degrees((L.nu_of(np.array([x["t"]]), P, e, Tp)[0] + om) % (2 * np.pi)) for x in dips])
        for i, r in f.iterrows():
            t = float(r.t_btjd)
            best = None
            for x, uu in zip(dips, ud):
                tb = float(L.conj_time(np.radians(uu), P, e, om, Tp))
                tp = tb + np.round((t - tb) / P) * P
                dt = abs(t - tp)
                tol = max((x["L"] / 24.0 / 2.0) if x["L"] else 0.5, 0.25)
                ok = dt <= tol
                if best is None or dt < best[0]:
                    best = (dt, ok, x, uu, tp, tol)
            u, tc, sig, du90, du270, use270 = L.phase_geometry(np.array([t]), P, e, om, Tp,
                                                                 Pd, ed, omd, Tpd)
            inw = bool(abs(t - tc[0]) < 2 * sig[0] + 0.5)
            rec = dict(tic=tic, gaia_dr4=sid, t_btjd=t, warning=bool(r.warning), res_g=float(r.res_g),
                       res_bp=float(r.res_bp), res_rp=float(r.res_rp), s_g=float(r.s_g),
                       s_bp=float(r.s_bp), s_rp=float(r.s_rp), sig_g=float(r.res_g / r.s_g),
                       u_deg=float(u[0]), du90=float(du90[0]), du270=float(du270[0]),
                       dt_lineup_d=float(t - tc[0]), sigma_tc_d=float(sig[0]), in_lineup=inw,
                       nearest_dip_t=float(best[2]["t"]), nearest_dip_src=best[2]["src"],
                       nearest_dip_L_h=best[2]["L"] if best[2]["L"] is not None else np.nan,
                       dt_known_dip_d=float(best[0]), on_known_dip=bool(best[1]),
                       tol_known_d=float(best[5]))
            allfaint.append(rec)
        fdf = pd.DataFrame([r for r in allfaint if r["tic"] == tic])
        onclean = fdf[(~fdf.warning) & fdf.on_known_dip] if len(fdf) else fdf
        summary.append(dict(tic=tic, n_vis=len(st["t"]), n_faint=len(fdf),
                            n_clean=int((~fdf.warning).sum()) if len(fdf) else 0,
                            n_flagged=int(fdf.warning.sum()) if len(fdf) else 0,
                            n_on_dip=int(fdf.on_known_dip.sum()) if len(fdf) else 0,
                            n_on_dip_clean=len(onclean),
                            n_in_lineup=int(fdf.in_lineup.sum()) if len(fdf) else 0,
                            n_known_dips=len(dips)))
        print("CTRL", tic, "nvis", len(st["t"]), "faint", len(fdf), "clean", int((~fdf.warning).sum()) if len(fdf) else 0,
              "on_dip", int(fdf.on_known_dip.sum()) if len(fdf) else 0, "on_dip_clean", len(onclean),
              "lineup", int(fdf.in_lineup.sum()) if len(fdf) else 0, flush=True)
        if len(fdf):
            print(fdf[["t_btjd", "warning", "res_g", "res_bp", "res_rp", "s_g", "sig_g",
                       "dt_known_dip_d", "on_known_dip", "dt_lineup_d", "in_lineup"]].round(4).to_string(), flush=True)
    sumdf = pd.DataFrame(summary)
    sumdf.to_csv(OUT / "sfv_controls_summary.csv", index=False)
    fdf = pd.DataFrame(allfaint)
    fdf.to_csv(OUT / "sfv_controls_faint_visits.csv", index=False)
    print("\nSUMMARY\n", sumdf.to_string())
    print("\nstars with >=1 faint visit on known dip (all / clean):",
          int((sumdf.n_on_dip > 0).sum()), int((sumdf.n_on_dip_clean > 0).sum()), "of", len(sumdf))


if __name__ == "__main__":
    main()
