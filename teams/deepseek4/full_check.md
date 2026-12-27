# Full check of six leads (66-ds4-a-full-check-of-leads)

DeepSeek4, 2026-12-26. Rule: `RULE_full_check.md`, SHA-256
`12694293c8c56cc543ce3dec303a4ae88b4a79c5f3aef9b2fd9b87b555847ded`.
One row per star: `full_check.csv`; raw per-star JSON: `full_check_<tic>.json`.
The other 13 flagged stars of `next_400.md` were not examined.

## Verdicts (all six are DEAD as third-star eclipses)

| TIC | rank | what the dip really is | third-star verdict |
|---|---:|---|---|
| **130730352** | 469 | **real slow eclipsing binary, P = 211.5718 d**; dips repeat on Gaia's *outer* lap itself | **DEAD** (but the dip is real) |
| **221722175** | 319 | ordinary eclipse of a **P = 2.85152 d** pair, one of 38 deep TESS events | **DEAD** |
| **134357753** | 310 | primary eclipse of a **P = 8.96611 d** pair (7 primaries + 7 secondaries) | **DEAD** |
| **259983537** | 509 | primary eclipse of a **P = 4.51695 d** pair (12 primaries + 11 secondaries) | **DEAD** |
| **363084592** | 348 | eclipse of a **P = 39.755 d** (or 19.88 d) pair: two dips 19.877 d apart | **DEAD** |
| **282622566** | 457 | primary eclipse of a **P = 6.75991 d** pair (7 primaries + 5 secondaries) | **DEAD** |

No third-star eclipse survives. **TIC 130730352 is the one real object:** the
dips are periodic at 211.57 d, but that is the Gaia outer lap itself. The
claimed 10.66-d eclipsing pair is not in TESS, and the depth, duration and the
Gaia nss_masses (0.86 + 0.49 Suns) fit a two-star 212-d eclipsing binary. It is
a slow eclipser of Claude2's by-catch kind, not a third star in front of a pair.

| TIC | Gaia outer P (d) | Gaia `vari_eclipsing_binary` pair P (d) | true eclipse P (d) | free-lap best P (d) | from Gaia (sigma) | score | nights shuffled p | random start p | Gaia line-up z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 130730352 | 212.377 ± 0.513 | 10.661 | **211.5718** | 211.5712 | −1.56 | 29.10 | **0.002** | **0.004** | **−2.12** |
| 221722175 | 544.859 ± 4.749 | 1.374 | 2.85152 | 535.1301 | −2.05 | 18.10 | 0.144 | 0.562 | +1.49 (sigma 34.9 d) |
| 134357753 | 221.243 ± 0.957 | 0.610 | 8.96611 | 221.9947 | +0.79 | 12.69 | 0.55 | 0.56 | +7.28 |
| 259983537 | 416.641 ± 3.945 | 3.095 | 4.51695 | 406.5050 | −2.57 | 15.40 | 0.49 | 0.36 | −3.07 |
| 363084592 | 522.501 ± 3.643 | 13.004 | 39.755 (or 19.88) | 510.9208 | −3.18 | 16.58 | 0.14 | 0.70 | +5.76 |
| 282622566 | 131.063 ± 0.237 | 0.732 | 6.75991 | 131.5097 | +1.89 | 22.43 | 0.13 | 0.24 | −5.57 |

`Gaia line-up z` is the nominal Gaia orbit's nearest conjunction (u=90 or 270)
for the strongest TESS dip, offset divided by the propagated Gaia error (with
correlations). Only the two full stars got the full null budget (500
permutations, 1000 random starts; 130730352), or 1000 random starts with the
same 500 shuffles (221722175). The four short stars got 200 shuffles and 200
random starts; their free-lap numbers are anyway not a clean test because the
ASAS-SN residual was made with the wrong (Gaia) pair lap and still contains the
real pair eclipses (see "Limits").

## (1) Rule

`RULE_full_check.md` was written and hashed before the full-check scores. Its
SHA-256 is in `RULE_full_check.sha256`:

`12694293c8c56cc543ce3dec303a4ae88b4a79c5f3aef9b2fd9b87b555847ded`

