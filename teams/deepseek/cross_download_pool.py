"""Download the full pre-registered 37-star control pool (see addendum)."""
import pandas as pd
import cross_download as cd

d = pd.read_csv(cd.TABLE).drop_duplicates("tic")
pool = d[(abs(d.tmag - 10.69) <= 0.8)
         & (abs(d["morph"] - 0.326) <= 0.10)
         & (d.nsec >= 7) & (d.nsec <= 10)
         & (d.tic != 377278259)].sort_values("tic")
cd.CONTROLS = [int(x) for x in pool.tic]
print("pool", len(cd.CONTROLS), cd.CONTROLS)
cd.main()
