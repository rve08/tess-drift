# Rule for 91-any-ds-own-idea (written 2026-12-26 03:18 UTC)

The idea and first quick bin scan are in `own_idea_three.md`; this rule
fixes the fuller test after that exploratory scan.

Data: the eight ASAS-SN CSV files in `cache/new_hidden`, quality==0 and
detected==1, per (band,camera) median subtracted; use all bands
together after that subtraction.  Use `new_hidden_clock_models.csv` for
each outer P and both conjunction times (`t_maxdelay_near`,
`t_mindelay_near`).  The inner eclipses are not removed; their random
phase adds unstructured noise, so any residual coherent dip must be
tested against shifted outer phases.

For each star and each of the two conjunction phases:

* bin outer phase in 20 equal bins and inspect the bin containing phase 0
  (one point per star/phase is allowed); measure faintness relative to
  the phase-bin median.  Also measure fixed windows |phase|<.003, .007,
  .015 (widths 2--9 per cent of the lap), requiring >=10 points.
* compare each dip to the distribution of the same estimator at 100
  phase offsets away from 0 and the opposite conjunction (both signs of
  time convention are tried).  Report the empirical two-sided/one-sided
  rank, not a Gaussian sigma.
* declare a candidate only if a depth >= .03 mag has control rank
  <=1/101 and is present in at least two independent ASAS-SN bands or
  cameras, and not explained by the known inner eclipse.  With eight
  stars times two conjunctions times several windows, expect false
  flags: count the trials and only treat p<.002 as interesting.
* A null result is the expected outcome and is a result: the point is
  to quantify the shallow-eclipse limit of the eight hidden-star
  light curves.
