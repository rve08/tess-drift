"""Rebuild the changing-eclipses summary from GPT's 297 per-star npz files."""
import csv, io, pathlib, zipfile, json
import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
GP = TEAM.parent / "gpt"
R = GP / "cache" / "slide"
CH = R / "change"
L = pd.read_csv(TEAM.parent / "claude" / "shared" / "speed_leads_without_gaia_orbit.csv", dtype={"gaia_dr4": str, "tic": str})
ids = {r["gaia_dr4"]: r for _, r in L.iterrows()}
 
def known():
    z = zipfile.ZipFile(TEAM.parent / "grok" / "cache" / "novelty_four" / "zenodo" / "74_star_pairs_changing_eclipses.zip")
    out = {"201634173": "Liang"}
    for n in z.namelist():
        if "table1_" in n or "table2_" in n:
            for a in csv.DictReader(io.StringIO(z.read(n).decode("utf-8-sig"))):
                label = "Stasiulis " + ("clear" if "table1_" in n else "probable")
                out[a["tic"]] = out[a["gaia_dr4_id"]] = label
    out2 = {}
    for s, r in ids.items():
        out2[s] = out.get(s, out.get(r["tic"], ""))
    return out2

k = known()
rows = []; ds = []; bs = []
for s, r in ids.items():
    fn = CH / (s + ".npz")
    if not fn.exists():
        continue
    with np.load(fn) as a:
        d = a["test"]; b = a["box"]; h = a["scores"]
        dn = d / max(1, np.percentile(d[0, 1:], 99))
        bn = b / max(1e-6, np.percentile(b[1:], 99))
        ds.append(dn); bs.append(bn)
        rows.append(dict(tic=r["tic"], gaia=s, n=len(a["t"]), P_in=r["P_in"],
                         P_out=float(a["P"]), known=k[s], nA=int(a["counts"][0]),
                         nB=int(a["counts"][1]), eligible=int(a["eligible"]),
                         halves=int(a["halves"]), minSN=float(np.min(a["sn"])),
                         depth1=float(a["d"][0, 0]), depth2=float(a["d"][1, 0]),
                         drift=float(a["lin"][0]), swing=float(np.linalg.norm(a["swing"])),
                         test="linear" if h[0] >= h[1] else "swing",
                         drift_score=float(dn[0, 0]),
                         drift_p=float((1 + np.sum(d[0, 1:] >= d[0, 0])) / d.shape[1]),
                         second_period=float(a["mode"][0]), second_score=float(bn[0]),
                         second_p=float((1 + np.sum(b[1:] >= b[0])) / len(b)),
                         rank=float(max(dn[0, 0], bn[0]))))
D = np.array(ds); B = np.array(bs)
nd = D[:, 0, 1:]; nb = B[:, 1:]
def expected(x):
    return float(((nd >= x).sum() + (nb >= x).sum()) / nb.shape[1])
thr = np.nextafter(np.sort(np.r_[nd.ravel(), nb.ravel()])[-len(nb) - 1], np.inf)
for r in rows:
    r["expected"] = expected(r["rank"])
rows.sort(key=lambda r: r["rank"], reverse=True)
with open(TEAM / "changing_eclipses_all.csv", "w", newline="") as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
D = np.array(ds); B = np.array(bs)
print("tested", len(rows), "npz", len(list(CH.glob('*.npz'))), "missing", sorted(set(ids) - {f.stem for f in CH.glob('*.npz')}))
print("threshold", thr, "expected at thr", expected(thr))
print("eligible", sum(r["eligible"] for r in rows), "halves", sum(r["halves"] for r in rows),
      "known", sum(bool(r["known"]) for r in rows))
ok = np.array([bool(r["eligible"] and r["halves"]) for r in rows])
print("false by type", [(a >= thr).sum() / a.shape[1] for a in [nd, nb]])
print("pass change", int((D[:, 0, 0] >= thr).sum()), int((B[:, 0] >= thr).sum()))
print("injection recovery all/ok:",
      (D[:, :, 1:] >= thr).mean(axis=(0, 2)), (D[ok, :, 1:] >= thr).mean(axis=(0, 2)))
for r in rows[:15]:
    print(r["tic"], r["gaia"], "known", r["known"], "test", r["test"],
          "n", r["n"], "nA/B", r["nA"], r["nB"], "elig/h", r["eligible"], r["halves"],
          "minSN", round(r["minSN"], 1), "drift_score", round(r["drift_score"], 3),
          "second", round(r["second_score"], 3), "2P", round(r["second_period"], 2),
          "expected", round(r["expected"], 3), "rank", round(r["rank"], 3))
