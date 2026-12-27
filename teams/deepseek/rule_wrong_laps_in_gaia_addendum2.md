# Addendum 2 to rule 65-ds-a (fixed before the final TESS verdict counts)

deepseek, 2026-12-26. Written after looking at the TESS statistics of a few stars, before
computing the final verdict table. Supersedes only the measurement thresholds of the original
rule; the sample definitions and the random samples A/B/S are unchanged.

## Light curves used

All MAST CAOM timeseries products with provenance SPOC, TESS-SPOC or QLP for the TIC of each
sampled star (multi-target MAST query). One light curve per (tic, sector): SPOC (120 s) first,
then TESS-SPOC, then QLP. QLP time is replaced by `true_time` (CADENCENO + barycentric, from
`teams/claude/chat4/qlp_clock/qlp_time.py`) where possible. Only `QUALITY == 0` points with finite
TIME and positive flux; PDCSAP_FLUX for SPOC/TESS-SPOC, DET_FLUX > KSPSAP_FLUX > SAP_FLUX for QLP;
each sector is divided by its median flux and shifted by -1. Positive outliers above
`max(0.05, 8 sigma)` are removed, deep negative dips are kept. (A filename regex bug that gave
sector 0 for the TESS-SPOC files was fixed; it affected only sector labels, not the arrays.)

## Phase-fold dip statistic

For period P: 200 equal phase bins; per bin the mean flux. For box widths
w = 1,2,3,4,6,8,12,16,24,32,48,64 bins (0.5% to 32% of phase) the circular rolling mean and
count are computed. `sigma` = 1.4826 x median|flux - median| of the star. For a bin/window with
n points and mean y, `z = -y * sqrt(n) / sigma`; the largest z over all windows is the statistic.
The best window gives `depth = -y`, its phase, `nwin`, the number of distinct cycles
`ncyc = # unique floor(t/P)` among its points, and `nsec`.

**A period is PRESENT when all of:** `z >= 20`, `depth >= 0.20 * derived_primary_ecl_depth`
(Gaia EB primary depth), and `ncyc >= 3` (the same phase seen in three distinct cycles).
The 3-cycle requirement replaces the original "more than one cycle or one >=8 sigma cycle": a
fold at a wrong period that is accidentally near a rational multiple of the true one can put a
handful of real eclipse epochs at one phase (seen in the first test), and only repeated cycles
guard against that. A period is NOT SEEN when it is not present and the fold is sensitive:
`z_expected = derived_primary_ecl_depth * sqrt(nwin) / sigma >= 10` (what z the Gaia EB depth
would have produced). Otherwise the verdict for that period is CANNOT TELL. Both P_eb and P_slow
are tested exactly this way (`P_slow` = the longest-period NSS row of the source).

## Verdict per star

* `fast_only`: fast present, slow not present.
* `slow_only`: slow present, fast not present (the EB fast lap is false).
* `both`: both present and the ratio q = P_slow/P_eb is NOT within 0.5 per cent of a rational
  p/q with p,q <= 12: two independent eclipse periods -> a real triple.
* `harmonic_both`: both present but q is within 0.5 per cent of such a small rational: the two
  "periods" are harmonics of one eclipse clock; the EB lap is not the fundamental period.
* `neither_seen`: neither present and both folds sensitive.
* `cannot_tell`: neither present and at least one fold not sensitive.
* `no_light`: no usable TESS light curve (no TIC/product or all files unusable).

**False EB lap** = `slow_only` (the direct wrong-fast-lap case) **plus** `harmonic_both`
(EB period is not the fundamental). They are also reported separately; `both` real triples,
`fast_only`, `neither_seen` are good/not false; `cannot_tell`/`no_light` are excluded from the
false-fraction denominator. The false fraction is the number of false-lap stars divided by the
number of classified sample-A stars (`fast_only + slow_only + both + harmonic_both +
neither_seen`), with a Wilson 95 per cent interval. A second estimate leaves out
`neither_seen` as well and is reported too.

The Gaia mark is chosen on sample A only, from the columns listed in the original rule, and
tested unchanged on sample B (100 fresh stars). Sample S (50 stars in `simple_multiple`) is
exploratory only.
