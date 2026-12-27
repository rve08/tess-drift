"""Assemble the per-star next_400.csv from block outputs."""
import glob, os
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
info = pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str})
info["tic"] = info["tic"].str.replace(r"\.0$", "", regex=True)

def concat(files):
    fs = [os.path.join(TEAM, f) for f in files if os.path.exists(os.path.join(TEAM, f))]
    return pd.concat([pd.read_csv(f, dtype={"tic": str}) for f in fs], ignore_index=True) if fs else pd.DataFrame()

status = concat(["next_400_status_301_400.csv", "next_400_status_401_450.csv", "next_400_status_451_500.csv",
                 "next_400_status_501_550.csv", "next_400_status_551_600.csv",
                 "next_400_status_601_650.csv", "next_400_status_651_700.csv"])
cand = concat(["next_400_candidates_301_400.csv", "next_400_candidates_401_450.csv", "next_400_candidates_451_500.csv",
               "next_400_candidates_501_550.csv", "next_400_candidates_551_600.csv", "next_400_candidates_601_650.csv",
               "next_400_candidates_651_700.csv"])
pair = concat(["next_400_pairtrap_301_400.csv", "next_400_pairtrap_401_450.csv", "next_400_pairtrap_451_500.csv",
               "next_400_pairtrap_501_550.csv", "next_400_pairtrap_551_600.csv", "next_400_pairtrap_601_650.csv",
               "next_400_pairtrap_651_700.csv"])
pixel = concat(["next400_pixel_checks_301_400.csv", "next400_pixel_checks_401_450.csv", "next400_pixel_checks_451_500.csv",
                "next400_pixel_checks_501_550.csv", "next400_pixel_checks_551_600.csv", "next400_pixel_checks_601_650.csv",
                "next400_pixel_checks_651_700.csv"])
sd = concat(["next400_seconddip_301_400.csv", "next400_seconddip_401_450.csv", "next400_seconddip_451_500.csv",
             "next400_seconddip_501_550.csv", "next400_seconddip_551_600.csv", "next400_seconddip_601_650.csv",
             "next400_seconddip_651_700.csv"])
for d in [status, cand, pair, pixel, sd]:
    if len(d): d["tic"] = d.tic.astype(str).str.replace(r"\.0$", "", regex=True)

rows = []
for _, r in info.sort_values("rank").iterrows():
    tic = str(r.tic)
    rec = dict(tic=tic, rank=int(r["rank"]), G=float(r.G), outer_lap_d=float(r.outer_lap_d),
               outer_lap_err=float(r.outer_lap_err), pair_lap_d=float(r.pair_lap_d),
               tess_sectors=int(r.tess_sectors) if pd.notna(r.tess_sectors) else "")
    st = status[status.tic == tic]
    rec["search_status"] = st.status.iloc[0] if len(st) else "not_processed"
    cc = cand[cand.tic == tic]
    rec["n_candidate_dips"] = len(cc)
    if len(cc):
        best = cc.sort_values("z", ascending=False).iloc[0]
        rec.update(max_z=float(cc.z.max()), max_depth=float(cc.depth.max()),
                   best_sector=int(best.sector), best_t=float(best.t), best_L_h=float(best.L_h),
                   best_depth=float(best.depth), best_pair_mul=float(best.pair_mul) if pd.notna(best.pair_mul) else "")
        pp = pair[pair.tic == tic]
        rec["n_pair_like_dips"] = int(pp.pair_like.sum()) if len(pp) else 0
        rec["survives_pairtrap"] = str(bool(len(pp) and pp.survives_pairtrap.any()))
        if not (len(pp) and pp.survives_pairtrap.any()):
            rec["final_status"] = "PAIR_VETO"
        else:
            px = pixel[pixel.tic == tic]
            if len(px):
                q = px.iloc[0]
                rec.update(pixel_ok=str(bool(q.pixel_ok)), pixel_dist_px=float(q.dist_px),
                           pixel_sig_peak=float(q.sig_peak), pixel_lost_target=float(q.lost_target))
                if not bool(q.pixel_ok):
                    rec["final_status"] = "PIXEL_VETO"
                else:
                    ss = sd[sd.tic == tic]
                    if len(ss):
                        qq = ss.iloc[0]
                        rec["second_dip_flag"] = str(bool(qq.has_second_dip))
                        rec["asassn_allowed_outliers"] = qq.get("asassn_allowed_outliers", "")
                        rec["gaia_allowed_outliers"] = qq.get("gaia_allowed_outliers", "")
                        rec["asassn_hits"] = qq.get("asassn_hits", "")
                        rec["gaia_hits"] = qq.get("gaia_hits", "")
                        rec["tess_second_hits"] = qq.get("tess_second_hits", "")
                        rec["final_status"] = "SURVIVOR_SECOND_DIP_FLAG" if bool(qq.has_second_dip) else "SURVIVOR_NO_SECOND_FLAG"
                    else:
                        rec["final_status"] = "SURVIVOR_SECOND_DIP_NOT_RUN"
            else:
                rec["final_status"] = "PIXEL_NOT_RUN"
    else:
        rec["final_status"] = "NO_CANDIDATE" if rec["search_status"] != "not_processed" else "NOT_PROCESSED"
    rows.append(rec)
S = pd.DataFrame(rows)
S.to_csv(os.path.join(TEAM, "next_400.csv"), index=False)
print(S.final_status.value_counts().to_string())
print("\nSurvivors after both pixel and second-dip search:")
cols = ["tic", "rank", "max_depth", "max_z", "pixel_ok", "second_dip_flag", "asassn_allowed_outliers", "gaia_allowed_outliers"]
print(S[S.final_status.str.startswith("SURVIVOR")][[c for c in cols if c in S]].to_string(index=False))
