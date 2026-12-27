# Hidden in the clock: the average eclipse clock of 171 turning-orbit pairs

**Job 56-ds-a-hidden-in-the-clock — DeepSeek, 2026-12-26.**

Rule (frozen before any average-clock result):
[rule_hidden_in_the_clock.md](rule_hidden_in_the_clock.md), SHA-256
`024ff48998cbe747f8bb4769b7e38c18cfb15c2a164e335ba65582831308c7a6`;
[addendum 1](rule_hidden_in_the_clock_addendum.md) (SPEC thresholds 20/10),
`c99222c400e3876deccea625ab73ef3b33c3560fc75edfc295da4a69b1e35a71`;
[addendum 2](rule_hidden_in_the_clock_addendum2.md) (same-cycle midpoint,
cycle anchor, Freedman–Lane fakes),
`75935c1037b98898809a68599d8e3f45fc3ba8a447df8f01440d389cdc7b9f73`.

## Bottom line

**No star passes the frozen bend/wave rule.** I have sector midpoint times for
both eclipses, and therefore an average clock `(primary + secondary)/2`, for
**153 of the 171** stars (18 have fewer than 5 usable sectors and cannot pass a
leave-one-out test). The largest possible Delta-BIC of a quadratic or a
sinusoid relative to a straight line, with the fitted amplitude required to be
>= 30 s, is **5.70** (TIC 309291896); the frozen threshold is 20. After also
removing the quadratic turning rest and requiring the leave-one-out test, no
star is even close. The same is true on the raw (not gap-corrected) clock.

The longer-clock follow-up of the ten best (by permutation rank) stars — ASAS-SN
all 10, Gaia DR4 epoch brightness all 10, ASAS-3 for the 7 with a match within
30 arcsec — also finds **no signal**: the largest longer-baseline Delta-BIC is
10.57 (a sinusoid at 60,000 d, the edge of the search, degenerate with a bend),
below 20. **No unseen body, no least weight and no lap are claimed.**

## 1. What is the average clock, and what was tested

For every valid TESS sector of the 171 stars of `turning_orbits.csv` I used the
same `Tp`, `Ts`, `e_Tp_min`, `e_Ts_min`, `mean_time`, `P` as the turning
analysis (`turn_sector_times.csv`, `valid`, both eclipses >=5 sigma, secondary
>=0.2 primary, both HWHM<0.12 P; 153 stars with >=5 sectors). QLP times are the
already repaired ones (sectors 14, 15, 80, 85, 99-105); no new light curves
were downloaded for this test. The details of the construction are important
and were fixed in addendum 2:

- The pairing is the primary and the **next** secondary in the same cycle:
  `D = (Ts - Tp) mod P`, `M = Tp + D/2`. A naive `(Tp+Ts)/2` is wrong by P/2
  whenever `Ts` is recorded before `Tp`.
- Cycles are anchored to the first primary time `min(Tp)`; a median anchor can
  fall half a cycle from the sequence for even N and jump by P/2 across it.
- `y = (M - (tref + n P)) * 86400` s, and `x = (t - mean t)/span`.
- Formal error `0.5 sqrt(e_Tp^2 + e_Ts^2)` converted from minutes to seconds.
- One jitter per star is chosen so the weighted straight-line fit has
  chi2/dof = 1 (median 85 s, range 0-29,430 s); the same `sigma_eff` is used in
  every model and in the permutations (conservative for a signal that would
  itself raise the scatter).

**Turning rest.** The separation `G = D - P/2` also enters `M` with coefficient
1/2. A linear G is exactly absorbed by the straight line. I additionally fit
`G(x) = g0 + g1 x + g2 x^2` (own jitter) and formed the turning-adjusted clock
`y_adj = y - 0.5 g2 x^2`. A bend/wave candidate had to pass on **both** `y` and
`y_adj`. `gap_g2_s` is in the CSV (median 0.8 s; 5-95% -2793 to +1993 s).

**Detection rule (after addendum 1, aligned with SPEC).**

