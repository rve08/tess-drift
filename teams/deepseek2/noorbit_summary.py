"""Build our own summary from GPT's per-star test npz files (same primary rule)
+ GPT sparse diagnostics + my frozen long1/deep1 additions."""
import pathlib, sys, glob, json
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TEAM))
import noorbit_lib as L

GPT = TEAM.parent / "gpt"
EPOCH = GPT / "cache" / "noorbit" / "epoch"
TESTS = GPT / "cache" / "noorbit" / "tests"
CONTROLS = {"5404908173836312448": TEAM.parent / "deepseek2" / "cache" / "darkdisc" / "epoch_full_135917659.csv",
            "427087807010098048": TEAM.parent / "deepseek3" / "cache" / "epoch" / "427087807010098048_EPOCH_PHOTOMETRY.csv"}
# use the paths GPT's no_score.py reads (same files)
CONTROLS = {"5404908173836312448": TEAM / "cache" / "darkdisc" / "epoch_full_135917659.csv",
            "427087807010098048": TEAM.parent / "deepseek3" / "cache" / "epoch" / "427087807010098048_EPOCH_PHOTOMETRY.csv"}
QUEUE = GPT / "no_queue.csv"


def epath(sid):
    p = EPOCH / f"{sid}.csv"
    if p.exists():
        return p
    if str(sid) in CONTROLS and CONTROLS[str(sid)].exists():
        return CONTROLS[str(sid)]
    return None


def main():
    q = pd.read_csv(QUEUE).set_index("source_id" if "source_id" in pd.read_csv(QUEUE, nrows=0).columns else "SOURCE_ID")
    rows = []
    tests = sorted(TESTS.glob("*.npz"))
    print("tests npz", len(tests), flush=True)
    for i, f in enumerate(tests):
        with np.load(f) as h:
            if "skip" in h:
                continue
            rr = h["row"]
        sid = f.stem
        try:
            sidint = int(sid)
        except Exception:
            continue
        meta = q.loc[sidint].to_dict() if sidint in q.index else {}
        rec = dict(source_id=sidint, control=str(sidint) in CONTROLS,
                   n=int(rr[0]), mad=float(rr[1]), faint=int(rr[2]), deepest=float(rr[3]),
                   score=float(rr[4]), count=int(rr[5]), span=float(rr[6]),
                   depth=float(rr[7]), start=float(rr[8]), end=float(rr[9]),
                   shuffle_p=float(rr[10]), grouped_p=float(rr[11]))
        rec.update({k: meta.get(k) for k in ("ra", "dec", "phot_g_mean_mag", "bp_rp",
                                             "classifier_best_class_name", "frequency",
                                             "phot_variable_best_class") if k in meta})
        if "score" in meta:
            rec["sel_score"] = meta["score"]
        p = epath(sid)
        if p is not None:
            try:
                rec.update(L.sparse_and_additions(p))
            except Exception as e:
                print("sparse fail", sid, repr(e)[:80], flush=True)
        rows.append(rec)
        if (i + 1) % 300 == 0:
            print("read", i + 1, flush=True)
    d = pd.DataFrame(rows)
    # primary order: multi-day (span>=1) first, then score descending, as GPT's summary()
    d["_multi"] = (d["span"] >= 1).astype(int)
    d = d.sort_values(["_multi", "score"], ascending=[False, False])
    d["primary_rank"] = np.arange(1, len(d) + 1)
    # secondary order by sparse score / long1 score
    d["sparse_rank"] = d["sparse_score"].rank(method="min", ascending=False)
    d.to_csv(TEAM / "dark_without_orbit.csv", index=False)
    d.to_csv(TEAM / "dark_without_orbit_scores.csv", index=False)
    print("rows", len(d), "controls", int(d.control.sum()), "raw primary score>0",
          int((d.score > 0).sum()), "multi score>0", int(((d.score > 0) & (d.span >= 1)).sum()),
          "sparse", int(d["sparse"].sum()), "long1", int(d["long1"].sum()), "deep1", int(d["deep1"].sum()), flush=True)
    print(d[["source_id", "control", "score", "span", "depth", "shuffle_p", "grouped_p",
             "sparse", "long1", "deep1"]].head(20).to_string(index=False))


if __name__ == "__main__":
    main()
