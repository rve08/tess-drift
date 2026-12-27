"""Gaia outer-orbit line-up predictions and alignment fakes for 60-ds-a."""
from __future__ import annotations
import json, pathlib
import numpy as np, pandas as pd
from scipy.optimize import brentq

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_more"
TIC_FILES = {
    396654438: dict(src=OUT / "gaia_5786621090154074240_nss_two_body_orbit.csv",
                    P=143.45723506179175, Pe=0.26410452,
                    tper=-7.780887991399538, tpere=5.7446537,
                    e=0.42084216979295797, ee=0.020677943,
                    om=52.54075921222618, ome=3.5011458,
                    inc=90.7346139218881, ince=0.5,
                    parallax=0.844522, ra=214.684423, dec=-77.531612),
    170740143: dict(src=OUT / "gaia_2073575717651114752_nss_two_body_orbit.csv",
                    P=675.6726973103142, Pe=1.2781532,
                    tper=-4.64376807826568, tpere=6.2182965,
                    e=0.36684607076794856, ee=0.020677943,
                    om=169.79701124032653, ome=3.5011458,
                    inc=88.83557737448997, ince=0.51644534,
                    parallax=1.735430192100386, ra=298.409827, dec=40.156761),
}
EPOCH_BTJD = 936.875  # gaia_source.ref_epoch 2017.5
EVENTS = {396654438: [2372.256562, 3089.378827, 4093.248517,
                      2372.666281, 3089.779292, 4093.734655],
          170740143: [1711.8892]}
MIDPOINTS = {396654438: [0.5*(2372.256562+2372.666281),
                         0.5*(3089.378827+3089.779292),
                         0.5*(4093.248517+4093.734655)],
             170740143: [1711.8892]}


def make_nu(P, tp, e, om):
    def nu(t):
        t = np.asarray(t, float)
        M = 2 * np.pi * ((t - tp) / P)
        E = M.copy()
        for _ in range(40):
            E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2),
                              np.sqrt(1 - e) * np.cos(E / 2))
    return nu


def conjunctions(P, tp, e, om, tmin=1500, tmax=4300):
    """roots of cos(nu+om)=0 in [tmin,tmax]"""
    nu = make_nu(P, tp, e, om)
    grid = np.arange(tmin, tmax, 0.05)
    f = np.cos(nu(grid) + om)
    roots = []
    for i in range(len(grid) - 1):
        if f[i] * f[i + 1] < 0:
            try:
                roots.append(float(brentq(lambda z: np.cos(nu(z) + om),
                                          grid[i], grid[i + 1])))
            except Exception:
                pass
    return roots


