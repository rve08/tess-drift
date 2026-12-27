"""Look for a second dip of each next-400 pair-trap survivor in ASAS-SN and Gaia DR4."""
import io, json, os, sys, time
import numpy as np
import pandas as pd
import requests

TEAM = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(TEAM, "cache", "next400_seconddip")
os.makedirs(OUT, exist_ok=True)
lo, hi = (int(sys.argv[1]), int(sys.argv[2]))
info = pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str}).set_index("tic")
P = pd.read_csv(os.path.join(TEAM, f"next_400_pairtrap_{lo}_{hi}.csv"), dtype={"tic": str})
C = pd.read_csv(os.path.join(TEAM, f"next_400_candidates_{lo}_{hi}.csv"), dtype={"tic": str})
surv = sorted(P[P.survives_pairtrap].tic.unique())


def fetch(url, path, params=None):
    if os.path.exists(path) and os.path.getsize(path) > 10:
        return open(path, "rb").read()
    r = requests.get(url, params=params, timeout=(20, 120))
    r.raise_for_status()
    open(path, "wb").write(r.content)
    return r.content


def asassn_series(raw):
    lines = raw.decode("utf-8", "replace").splitlines()
    h = next(i for i, l in enumerate(lines) if l.startswith("bjd,"))
    d = pd.read_csv(io.StringIO("\n".join(lines[h:])))
    obj = json.loads([l for l in lines if l.startswith("# object:")][0].split("object:", 1)[1])
    d["tt"] = d.bjd - 2457000.0
    return d, float(obj["default_aperture"])


def residual_outliers(d, ap, Ppair):
    d = d[(d.detected == 1) & ((d.quality.astype(int) & 1559) == 0) &
          np.isfinite(d.mag) & (d.mag < 30) & (np.abs(d.aperture - ap) < 1e-6)].copy()
    d["phase"] = (d.tt / Ppair) % 1
    out = []
    for (band, field), g in d.groupby(["band", "field"]):
        if band not in ("g", "V") or len(g) < 20:
            continue
        nb = 80; bins = np.minimum((g.phase.values * nb).astype(int), nb - 1)
        cs = np.full(nb, np.nan)
        for k in range(nb):
            q = g.mag.values[bins == k]
            if len(q) >= 3: cs[k] = np.median(q)
        fi = np.isfinite(cs)
        if fi.sum() < 20: continue
        cen = (np.arange(nb) + .5) / nb
        tmpl = np.interp(g.phase, np.r_[cen[fi]-1, cen[fi], cen[fi]+1], np.r_[cs[fi], cs[fi], cs[fi]])
        g = g.copy(); g["resid"] = g.mag.values - tmpl
        g["night"] = np.cumsum(np.r_[True, np.diff(g.bjd.values) > .25]) + 1000
        nn = g.groupby("night").agg(t=("tt", "median"), resid=("resid", "median"),
                                    err=("mag_err", "median"), n=("tt", "size"), q=("quality", "max")).reset_index()
        s = pd.Series(nn.resid.values, index=pd.to_timedelta(nn.t - nn.t.min(), unit="D"))
        base = s.rolling("60D", center=True, min_periods=5).median().fillna(s.median())
        nn["dm"] = nn.resid.values - base.values
        nn["band"] = band; nn["field"] = field
        out.append(nn)
    if not out: return pd.DataFrame()
    z = pd.concat(out, ignore_index=True)
    return z


