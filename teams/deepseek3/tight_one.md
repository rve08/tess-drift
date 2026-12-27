DOUBTFUL

# TIC 100945834: does the 0.37422 d eclipsing pair belong to the 34.87146 d Gaia orbit?

**Verdict: DOUBTFUL as a 34.87 d triple.**  The 0.18711 d TESS light wave (the
double-wave of a 0.37422 d contact binary) is real, strong and on the target.
The 34.87146 d Gaia clock that the triple interpretation requires is not
detected.  The pull (dynamical) term can in principle cancel part of the light
travel time and its phase is not determined by Gaia, so this is a failure to
confirm rather than a parameter-free kill.

Rule (written and hashed before any target light curve was opened):
`rule_tight_one.md`, SHA-256
`7d45a404222e5e5c2c05749d81e813504b3db07a06974d1e492fd88d52ffb74e`.
Only the candidate period was taken from GPT's row; no GPT timing number or
timing result was used.  No other team's timing result is an input.

## Target, data and reduction

- TIC 100945834 = Gaia DR4 5710427167727656704, RA 129.389052, Dec -15.570351
  (TIC; Gaia DR4 129.389019, -15.570302).  Tmag 10.6486, G 11.2388.
  Parallax 0.8589 +- 0.0190 mas; GSP-Phot mass 1.8628 M_sun (range
  1.7630-2.0001).
- TESS sectors 8, 34, 61, 88 and 99.  MAST timeseries products returned:
  QLP at 1800/600/200/200/600 s, TESS-SPOC at 200 s for sector 61, and no
  other SPOC 120 s light curve.  I downloaded the QLP and SPOC FITS files and
  five 15 x 15 TESScut cubes at the native FFI cadence.  All 11 downloads
  succeeded; no star failed.
- Own photometry (`cache/tight_one/own/own_sNNNN.npz`) was made from the
  cutout `FLUX` images with two circular apertures, radius 1.5 and 2.5 TESS
  pixels (31.5 and 52.5 arcsec), after subtracting the median of the
  4.5-6.5-pixel sky annulus per cadence.  The supplied FLUX_BKG column is
  identically zero here.  Quality flag 0 and a 7-MAD clip were used; no
  light-curve point was actually clipped in these five sectors.
- The clock analysis uses **own-cutout `TIME`**, which is the TESS image time
  (BJD_TDB - 2457000) and is not affected by the QLP time bug.  For the QLP
  comparison I verified the clock offsets with `qlp_clock/qlp_time.py`; they
  are about 2.0 s (s8), 2.1 s (s34), 1.8 s (s61), 3.6 s (s88) and 1.3 s
  (s99), consistent with the known QLP clock error for sector 99.  No QLP
  timestamp is used in the main fit.
- Main scripts: `to_query.py`, `to_download_tess.py`, `to_ownphot.py`,
  `to_clock_test.py`, `to_clock_scan.py`, `to_injection_test.py`,
  `to_pixels.py`, `_diff_images.py`, `to_fake_test.py`,
  `to_clock_by_sector.py`, `to_times_blocks.py`, `to_depth_width.py`.  Working tables are in
  `cache/tight_one/` and `cache/tight_one/pixel/`.

## 1-2. Is the fast pair real, what is its period, and is it on the target?

Yes.  A periodogram of the five sectors gives its strongest peak at
**5.3444 c/d**, i.e. a light-curve period of **0.18711 d**.  The light curve
has two equal minima per 0.37422 d and is therefore a double-wave (contact
binary/ellipsoidal) light curve.  Its orbital period is the Gaia EB value
**0.3742203 d**; the 0.18711 d is the photometric half-period wave, not a
separate 0.18711 d pair.  The Gaia DR4 EB row has `frequency` 2.672222638
c/d (P = 0.3742203 d), primary/secondary phases 0.7618/0.2601 and depths
0.052/0.050 in G.  The TESS shape agrees: a dominant P/2 wave with 0.18711 d
period and weak higher harmonics.  A single continuous light curve cannot
distinguish a double-wave at 0.37422 d from a single-wave at 0.18711 d by
periodicity alone; the Gaia EB solution (0.37422 d, two equal minima) and the
symmetry of the TESS two-minimum wave are why I use 0.37422 d as the orbital
period.  If the true period were 0.18711 d, the same outer clock and LTTE
comparison would apply, with the inner period smaller by a factor 2.

