"""62-ds-b: assemble the final one-row-per-star slow-eclipsers table."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
s = pd.read_csv(TEAM / "slow_sample83.csv")
tic = pd.read_csv(TEAM / "cache" / "slow_tic.csv")
tic["ID"] = tic["ID"].astype(str)
ph = pd.read_csv(TEAM / "slow_phases2.csv").drop(columns=["P_adopt"], errors="ignore")
# Gaia orbit quantities (stretch, e cos w, period)
g = pd.read_csv(TEAM / "slow_phase_gaia.csv")
g = g[["tic", "gaia_P", "gaia_e", "gaia_w", "stretch", "ecosw_gaia", "gaia_type_orbit", "gaia_sig"]]
nov = pd.read_csv(TEAM / "slow_novelty_prelim.csv")
nov = nov.rename(columns={"P_tess": "P_slow_gaia_lap"})

d = s.copy()
d["tic"] = d.tic.astype(int)
d = d.merge(tic[["ID", "ra", "dec", "Tmag", "Teff", "logg", "lumclass", "rad", "d", "Vmag",
                 "contratio", "numcont"]].assign(tic=lambda x: x.ID.astype(int)).drop(columns="ID"),
            on="tic", how="left")
d = d.merge(ph, on="tic", how="left", suffixes=("", "_ph"))
d = d.merge(g, on="tic", how="left")
d = d.merge(nov, on="tic", how="left", suffixes=("", "_nov"))

d["ecosw_tess_abs"] = (np.pi / 2 * (d.dphi - 0.5)).abs()
d["ecosw_gaia_abs"] = d.ecosw_gaia.abs()
d["ecosw_diff"] = d.ecosw_tess_abs - d.ecosw_gaia_abs
d["giant_like"] = d.lumclass.eq("GIANT") | ((d.logg.notna()) & (d.logg < 3.5))
d["shared_eclipses"] = d.both_phase.fillna(False).astype(bool)
d["flag_deep"] = d.deepest_dip >= 0.25
d["flag_verydeep"] = d.deepest_dip >= 0.40
d["flag_bright"] = d.G < 10.0
d["flag_ecosw"] = d.ecosw_gaia_abs > 0.30
d["flag_stretch"] = d.stretch.abs() > 0.30
d["flag_longlap"] = d.gaia_lap_d > 80
d["flag_eccentric"] = d.gaia_e > 0.50
d["flag_manydips"] = d.dates_with_dip >= 8
d["strange_score"] = (d.flag_deep.astype(int) + d.flag_verydeep.astype(int) + d.flag_bright.astype(int) +
                      d.flag_ecosw.astype(int) + d.flag_stretch.astype(int) + d.flag_longlap.astype(int) +
                      d.flag_eccentric.astype(int) + d.giant_like.astype(int) +
                      (d.shared_eclipses & d.flag_manydips).astype(int))
d["slow_lap_in_gaia4_orbit"] = d.gaia4orb_match.fillna(0) > 0
d["slow_lap_in_other_catalogue"] = d.published_lap_no_gaia4orb.fillna(False).astype(bool)
d["short_pair_lap_in_gaia4_eb"] = d.gaia4eb_match.fillna(0) > 0
d["openorbit_status"] = "not queried: gaiamock needs Gaia TAP; HTTP 503"

# keep useful columns, drop duplicated clutter
keep = ["tic", "gaia_dr4", "class", "G", "ra", "dec", "Tmag", "Teff", "logg", "lumclass", "rad", "d",
        "gaia_lap_d", "gaia_type", "pair_lap_in_gaia_d", "group", "dates_with_light",
        "dates_with_dip", "deepest_dip", "dip_times_btjd", "deep_dips_on_dates", "deep_dips_all",
        "n_dips", "shared_eclipses", "dphi", "ecosw_tess_abs", "ecosw_gaia", "ecosw_gaia_abs",
        "ecosw_diff", "stretch", "gaia_e", "gaia_w", "gaia_P", "gaia_type_orbit", "gaia_sig",
        "any_match", "vsx_match", "vsx_name", "vsx_type", "vsx_period",
        "asassn_match", "asassn_name", "asassn_period", "ztf_match", "ztf_name", "ztf_period",
        "gaia3eb_match", "gaia3eb_period", "gaia3orb_match", "gaia3orb_period",
        "villanova_match", "villanova_period", "gaia4eb_match", "gaia4eb_period",
        "gaia4orb_match", "gaia4orb_period", "P_slow_gaia_lap",
        "published_lap_sources", "published_lap", "published_lap_no_gaia4orb",
        "slow_lap_in_gaia4_orbit", "slow_lap_in_other_catalogue", "short_pair_lap_in_gaia4_eb",
        "openorbit_status", "flag_deep", "flag_verydeep", "flag_bright", "flag_ecosw",
        "flag_stretch", "flag_longlap", "flag_eccentric", "flag_manydips", "giant_like",
        "strange_score"]
d = d[keep]
d = d.sort_values(["strange_score", "G"], ascending=[False, True])
d.to_csv(TEAM / "slow_eclipsers.csv", index=False)
print(d.shape)
print(d[["tic", "G", "gaia_lap_d", "gaia_e", "stretch", "ecosw_gaia", "deepest_dip", "dates_with_dip", "both_phase", "strange_score"]].head(15).to_string(index=False))
print("published slow lap all:", d.published_lap.sum(), "; other cata:", d.slow_lap_in_other_catalogue.sum())
print("gaia4 orbit match", d.gaia4orb_match.gt(0).sum(), "gaia4 eb", d.gaia4eb_match.gt(0).sum())
print("flags", {c: int(d[c].sum()) for c in ["flag_deep", "flag_verydeep", "flag_bright", "flag_ecosw",
                                             "flag_stretch", "flag_longlap", "flag_eccentric", "flag_manydips", "giant_like"]})
print("both phases", int(d.shared_eclipses.sum()))
