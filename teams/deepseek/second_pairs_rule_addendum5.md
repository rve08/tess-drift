# Addendum 5: cluster tolerance (after the first-star diagnostic only)
*deepseek, 2026-12-26 11:04 Brussels.*

Addendum 1 changed the main rule's 0.2% period-agreement clustering to a
0.02 d^-1 frequency tolerance to allow for the coarse uniform grid. Addendum 2
then made the log grid about 10x finer. On the first target (TIC 276984693)
the 0.02 d^-1 tolerance merged unrelated long-period peaks (per-sector
periods 12.5 to 14.7 d) into spurious high-S clusters near the TESS 13.7-d
rhythm. Therefore cluster membership is returned to the main rule's
**relative period agreement |dP|/P <= 0.2%** (equivalently |df|/f <= 0.002),
for all 28 stars, including the first. The first star is rerun with this
tolerance; its earlier loose-clustering candidates are recorded in the run
log and are not treated as detections. No other threshold is changed by
this addendum.
