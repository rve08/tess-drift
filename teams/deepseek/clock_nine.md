# Eclipse-clock check of the nine speed leads (25-ds-a-clock-nine)

**Result.** I measured the eclipse clock of all nine stars from ASAS-SN
(2014-2026, 150-day blocks) plus the TESS sectors.  In every star a
stretched Keplerian light-time orbit beats the straight line and the
parabola strongly, and the improvement is not produced by the 500
fake series with the same scatter.  The best lap, stretch, size and date
are in the table and in `teams/deepseek/clock_nine.csv`.  The lap is
strongly determined for most stars, but **232530517 and 354158980 have
several distinct-period local minima within delta-chi2 < 10**, and
258090106 has a second minimum 39.5 worse; for those the clock alone
does not choose a unique lap.  This is step 1 only: no speed comparison,
literature, novelty or candidate claim is made here.

Rule fixed before the fits: `rule_clock_nine.md`
(SHA256 `a25c133d537c8dcaf9333a717f4c522651dd0eeec5a13e2614de0a004e01aa50`),
with the later alias bookkeeping addendum
`rule_clock_nine_addendum.md`
(SHA256 `5fd5cdccaf0a8682c2674c80b409f571f5ab0751a3263ac89e1969cc415fdb31`).
I did not open claude2's or GPT's slide-search laps, nor DeepSeek 2's
speeds table, before this file and `clock_nine.csv` were written.

## Method

- **ASAS-SN:** v3 cone at the TIC position, closest star, merged `lc` CSV;
  `quality==0`, `detected==1`, finite positive magnitudes/errors.
  Each band is folded on the short period from Gaia DR4
  `vari_eclipsing_binary` (1/frequency; the inner period is 0.256-0.590 d).
  For TIC 258090106 (no Gaia vari row) the short period given in the
  shared lead table, 0.32119 d, folds both TESS and ASAS-SN cleanly.
- **Blocks:** fixed non-overlapping 150-day blocks anchored at BTJD -365
  (2014).  A block needs >=25 quality points in the band.
- **Template/delay fit:** per band, a Fourier series (K chosen by BIC from
  2..10) + one constant per block; one delay per block, alternating
  template/delay fits; 5*MAD clipping; delay error from the least-squares
  Jacobian scaled by sqrt(reduced chi2) of the block.  The template is
  shifted so its deepest minimum defines phase zero.
- **Near-equal eclipses:** these are W UMa-like curves with almost equal
  primary/secondary depths, so a delay and delay+P/2 fit nearly equally
  well.  Per-band delays were unwrapped by continuity modulo P/2 (adjacent
  differences are a few hundred seconds, P/2 is 9,000-25,000 s), then the
  V clock was put on the g clock with one inverse-variance weighted offset
  from blocks where both bands exist.  Resulting V-to-g offsets are
  -1026 to +307 s normally (+/-83 to +/-827 s formal); TIC 232530517 has
  -11,213 s, i.e. exactly one half-period alias, not a physical offset.
- **TESS:** 200-s / 600-s TESS-SPOC PDCSAP (QUALITY==0) where present:
  27 sectors in total.  28006159 (QLP sectors 56, 83) and 49086824 (QLP
  sectors 6, 7, 33, 87) have only QLP; their times were repaired with the
  documented `qlp_time.py` CADENCENO clock (sector 83 is one of the bad
  QLP sectors).  One delay per sector, same template method and clipping.
- **O-C table:** 293 points (266 ASAS-SN band-blocks + 27 TESS sectors)
  in `teams/deepseek/clock_nine_oc.csv`.  `delay_s` is the time by which
  the primary minimum is late relative to the fixed folding ephemeris;
  an arbitrary constant and a free TESS zero-point were fitted.
