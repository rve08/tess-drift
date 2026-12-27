# Close eclipsing pairs that stand still: Gaia RVS search

## Bottom line

The strict Gaia sample contains **3173** close eclipsing pairs after the
requested cuts; I searched the best **200** (not 600; board message
2026-12-26 00:04 UTC) plus the separately added positive control
TIC 51172131.  Two non-control stars pass the speed-only threshold
(`p<=0.01`), and **neither passes the independent Gaia-brightness
eclipse-clock sign test**.  The known control comes out by itself:
period 311.65 d, speed p=0.0030, and a positive clock response at
3.47 sigma.  **No new standing-still candidate is confirmed by this
search.**

The two speed-only leads are:

- Gaia 1907963565402847744 (rank 90): speed `P=54.889 d`, p=0.0010,
  residual rms 84.5 km/s; clock `beta=-0.027 +/- 0.097` (wrong sign,
  -0.28 sigma).  Its best period moves to 136.4 d (still p=0.002) if
  the Gaia-scan alias masks are doubled to +/-15%, and the spectral
  window at 54.9 d has amplitude 0.45.  Speed-only, not confirmed.
- Gaia 2054900890599013376 (rank 146): speed `P=192.157 d`, p=0.0030,
  residual rms 28.2 km/s; clock `beta=0.594 +/- 0.534` (right sign
  only 1.11 sigma).  Its unrestricted best is 189.759 d, inside the
  half-year mask window; widening the mask to +/-10% makes p=0.011
  (no longer a pass; best 315.9 d).  Speed-only, not confirmed.

Both non-control speed leads are therefore tentative sampling-sensitive
velocity signals, not eclipse-clock candidates.  No false positive was
promoted: with 200 non-control stars at p<=0.01 the expected
speed-only false count is two, and exactly two were seen; the clock
sign requirement leaves expected false advancements ~0.0027 and zero
were seen.

## Selection and download

Gaia DR4 TAP, using `vari_eclipsing_binary` plus `gaia_source`:

1. `eb.frequency > 1/0.6 d^-1` (eclipse period <0.6 d),
   `eb.g_median < 13.5` (a query-tractability prefilter only),
   `gs.phot_g_mean_mag < 13`, `gs.ruwe < 1.2`,
   `gs.rv_nb_transits >= 20`: **4872** stars before exclusions.
2. Excluding every Gaia id appearing anywhere in
   `teams/claude/chat2/data/` (all CSV and JSON, including controls):
   60 removed, **4812** remain.
3. Excluding any row in `nss_two_body_orbit` (all solution types),
   `nss_acceleration_astro` or `nss_non_linear_spectro`: 1639 of those
   removed, leaving **3173** strict stars.
4. Rank by `rv_nb_transits * rv_uwe` (the addendum uses
   `all_source_rvs.rv_uwe` because `gaia_source.rv_renormalised_gof`
   is blank for 829 of the 3173).  Take the best **200**.
5. Add **TIC 51172131 = Gaia 987186108294034560** by hand as a
   mandatory positive control.  It is a Claude2 control and has a Gaia
   DR4 SB1 row at 310.57 d, so it fails both literal selection cuts.
   The literal sample remains 200; control analyses are always labelled
   separately.

All 201 `EPOCH_PARAMETERS_RVS_SINGLE` raw CSVs downloaded successfully
(4 concurrent DataLink requests, resumable status per star).  There
are **0 failed stars** (`standing_still_failed.csv`, header only).
After `rv_validity_flag=true` and finite velocity/error cuts, the 200
search stars have 12--108 valid visits (total 10,307); with the
35-visit control the 201 targets total 10,342.  The surprising
12-visit minimum comes from a star
whose summary says >=20 Gaia RVS transits but whose single-line
product has fewer valid rows; it is kept with its actual count.

Code, rule and hash:

- `rule_standing_still.md` SHA256 `ee34f354...`
- `rule_standing_still_addendum.md` SHA256 `87989f60...`
- `standing_still_tap.py`, `standing_still_download.py`
- `standing_still_analyze.py`, `standing_still_clock.py`,
  `standing_still_injections.py`

## Speed statistics