def main():
    rows = []
    for tic in surv:
        r = info.loc[tic]; P0 = float(r.outer_lap_d); sd = float(r.outer_lap_err); Ppair = float(r.pair_lap_d)
        ev = C[C.tic == tic].sort_values("z", ascending=False).iloc[0]
        t0, L = float(ev.t), float(ev.L_h) / 24; depth = float(ev.depth)
        rec = dict(tic=tic, rank=int(r["rank"]), P0=P0, sigma_P=sd, Ppair=Ppair,
                   candidate_t=t0, candidate_depth=depth, candidate_L_h=float(ev.L_h))
        # --- ASAS-SN V3 ---
        try:
            cone = fetch("https://asassn-v3.ifa.hawaii.edu/v3/stars/cone",
                         os.path.join(OUT, tic + "_cone.json"),
                         dict(ra=float(r.ra), dec=float(r.dec), r=60, limit=20))
            crows = json.loads(cone)["rows"]; near = crows[0]; sid = int(near["star_id"])
            rec["asassn_id"] = sid; rec["asassn_sep_arcsec"] = float(near["sep_arcsec"])
            raw = fetch(f"https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc",
                        os.path.join(OUT, tic + "_lc.csv"),
                        dict(format="csv", aperture="all", band="all", rows="all", cols="lean", exclude_quality=0))
            ad, ap = asassn_series(raw); res = residual_outliers(ad, ap, Ppair)
            rec["asassn_g_nights"] = int(((res.band == "g") & (res.n >= 2)).sum())
            n_allowed = 0; hits = []
            for band in ["g", "V"]:
                q = res[res.band == band]
                if len(q) < 10: continue
                sig = 1.4826 * np.median(abs(q.dm - np.median(q.dm)))
                thr = max(-2.5 * np.log10(1 - max(.01, .25 * depth)), 5 * sig)
                for _, o in q[q.dm >= thr].iterrows():
                    dt = float(o.t) - t0
                    for n in range(-80, 81):
                        if n == 0: continue
                        pi = dt / n
                        if abs(pi - P0) <= 3 * sd:
                            n_allowed += 1
                            hits.append(f"{band}:{o.t:.2f}:{o.dm:.3f}:P={pi:.2f}")
            rec["asassn_allowed_outliers"] = n_allowed
            rec["asassn_hits"] = ";".join(hits)
        except Exception as e:
            rec["asassn_error"] = repr(e)[:150]
        # --- Gaia DR4 epoch photometry via V3 ---
        try:
            sid = rec.get("asassn_id")
            if sid is not None:
                raw = fetch(f"https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/gaia/photometry",
                            os.path.join(OUT, tic + "_gaia.csv"), dict(format="csv"))
                lines = raw.decode("utf-8", "replace").splitlines()
                h = next((i for i, l in enumerate(lines) if l.startswith("transit_id,")), None)
                if h is not None:
                    gg = pd.read_csv(io.StringIO("\n".join(lines[h:]))); gg["tt"] = gg.bjd_tdb_g - 2457000
                    gg = gg[np.isfinite(gg.g_mag) & ((gg.q_g.astype(int) & 55) == 0)].copy()
                    med = gg.g_mag.median(); sig = 1.4826 * np.median(abs(gg.g_mag - med)); dg = gg.g_mag - med
                    hits = []
                    for _, o in gg[dg >= max(.02, 5 * sig)].iterrows():
                        dt = float(o.tt) - t0
                        for n in range(-80, 81):
                            if n == 0: continue
                            pi = dt / n
                            if abs(pi - P0) <= 3 * sd:
                                hits.append(f"G:{o.tt:.2f}:{dg[o.name]:.3f}:P={pi:.2f}")
                    rec["gaia_epoch_n"] = len(gg); rec["gaia_allowed_outliers"] = len(hits)
                    rec["gaia_hits"] = ";".join(hits[:20])
                    # count also requires not being an inner eclipse: check inner phase distance crudely
                    for hst in hits[:1]:
                        tt = float(hst.split(":")[1]); ph = (tt / Ppair) % 1
                        rec["gaia_hit_inner_phase"] = round(ph, 3)
        except Exception as e:
            rec["gaia_error"] = repr(e)[:150]
        # --- TESS: check other full-rule candidate dips on the same branch ---
        hits = []
        for _, o in C[(C.tic == tic)].sort_values("z", ascending=False).iterrows():
            if abs(float(o.t) - t0) < 1e-4: continue
            dt = float(o.t) - t0
            for n in range(-80, 81):
                if n == 0: continue
                pi = dt / n
                if abs(pi - P0) <= 3 * sd:
                    hits.append(f"TESS_s{int(o.sector)}:{o.t:.2f}:{o.depth:.3f}:P={pi:.2f}")
        rec["tess_second_hits"] = ";".join(hits)
        rec["has_second_dip"] = bool(rec.get("asassn_allowed_outliers", 0) or
                                     rec.get("gaia_allowed_outliers", 0) or len(hits))
        rows.append(rec)
        print("checked", tic, "ASASSN", rec.get("asassn_allowed_outliers"), "Gaia", rec.get("gaia_allowed_outliers"), "TESS", len(hits), flush=True)
        time.sleep(.15)
    pd.DataFrame(rows).to_csv(os.path.join(TEAM, f"next400_seconddip_{lo}_{hi}.csv"), index=False)


if __name__ == "__main__":
    main()