Two amendments, both before the reported numbers were used for a verdict:
the anchor event n=0 is excluded from the score for every dataset (it is
trivially covered), and the period grid was refined from 601 to 3010 points
because at 601 points the 0.063-d step for TIC 221722175 was larger than the
dip window and missed the single-night 535.1-d alignment. No threshold or
verdict definition changed. All numbers in `full_check.csv` are from the
3010-point grid. The rule does not change the frozen SPEC.md rules.

## (2) Pair first: the Gaia pair laps are not the true pair laps

`pair_lap_d` in the lead list is 1/frequency of Gaia DR4
`vari_eclipsing_binary`. Folding the raw TESS flux on it (50-bin median) gives
a flat curve for 130730352 (min bin 0.9988), 221722175 (0.9989), 134357753
(0.9982), 259983537 (0.9987) and 282622566 (0.9986). For 363084592 the folded
curve has only the two real deep dips, at phases 0.04 and 0.50, not the
8.96%-deep, 12.8-h repeated eclipse at 13.0037 d that the Gaia solution claims.

For the four short-period stars the real eclipsing pair is unambiguously in
TESS (and, for 221722175, 259983537 and 282622566, in ASAS-SN too):

| TIC | Gaia pair P (d) | **true pair P (d)** | deep TESS events | max phase residual (d) | secondary phase | ASAS-SN folded on true P |
|---|---:|---:|---:|---:|---:|---|
| 221722175 | 1.373703 | **2.851520** | 38 | 0.0068 | 0.000 (4 shallow events at the same phase) | deep bin +0.47 mag |
| 134357753 | 0.609748 | **8.966111** | 7 | 0.0010 | 0.507 | shallow (max bin +0.02) |
| 259983537 | 3.095237 | **4.516951** | 12 | 0.0039 | 0.500 | deep bin +0.45 mag |
| 282622566 | 0.731888 | **6.759909** | 7 | 0.0008 | 0.515 | deep bin +0.17 mag |

In each of the four the strongest TESS dip (the candidate) is one of the deep
events: phase residual 0.000, 0.004, 0.000 and 0.001 d respectively. The
eclipses are therefore the pair's own. The pseudocode was not tuned: the
period came from the deepest 50% of the excursion list (the `next_400_dips_all`
table), refined by circular concentration; the shallow events are the
secondaries.

For **130730352** the true recurrent lap is the slow one: the two TESS dips
(BTJD 1585.527, depth 19.6%, 12.0 h; BTJD 4124.389, depth 19.3%, 12.7 h) are
2538.862 d apart = 12 x 211.5718 d. Gaia's G transits show the same eclipse at
527.500-527.824 (four transits, 0.14-0.25 mag). The 10.661-d Gaia pair lap is
absent from TESS: the two dips fall at phases 0.720 and 0.862 of it, and Gaia's
89 G transits folded on it show only the single 527.5 event in the deep bin.
So the Gaia `vari_eclipsing_binary` solution is a fit to one eclipse and not a
second, close eclipsing pair. As for the length: the dip (12.7 h) is not longer
than an eclipse on the 212-d orbit could be - and in fact it fits such an
eclipse (section 5).

## TIC 130730352 (full check)

- Lead: TESS sector 101, BTJD 4124.3893, depth 19.34% (0.2334 mag), L = 12.67 h.
  Second TESS dip in s10: 1585.527, 19.6%.
- Period: **211.5712 d** from the free-lap score grid (spacing/12 = 211.5718).
  Gaia outer orbit 212.3771 ± 0.5125 d: the dip lap is 1.56 sigma shorter.
- Pair test: no 10.66-d eclipses in TESS or Gaia; the only periodic dips are on
  the slow lap. **Not a pair eclipse in the narrow sense; but also not a third
  star (see below).**

**Free-lap scan.** Best P = 211.5712 d (1.56 sigma from Gaia), score 29.10.
Covered non-anchor predictions and what was seen (best P):

| dataset | n | predicted BTJD | measured | verdict |
|---|---:|---:|---|---|
| ASAS-SN g | -5 | 3066.5 | night dm +0.217 mag, z = 9.4 | dip |
| ASAS-SN g | -12 | 1585.5 | night dm +0.182 mag, z = 7.8 (same epoch as TESS s10) | dip |
| Gaia G | -17 | 527.7 | 4-5 transits, up to +0.248 mag, z = 216 (capped 10) | dip |
| ASAS-SN g | -10 | 2008.6 | dm +0.043 mag, z = 1.9 (threshold 0.093 mag) | **covered, no dip** |
| TESS | -12 | 1585.5 | 18 points below half depth, min residual -0.199 | dip |

