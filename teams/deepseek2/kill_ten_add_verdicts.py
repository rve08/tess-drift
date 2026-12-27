"""Add the final verdict, a short reason, and claude2's claimed lap to kill_ten_results.csv."""
import pathlib

import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
d = pd.read_csv(TEAM / "kill_ten_results.csv", dtype={"tic": str})
c = pd.read_csv(TEAM.parent / "claude" / "chat2" / "data" / "next_hidden_2.csv")
c = c[c.tic.notna()]; c["tic"] = c.tic.astype("int64").astype(str)
claim = dict(zip(c.tic, c.lap_d))

V = {
    "51172131": ("STANDS", "speeds strong; TESS clock same lap; light centre null; clock amplitude large"),
    "272082148": ("STANDS", "positions + TESS/Gaia clocks agree"),
    "263306118": ("STANDS", "positions 1106.17 d = claimed 1104.23; clocks agree within broad peaks"),
    "450338244": ("STANDS", "positions 783.04 = claimed 782.95; all four tests agree"),
    "63219967": ("STANDS", "positions strong and equal at claimed 2179.8; clocks 1290/1579"),
    "383190695": ("STANDS", "positions 1139.5 (p=.004; dchi2 157 at claimed 1220) + Gaia clock/speeds 1263-1268"),
    "419472072": ("STANDS", "positions 759.13 = claimed 759.18; speeds and Gaia clock agree; TESS clock null"),
    "24077360": ("STANDS", "positions 2323 and Gaia clock 2280 agree; dchi2 at claimed 3477 is 541.5; TESS clock weak"),
    "288549085": ("DOUBTFUL", "positions/speeds weak at claimed 2209 (dchi2 29.3/22.5, p=.27/.99); clocks 3816/1550"),
    "243569925": ("STANDS", "claim 9635 outside 300-6000 grid; post-hoc fixed-P positions dchi2=338 > 500-shuffle max 135.5"),
    "26271720": ("STANDS", "positions 1679.9 strong (9465 at claimed 1849.3); speeds and clocks also positive"),
}
d["claim_lap_d"] = d.tic.map(claim)
d["verdict"] = d.tic.map(lambda x: V[x][0])
d["reason"] = d.tic.map(lambda x: V[x][1])
d.to_csv(TEAM / "kill_ten_results.csv", index=False)
print(d[["tic", "verdict"]].to_string(index=False))
