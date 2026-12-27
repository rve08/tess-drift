"""Refine phase-rotation p-values of top raw hits to 100,000 rotations."""
import pathlib, sys, time
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
import more_giants_analyze as M

TARGET_N = 40


def main():
    d = pd.read_csv(TEAM / "more_giants.csv")
    hits = d[d.raw_hit == True].copy()
    hits = hits.sort_values(["p_rot", "sn"], ascending=[True, False])
    hits = hits.drop_duplicates("source_id").head(TARGET_N)
    sample = M.load_sample()
    rows = []
    for i, (_, h) in enumerate(hits.iterrows()):
        sid = int(h.source_id)
        q = sample[(sample.source_id == sid)].copy()
        # choose the row that produced this hit (closest period)
        if "period" in h and np.isfinite(h.period):
            q["dd"] = np.abs(q.period.astype(float) - float(h.period))
            q = q.sort_values("dd")
        if len(q) == 0:
            continue
        r = q.iloc[0]
        ep = M.load_epoch(sid)
        if ep is None:
            continue
        res = M.score_star(r, *ep, nrot=100000)
        if res is None: continue
        rec = dict(source_id=sid, period=float(r.period),
                   solution_type=r.solution_type,
                   p_rot_100k=res.get("p_rot"), sn=res.get("sn"),
                   depth=res.get("depth"), width_days=res.get("width_days"),
                   which=res.get("which"), n_laps_cov=res.get("n_laps_cov"),
                   n_laps_dip=res.get("n_laps_dip"), repeat=res.get("repeat"),
                   raw_hit=res.get("raw_hit"), lead=res.get("lead"), best=res.get("best"))
        rows.append(rec)
        print(i + 1, sid, rec, flush=True)
    pd.DataFrame(rows).to_csv(TEAM / "more_giants_refined.csv", index=False)


if __name__ == "__main__":
    main()