For each star the weights are `1/max(rv_error,0.1)^2 km/s`.
The baseline is a constant plus the fundamental and second harmonic at
the Gaia pair frequency (`P_in=1/frequency`).  No linear trend is in
the baseline.  The outer model adds four columns:
`cos/sin(2pi t/Pout)` and their second harmonics.  Frequencies are
uniform from `1/1500` to `1/50 d^-1` with spacing `1/(8*baseline)`;
periods within +/-5% of 63.0, 182.625 and 365.25 d are masked for the
real data and all shuffles.  The statistic is the weighted
chi-square improvement of the four outer columns over the baseline
at the best masked frequency.  The null permutes the baseline
residuals 1000 times, refits the baseline and repeats the whole
frequency/harmonic search.

The search sample has large residuals: median post-baseline rms is
87.8 km/s (10--90%: 49--125 km/s).  This is a warning about power,
not a claim that the speeds are useless.

| quantity | value |
|---|---:|
| targets analysed (including control) | 201 |
| valid visits range / total | 12--108 / 10,307 (200 non-control); control 35; all 201 total 10,342 |
| baseline range | 1434--1997 d |
| best-period range allowed | 50--1500 d; none had P>0.9*baseline |
| raw (unmasked) best inside an alias window | 29/201 |
| p<=0.05 | 8/201 |
| p<=0.02 | 6/201 |
| p<=0.01 | 3/201 (2 non-control + control) |
| p<=0.001 | 1/201 (1907963565402847744) |

The three p<=0.01 stars are in `standing_still_clock_results.csv` and
in the top of `standing_still.csv` (sorted p ascending, control
labelled).  The full per-star speed result (n, span, best P, gain,
null p99, max, raw best P and alias window, residual rms) is in
`standing_still_speed_results.csv`.

## Alias / scan-rhythm checks

The required +/-5% masks remove exact half-year, year and 63-day scan
periods from every real/shuffle comparison.  I additionally tested
wider masks as a robustness diagnostic (`standing_still_alias_checks.csv`):

| star | best P, +/-5% mask | p, +/-5% | best P, +/-10% mask | p, +/-10% | best P, +/-15% mask | p, +/-15% |
|---|---:|---:|---:|---:|---:|---:|
| TIC 51172131 (control) | 311.65 | 0.0030 | 311.65 | 0.0020 | 305.28 | 0.0020 |
| 1907963565402847744 | 54.89 | 0.0010 | 54.89 | 0.0010 | 136.41 | 0.0020 |
| 2054900890599013376 | 192.16 | 0.0030 | 315.90 | 0.0110 | 143.27 | 0.0180 |

The control's period is stable in the wide-mask variants (305--312 d,
with 624 d appearing only when the +/-20% annual mask is used, as
expected for a 312-d signal with a 1-yr window).  In contrast:
1907963565402847744 has no stable period when the 63-day/182-day
windows are widened, and its spectral window amplitude at 54.89 d is
0.45.  For 2054900890599013376 the unrestricted best is the
189.759 d half-year-window peak and the signal stops passing p<=0.01
at +/-10%.  The half-year, year and Gaia scan cadence are therefore
real dangers for exactly these leads; they are not accepted as
candidates.

## Independent Gaia eclipse-clock test

For the three speed passes I downloaded Gaia DR4 `EPOCH_PHOTOMETRY`
(75--119 good visits) and fitted, in flux fraction, a Fourier curve at
the *same inner period* with H=2--6 chosen by BIC plus a linear phase
drift.  The outer speed model gave `v_pred(t)`; I integrated it to
`u(t)` (km) and formed the light-time delay prediction
`d_pred = -u/c` (seconds, positive = pair late when the third star is
on its near side).  The linearised timing column is
`-F'(phi) * omega_in * d_pred`; its fitted coefficient `beta` should
be positive with size of order the mass ratio M_third/M_pair.
Permutation nulls are not used for this second test; the error is the
residual-scaled covariance.  This was the pre-registered clock test;
it chooses no period.

| star | speed P (d) | p_speed | n_phot | H | beta | sigma_beta | beta/sigma | clock verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| TIC 51172131 (control) | 311.65 | 0.0030 | 75 | 6 | +1.123 | 0.324 | +3.47 | **passes sign and amplitude** |
| 1907963565402847744 | 54.89 | 0.0010 | 118 | 6 | -0.027 | 0.097 | -0.28 | fails: wrong sign, no signal |
| 2054900890599013376 | 192.16 | 0.0030 | 119 | 6 | +0.594 | 0.534 | +1.11 | fails: right sign but <3 sigma |

