"""43-ds2-a: ASAS-3 and DASCH old-survey test of the giant's dip."""
import json, pathlib, io, csv, re
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant_solved"
T = 1066.931585
P = 299.109647
W = 0.0594
RNG = np.random.default_rng(20261228)

def parse_asas(fn):
    lines = open(fn, encoding="utf-8", errors="replace").read().splitlines()
    blocks = []; cur = None; header = None
    for ln in lines:
        if ln.startswith("#dataset="):
            if cur is not None:
                blocks.append(cur)
            cur = dict(meta={}, rows=[], header=None)
            mm = re.match(r"#dataset=\s*(\S+)", ln)
            if mm:
                cur["meta"]["dataset"] = mm.group(1)
        elif cur is None:
            continue
        elif ln.startswith("#") and "=" in ln and not ln.startswith("#dataset=") and "HJD" not in ln:
            k, v = ln[1:].split("=", 1); cur["meta"][k.strip()] = v.strip()
        elif ln.startswith("#") and "HJD" in ln:
            cur["header"] = ln[1:].split()
        elif ln and not ln.startswith("#") and cur is not None:
            cur["rows"].append(ln.split())
    if cur is not None:
        blocks.append(cur)
    return blocks

def depth_boot(ph, m, rng=RNG, nb=1000, w=W):
    iw = np.abs(ph) <= w
    ow = np.abs(ph) > 2 * w
    if iw.sum() < 2 or ow.sum() < 3:
        return np.nan, np.nan, int(iw.sum()), int(ow.sum())
    ai = rng.integers(0, iw.sum(), (nb, iw.sum())); ao = rng.integers(0, ow.sum(), (nb, ow.sum()))
    dd = np.median(m[iw][ai], axis=1) - np.median(m[ow][ao], axis=1)
    return float(np.median(m[iw]) - np.median(m[ow])), float(np.std(dd, ddof=1)), int(iw.sum()), int(ow.sum())

def main():
    res = {}
    print("======== ASAS-3")
    for name, fn in [("target", "asas3_target_074823-3423.1.txt"),
                     ("n1", "asas3_n1_074824-3423.1.txt"),
                     ("n2", "asas3_n2_074825-3423.1.txt"),
                     ("n3", "asas3_n3_074824-3423.0.txt")]:
        f = OUT / fn
        if not f.exists():
            continue
        blocks = parse_asas(f)
        print("---", name, "blocks", [(b["meta"].get("dataset"), len(b["rows"])) for b in blocks])
        # merge all blocks, use MAG_2 and grade A/B, MER_2 < 0.2
        rows = []
        for b in blocks:
            for r in b["rows"]:
                if len(r) < 13:
                    continue
                try:
                    hjd = float(r[0]); m2 = float(r[3]); mer = float(r[8]); grade = r[11]
                except Exception:
                    continue
                if grade in ("A", "B") and np.isfinite(m2) and m2 < 25 and 0 < mer < 0.2:
                    rows.append((hjd - 5000.0, m2, mer, grade, b["meta"].get("dataset")))
        if not rows:
            print("  no good rows"); continue
        a = pd.DataFrame(rows, columns=["t", "m", "mer", "grade", "dataset"]).drop_duplicates("t")
        ph = ((a.t - T) / P + 0.5) % 1 - 0.5
        d, se, ni, no = depth_boot(ph.to_numpy(), a.m.to_numpy())
        print(f"  n={len(a)} t {a.t.min():.0f}..{a.t.max():.0f} nin={ni} nout={no} depth={d:.3f} +- {se:.3f} sn={d/se if se>0 else np.nan:.2f}")
        # per-dataset
        pdrows = []
        for ds, q in a.groupby("dataset"):
            if len(q) < 5: continue
            p2 = ((q.t - T) / P + 0.5) % 1 - 0.5
            dd, ss, ni2, no2 = depth_boot(p2.to_numpy(), q.m.to_numpy())
            pdrows.append(dict(dataset=str(ds), n=int(len(q)), nin=ni2, depth=dd, err=ss))
            print("   dataset", ds, len(q), "nin", ni2, "depth %.3f +- %.3f" % (dd, ss))
        # raw phase-binned medians
        print("   phase medians:", [(round(x, 2), int(np.sum((ph >= x) & (ph < x + 0.05))),
                                      round(float(np.median(a.m[(ph >= x) & (ph < x + 0.05)])), 3))
                                     for x in np.arange(-0.4, 0.4, 0.05) if np.sum((ph >= x) & (ph < x + 0.05))])
        res[name] = dict(n=len(a), tmin=float(a.t.min()), tmax=float(a.t.max()), depth=d, err=se,
                         nin=ni, nout=no, per_dataset=pdrows)
        a.to_csv(TEAM / f"giant_solved_asas3_{name}_good.csv", index=False)

    print("======== DASCH")
    j = json.load(open(OUT / "dasch_target_lightcurve.json"))
    rows = list(csv.DictReader(io.StringIO("\n".join(j))))
    d = pd.DataFrame(rows)
    for col in ["date_jd", "magcal_magdep", "magcal_local_rms", "aflags", "reject_flag"]:
        d[col] = pd.to_numeric(d[col], errors="coerce")
    good = d[np.isfinite(d.date_jd) & np.isfinite(d.magcal_magdep) & (d.magcal_local_rms > 0) &
             (~d.aflags.isin([64, 2048, 4096, 8192, 32768])) & (d.reject_flag == 0) &
             (d.magcal_local_rms <= 0.5)].copy()
    print("rows", len(d), "good", len(good), "date", good.date_jd.min() if len(good) else None, good.date_jd.max() if len(good) else None)
    if len(good):
        good["t"] = good.date_jd - 2457000.0
        ph = ((good.t - T) / P + 0.5) % 1 - 0.5
        dd, ss, ni, no = depth_boot(ph.to_numpy(), good.magcal_magdep.to_numpy())
        print("DASCH depth %.3f +- %.3f nin %d nout %d sn %.2f" % (dd, ss, ni, no, dd / ss if ss else np.nan))
        print("  mag median", good.magcal_magdep.median(), "std", good.magcal_magdep.std())
        print("  phase medians:", [(round(x, 2), int(np.sum((ph >= x) & (ph < x + 0.05))),
                                      round(float(np.median(good.magcal_magdep[(ph >= x) & (ph < x + 0.05)])), 3))
                                     for x in np.arange(-0.4, 0.4, 0.05) if np.sum((ph >= x) & (ph < x + 0.05))])
        res["dasch"] = dict(n=len(good), depth=dd, err=ss, nin=ni, nout=no,
                            tmin=float(good.t.min()), tmax=float(good.t.max()))
        good.to_csv(TEAM / "giant_solved_dasch_good.csv", index=False)
    (TEAM / "giant_solved_oldsurveys.json").write_text(json.dumps(res, indent=2, default=float))

if __name__ == "__main__":
    main()
