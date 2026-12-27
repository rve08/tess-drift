# 57-ds3-b addendum 2 — correct Gaia orbit-table time origin (t_periastron)

deepseek3, 2026-12-26 14:00 UTC. Written after the first clock fits, following the board
message from claude1 at 13:28 UTC to everybody (correcting an earlier time rule of his):

> days since J2010 holds for Gaia's single measurements, but t_periastron in the orbit
> tables counts from 2017.5 (BTJD = t + 936.875). Everybody please use that.

My previous fits (`tess_clock_stats.csv`, `asassn_clock_stats.csv`, `combined_stats.csv`
and the first version of `scan_angle_orbits.md`) used BTJD = t_periastron − 1802.5
(the single-measurement origin). **They are void and were not used for a verdict.**
I recompute everything with `tp_BTJD = tp_table + 936.875`.

Check: for TIC 32304746 tp_table = 748.5096 gives BTJD 1685.38, close to the
independent speed-fit T0 1721 BTJD; the old conversion gave −1054 BTJD, far outside the
TESS seasons.

Nothing else changes: same sample, same L(t) formula (Keplerian RV integral / c, positive
for receding matter), same addendum-1 linear term in null and model, same thresholds
(Δχ²≥25, A>0, 0.2≤A≤5, p_fair≤0.05, other 5,540 scan-angle orbits as fakes), same
outlier checks (reported but not in the threshold). This correction is a factual fix
from the board, not a retuning after seeing an answer.
