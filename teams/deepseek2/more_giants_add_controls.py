"""Append the three controls to more_giants.csv and sort best first."""
import pathlib, sys
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
import more_giants_analyze as M

d = pd.read_csv(TEAM / "more_giants.csv")
ref = pd.read_csv(TEAM / "more_giants_refined.csv")
d = d.merge(ref[["source_id", "p_rot_100k"]], on="source_id", how="left")
d["control"] = d.source_id.isin(M.CTRL)
dark = pd.read_csv(TEAM / "cache" / "darkdisc" / "dark_nss.csv", low_memory=False)
newrows = []
for sid in M.CTRL:
    if (d.source_id == sid).any():
        continue
    r = dark[dark.source_id == sid].iloc[0]
    ep = M.load_epoch(sid)
    res = M.score_star(r, *ep, nrot=1000) if ep is not None else None
    if res is None:
        res = {}
    base = dict(source_id=int(sid), solution_type=str(r.solution_type), period=float(r.period),
                eccentricity=float(r.eccentricity), arg_periastron=float(r.arg_periastron),
                t_periastron=float(r.t_periastron),
                inclination=float(r.inclination) if np.isfinite(r.inclination) else np.nan,
                absmag_g_gspphot=np.nan, phot_g_mean_mag=float(r.phot_g_mean_mag),
                distance_gspphot=1000.0 / float(r.parallax) if np.isfinite(r.parallax) and r.parallax > 0 else np.nan,
                ag_gspphot=np.nan, mg_computed=np.nan,
                semi_amplitude_primary=np.nan, mass_function="nan", has_speeds=False,
                ra=float(r.ra), dec=float(r.dec),
                teff=float(r.teff) if np.isfinite(r.teff) else np.nan,
                bp_rp=float(r.bp_rp) if np.isfinite(r.bp_rp) else np.nan,
                phot_variable_flag=str(r.get("phot_variable_flag")),
                phot_variable_best_class=str(r.get("phot_variable_best_class")),
                fm_derived=np.nan)
    base.update(res)
    base["control"] = True
    newrows.append(base)
if newrows:
    d = pd.concat([d, pd.DataFrame(newrows)], ignore_index=True)
for c in ("raw_hit", "lead", "best", "control"):
    if c in d:
        d[c] = d[c].fillna(False).astype(bool)
# sort: leads first, then by 100k p if present else 1000 p, then SN
d["_sortp"] = d.p_rot_100k.where(np.isfinite(d.p_rot_100k), d.p_rot)
d = d.sort_values(["lead", "_sortp", "sn"], ascending=[False, True, False]).drop(columns=["_sortp"])
d.to_csv(TEAM / "more_giants.csv", index=False)
d[d.control].to_csv(TEAM / "more_giants_controls.csv", index=False)
print("rows", len(d), "controls", d.control.sum(), "leads", int(d.lead.sum()),
      "raw", int(d.raw_hit.sum()), flush=True)
print(d[d.control][["source_id", "period", "phot_g_mean_mag", "depth", "sn", "width_days",
                    "which", "n_laps_cov", "n_laps_dip", "p_rot", "raw_hit", "lead"]].to_string())
