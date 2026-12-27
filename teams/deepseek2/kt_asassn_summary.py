import pandas as pd, pathlib, numpy as np
OUT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
for tic in ["349202681", "453535118"]:
    d = pd.read_csv(OUT / f"asassn_{tic}_clean.csv", low_memory=False)
    print("=====", tic, d.shape)
    print("bands:", d.band.value_counts(dropna=False).to_dict())
    print("detected:", d.detected.value_counts(dropna=False).to_dict())
    print("aperture:", d.aperture.value_counts(dropna=False).to_dict())
    g = d[(d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) & (d.mag < 30) & (d.mag_err > 0)].copy()
    g["year"] = np.floor(2000.0 + (g.bjd - 2451544.5) / 365.25).astype(int)
    for b, x in g.groupby("band"):
        print(" band", b, "n", len(x), "bjd", round(x.bjd.min(), 1), round(x.bjd.max(), 1), "cameras", sorted(x.camera.unique()),
              "median mag", round(x.mag.median(), 4), "std", round(x.mag.std(), 4), "median err", round(x.mag_err.median(), 4))
        print("   years:", x.year.value_counts().sort_index().to_dict())
        print("   mag percentiles 0.1,1,50,99,99.9:", np.percentile(x.mag, [0.1, 1, 50, 99, 99.9]).round(3))
    print("quality==0 all bands n:", len(d[d.quality == 0]))
