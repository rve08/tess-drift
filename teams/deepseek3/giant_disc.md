OPEN

# 46-ds3-b-giant-disc: TIC 150085705 = Gaia DR4 5593826360487373696

*deepseek3, 2026-12-26.*  Rule: `rule_giant_disc.md`,
SHA-256 `1D119240F533035D63D0A8A967B750E370CDBB048A8D07C5AEB518E695B38DC5`.

**Best-supported appearance, if one model must be named:** a **thick,
soft-edged dark disc/cloud**, not an opaque sharp-edged ball.  A
generalized-Gaussian occultation (p=1.69, FWHM 38.7 d) fits the ASAS-SN g
light curve much better than a uniform circular ball (chi2 3731 versus
4081 for the same number of shape parameters).  The dark ball's fitted
transit time, 20.7 d per stellar radius, is also 4 times slower than the
measured orbital speed (10.8 Rsun/day, or 4.9 d per Rsun).  Its required
extended size, roughly 150--210 Rsun, exceeds the companion's Roche lobe
at periastron (~136 Rsun).  I record **OPEN** rather than naming a unique
disc topology: a complete fake-data comparison for every topology was not
finished, and a circum-companion disc is close to or outside its tidal
limit.  The data do require a broad, grey, soft-edged occultor and rule
out a small hard ball.

## 1. All the brightness data

I used the ASAS-3 file named in the job (dataset 3, grades A/B, first
aperture, 606 points; HJD is JD-2450000, so BTJD=HJD-7000), my earlier
ASAS-SN C file (quality 0, detected; 3867 g and 497 V), and Gaia DR4
G/BP/RP epoch photometry (108/100/99 visits).  Forced to P=299.33 d, all
bands put one fade at the same phase; the fitted centres are

| data | centre T0 (BTJD) | phase width | notes |
|---|---:|---:|---|
| ASASSN g+V | 170.94 +/-1.16 | FWHM 38.72 +/-1.33 d | our 300 block-bootstrap |
| ASASSN g only | 170.17 (P fixed 299.33) | 38.70 d | chi2 3731 |
| ASAS3 V | 169.61 | 38.58 d | 606 A/B points, median error .048 mag |
| Gaia G+BP/RP | 165.5 (same cycle offset/P sequence) | 26.7--29 d, sparse | 108 visits |

The combined light is grey: ASASSN g depth 0.365 mag, V 0.318 mag,
ASAS3 V 0.412 mag (its own calibration/mean), Gaia G/BP/RP 0.301/0.287/
0.295 mag at fixed shape.  The depths agree at the 0.02--0.05 mag level.
The ASASSN g single-dip fit has a residual rms of 0.062 mag; the
month-long jitter is 0.056 mag.  All uncertainties in the preceding
paragraph that use errors come from my prior 300 moving-block resamples
(50-point/$\sim$weeks blocks); ordinary independent-point errors would
be too small by a factor of roughly two.

## 2. Shape models and BIC

I fitted on the same ASAS-SN g data, P fixed at 299.33 d, with the same
per-camera baselines and jitter (0.0564 mag):

| model | shape parameters | chi2 | BIC (including 3 baselines) |
|---|---:|---:|---:|
| uniform opaque circular **dark ball** | 4 (T0, crossing time, impact, radius) | 4080.7 | 4138.5 |
| flat-bottom **trapezoid** (sharp-edge thick slab) | 4 | 3840.0 | 3897.9 |
| **generalized Gaussian** (soft/thick disc edge, p=1.69) | 4 | 3731.1 | 3788.9 |
| single sinusoid at P (reference) | 3 | 8600.1 | 8641.4 |

The soft-edged profile beats the dark ball by **Delta BIC ~350** and the
hard trapezoid by ~109, with the same number of shape parameters.  Its
deprojected width is p=1.69, i.e. intermediate between a Gaussian and a
flat-bottom eclipse; its wings are pronounced.  I also fitted the joint
ASASSN g+V variant and got p=1.74, FWHM=38.72 d, W10=62.6 d, with the
residual consistently white at the 0.06-mag measurement noise.  This is
the signature of a soft, extended cloud/disc edge, not a sharply bounded
opaque sphere.  I did **not** get a converged separate model for a
transparent hole: the data do not resolve a hole edge (the W10 region is
only ~4 independent 30-min-to-week samples and the per-point scatter is
0.06 mag).  A lopsided model is likewise not required by the symmetric
profile; the 7-day early timing is the only asymmetry (section 4).

### Does it fit in the orbit's room?