- **Models:** weighted least squares with common free linear baseline
  (constant + slope + one TESS offset).  Parabola adds c*t^2.  Stretched
  orbit is a Keplerian Roemer delay (P_out searched 300-6000 d,
  e=0..0.85, time of periastron and omega free) with the same linear
  baseline; dense grid then least-squares refinement from local minima.
  Delta-chi2 and Delta-BIC refer to orbit minus parabola (orbit has 4 more
  free parameters).

## Best fits

Pout, its formal error, e, K (a sin i / c in seconds), and the half
peak-to-peak of the fitted light-time curve are from the best refined
orbit.  Dates are BTJD at the nearest periastron and at the nearest
maximum of the delay.  N_oc is ASAS-SN blocks / TESS sectors.

| TIC | N_oc (A/T) | Pout (d) | e | K (s) | half p2p (s) | T_peri | T_max | chi2_par | dchi2 orb-par | p_500 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 63562828 | 32 (29/3) | 2394 +- 25 | 0.56 +- 0.07 | 1074 | 927 | 1708 | 1813 | 8543 | 8495 | 0.004 |
| 232530517 | 39 (35/4) | 2814 +- 40 | 0.61 +- 0.09 | 1729 | 1390 | 2744 | 2871 | 29428 | 29289 | 0.004 |
| 258090106 | 38 (33/5) | 2897 +- 58 | 0.72 +- 0.15 | 1277 | 652 | 2760 | 2993 | 1718 | 1501 | <0.002 |
| 194386142 | 28 (27/1) | 2921 +- 67 | 0.24 +- 0.13 | 1313 | 1295 | 2822 | 1080 | 557 | 518 | <0.002 |
| 49086824 | 31 (27/4) | 2713 +- 152 | 0.50 +- 0.18 | 744 | 555 | 1462 | 1023 | 171 | 152 | <0.002 |
| 241124870 | 30 (28/2) | 3402 +- 95 | 0.17 +- 0.10 | 1263 | 1235 | 3686 | 783 | 619 | 547 | <0.002 |
| 28006159 | 33 (31/2) | 4246 +- 195 | 0.33 +- 0.07 | 1686 | 1570 | 979 | 3855 | 944 | 916 | <0.002 |
| 354158980 | 33 (29/4) | 3301 +- 271 | 0.80 +- 0.05 | 1689 | 1080 | 1723 | 2931 | 4136 | 4096 | 0.002 |
| 39718089 | 29 (27/2) | 2429 +- 21 | 0.52 +- 0.07 | 1152 | 916 | 1492 | 2182 | 1758 | 1719 | <0.002 |

The straight-line chi2 is much larger than the parabola for 63562828
(10,362), 232530517 (43,818) and 354158980 (167,428), and comparable to
the parabola for 194386142 (566 vs 557) and 49086824 (249 vs 171); the
parabola itself never approaches the orbit.

The full nine-row table with Delta-BIC, chi2_red, residual diagnostics,
band offsets and all local minima is `teams/deepseek/clock_nine.csv`;
per-star fits and profiles are `clock_nine_models.csv`,
`clock_nine_profile.csv`, `clock_nine_residuals.csv`.

## Fake series with the same scatter (500 per star)