def main():
    d = pd.read_csv(TEAM / "cache" / "kill_two_more" / "lc" / "aperture_lc_multiradius.csv")
    rng = np.random.default_rng(20261226)
    summary = {}
    pred_rows = []
    for tic, cfg in TIC_FILES.items():
        tp0 = EPOCH_BTJD + cfg["tper"]
        om_rad = np.deg2rad(cfg["om"])
        nom = conjunctions(cfg["P"], tp0, cfg["e"], om_rad)
        print("\nTIC", tic, "n nominal conjunctions", len(nom))
        # MC error for each nominal root (independent draws of P,tp,e,om)
        root_err = []
        for r in nom:
            vals = []
            for _ in range(800):
                Pp = rng.normal(cfg["P"], cfg["Pe"])
                tpp = EPOCH_BTJD + rng.normal(cfg["tper"], cfg["tpere"])
                ee = rng.normal(cfg["e"], cfg["ee"])
                oo = np.deg2rad(rng.normal(cfg["om"], cfg["ome"]))
                try:
                    rr = brentq(lambda z: np.cos(make_nu(Pp, tpp, ee, oo)(z) + oo),
                                r - 0.25 * Pp, r + 0.25 * Pp)
                    vals.append(rr)
                except Exception:
                    pass
            vals = np.array(vals)
            root_err.append((float(np.percentile(vals, 16)), float(np.percentile(vals, 84))))
        for r, (lo, hi) in zip(nom, root_err):
            pred_rows.append(dict(tic=tic, t_conj=float(r), lo16=lo, hi84=hi,
                                  sigma=float(0.5 * (hi - lo))))
        # event offsets and matching nominal root
        ev_res = []
        for ev in EVENTS[tic]:
            j = int(np.argmin(np.abs(np.array(nom) - ev)))
            sig = 0.5 * (root_err[j][1] - root_err[j][0])
            ev_res.append(dict(t_event=float(ev), t_conj=float(nom[j]),
                               delta=float(ev - nom[j]), sigma=float(sig),
                               z=float((ev - nom[j]) / sig)))
        # midpoints (double-dip centre)
        mid_res = []
        for ev in MIDPOINTS[tic]:
            j = int(np.argmin(np.abs(np.array(nom) - ev)))
            sig = 0.5 * (root_err[j][1] - root_err[j][0])
            mid_res.append(dict(t_mid=float(ev), t_conj=float(nom[j]),
                                delta=float(ev - nom[j]), sigma=float(sig),
                                z=float((ev - nom[j]) / sig)))
        # alignment fake: random observed-time samples and nearest conjunction
        # time-uniform random times in the observed coverage intervals
        gd = d[(d.tic == tic) & d.good]
        ints = [(float(g.t.min()), float(g.t.max())) for _, g in gd.groupby("sector")]
        lens = np.array([b - a for a, b in ints])
        pick = rng.choice(len(ints), size=20000, replace=True,
                          p=lens / lens.sum())
        rr_t = np.array([ints[j][0] + rng.random() * (ints[j][1] - ints[j][0])
                         for j in pick])
        nomarr = np.array(nom)
        dist = np.min(np.abs(rr_t[:, None] - nomarr[None, :]), axis=1)
        align = []
        for m in mid_res:
            p = float((1 + np.sum(dist <= abs(m["delta"]))) / (1 + len(rr_t)))
            # same-node alignment: restrict to the node parity of the matched root
            j = int(np.argmin(np.abs(nomarr - m["t_mid"])))
            same = nomarr[np.arange(len(nomarr)) % 2 == j % 2]
            ds = np.min(np.abs(rr_t[:, None] - same[None, :]), axis=1)
            ps = float((1 + np.sum(ds <= abs(m["delta"]))) / (1 + len(rr_t)))
            align.append(dict(t_mid=m["t_mid"], p_any_node=p, p_same_node=ps))
        summary[str(tic)] = dict(n_conjunctions=len(nom), event_matches=ev_res,
                                 midpoint_matches=mid_res, alignment_fakes=align)
        print("event matches:")
        print(pd.DataFrame(ev_res).round(3).to_string(index=False))
        print("midpoint matches:")
        print(pd.DataFrame(mid_res).round(3).to_string(index=False))
        print("alignment fakes:")
        print(pd.DataFrame(align).round(4).to_string(index=False))
        # linear ephemeris from midpoints if >=2 (396654438)
        if len(MIDPOINTS[tic]) >= 2 and tic == 396654438:
            tm = np.array(MIDPOINTS[tic])
            ks = np.array([0, 5, 12])
            # fit P and T0 with k as outer lap count differences
            A = np.c_[np.ones(3), ks]
            b = np.linalg.lstsq(A, tm, rcond=None)[0]
            res = tm - A @ b
            summary[str(tic)]["ephemeris_fit"] = dict(T0=float(b[0]), P=float(b[1]),
                                                     rms_d=float(np.std(res)),
                                                     gaia_P=cfg["P"], gaia_Pe=cfg["Pe"])
            print("ephemeris fit T0 P rms", b, np.std(res))

    pd.DataFrame(pred_rows).to_csv(TEAM / "kill_two_more_conjunctions.csv", index=False)
    (TEAM / "kill_two_more_orbit_summary.json").write_text(
        json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print("\nWROTE kill_two_more_conjunctions.csv / orbit_summary.json")


if __name__ == "__main__":
    main()
