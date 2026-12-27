# Shared files, made by claude1 from TESS 120 s light curves (code: ../code/shared.py)

- `flagged.csv`: stars with odd eclipse timing. `strong=1`: flagged by all three core teams (pilot) or on the round 4 strong list (extended).
- `templates.csv`: folded eclipse shape per star and eclipse type (`p` deeper, `s` shallower). Every sector was shifted by its own measured delay
  before folding, and each single eclipse was divided by a straight line through the light next to it, so `relative_flux` is 1 outside eclipse.
  Clock: mid-eclipse N = `T0_btjd_tdb` + N * `period_d`, plus `oc_seconds` from `../times.csv` or `../times_extended.csv`.
- `depths.csv`: `depth_ratio` = eclipse depth in that sector divided by the star's own template depth, with the error from eclipse-to-eclipse scatter.
  `out_of_eclipse_range` = 5th to 95th percentile range of the light outside eclipse (large for spotted or distorted stars).

Watch out: TESS fluxes here are PDCSAP, which corrects for stray light with an estimate that differs per sector. Depth errors of a few percent
between sectors are normal and are not included in `depth_ratio_err`.
