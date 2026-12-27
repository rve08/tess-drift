import disc_model_lib as D
import numpy as np
import pandas as pd

for name, path, T0, P in [("A", "cache/kill_dark_disc/asassn.csv", 533.39, 583.64),
                          ("B", "../deepseek3/cache/asassn_7035080_lc.csv", 619.90, 240.452)]:
    b = D.binned_asassn(path, T0, P, binw=0.02, nmin=5)
    print("===", name, "bins", len(b), "bands", list(b.band.unique()))
    g = b.groupby("phi").agg(dmag=("dmag", "mean"), n=("n", "sum"))
    print("phi<0.06 or >0.94:")
    print(g[(g.index < 0.06) | (g.index > 0.94)].round(2).to_string())
    print("all:")
    for phi, row in g.iterrows():
        print(f"{phi:.2f} {row['dmag']:.2f} n{int(row['n'])}", end=" | ")
    print()
    for band in b.band.unique():
        bb = b[b.band == band]
        gg = bb.groupby("phi").agg(dmag=("dmag", "mean"), n=("n", "sum"))
        print("--- band", band)
        for phi, row in gg.iterrows():
            print(f"{phi:.2f} {row['dmag']:.2f} n{int(row['n'])}", end=" | ")
        print()
