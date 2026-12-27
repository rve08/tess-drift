# Addendum 1 to rule_kill_four_tippers.md — fit implementation change

deepseek3, 2026-12-26 12:25 UTC.  The original rule file and hash are kept.
Thresholds, cuts, ownership and verdict logic are unchanged.  Only the fitting
implementation changed after the first attempt proved numerically unstable:

- `tipper_fit.py` first fitted a quadratic time baseline plus two generalized
  Gaussians simultaneously (raw log `tipper_fit_firstattempt.log`).  A quadratic
  in time cannot follow the orbital ellipsoidal variation over 15 cycles; fits
  jumped to p=8/depth 0.99 bounds.  v2 used a phase-Fourier baseline fitted
  together with both eclipses; some sectors (e.g. 386212252 secondaries and
  311730600 600-s sectors) still returned FWHM values contradicted by the raw
  binned profiles.
- `tipper_widths.py` now does what the data support: a Fourier baseline
  (k=1..3; k=1..2 for P>10 d) is fitted to the out-of-eclipse points only, then
  one generalized Gaussian per eclipse is fitted to the baseline-subtracted
  points inside a window.  The FWHM is still `2 h (ln 2)^(1/p) * P`, and the
  same primary+secondary, same-sector, same-cadence logic is used.  The raw
  binned half-depth crossings are computed as an independent check.  A sector is
  kept only if both eclipses have data on both sides of their centres.
- The first two fit tables are kept (`tipper_sector_fits_firstattempt.csv`,
  `tipper_sector_fits.csv` v2), but only `tipper_width_sectors.csv` is used for
  the verdict.  Sectors whose eclipse is not covered (115396972 S80 primary,
  S81 secondary) are rejected; QLP >=99 depth is still never used.
- No sigma threshold, time cut, or verdict rule was changed by this addendum.