For each star I took the real best parabola, replaced its residual
scatter by 500 Gaussian drawings with the same per-instrument scatter
(observed RMS of real parabola residuals separately for ASAS-SN and TESS,
times each point's error), and reran the identical parabola + stretched
orbit search (grid and least-squares refinement of the best grid point).
The table's `p_500` is the share of fake series with delta-chi2 at least
the real value; 0/500 is quoted as `<0.002`.

- 63562828: 2/500; fake median 1356, 95th pct 4288, max 19,873.
- 232530517: 2/500; fake median 3129, 95th 12,898, max 32,230.
- 258090106: 0/500; fake median 217, 95th 621, max 936.
- 194386142: 0/500; fake median 170, 95th 302, max 429.
- 49086824: 0/500; fake median 23, 95th 63, max 106.
- 241124870: 0/500; fake median 56, 95th 183, max 383.
- 28006159: 0/500; fake median 106, 95th 311, max 583.
- 354158980: 1/500; fake median 396, 95th 1127, max 4545.
- 39718089: 0/500; fake median 474, 95th 909, max 1304.

Thus an orbit-vs-parabola improvement as large as the real one occurs in
0-0.4% of these fake series for every star.  This is a false-alarm test
for the *improvement*, not a proof that the orbit is the unique
explanation (e.g. starspots, band shape changes or a wrong short period
are not tested here).

## Aliases and what did not work

- A first joint g+V harmonic fit with one shared delay put the early
  V-only blocks (`g` starts only in 2017) on the wrong P/2 alias for
  TIC 232530517, 258090106 and 28006159: the delay series jumped by about
  P/2.  I kept that attempt in
  `cache/clock_nine/clock_nine_oc_jointband_attempt.csv`, then switched
  to separate per-band fits, continuity unwrapping modulo P/2, and the
  overlap V-to-g offset described in the addendum.  The final table is
  the fixed per-band result.
- TESS sector 83 of 28006159 and sector 77 of 232530517 also came out
  on the other P/2 branch in the template fit; continuity unwrapping of
  the TESS sector delays fixes both (S83: -5254 -> +6859 s; S77:
  -5539 -> +5539 s).
- Removing the free TESS zero-point offset gives the same qualitative
  result: orbit-minus-parabola delta-chi2 = 533 (194386142), 545
  (241124870), 147 (49086824), 1331 (28006159), 2198 (258090106),
  8719 (63562828), 30333 (232530517), 4694 (354158980), 2140
  (39718089).  The no-offset 232530517 lap hits the 6,000-d search edge
  (P=6000, e=0.78), so its exact lap is less secure; the main fit with
  the TESS offset gives 2,814 d.
- Other low local minima in the P profile (P:dchi2 relative to the best
  refined orbit): 63562828 2418:2.9 then 321:709; 232530517 2861:7.1,
  5244:7.8, 4143:15.6; 258090106 2861:6.8, 3745:39.5, 4903:47.9;
  194386142 2959:0.6 then 332:287; 49086824 2766:0.1 then 434:52;
  241124870 3386:0.5 then 332:799; 28006159 4285:0.7 then 332:978;
  354158980 3745:4.1, 2959:4.2, 3502:4.7, 4903:7.2, 5244:10.4;
  39718089 2418:4.9 then 5424:877.
  The first values are the same broad peak / grid sampling; the close
  alternatives for 232530517 and 354158980 are genuine distinct-period
  minima and should be compared with the speed fits before calling a lap.
- The template zero by "deepest minimum" is noisy for the V band (which
  has far fewer points); this is why the independent V-to-g offset from
  overlapping blocks, rather than the template zero itself, is used.

## Files

- `clock_nine.csv` - nine-row answer table.
- `clock_nine_oc.csv` - 293-point O-C table (tic, instrument, band,
  label/sector, t_centre, delay_s, delay_err_s, n_points, span_days,
  n_cycles, chi2red, note).
- `clock_nine_models.csv`, `clock_nine_variants.csv`,
  `clock_nine_profile.csv`, `clock_nine_residuals.csv`,
  `clock_nine_band_offsets.csv`, `clock_nine_fakes_summary.csv`,
  `clock_nine_fakes_<tic>.csv`.
- Code: `clock_nine_asassn.py`, `clock_nine_tess_query.py`,
  `clock_nine_tess_download.py`, `clock_nine_timing_run.py`,
  `clock_nine_timing_bands.py`, `clock_nine_unwrap_tess.py`,
  `clock_nine_models.py`, `clock_nine_fakes.py`,
  `clock_nine_profiles.py`, `clock_nine_variants.py`,
  `clock_nine_tables.py`, shared helpers `clock_nine_lib.py`,
  `clock_nine_timing.py`, `clock_nine_orbit.py`.
- Raw downloads: `cache/clock_nine/` (ASAS-SN cone JSON + light curves,
  MAST product JSON, TESS-SPOC/QLP FITS).