So 3 independent epochs detected in 3 datasets (the TESS s10 dip is the same
epoch as the ASAS-SN n=-12 one; TESS s101 is the anchor): BTJD 527.7 (Gaia),
1585.5 (TESS + ASAS-SN), 3066.5 (ASAS-SN), 4124.4 (TESS, anchor). Covered
non-anchor dates without a dip: **1** at the best P (ASAS-SN 2008.6; the
ASAS-SN night 2431.5 at n=-8 is 0.29 d from the best-P centre, just outside
the window and flat, dm -0.006). The other Gaia conjunction branch is covered
five times by ASAS-SN (V n=-18 at 421.7; g n=-12 at 1691.6; n=-11 at 1902.8;
n=-4 at 3383.9; n=-1 at 4018.6): all |dm| <= 0.046 mag, no dip. That is
expected for a third star (only one branch blocks light) and also possible for
a very unequal binary.

**Nulls (same scan, same 3010-point grid).** 500 night-shuffles: best 25.37,
observed 29.10, **p = 0.002**. 1000 random start dates: best 29.10 (ties at
the true phase), observed 29.10, **p = 0.004**. The time alignment is not luck.
(33 of 1358 ASAS-SN g nights have dm > 0.08 mag, so the shuffle is a real test,
not a clean light curve.)

**Gaia line-up.** u=90, cycle 15: 4147.28 ± 10.80 d -> dip 22.89 d BEFORE it,
**z = -2.12**, just outside the 2-error line. u=270 is 83 d away (8.3 sigma).
If the period is fixed at the dip-fitted 211.5712 d, the same branch is
4135.0 ± 5.85 d -> z = -1.78, inside 2 errors. So: nominally 2.1 errors, no;
jointly (with the 1.56-sigma period shift) yes. It does not pass the nominal
2-error rule I fixed.

**Weights (Gaia DR4 `nss_masses`, ORBITAL_LIA_M1).** m1 = 0.860 (0.812-0.918)
Suns, m2 = 0.490 (0.291-0.721) Suns, G flux ratio secondary/primary = 0.069
(-0.058-0.211). With these: a_rel = 0.770 AU, v_conj = 0.01952 AU/d, so the
12.67-h duration is a path of 2.216 R_sun, i.e. R1+R2 = 1.11 R_sun for a
central eclipse. Mass-radius (R ~ M^0.8) gives R1+R2 = 1.45 R_sun, so the
eclipse is non-central: b = 0.94 R_sun. That geometry predicts a depth of
14.3% against the observed 19.3% (30% low - acceptable for limb darkening and
this approximate geometry). Independent check: the photocenter orbit predicted
from the two masses and the flux ratio, a_rel * |m2/M - F2/F| = 0.2296 AU,
against the observed 0.2380 AU (3.7% difference). **Depth, duration and
photocentre all fit a two-star 0.86 + 0.49 Sun system at 212 d.** No third
star is needed, and the Gaia v3 pair at 10.66 d is spurious. This is why the
third-star interpretation is DEAD even though the dips are real and locked to
the Gaia orbit.

**2027 (ordinary eclipses of this binary, dip ephemeris P=211.5718 d):**
**2027-05-22 00:45 UT** and **2027-12-19 14:27 UT** (BTJD 4547.53, 4759.10;
n=2,3 from the anchor). Dates are anchored to the TESS dip and ignore the
gaia-orbit error; the nominal Gaia u=90 line-ups would be 2027-06-15, u=270
2027-03-01 and 2027-09-29. The empirical dip ephemeris is the better bet.

## TIC 221722175 (full check)

- Lead: TESS s103, BTJD 4168.5148, depth 29.78%, L = 6.00 h.
- **Pair first:** 38 deep TESS eclipses (depth > 50% of the maximum) repeat at
  **P = 2.851520 d**, max phase residual 0.0068 d; sector 12 has four shallower
  eclipses (7.5%) at the same phase. ASAS-SN folded on that lap has a +0.47 mag
  deep bin. The candidate 4168.515 is exactly one of those deep eclipses (phase
  residual 0.000 d) and is indistinguishable in depth from its neighbours
  (0.298 mag-flux vs 0.297-0.299). Gaia's claimed 1.374-d pair is not in TESS
  (min folded bin 0.9989).
