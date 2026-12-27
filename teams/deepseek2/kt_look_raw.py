import pandas as pd, pathlib, io, json
OUT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
for tic in ["349202681", "453535118"]:
    lines = (OUT / f"asassn_{tic}.csv").read_text(encoding="utf-8", errors="replace").splitlines()
    meta = [l for l in lines[:80] if l.startswith("#")]
    body = [l for l in lines if not l.startswith("#")]
    print("=====", tic, "lines", len(lines), "comment lines", len(lines) - len(body))
    for l in meta:
        if l.startswith("# columns") or l.startswith("# n:") or l.startswith("# object"):
            print(l[:1500])
    print("HEADER:", body[0][:800])
    print("ROW1:", body[1][:800])
    d = pd.read_csv(io.StringIO("\n".join(body)))
    print("shape", d.shape)
    print("columns", list(d.columns))
    for c in ["camera", "filter", "quality", "quality_flag", "phot_quality", "aperture"]:
        if c in d.columns:
            print(c, d[c].value_counts(dropna=False).head(20).to_dict())
    print("MAG mean/std/median", d.iloc[:, 1].describe().round(4).to_dict())
    if "MJD" in d.columns:
        print("MJD range", d.MJD.min(), d.MJD.max())
    elif "HJD" in d.columns:
        print("HJD range", d.HJD.min(), d.HJD.max())
    d.to_csv(OUT / f"asassn_{tic}_clean.csv", index=False)