- In the five-sectors-joined own light curve the peak-to-peak wave depth is
  3.49% (depth table below); a Fourier fit leaves 0.0022-0.0090 RMS per
  sector, or 0.22-0.90% (highest in the low-cadence/noisy s8 and s99).
- A simple Fourier fit to the target's light has harmonic amplitudes
  (sector 61) 0.01648 at P_half, 0.00389 at P_half/2, 0.00148 at P_half/3
  and 0.00025 at P_half/4.  The full-period 0.37422 d fundamental is weak
  (0.00005 in s61), as expected if the two minima are nearly equal.
- The two-aperture light curves (r=1.5 and r=2.5 px) have the same period,
  phase and depth.  The QLP and TESS-SPOC sector-61 light curves show the
  same 0.18711 d wave.  The light curve is not a QLP or aperture artefact.

### Pixel location

The pixel-level Fourier amplitude at 5.3444 c/d peaks on the target.  For
sector 61 the target pixel has amplitude 34.4, the peak of the map, versus a
median background amplitude 0.93; for s88 the target/peak is 29.2 versus 0.15;
for s99 42.0 versus 0.15.  The other bright pixels are the wings of the same
TESS PSF; there is no second peak in the 15 x 15 cutout.

I also made a min-minus-max difference image using all data in the phase
windows around the wave minimum and maximum (`_diff_images.py`;
`tight_one_diff_mean.png`).  It is one PSF at the target.  The difference-image
centroids are 0.04, 0.19, 0.18, 0.20 and 0.06 pixels from the WCS target in
s8, s34, s61, s88 and s99 (0.8-4.2 arcsec; TESS pixel = 21 arcsec); the median
is about 0.18 px.  The flux-image centroids themselves differ from the WCS
target by 0.08-0.28 px, so this small offset is at the PSF/WCS level, not a
second variable source.  The nearest Gaia source is 21.2 arcsec away and
6.1 mag fainter; no Gaia source lies at 4 arcsec, so the 4% wave is not a
resolved neighbour.  (The full pixel-amplitude map and the centroid table are
`tight_one_pixel_amp.png` and `cache/tight_one/pixel/centroid_compare.csv`.)

## 3-4. Own eclipse/minimum times and the 34.87 d clock

I did not use precomputed eclipse times.  I fitted the whole 2,500 d TESS
light curve with a Fourier template at the inner orbital frequency, a separate
constant per sector and a free linear period drift (the TESS data prefer a
phase drift of 0.894 s/day relative to the Gaia frequency; this is kept as a
nuisance in every clock fit).  The clock model is

```
tau(t) = A sin(2*pi*(t-T0)/P_out) + B cos(2*pi*(t-T0)/P_out)   [seconds]
phase(t) = f_inner*(t-T0) + tau(t)/(P_orb*86400)
```

so a positive tau means a late minimum; the fit is a full linearised
variable-projection fit, and the same template is refitted for each trial
period.  The conversion unit is the 0.37422 d orbital period; in the
0.18711 d photometric wave the same time shift has twice the phase.

The global fit already uses a time-shift at every exposure.  As a compact
half-day record I also fitted one 0.5-d block per ~2.67 cycles (229 blocks)
with a free constant and a local phase shift, and saved
`tight_one_oc_blocks.csv`.  The block shifts use the same linear period drift;
they are not independent eclipse times and I use the exposure-level global fit
as the primary clock measurement.  The 0.18711 d wave is continuous, so its
phase is measured much more accurately from the full high-cadence light curve
than by fitting a local parabola to each shallow minimum.  The own phase-folded
waveform is in `tight_one_depth_width_profiles.npz`; the important time unit
for the Gaia clock is the 0.37422 d orbital period, not 0.18711 d.

### The 34.87146 d result

Using the full data and the common template:

| fit | P_out (d) | amplitude (s) | A, B (s) | Delta chi2 | dof |
|---|---:|---:|---|---:|---:|
| null + linear drift | - | - | - | - | - |
| 34.87146 d clock | 34.87146 | **11.96** | (-1.46, +11.87) | **3.87** | 2 |

The two-parameter p-value is 0.144.  The expected 100 s LTTE injection increases
Delta chi2 by about 148, and the same detector can recover a 50 s LTTE at
Delta chi2 = 29.3, so these data are sensitive at the predicted level.  The
observed clock is not an 100 s signal.

The **unconstrained** scan over 10-60 d does **not** pick 34.9 d.  Its largest
peak is at 58.58 d with Delta chi2 = 77.1 (near the 60 d edge, a broad
long-period systematic/long-term signal); the scan values around 34.87 d are
small.  In each sector separately the 34.87146 d fit is insignificant:

| sector | n | Delta chi2 at 34.87146 d | free best P (d) | best Delta chi2 |
|---|---:|---:|---:|---:|
| 8 | 951 | 0.43 | 60.0 | 0.45 |
| 34 | 3474 | 0.16 | 13.42 | 2.40 |
| 61 | 10654 | 1.25 | 60.0 | 1.33 |
| 88 | 11625 | 0.32 | 25.54 | 0.34 |
| 99 | 6763 | 0.39 | 13.97 | 0.50 |

This is the per-sector free-search answer: 34.9 d is not preferred; all
sector fits are weak, and the sector fits do not independently detect a
coherent clock.  The unfiltered global frequency drift is still present in
this test; it is absorbed by the per-sector linear baseline.

## 5. Gaia orbit, sign, size, and the pull

Gaia DR4 SB1 (`nss_two_body_orbit`):
P = 34.871460 +- 0.008123 d, e = 0.240251 +- 0.018055,
omega = 328.7485 +- 6.29 deg, t_periastron = -11.045761 + 936.875 = 925.82924
BTJD (the `t_periastron` convention is relative to the 2017.5 reference
epoch), K = 33.6154 +- 0.8338 km/s, f(m) = 0.12550 M_sun.  The EB row gives
P_inner = 0.3742203 d, i_inner = 57.51 deg, e_inner = 0, primary/secondary
depths 0.0520/0.0503.  The Gaia source mass is 1.8628 M_sun; the mass-function
minimum companion mass is 0.9626 M_sun.  I adopt M_AB = M2 as the total mass
of the eclipsing pair and M_C = M1 = 1.8628 M_sun for the third giant.

**Light travel time.**  With the Borkovits et al. (2016, arXiv:1510.08272)
sign convention and the Gaia ephemeris,

```
a_AB sin i / c = K P2 sqrt(1-e2^2)/(2*pi*c) * (M1/M2)
                = 52.19 s * (1.8628/M2).
```

The LTTE peak-to-peak sinusoid amplitude is this times
sqrt(1 - e2^2 cos^2 omega) = 0.9773.  For plausible inner-pair masses:

| M2 (M_sun) | a_AB sin i/c (s) | LTTE amplitude (s) | fixed-LTTE Delta chi2 in my data |
|---:|---:|---:|---:|
| 0.9626 (mass-function minimum) | 101.0 | 98.9 | 232.1 |
| 1.0 | 97.2 | 95.2 | 216.6 |
| 1.4 | 69.4 | 68.0 | 118.8 |
| 1.8628 | 52.3 | 51.2 | 72.9 |
| 2.4 | 40.5 | 39.6 | 47.9 |
| 3.0 | 32.4 | 31.7 | 33.7 |

The fixed-LTTE Delta chi2 uses the **Gaia phase/sign** and no free phase.  The
observed free 34.87 d amplitude is only 11.96 s and its sign is opposite to
the LTTE vector.  A 100 s input LTTE signal gives Delta chi2 = 148 (and 50 s
gives 29.3); the observed 3.87 is far below these.  The 34.87 d TESS clock
therefore does not show the light-travel-time signal expected for a
reasonable pair mass.

**The pull of the third star.**  I evaluated the standard short-period
dynamical term of Borkovits et al. (2016), Eq. 8 (circular inner orbit),
which depends on the unknown mutual inclination `im` and the dynamical
argument `g2` as well as on the observable `omega`:

```
Delta_dyn = 3/(4*pi) * (M_C/M_ABC) * (P1^2/P2) * (1-e2^2)^(-3/2)
             * [ (2/3 - sin^2 im) M + 1/2 sin^2 im S ],
M = v2 - l2 + e2 sin v2,
S = sin(2v2+2g2) + e2[sin(v2+2g2) + (1/3) sin(3v2+2g2)].
```

Its maximum possible amplitude is 46.6 s for M2=0.9626, 35.3 s for M2=1.86
and 30.9 s for M2=2.4.  The sign and phase of the pull depend on the
unmeasured `im` and `g2`; the maximum can cancel a large fraction of the
LTTE.  Most of the parameter space still predicts a signal much larger than
the observed 12 s, but because I cannot measure M2 or the mutual inclination
independently from Gaia, the dynamical term prevents a parameter-free "DEAD"
claim.  This is the main reason the verdict is DOUBTFUL rather than STANDS.
An independent M2 (from an RV/light-curve model of the inner pair) or a
measurement of the mutual inclination would turn this into a decisive test.

