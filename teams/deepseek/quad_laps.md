TIC 459959916: UNDECIDED
TIC 95928255: UNDECIDED

# 4-laps-deepseek: test Gaia lap orbits against TESS eclipse times

I used my own code and did not read another team's report on these stars
before finishing this analysis. The source of the Gaia orbit parameters is
`teams/claude/shared/quad_laps.csv`; formulas are from
`teams/claude/RULE_quad_laps.md`.

## Light curves and eclipse times

All light curves are TESS quality-zero, finite positive-flux data from MAST
(at most five requests at a time). I chose the best-cadence usable product
per sector:

| TIC | sectors used (cadence) |
|---:|---|
| 459959916 | 5 QLP KSPSAP 30 min; 32 TESS-SPOC PDCSAP 10 min; 98 SPOC PDCSAP 2 min |
| 95928255 | 8 QLP KSPSAP 30 min; 35 QLP KSPSAP 10 min; 61 QLP DET 200 s; 88 QLP DET 200 s |

In each sector I fitted jointly a quadratic baseline per orbit segment and
a Fourier series in **both** pair periods (30--80 harmonics per pair,
depending on cadence). The two periodic waveforms are separated by the
simultaneous fit; I then measured each primary/secondary phase centre from
its reconstructed waveform. Internal pair periods (`iter2`) were refined to
1.054501 and 8.7705 d for TIC 459959916 A/B and 2.365321 and 4.429736 d for
TIC 95928255 A/B. Phase errors come from 600 Monte-Carlo draws of the
least-squares coefficients (their covariance scaled by residual variance).
The fitted residual RMS is 0.0022--0.0056 in the star-1 sectors and
0.0065--0.0144 in the star-2 sectors. The code is `quad_fourier_dev.py`,
`quad_measure.py`; detailed machine-readable times, phase errors, depths and
fit diagnostics are in `quad_measurements/sector_times.csv` and
`fit_diagnostics.csv`.

**TIC 459959916** (times in BTJD; +/- are formal 1 sigma in seconds):

| sector | A primary | A secondary | B primary | B secondary |
|---:|---:|---:|---:|---:|
| 5 | 1449.6637 +/- 61 | 1450.1922 +/- 84 | 1447.5071 +/- 118 | 1451.8727 +/- 202 |
| 32 | 2187.8112 +/- 70 | 2188.3391 +/- 69 | 2184.1962 +/- 59 | 2188.5698 +/- 95 |
| 98 | 4017.3748 +/- 58 | 4017.9006 +/- 78 | 4017.2498 +/- 38 | 4021.6441 +/- 66 |

The waveform depths for A are 1.7--1.9% (primary) and 1.3--1.6%
(secondary), and for B 4.1--5.4% (primary) and 2.4--3.1% (secondary).
All four eclipse kinds were measured in all three sectors.

**TIC 95928255**:

| sector | A primary | A secondary | B primary |
|---:|---:|---:|---:|
| 8 | 1525.2200 +/- 61 | 1526.4013 +/- 79 | 1527.6502 +/- 377 |
| 35 | 2265.5574 +/- 12 | 2264.3750 +/- 16 | 2262.8751 +/- 85 |
| 61 | 2975.1520 +/- 15 | 2973.9696 +/- 20 | 2975.9452 +/- 84 |
| 88 | 3706.0328 +/- 16 | 3704.8508 +/- 21 | 3706.7948 +/- 80 |

Pair A has deep eclipses (~26--38% primary, 21--29% secondary). Pair B has
one detectable eclipse kind (~7--8.5% deep); the reconstructed waveform has
no other dip above 0.5%, so the B secondary is not measurable in these data.
That is an upper limit, not an invented zero.

## Timing model and fits

I used Gaia's `G(t)=(1-e^2)sin(v+omega)/(1+e cos v)+e sin omega` and
`M(t)=v-l+e sin v`, fixed e and omega, and fitted per pair
`t = T_kind + P_pair*n + s*G(t) + d*M(t)` with d>=0 and independent start
offsets for primary and secondary. The Gaia TCB epoch was shifted by -20 s
to TDB. `P_out,e,omega,t_peri` were fixed at Gaia first; I also refit with
`P_out,t_peri` free within +/-2 Gaia errors. Code: `quad_fit.py`;
`quad_measurements/fit_summary.csv`.

The fitted times are the average centres of many eclipses per sector; their
formal covariance errors assume white residuals. I checked the white-error
interpretation against the fit residuals below. No external ASAS-SN/ZTF/Gaia
light was added to the timing fits; a Sky Patrol light curve for TIC
95928255 exists (13,670 V/g measurements) but I did not use it. This is the
main remaining limitation.

