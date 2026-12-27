"""64-ds2-a: search all 201 unsearched EDGE stars with outer lap <300 d for single faint
Gaia visits (rule: RULE_single_faint_visits.md, written before these data were opened)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import sfv_lib as L

TEAM = L.TEAM
OUT = L.OUT
NFAKE = 10000


def fake_pvalue(u_f, sig_f, P, n_trials, rng):
    """u_f, sig_f for the clean faint visits of one star (degrees / days)."""
    duthr = 360.0 * (2 * sig_f + 0.5) / P

    def inwin(u):
        d90 = np.abs((u - 90 + 180) % 360 - 180)
        d270 = np.abs((u - 270 + 180) % 360 - 180)
        return (d90 < duthr) | (d270 < duthr)

    obs = int(inwin(u_f).sum())
    cnt = np.zeros(n_trials, int)
    for j in range(n_trials):
        sh = rng.uniform(0, 360)
        cnt[j] = int(inwin((u_f + sh) % 360).sum())
    p = (1.0 + float((cnt >= obs).sum())) / (1.0 + n_trials)
    return p, obs, cnt


def main():
    dates = pd.read_csv(OUT / "gaia_dates_1554.csv")
    orb = pd.read_csv(OUT / "nss_orbit_all.csv")
    sample = dates[dates.P < 300].sort_values("P").reset_index(drop=True)
    print("sample", len(sample), flush=True)
    rng = np.random.default_rng(20261226)
    rows = []
    stars = []
    for i, r in sample.iterrows():
        sid = int(r.gaia_dr4); tic = int(r.tic) if pd.notna(r.tic) else np.nan
        try:
            st = L.load_epoch(sid)
        except Exception as exc:  # noqa: BLE001
            print("ERR load", tic, repr(exc)[:120], flush=True)
            stars.append(dict(tic=tic, gaia_dr4=sid, P=r.P, G=r.G, tilt=r.tilt,
                              n_vis=0, error="load"))
            continue
        df, f = L.faint_visits(st, float(r.pair_lap_d), float(r.Tp_btjd))
        nvis = len(st["t"])
        if df is None:
            print("SKIP", tic, "visits", nvis, flush=True)
            stars.append(dict(tic=tic, gaia_dr4=sid, P=r.P, G=r.G, tilt=r.tilt,
                              n_vis=nvis, error="too_few"))
            continue
        # orbit row exactly as in tdates.py
        g = orb[orb.source_id == sid]
        gg = g[g.solution_type == r.orbit_type]
        if len(gg) == 0:
            gg = g
        if len(gg) == 0:
            stars.append(dict(tic=tic, gaia_dr4=sid, P=r.P, G=r.G, tilt=r.tilt, n_vis=nvis,
                              error="no_orbit"))
            continue
        orow = gg.iloc[np.argmin(np.abs(gg.period.values - r.P))]
        P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
        nf = len(f)
        star_rec = dict(tic=tic, gaia_dr4=sid, P=P, e=float(e), G=float(r.G), tilt=float(r.tilt),
                        pair_lap_d=float(r.pair_lap_d), n_vis=nvis, n_faint=int(nf),
                        n_clean=int((~f.warning).sum()) if nf else 0,
                        n_flagged=int(f.warning.sum()) if nf else 0,
                        E_expected=nvis * 2 * 1.0 / P)
        if nf:
            u, tc, sig, du90, du270, use270 = L.phase_geometry(f.t_btjd.values.astype(float), P, e, om, Tp,
                                                                 Pd, ed, omd, Tpd)
            f = f.copy()
            f["u_deg"] = u; f["du90"] = du90; f["du270"] = du270
            f["dt_lineup_d"] = f.t_btjd.values - tc
            f["sigma_tc_d"] = sig
            f["in_lineup"] = np.abs(f.dt_lineup_d.values) < (2 * sig + 0.5)
            f["in_lineup_strict"] = np.abs(f.dt_lineup_d.values) < 2 * sig
            f["p_fake"] = np.nan
            f["p_fake_clean"] = np.nan
            f["sig_g"] = f.res_g / f.s_g
            # addendum 2: fakes / primary list for ALL faint visits (clean + flagged)
            pf, obs, cnt = fake_pvalue(f.u_deg.values, f.sigma_tc_d.values, P, NFAKE, rng)
            f["p_fake"] = pf
            star_rec.update(p_fake=pf, n_in_lineup_all=int(f.in_lineup.sum()),
                            n_in_lineup_clean=0, max_sig_g=float(f.sig_g.max()))
            clean = f[~f.warning]
            if len(clean):
                pfc, obc, cntc = fake_pvalue(clean.u_deg.values, clean.sigma_tc_d.values, P, NFAKE, rng)
                f.loc[~f.warning, "p_fake_clean"] = pfc
                star_rec["p_fake_clean"] = pfc
                star_rec["n_in_lineup_clean"] = int(clean.in_lineup.sum())
            for j, (_, x) in enumerate(f.iterrows()):
                rec = dict(tic=tic, gaia_dr4=sid, G=float(r.G), P=P, e=float(e), tilt=float(r.tilt),
                           pair_lap_d=float(r.pair_lap_d), n_vis=nvis,
                           t_btjd=float(x.t_btjd), warning=bool(x.warning),
                           res_g=float(x.res_g), res_bp=float(x.res_bp), res_rp=float(x.res_rp),
                           s_g=float(x.s_g), s_bp=float(x.s_bp), s_rp=float(x.s_rp),
                           sig_g=float(x.sig_g), u_deg=float(x.u_deg), du90=float(x.du90),
                           du270=float(x.du270), dt_lineup_d=float(x.dt_lineup_d),
                           sigma_tc_d=float(x.sigma_tc_d), in_lineup=bool(x.in_lineup),
                           in_lineup_strict=bool(x.in_lineup_strict),
                           p_fake=float(x.p_fake) if pd.notna(x.p_fake) else np.nan,
                           p_fake_clean=float(x.p_fake_clean) if pd.notna(x.p_fake_clean) else np.nan)
                rows.append(rec)
        else:
            star_rec.update(p_fake=np.nan, p_fake_clean=np.nan, n_in_lineup_all=0,
                            n_in_lineup_clean=0, max_sig_g=np.nan)
        stars.append(star_rec)
        if (i + 1) % 20 == 0:
            pd.DataFrame(stars).to_csv(OUT / "sfv_search_stars_partial.csv", index=False)
            pd.DataFrame(rows).to_csv(OUT / "sfv_search_visits_partial.csv", index=False)
            print(i + 1, len(sample), "faint visits", len(rows), "stars with faint",
                  sum(1 for s in stars if s.get("n_faint", 0) > 0), flush=True)
    sd = pd.DataFrame(stars)
    vd = pd.DataFrame(rows)
    sd.to_csv(OUT / "sfv_search_stars.csv", index=False)
    vd.to_csv(TEAM / "single_faint_visits.csv", index=False)
    print("done stars", sd.shape, "visits", vd.shape, flush=True)
    print("expected total dip visits", float(sd.E_expected.sum()), flush=True)
    print("faint visits", len(vd), "clean", int((~vd.warning).sum()) if len(vd) else 0, flush=True)
    if len(vd):
        print(vd.sort_values(["in_lineup", "sig_g"], ascending=[False, False]).head(30).round(3).to_string())
    print(sd.sort_values("p_fake").head(20).round(3).to_string())


if __name__ == "__main__":
    main()