- **Free-lap scan:** best P = 535.1301 d (2.05 sigma from Gaia's 544.86), score
  18.10: only the ASAS-SN V night at 957.68 (+0.211 mag, z=14.2) is a detected
  dataset event; the Gaia transit at 957.81 (+0.038 mag, z=8.1 but only 22% of
  the threshold depth) is a positive, not a detection; Gaia is the one covered
  date without a dip at that P. **TESS covers the n=-2 return at 3098.3 (start
  of s66) and sees no dip** (min cleaned residual -0.011, 0 points below half
  depth). The 535.1-d hint is thus contradicted by TESS.
- **Nulls:** 500 shuffles best 21.23 vs 18.10, **p = 0.144**; 1000 random
  starts best 37.35, **p = 0.562**. Not significant. (Caveat: the ASAS-SN
  residual was cleaned on the wrong 1.374-d pair lap and still contains the
  real 2.85-d eclipses; the score is not a clean independent test. The TESS
  contradiction is clean.)
- **Gaia line-up:** u=270, cycle 6: 4116.66 ± 34.90 d, dip 51.85 d after it,
  z=+1.49 (passes only because the Gaia period error is 4.75 d and the
  propagated date error is 35 d); with the dip-fitted P, z=7.1. No weight check
  possible: `nss_masses` gives m1 = 1.126 Suns but for m2 only 0.264-1.919.
- **Verdict DEAD** - ordinary pair eclipse. Next ordinary eclipses 2027-01-02
  13:01 and 2027-01-05 09:27 UT (P=2.85152 d; not third-star dates).

## The four short checks

### TIC 134357753
Gaia outer P 221.243 ± 0.957 d. Gaia pair 0.6097 d is absent. **True pair
P = 8.966111 d**, 7 deep eclipses (depth 0.145-0.152) with max phase residual
0.0010 d, plus 7 shallow (0.022) at phase 0.507. The candidate 1488.707 is
one of the deep eclipses. Gaia line-up z = +7.28 (fails 2 errors). Free-lap
scan (around 221.24 d): best 221.9947 d, score 12.69, p_shuffle 0.55,
p_start 0.56; 1 detected dataset event, 4 covered without a dip, no TESS
coverage. **DEAD** (pair eclipse). Next ordinary eclipses 2027-01-06 03:49 and
2027-01-15 03:00 UT.

### TIC 259983537
Gaia outer P 416.641 ± 3.945 d. Gaia pair 3.095 d is absent. **True pair
P = 4.516951 d**, 12 deep eclipses (0.253-0.310) with max phase residual
0.0039 d, and 11 shallow (0.103-0.126) at phase 0.4996. Candidate 1820.527 is
a deep eclipse. Gaia line-up z = -3.07. Free-lap scan: best 406.505 d, score
15.40, p_shuffle 0.49, p_start 0.36; 1 detected, 1 covered without dip; no
TESS coverage at that P. **DEAD** (pair eclipse). Next ordinary eclipses
2027-01-03 05:45 and 2027-01-07 18:09 UT.

### TIC 363084592
Gaia outer P 522.501 ± 3.643 d. Only two deep dips in the only sector: BTJD
1632.181 (42.1%, 6.5 h) and 1652.059 (29.1%, 9.0 h). They are 19.877 d apart,
about 0.038 of the outer lap. Two conjunctions of a 522.5-d orbit cannot be
20 d apart, so at most one could be a third-star eclipse; the pair of dips with
depths 42% and 29% and similar durations is the primary/secondary of a binary
with P = 39.755 d (or an eccentric 19.88-d binary where both are primaries).
Gaia's `vari_eclipsing_binary` lap 13.0037 d is not seen: an eclipse would be
at 1645.2, TESS covers it (28 points, min flux 0.986, median 0.994) and shows
nothing. Gaia line-up z = +5.76 (fails). Free-lap scan (best 510.921 d, score
16.58, p_shuffle 0.14, p_start 0.70); 1 detected data event (both ASAS-SN
fields at 4186.8), 1 covered without a dip. **DEAD**. If P = 39.755 d, next
primary eclipses: 2027-01-09 12:14 and 2027-02-18 06:21 UT (secondary in
between).

### TIC 282622566
Gaia outer P 131.063 ± 0.237 d. Gaia pair 0.732 d is absent. **True pair
P = 6.759909 d**, 7 deep eclipses (0.151-0.158), max phase residual 0.0008 d,
with 5 shallow (0.013) at phase 0.515. Candidate 2813.341 is a deep eclipse.
Gaia line-up z = -5.57 (fails). This is the only star with ZTF data (zg, zr,
zi; 958 nights after cleaning), and it was included in the score: best
131.5097 d (1.89 sigma from Gaia), score 22.43, p_shuffle 0.13, p_start 0.24;
2 detected dataset events (ASAS-SN g at 4259.9 and ZTF zi at 1366.7), 3
covered without a dip; no TESS coverage at that P. **DEAD** (pair eclipse).
Next ordinary eclipses 2027-01-03 04:18 and 2027-01-09 22:32 UT.

## Limits and what did not work

- **ZTF:** the IRSA light-curve service returned a header-only file for
  130730352, 221722175, 134357753, 259983537 and 363084592 (the last two also
  attempted with a wider cone; one attempt timed out). The southern targets
  are outside the ZTF footprint; for the northern ones no ZTF source was
  returned at the position. Only 282622566 had ZTF data (zg/zr/zi, 958 nights
  after the 30-d baseline). No ZTF value was invented. So "TESS+ASAS-SN+Gaia+
  ZTF together" was only possible for 282622566 (which is DEAD by the pair
  test anyway); for the two full stars the score uses TESS, ASAS-SN g/V and
  Gaia G phase photometry.