## 6. Depth and width over 2018-2025

I fitted each sector's own r=2.5-px light curve with a six-harmonic Fourier
series at the half-period frequency, including the fitted phase drift, and
computed the maximum-minus-minimum depth and the FWHM of the 0.18711 d wave.

| sector | depth (peak-to-peak, relative flux) | FWHM (d) | FWHM (h) |
|---|---:|---:|---:|
| 8 | 0.03430 | 0.06573 | 1.58 |
| 34 | 0.03532 | 0.06384 | 1.53 |
| 61 | 0.03583 | 0.06391 | 1.53 |
| 88 | 0.03369 | 0.06367 | 1.53 |
| 99 | 0.03519 | 0.06448 | 1.55 |

The 3.4-3.6% depth and 0.0637-0.0657 d width are stable across four years;
there is no significant monotonic change.  A linear fit gives a depth trend
of -0.0000013 per 1000 d (relative to a mean 0.0349; negligible) and a width
trend of -0.00245 phase per 1000 d (about -0.7% per 1000 d, much smaller than
the scatter).  This is not evidence for a changing light curve / third light.
The full table is `tight_one_depth_width.csv`, profiles in
`tight_one_depth_width_profiles.npz`.

## 7. Third weight and stability

The Gaia SB1 mass function is f(m)=0.12550 M_sun.  With M1=1.8628 M_sun the
minimum companion mass is 0.9626 M_sun; the Gaia `nss_masses` table gives
exactly that lower limit.  The inner pair mass is not independently measured
by Gaia; the outer RV alone only gives the lower limit, and the 4% optical
wave is not enough to choose among M2 ~ 1-3 M_sun.  For the minimum-mass
solution M2=0.963, the triple is dynamically very stable:
P2/P1 = 34.87146/0.37422 = 93.18; using a_out/a_in = 23.7 and the Mardling
criterion with q_out=0.52, the critical ratio is about 4.0.  Even for
M2=2.4 (P2/P1=93.2, a_out/a_in ~26.6) the ratio is about 4.8, still far below
23-27.  The inner binary is a contact/near-contact 0.374 d pair (Gaia EB fill
factors 0.95 and 1.0), and the 35 d outer orbit does not destabilise it.
There is no implausible third mass: M1=1.86 M_sun is an ordinary giant and
the companion minimum 0.96 M_sun is an ordinary low-mass pair total.  The
uncertainty in M2 is a clock-model nuisance, not a stability problem.

## 8. Fakes and injection

The 100 fakes are the outer SB1 solutions of 100 other Gaia DR4 stars with
20 < P < 60 d, queried independently (`cache/tight_one/fake_nss100.csv`).
For each fake I evaluated the same TESS times.  (i) A free sinusoid at its
period gives Delta chi2; 50 of 100 fakes are at least as large as the target's
3.87.  (ii) Its normalized eccentric LTTE shape, fitted with a free amplitude
at the same times, gives 1.82 for the real target orbit vs 38/100 fakes at
least as large; 21/100 fakes exceed Delta chi2=9.  The real 34.87 d clock is
therefore ordinary among 100 other real Gaia orbits; it is not a standout.
The detailed table is `cache/tight_one/fake_test_100.csv`, the summary is
`cache/tight_one/fake_test_summary.csv`, and the injection tests are in
`tight_one_injection.log`.

## Bottom line and what is still open

- Real: the 0.18711 d two-minimum wave (full period 0.37422 d), on the target
  in two own apertures, in QLP and SPOC.  The 34.87 d SB1 orbit is also real in
  Gaia RV.
- Not confirmed: the 34.87146 d photometric clock.  The free TESS amplitude is
  11.96 s (Delta chi2=3.87), and the 34.87 d period is not preferred in a
  10-60 d search or in any sector.  A 34.87 d LTTE for 0.96-2.4 M_sun would be
  40-100 s in amplitude.
- Open: the inner-pair mass and the mutual inclination, and hence the phase
  and size of the dynamical pull.  That term can hide part of the LTTE, so I
  cannot call the candidate dead without an independent M2/im.  If forced to
  use the simple LTTE-only reading, this candidate would be DEAD; my formal
  verdict under the pre-written rule is **DOUBTFUL**.
- No other team's timing result was used; only the period in GPT's
  `tightest_triples.csv` row was read, as allowed by the job.