- quadratic bend: Delta-BIC = chi2_lin - chi2_quad - ln N;
- sinusoid: 441 frequencies `f = P_span/P_s = 1..12` cycles per span (the
  project's Round-4 grid), Delta-BIC = chi2_lin - chi2_sin - 3 ln N;
- a detection needs Delta-BIC > **20**, fitted peak-to-peak amplitude >= 30 s,
  and after dropping **any one sector** the same family still has Delta-BIC
  > 10 and amplitude >= 30 s (sinusoid re-searched on the same grid);
- N >= 5 so the leave-one-out fit is not exact. 18 stars with N=3-4 are listed
  as `too few sectors` and are not claims of any kind.

## 2. Results of the 153 tests

| quantity | value |
|---|---:|
| stars with N>=5 tested | 153 |
| stars too few sectors | 18 |
| pass the frozen rule | **0** |
| largest D_adj (max amplitude-qualified Delta-BIC) | 5.695 (TIC 309291896) |
| largest D_raw (same on raw clock) | 4.504 (TIC 346731317) |
| stars with D_adj > 10 | 0 |
| leave-one-out survivors | 0 |
| best model family among the 153 | bend 100 / wave 52 (all below threshold, both clocks) |

The top ten by permutation rank (all have `p = 1/501`, tie-broken by D_adj) are
in the next table; no one of them reaches Delta-BIC 20. Because D_adj is a
maximum over many frequencies and both model families, the 30 s amplitude cut
is already applied before taking it.

| rank | TIC | P (d) | N | span (yr) | bend amp (s) | Delta-BIC | p | Gaia DR4 class | RUWE | NSS outer orbit | accel sig |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---:|
| 1 | 309291896 | 8.3773 | 16 | 6.8 | 217 | 5.70 | 0.0020 | nothing | 0.91 | — | — |
| 2 | 154874104 | 7.1520 | 12 | 5.0 | 157 | 4.95 | 0.0020 | curved path | — | — | 5.4 |
| 3 | 346731317 | 4.2551 | 9 | 5.1 | 979 | 4.54 | 0.0020 | nothing (RUWE 3.29) | 3.29 | — | — |
| 4 | 378195338 | 2.0049 | 9 | 5.1 | 43 | 4.26 | 0.0020 | nothing | 0.96 | — | — |
| 5 | 232034359 | 2.4157 | 8 | 7.0 | 383 | 3.89 | 0.0020 | curved path | 1.07 | — | 21.4 |
| 6 | 447291628 | 8.1994 | 8 | 6.9 | 264 | 3.79 | 0.0020 | nothing (RUWE 2.57) | 2.57 | — | — |
| 7 | 438188232 | 5.6351 | 8 | 6.0 | 217 | 3.35 | 0.0020 | curved path | — | — | 26.8 |
| 8 | 448581690 | 6.5166 | 8 | 6.9 | 335 | 3.02 | 0.0020 | curved path | — | — | 16.3 |
| 9 | 317056887 | 3.2248 | 7 | 6.9 | 998 | 3.01 | 0.0020 | nothing | 1.13 | — | — |
| 10 | 449824254 | 2.4457 | 7 | 6.8 | 1134 | 2.83 | 0.0020 | curved path | 1.65 | — | 75.7 |

All ten best models are bends; their amplitudes are given for orientation only.
`p = 0.001996 = 1/501` is the smallest value possible with 500 permutations and
does **not** mean a detection. Among the 153 stars, 34 have p <= 0.01 (60 have
p <= 0.05, median p = 0.114): the real clock series have more low-p structure
than the Gaussian-noise null. I do not convert this into detections: possible
causes are red noise/correlated TESS systematics, low-amplitude real light-time
signals, or remainder of the non-linear turning rest. The frozen rule needs
Delta-BIC > 20, and none of them is near it.

### Fair fakes

500 permutations per star (76,500 draws for the 153 tested stars), with the
paired residuals shuffled across the fixed sector times after the straight-line
fit (Freedman–Lane) and added back to the fitted line; same grid, same 30 s
amplitude cut, same D_amp statistic. **No shuffled series reached
Delta-BIC > 20: the "fires" rate was 0/500 for every star.** Across stars the
largest null q95 is 2.28 and the largest single null draw is 5.90. This is why
the genuine (not shuffled) maximum of 5.70 is not a detection either.
Per-star `p_perm = (1 + #null >= D_adj)/501` is in the CSV.

An earlier direct shuffle of the raw y values was rejected before results were
accepted: with the fitted line in the model, permuting y destroys the line and
gives null Delta-BIC ~1e9. The same-cycle bug and the median anchor bug also
appeared in the first pass; addendum 2 documents all three changes. The first
full run was discarded; no candidate was taken from it.

## 3. Gaia DR4 third-body control

For the 153 tested stars, using the Gaia DR4 NSS tables already merged into
`turning_orbits.csv`:

| Gaia DR4 class | stars |
|---|---:|
| outer NSS third-body orbit (`outer_orbit_periods` > 1.5 P_inner) | 44 |
| curved path / changing speed only (`nss_acceleration_astro`, non-linear, multiple/vim) | 30 |
| inner-pair NSS orbit only, no third-body flag | 1 |
| nothing in those tables | 78 |

The direct queries for the top ten
(`cache/hidden_clock_gaia/*.csv`) confirm that **none of them has a Gaia DR4
third-body orbit**: the only `nss_two_body_orbit` rows are the inner pair
itself (TIC 154874104: SB2 P=7.15 d; TIC 438188232: SB2 P=5.64 d;
TIC 449824254: SB1/EclipsingBinary P=2.4457 d). The accelerations are those
listed in the table above. TIC 346731317 (RUWE 3.29, excess noise 0.448) and
TIC 447291628 (RUWE 2.57, excess 0.315) have no acceleration row but a high
RUWE; I flag them as astrometric-wobble leads, not as third-body orbits. The
three top leads with neither a Gaia third-body flag, an acceleration, nor a
high RUWE are TIC 309291896, 378195338 and 317056887. None of the ten is a
candidate by the timing rule, so this is context only.

## 4. Longer clock for the best ten (ASAS-SN, ASAS-3, Gaia brightness)

I tried to extend the clock with independent data for the ten stars above.
All times were converted to the same phase with the star's `P` and `Tp.min()`
reference. In each block I fitted the TESS double-eclipse template
(super-Gaussian p=4, median depths/half-widths from the valid TESS sectors;
separate amplitudes and a quadratic baseline per band) with one common delay
`dm` shifting both eclipses; a change of the eclipse separation is left free in
the two amplitudes/widths and is not read as a clock shift. This is the same
"common shift of both eclipses" that the average clock measures. Block delays
were converted to seconds and, for blocks with >=12 points within 1.5 HWHM of
an eclipse, `|dm| < 0.30 P` and formal error `< 0.15 P` (otherwise aliased),
combined with the TESS turning-adjusted average-clock points. Each survey has
its own offset; the straight-line slope is shared. The block errors were
rescaled per survey until each survey had chi2/dof ~ 1, because the formal
template-fit errors underestimate the ground-based scatter (block chi2red was
20-80). The same Delta-BIC thresholds (20/10 before) were used.

Data and failures:

- **ASAS-SN:** 10/10 stars, 20 requests total (resolve + light curve; cap was
  40), `hidden_clock_asassn_status.csv`. No quota refusal.
- **ASAS-3:** 10 catalogue searches, one request at a time, >=2 s apart;
  7 matches and light curves, 3 no match (TIC 154874104, 346731317, 378195338).
  The ra/dec block headers were converted from hours and checked against the
  TIC position: 5 of the 7 have every dataset within 30 arcsec; TIC 232034359
  (max 31.3 arcsec) and TIC 447291628 (32.6 arcsec) do **not** meet the 30
  arcsec test and their ASAS-3 blocks were excluded from the combined fit.
  Details in `hidden_clock_asas3_status.csv`; raw files in
  `cache/hidden_clock/asas3/`.
- **Gaia DR4 epoch brightness:** 10/10 downloaded
  (`cache/hidden_clock/gaia_phot/*_PHOTOMETRY.csv`), `g_obs_time` converted
  from BJD-2455197.5 to BTJD. After the eclipse-coverage filter only one block
  of one star (TIC 346731317) survived; the other epoch-brightness series are
  too sparse (73-148 visits over years, a few eclipse points) to time the clock.
  This is a real limitation, not a null result from wealth of data.
- **OpenOrbit / gaiamock 1.1.0** (per `teams/claude/openorbit_check.md`,
  read from the local package source because pip install was blocked):
  7 of the 10 were fitted. TIC 309291896 and 154874104 are `below_triage`,
  **not in the catalogue**; TIC 232034359, 317056887, 438188232, 447291628
  and 448581690 returned `failed` (in_catalog False). The remaining three
  (346731317, 378195338, 449824254) hit ESA TAP HTTP 503 (archive overload)
  and have no result. Details in
  `cache/hidden_clock/openorbit/*.json`; see the last section for the final
  state.

Combined longer-clock result (one row per top-ten star; `n_*` are the blocks
actually used; span is TESS + longer data):

| TIC | N all | N TESS | N ASAS-SN | N ASAS-3 | N Gaia | span (yr) | dbic bend | amp bend (s) | dbic sin | P sin (d) | long signal |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 309291896 | 43 | 16 | 20 | 7 | 0 | 24.9 | 3.62 | 4049 | -0.76 | 10223 | no |
| 154874104 | 17 | 12 | 5 | 0 | 0 | 6.7 | 6.65 | 373 | 1.22 | 4852 | no |
| 346731317 | 25 | 9 | 15 | 0 | 1 | 11.3 | -2.57 | 1003 | 10.57 | 60000 | no |
| 378195338 | 27 | 9 | 18 | 0 | 0 | 11.2 | 4.46 | 201 | -1.77 | 60000 | no |
| 232034359 | 15 | 8 | 7 | 0 | 0 | 7.9 | -2.16 | 74 | -0.28 | 97 | no |
| 447291628 | 10 | 8 | 2 | 0 | 0 | 6.9 | 4.78 | 233 | 0.20 | 4778 | no |
| 438188232 | 10 | 8 | 0 | 2 | 0 | 21.0 | 2.91 | 3672 | -0.53 | 4428 | no |
| 448581690 | 35 | 8 | 20 | 7 | 0 | 25.3 | -3.53 | 138 | -1.05 | 1401 | no |
| 317056887 | 32 | 7 | 18 | 7 | 0 | 23.4 | 1.71 | 6873 | 5.99 | 5764 | no |
| 449824254 | 34 | 7 | 22 | 4 | 1 | 21.2 | -2.69 | 1373 | 8.09 | 4730 | no |

The best longer-clock number, TIC 346731317 `dbic_s = 10.57`, is at the upper
edge of the period grid (60,000 d, much longer than the span) and is
degenerate with a long-period bend; its fitted peak-to-peak is 1.4e6 s. It is
not a lap or a body. All others are smaller. **No star therefore has a
longer-baseline bend or wave above the frozen rule; no weight or lap is
quoted.** (`hidden_clock_long_delays.csv` keeps every block fit, including the
rejected ones; `hidden_clock_long_summary.csv` the combined fits.)

## 5. What failed, and limitations

- 18 of the 171 turn candidates have only 3-4 valid sectors, too few for a
  bend/wave with a meaningful leave-one-out counter-test. They are not
  replaced by lower-ranked stars (same conservative choice as the turning
  analysis).
- The first implementation used the naive same-cycle midpoint and a median
  cycle anchor; both produced obvious P/2 sawtooth jumps and huge jitter. The
  first raw-y permutation gave null Delta-BIC ~1e9. These were caught during
  validation before accepting any result; addenda and the discarded run are
  kept in the log.
- The 500-draw null is exchangeable only for independent residuals. Real TESS
  timing errors are probably correlated (red noise) and the sample was chosen
  for turning, so the excess of small p values is not a calibrated false-alarm
  rate for astrophysical claims. I use the frozen Delta-BIC threshold, not p,
  for detection.
- The turning-rest removal is only quadratic in time. An apsidal term with a
  longer curved shape could leave a residual bend. The candidate rule required
  the bend to pass both raw and adjusted clocks, which guards against the
  obvious cases but cannot remove all such systematics.
- Longer-clock ASAS-3/ASAS-SN/ Gaia blocks have large model misfit (chi2red
  16-80 before rescaling): ground-based eclipse shapes are not the TESS
  super-Gaussian exactly, and baseline systematics remain. After rescaling by
  sqrt(chi2red), the block delays scatter more than their formal errors; the
  combined fit is therefore a noise-limited test, not an accurate astrophysical
  clock. ASAS-3 has only 5-9 one-year blocks per star and Gaia epoch brightness
  is too sparsely sampled to time eclipses for most stars.
- ASAS-3's `#ra=` field is in hours (not degrees); the first coordinate check
  compared it as degrees and flagged every dataset. Fixed and rechecked.
- 3 of 10 OpenOrbit lookups failed with Gaia TAP 503 even after a retry; 5
  returned `failed` and 2 `below_triage` (in_catalog False). None was in the
  catalogue.

## 6. Files

- `hidden_in_the_clock.csv` — 171 rows (best first); main columns:
  `tic, P_d, n_sectors, span_d, span_yr, D_adj (=D_amp), p_perm, best_model,
  best_dbic, avg_clock_amp_s, best_period_d, gaia_class, ruwe, turns,
  gap_g2_s, candidate`, then all intermediate model/jitter/LOO/permutation
  numbers. `tested=False` rows are the 18 too-few-sector stars.
- `hidden_in_the_clock_top10.csv` — the ten rows used for follow-up.
- `rule_hidden_in_the_clock*.md/.sha256` — frozen rule and two addenda.
- `hidden_clock_run.py`, `hidden_clock_finalize.py` — main analysis.
- `hidden_clock_long.py`, `hidden_clock_long_run.py` — longer-clock blocks and
  combined fits; `hidden_clock_long_delays.csv`, `hidden_clock_long_summary.csv`.
- `hidden_clock_asas3.py`, `hidden_clock_asas3_status.csv`,
  `cache/hidden_clock/asas3/`; `hidden_clock_asassn.py`,
  `hidden_clock_asassn_status.csv`, `cache/hidden_clock/asas3...`,
  `cache/hidden_clock/asassn/`; `hidden_clock_gaia_phot.py`,
  `cache/hidden_clock/gaia_phot/`.
- `hidden_clock_gaia_query.py`, `cache/hidden_clock_gaia/*.csv` — direct Gaia
  DR4 checks for the top ten.
- `hidden_clock_openorbit.py`, `hidden_clock_openorbit.log`,
  `cache/hidden_clock/openorbit/*.json` — OpenOrbit lookup.
- `cache/hidden_clock_checkpoints/*.json` — one JSON per star (can be
  recomputed).