| TIC / pair | N | chi2 (dof) | chi2 steady | delta-chi2 (2 extra) | Gaussian equiv. | s (s) | d (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 459959916 A | 6 | 2.93 (1) | 24.51 | 21.58 | 4.26 sigma | -284 +/- 4987 | 0 (boundary) +/- 1154 |
| 459959916 B | 6 | 238.8 (1) | 1048.0 | 809.2 | formal only, model rejected | -2748 +/- 1038 (unusable) | ~0 +/- 214 (unusable) |
| 95928255 A | 8 | 3.90 (3) | 88.89 | 84.99 | **8.95 sigma** | **-117.9 +/- 15.0** | 23.5 +/- 3.9 |
| 95928255 B | 4 | 0.00 (0) | 760.79 | 760.79 | saturated fit | +2088 +/- 113 | 431 +/- 29 |

For TIC 95928255 A, freeing P_out and t_peri inside +/-2 errors gave
P_out=261.9104 d, t_peri=933.608 BTJD, chi2=3.90, and the same s,d
(s=-117.9 s). For TIC 459959916 A it gave almost no change (chi2=2.93,
s=-286 s). For 459959916 B even the bounded refit had chi2=148 for one
residual degree of freedom (and required P_out at its +2 sigma edge); the
fixed-Gaia B residuals are 585,257,-162,-1665,-670,+506 s in p/s/sector
order. The pair-B secondary-minus-primary separation changes by ~40 minutes
over the seasons, which a constant secondary phase cannot absorb; it is
probably intrinsic apsidal motion or low-cadence systematics within pair B
rather than evidence against the outer orbit. With only 3 epochs per kind,
pair B alone cannot constrain s and d (3 points for four linear unknowns).
I therefore do not treat that fit as a clean FAIL.

### Swing sizes and weight ratio

With Gaia's eccentricity and omega, G spans 2.000 (TIC 459959916) and
1.8249 (TIC 95928255). Peak-to-peak light-time swing is `|s| * G_range`:

- **TIC 459959916:** pair A nominal swing **568 s** but its uncertainty is
  ~10000 s; pair B cannot provide a reliable swing (the model is rejected,
  formal -2748 s is not usable). No trustworthy weight ratio.
- **TIC 95928255:** pair A **215 s** peak-to-peak (+/- ~27 s); pair B
  **3810 s** peak-to-peak (+/- ~205 s) formally. The formal coefficient
  ratio is `|s_A/s_B| = 0.0565`, or `|s_B/s_A| = 17.7`; literally this
  would make pair A ~17.7 times heavier than pair B. **Do not quote that
  ratio as a mass result:** pair B has 4 measurements and 4 fitted linear
  parameters, so its fit is exactly saturated. Its formal B amplitude
  corresponds to ~4.2 AU of light travel and is inconsistent with a simple
  system where the Gaia photocentre semi-axis is 0.25 AU unless the
  component assignment is very unusual. Pair A, in contrast, has
  `|s_A|=118 s`; Gaia's `photocentre_a_mas/parallax = 0.612/2.425 = 0.252
  AU`, whose light-time amplitude is 0.252 AU x 499 s/AU = 126 s, in good
  agreement with the measured 118 +/- 15 s. That agreement supports the
  Gaia orbit as the pair-A outer-orbit shape.

### Invented-orbit control (300 orbits)

`quad_null.py` replaced Gaia's (P_out, phase, eccentricity, omega) by 300
random orbits, with lap times log-uniform from 100 to 1500 d, random phase
over the orbit, random e in [0,0.85], random omega; I refit the same s,d
(d>=0) and all linear timing parameters to our measured times. The null
files are `quad_measurements/null_<tic>_<pair>.csv`.

| TIC / pair | real chi2 | fraction of random orbits fitting as well or better | Gaia better than |
|---|---:|---:|---:|
| 459959916 A | 2.93 | 183/300 | 39.0% |
| 459959916 B | 238.83 | 257/300 | 14.3% (model itself rejected) |
| 95928255 A | 3.90 | 87/300 | **71.0%** |
| 95928255 B (saturated) | 0 | not informative | -- |

For TIC 95928255 A, even restricting the invented orbits to circular
sinusoids or to Gaia's own e,omega with random period/phase gave Gaia only
68.3--71.0% (never the required 95%). For TIC 459959916 it was only
37--43% for all variants. Thus neither star passes the pre-written
"better than 95% of 300 invented orbits" criterion.

## Verdicts against the rule

**TIC 459959916 -- UNDECIDED.** Only three TESS sectors and 30-min cadence
in the first sector limit the test. Pair A's delays are preferred over a
steady clock by delta-chi2=21.6 for two extra parameters
(p=2.1e-5, 4.26 sigma), short of the required 5 sigma; its s is not
individually significant (-284 +/- 4987 s), and the formal feature is partly
at the d=0 gravity boundary. Pair B is measured but does not fit a constant
secondary-phase Gaia-orbit model (chi2 239 for 1 dof); this may be apsidal
motion/internal pair-B phase drift or low-cadence bias and cannot cleanly
kill the orbit. Gaia's shape is better than only 39% of invented orbits for
pair A. It fails the pass conditions, but the delays are not a clean
measured contradiction, so **UNDECIDED**, not FAIL.

**TIC 95928255 -- UNDECIDED.** Pair A gives a strong improvement over a
steady clock (delta-chi2=85.0, 8.95 sigma with 3 residual dof), a good Gaia
fit (chi2 3.90), and an amplitude consistent with Gaia's photocentre. The
nominal signs are opposite: s_A=-118 s, s_B=+2088 s. However the invented
orbit test fails badly (Gaia better than only ~71% of 300 random orbits,
not 95%); indeed arbitrary period/eccentricity shapes can fit three epochs
of delays almost as well. Pair B has only one measurable eclipse kind,
its four-point fit is saturated (0 residual dof) and gives an inflated
formal amplitude, so neither its sign nor the 17.7 ratio is independent
evidence. The delays therefore show real timing variation, but do not yet
distinguish Gaia's specific outer orbit from arbitrary orbits with the
same few TESS epochs. **UNDECIDED**, not PASS and not FAIL. Additional
epochs from ASAS-SN/ZTF/Gaia light curves would be the decisive next step.