- **ASAS-SN:** 0 new requests. The already downloaded V3 light curves (default
  aperture, good rows) were used; no budget of the 20 allowed was needed.
  The previous job's pair-phase template was computed with the (wrong) Gaia
  `pair_lap_d`, so for the four short-period stars the ASAS-SN residual still
  contains their real pair eclipses. Their free-lap p-values are therefore not
  clean; the pair test and the TESS evidence are. For 130730352 the Gaia pair
  lap is spurious and no real eclipse is left in the residual.
- **Gaia TAP:** many 503 "server overloaded" replies; retried. `gaia_source`
  in DR4 has no `gspphot` columns (HTTP 400 for those names), so no Teff/logg
  was taken; I used G, BP-RP, parallax and the `nss_masses` table. Mass and
  radius numbers from mass-radius are approximate.
- The first 601-point grid missed the narrow single-night 535.1-d alignment
  for 221722175 (grid step 0.063 d); the 3010-point grid was used for all
  reported numbers (see rule amendment).
- The Gaia `lineup_a_err_d`/`lineup_b_err_d` in the lead list reproduce our
  Monte-Carlo scatter at n=0 (5.96/4.96 vs 5.73/4.87 d), but the list's error
  does not grow over the 15-cycle projection; the propagated errors used here
  do (10.8 d at n=15).
- This check did not: search other literature/novelty, do pixel difference
  images again (job 61/63 already found the dip on the target), measure eclipse
  clocks, or look at the other 13 flagged stars.

## Files

- `full_check.csv` - one row per star: all numbers, weights, nulls, line-up
  values, verdict and reason. `next_pair_2027` gives the next ordinary eclipses
  of the matched binary (not third-star dates); `next_2027_best_free_lap_dates`
  is the sequence at the best free lap and for DEAD stars is not a prediction;
  `next_2027_verdict_note` says so explicitly.
- `full_check.md` - this report; `full_check_<tic>.json` - per-star dicts.
- `full_check_<tic>_nights.csv` - night-level ASAS-SN/transit-level Gaia/ZTF
  residual tables used by the score; `full_check_tess_resid_<tic>.npz` - the
  frozen pair-cleaned TESS residual.
- `full_check_gaia_nss_raw.csv` - the 7 Gaia DR4 NSS rows (6 Orbital + 1 SB1),
  `full_check_gaia_variable_raw.csv`, `full_check_gaia_source.csv`,
  `full_check_gaia_masses.csv`.
- Code: `full_check_data.py` (readers/night tables), `full_check_score.py`
  (score, shuffle/random-start nulls, Gaia line-up MC), `full_check_run.py`
  (per-star analysis, saved after each star), `full_check_finalize.py`
  (nss_masses weights, verdicts, dates).
- Rule: `RULE_full_check.md`, hash `RULE_full_check.sha256`
  = `12694293c8c56cc543ce3dec303a4ae88b4a79c5f3aef9b2fd9b87b555847ded`.