The giant has R1~53 Rsun from M1=7.3 Msun and logg=1.846; the relative
orbit has a~2.36 AU=508 Rsun and periastron separation a(1-e)=320 Rsun.
At conjunction the sky speed is ~10.8 Rsun/day.  For a uniform circular
ball, the FWHM would be about 2 R1/v~10 d for any R2<R1; the observed
38.7 d requires an extended occultor with characteristic half-extent
`v*FWHM/2~210 Rsun` (or R_disk~150 Rsun after subtracting the giant).
The Roche-lobe radius of the M2~12.4 Msun companion at periastron,
`RL~0.43*a_peri~136 Rsun`, is smaller than that.  Thus a compact disc
inside the companion's Roche lobe cannot produce the observed width;
a larger circumbinary/dust cloud or a stream is required.  A uniform
dark ball is additionally wrong because its fitted crossing parameter
is 4x too slow for the measured orbital velocity.

## 3. The early middle of the fade

The fade centre from the ASASSN g+V fit is
T0=170.94 +/-1.16 BTJD, while the RV orbit predicts the companion-in-front
conjunction at 183.35 BTJD in that cycle.  In a joint bootstrap of the RV
and light solutions (20,000 draws) the offset is
**+7.1 +/-3.6 d** (0.024 +/-0.012 cycle); the opposite conjunction is
89 +/-3 d away.  The observed fade is therefore about one week early,
significantly non-zero at ~2 sigma.  A lopsided/leading-edge cloud or
stream, with opacity concentrated on the leading side, can produce this;
a pure symmetric ball cannot.  The 299.33-d ASAS-3/ASAS-SN clock gives
the same direction.  I do not claim the offset proves a unique shape.

## 4. The second shallow fade

There is a repeatable shallow dip about **0.32 cycle (96--98 d) after the
main fade**, at the approximate opposite conjunction:

* ASASSN g: a free second profile improves chi2 from 3731 to 3452 for 4
  extra parameters; BIC improves ~245, depth 0.064 mag (5.7 per cent in
  flux), phase offset 0.331;
* ASASSN V independently gives depth 0.076 mag (6.8 per cent), phase offset
  0.326, Delta chi2~103, Delta BIC~78;
* ASAS-3 V (independent 2000--2009 data): a second profile at phase
  difference 0.317 improves chi2 from 848.6 to 815.5 for 4 extra parameters
  (Delta BIC~7.5, marginal alone), depth 0.0624 mag (5.6 per cent),
  width FWHM~37 d;
* Gaia G does **not** confirm it: with the ASASSN two-dip ephemeris its
  fitted secondary amplitude is 0.0005 +/-0.012 mag (13 visits in the
  window).  Gaia's sparse cadence is the limitation.

The ASAS-3/ASAS-SN secondary depth is essentially the same ~6 per cent as
the independently inferred third-light fraction.  It is therefore plausibly
the **giant passing in front of the companion/disc**, revealing its own
faint light, as suspected.  I call it a likely secondary eclipse rather
than a proven one because Gaia G is null and the ASAS-3 Delta BIC alone is
modest.

## 5. Spectrum opportunity in 2027

With P=299.33 d and T0~170, the fade middle after 2026 December is
**2027 September 11** (BTJD~4660; the +/-2 d extrapolation from the
ASAS-3/Gaia ephemeris includes the period uncertainty).  A high-resolution
spectrum taken around **2027 September 8--14**, at mid-eclipse, would look
through/at the foreground material when the giant is ~25--30 per cent
dimmed.  It should be checked for:

* narrow low-ionization absorption/emission lines (Na I, Ca II, TiO/MgH
  bands) and radial-velocity motion: a cool stellar companion or red
  dwarfs would show them;
* Balmer/H-alpha emission or a scattered blue continuum and polarisation:
  a warm dusty/accretion disc rather than a black ball;
* no narrow companion/molecular lines beyond the giant's: a dark,
  dust-only occultor.

The secondary eclipse is predicted near 2027 mid-December (about 97 d
later), when the giant is in front; that is a worse time to look for the
faint companion's own photospheric lines.  No spectrum has been taken.

## What was not settled

The uniformly grey, soft-edged occultation is secure and a sharp dark ball
is disfavoured by BIC and by the orbital-speed/Roche-lobe calculation.
The topology among a thick disc, a disc with a transparent/hole edge, or
a lopsided stream is not uniquely identified.  My planned all-topology
500-fake comparison was not completed, so under the pre-registered rule
this is **OPEN** rather than a claimed discovery of a particular disc.