For the control the predicted displacement has rms 176.6 s
(peak-to-peak 466 s), and `beta~1.12`, matching the known
M_third/M_pair scale (~1.17).  Its best speed model has peak-to-peak
37.9 km/s, close to the known 2*18.7 km/s swing.  Thus the control is
recovered independently in both speed and clock tests.

The clock fits have large residual chi-square per dof (668, 547, 1925)
because a simple Fourier curve does not model every eclipse shape;
the formal error is scaled by that chi-square.  The sign result is
nevertheless clear for the control and for the wrong-sign 190796 lead;
the 205490 lead is simply not significant and would not advance even
before considering its alias instability.

## Planted swings (injection recovery)

For each of 100 injections at semi-amplitude K=1, 2, 5, 10, 20 km/s,
I drew a random analysed non-control star, a uniform log period in
50--1500 d and a uniform phase, added `K cos(2pi t/P + phase)` to the
real RVS velocities, refitted the inner baseline, and repeated the
full masked scan.  Recovery was defined as a scan gain at or above
that star's saved 99th-percentile shuffled null maximum (the same
p<=0.01 threshold).

| K (km/s) | recovered / 100 | fraction | 95% binomial rough range |
|---:|---:|---:|---|
| 1 | 4 | 4% | 1--10% |
| 2 | 1 | 1% | 0--5% |
| 5 | 0 | 0% | 0--3% |
| 10 | 4 | 4% | 1--10% |
| 20 | 3 | 3% | 1--9% |

In total **12/500 = 2.4%** were recovered, close to the 1% expected
false-trigger rate and with no improvement at 20 km/s.  Forty-three
injections landed inside an alias-masked period window and could not
be recovered by construction; excluding them gives the same picture
(4/93, 1/90, 0/94, 4/90, 3/90).  The 200-star sample was chosen to
maximise Gaia velocity scatter and visits, so its median residual
rms is 88 km/s; the search is **insensitive**: even 20 km/s circular
swings are mostly missed.  A null result here is therefore not a
strong upper limit on small third-body velocities.  This is the main
negative lesson of the task.

## Addendum result requested on the board: long orbits already in Gaia

In the same base parent sample before excluding Claude2 lists or NSS
rows (4872 stars: close eclipsing pairs, `RUWE<1.2`, G<13, at least
20 RVS transits):

- **1640** have any `nss_two_body_orbit` row;
- only **7** have a row whose `period > 50 d`.

Those seven are
`262636184998527104` (SB1, 151.6 d),
`6964963781036800` (SB1, 211.6 d),
`987186108294034560` = TIC 51172131 (SB1, 310.57 d),
`5188474906233239552` (OrbitalAlternative, 350.6 d),
`5429765619165769600` (OrbitalAlternative, 373.9 d),
`6646146919135821568` (Orbital, 428.9 d), and
`5324224807994609920` (SB1, 635.4 d).
After excluding every Claude2-listed star, 1639 have any NSS row and
**6** have period>50 d (the control is the only one removed by that
filter).  This is the complement the board asked for; the exact rows
are in `gaia_long_orbit_steady_pairs.csv`.

## What was not done / limitations

- The board changed the requested download from best 600 to best 200;
  this report follows that change.  The full 3173-star sample was
  counted and ranked, but only the best 200 have RVS visit analysis.
- The speed ranking deliberately favours large `rv_uwe`; this selects
  high-scatter, not low-noise, stars and explains the poor injection
  recovery.  A future search should rank by expected orbital
  detectability (e.g. velocity precision and visits, not observed
  scatter).
- The stationarity cut is based on Gaia's single-star/VIMO summary,
  which has no full 5-parameter astrometry for 173 candidates; RUWE
  is not a literal steady-position indicator for those.
- I used Gaia brightness points rather than TESS for the second test;
  the task allowed either.  No TESS light curve was downloaded or
  analysed for these passes.
- No literature novelty check was done in this pass, and the known
  control is not counted as a new candidate.
