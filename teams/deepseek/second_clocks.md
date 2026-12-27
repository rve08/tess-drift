TIC 255921197: STANDS
TIC 202490797: STANDS

# Independent second-clock test for BD+70 1123 and HD 136709

I wrote the rule in `teams/deepseek/rule_second_clocks.md` and recorded its
SHA256 in `LOG.md` before opening either target's data. I did not read
`teams/claude/chat3/second_clock_wide.md` or
`teams/claude/chat5/kill_second_clocks.md` before saving this result.

The result is a repetition of the test in `teams/claude/second_clock.md`,
using my own code and an independent extraction. **Both stars show the
pulsations moving opposite to the eclipses**: the dominant coherent
pulsation clocks give pulse/eclipse delay ratios below zero, the pulsation
amplitudes survive eclipse, and shuffled-delay / injected-steady-clock
controls behave as required.

## Data and measured clocks

I used all available SPOC 2-minute PDCSAP light curves (quality zero):

| star | TIC | TESS sectors | N sectors |
|---|---:|---|---:|
| BD+70 1123 | 255921197 | 22,26,49,52,53,56,57,58,59,73,76,77,78,79,83 | 15 |
| HD 136709 | 202490797 | 14,15,16,21,22,23,41,48,50,75,76,77,81 | 13 |

No external ZTF/ASAS-SN/Gaia light was needed for this timing result.

All intermediate files are in `second_clock_results/`; the scripts are
`second_clocks_download.py`, `second_clocks_eclipse.py`,
`second_clocks_puls.py`, `second_clocks_puls_full.py`,
`second_clocks_phasefit.py`, `second_clocks_mode_timing.py`,
`second_clocks_puls_multi.py`, `second_clocks_shuffle.py` and
`second_clocks_inject.py`.

### Eclipse clock

The eclipse periods found from the data are P=1.7785206 d for
TIC 255921197 (two eclipses per orbit, separated by almost exactly half a
period; depths about 3.6%) and P=1.696279 d for TIC 202490797 (one strong
~1.7% eclipse per orbit was measurable). I folded each sector, measured the
eclipse centres by a local profile fit, and fitted a linear ephemeris with
independent offsets for the two eclipse kinds of TIC 255921197. Averaging
the two eclipse delays of that star gives its per-sector delay.

The eclipse-delay (observed minus linear ephemeris) series in seconds:

| TIC 255921197 sector | delay | TIC 202490797 sector | delay |
|---:|---:|---:|---:|
| 22 | +344.4 | 14 | +420.9 |
| 26 | +599.8 | 15 | +352.1 |
| 49 | -465.2 | 16 | +326.6 |
| 52 | -613.5 | 21 | -10.9 |
| 53 | -568.3 | 22 | -12.5 |
| 56 | -285.0 | 23 | -123.0 |
| 57 | -176.8 | 41 | -634.7 |
| 58 | -92.4 | 48 | -682.2 |
| 59 | +15.7 | 50 | -594.9 |
| 73 | +490.9 | 75 | +85.7 |
| 76 | +348.8 | 76 | +178.6 |
| 77 | +272.1 | 77 | +164.9 |
| 78 | +218.4 | 81 | +529.4 |
| 79 | +141.0 | | |
| 83 | -230.0 | | |

For TIC 255921197 the primary and secondary residuals agree to a typical
30 s (range 8--71 s) after their separate linear fits. Their period fits
are 1.77852061 and 1.77852093 d. A direct joint fit with a shared period
was not forced; the agreement of the two independent series is a useful
check. The eclipse delays have smooth ~1 yr structure, as expected for an
outer orbit.

### Pulsation clock

The light outside eclipse contains many coherent delta-Scuti-like
frequencies. I first searched masked out-of-eclipse residuals and found
the dominant frequencies; I then avoided the eclipse-mask window aliases
by fitting a Fourier series of orbital/eclipse harmonics (80 harmonics
for TIC 255921197, 100 for TIC 202490797) **simultaneously** with the
pulsation sinusoid(s) to the full light curve of every sector. The Fourier
series absorbs the periodic eclipses and ellipsoidal light; the
pulsation phase is measured from the joint fit. This is essential: a
masked light curve has strong artificial peaks at f +/- n*f_orb that are
not additional pulsation modes.

The strongest isolated mode of TIC 255921197 is
**f=18.730354761 d^-1** (period 1.28134 h), amplitude 0.00293 (0.29%);
it is the dominant peak in every one of the 15 sectors.

TIC 202490797 is more multi-periodic. The coherent modes used below are
f=6.070692191, 6.348185713 and 19.819000474 d^-1 (amplitudes
0.00029, 0.00044, 0.00032). In addition there are lower-frequency
features at 3.944356597 and 5.114629294 d^-1; see the caveat below.

For a pulsation phase lag theta(t) measured relative to a fixed reference
frequency f0, the model is

`theta_s = c + (frequency offset)*t_s + (2*pi*f0/86400)*r*eclipse_delay_s`

modulo 2*pi. The coefficient `r` is the pulse timing delay divided by
eclipse timing delay, both in seconds (positive = later than linear
ephemeris). I fitted this wrapped-phase model globally by searching the
frequency slope and `r`, then refining the best solution. I did not
unwrap phases by eye or assume the sign of r. This gives the following
fits to the per-sector phases.

**TIC 255921197**:

| f (d^-1) | amplitude | r | 1-sigma (formal) | bootstrap 1-sigma | wrapped-phase RMS | concentration R |
|---:|---:|---:|---:|---:|---:|---:|
| **18.730354761** | 0.002947 | **-1.659** | 0.022 | 0.035 | 0.044 rad | 0.9990 |
| 19.226977 | 0.000610 | -1.626 | -- | -- | 0.281 rad | 0.961 |
| 21.621567 | 0.000432 | -1.643 | -- | -- | 0.074 rad | 0.997 |
| 24.135164 | 0.000337 | -1.645 | -- | -- | 0.112 rad | 0.994 |
| 34.929046 | 0.000309 | -1.679 | -- | -- | 0.112 rad | 0.994 |

The four additional modes were measured by fitting all of these modes
jointly (to avoid cross-talk). Their ratios agree with the dominant mode
at the 0.03 level. Using the dominant mode alone:
**r = -1.65 +/- 0.03 (1 sigma statistical/bootstrap; 3-sigma range about
-1.72 to -1.58)**. The inverse-variance weighted mean of the modes is
-1.655.

**TIC 202490797**:

| f (d^-1) | amplitude | r | 1-sigma (formal) | bootstrap 1-sigma | wrapped-phase RMS | concentration R |
|---:|---:|---:|---:|---:|---:|---:|
| 6.070692191 | 0.000297 | **-0.994** | 0.142 | 0.164 | 0.078 rad | 0.9970 |
| 6.348185713 | 0.000465 | **-0.988** | 0.138 | 0.164 | 0.079 rad | 0.9969 |
| 19.819000474 | 0.000323 | **-1.112** | 0.060 | 0.069 | 0.108 rad | 0.9942 |
| 3.944356597 | 0.000386 | -6.74 | 0.63 | 1.12 | 0.224 rad | 0.975 |
| 5.114629294 | 0.000407 | -0.516 | 0.35 | 0.52 | 0.162 rad | 0.987 |

The inverse-variance weighted mean of the first three (the statistically
significant, mutually consistent modes) is **r = -1.08 +/- 0.05**
(bootstrap 0.06); the mode-to-mode spread is -1.11 to -0.99. I adopt
**r = -1.08 +/- 0.06 (1 sigma)** for the common pulsation clock, with a
generous systematic range of about -1.20 to -0.96. The 3.944 d^-1 mode is
a real, significant phase-coherent feature in the periodogram
(shuffle p<1/300 below), but it gives a different ratio; this is discussed
as a caveat, not folded into the quoted common ratio.

For TIC 255921197 the ratio differs from zero by about 60 sigma and from
+1 by about 100 sigma. For TIC 202490797 the mean ratio differs from zero
by about 18 sigma and from +1 by about 35 sigma. Thus within the coherent
dominant modes these are not a member of the pair (r~1) and not a
non-moving pulsator (r~0): the pulsation clock moves **opposite** to the
eclipses.

If the timing ratio is interpreted as the mass ratio of the outer orbit,
then M_pair/M_pulsator = -r: about 1.65 for BD+70 1123 and about 1.08 for
HD 136709. These mass ratios are conditional on the pulsating star being
the third body and on the delay being dynamical, not on a synonym for a
spot or gas-stream clock.

## Does the pulsation survive eclipse?

I fitted the carrier sinusoid with separate amplitudes in and outside the
eclipses, simultaneously with the orbital Fourier model. The raw flux
amplitude ratios A_in/A_out are:

- **TIC 255921197, f=18.730354761:** mean 0.9907 across 15 sectors,
  scatter 0.0144, SEM **0.0037** (weighted flux ratio 0.991). Every sector
  is 0.96--1.01. It survives at 99% of full amplitude; it does not fade.
- **TIC 202490797, f=19.819000474:** mean 1.041, scatter 0.158, SEM
  **0.044** (weighted ratio 1.027) across 13 sectors. It survives at
  ~1.0--1.04 of full amplitude. The other low-amplitude star-2 modes
  give noisy ratios consistent with survival but with large errors
  (e.g. f=6.0707: mean 1.13 +/- 0.15; f=6.3482: mean 1.13 +/- 0.17);
  their in-eclipse windows contain only a small fraction of the already
  weak signal and are less constraining than the clean 19.819 mode.

A member star that is totally eclipsed would show a large drop of its
own pulsation amplitude in eclipse (down to zero; in the published
methodology the comparison cases had large drops). The observed survival
therefore agrees with a third star not blocked by the eclipses. The
survival test is strongest for TIC 255921197 and is still ~1 at
TIC 202490797's cleanest high-frequency mode.

## Controls

### Shuffled eclipse delays (300 permutations, same fit)

For each control I permuted the eclipse-delay values among TESS sectors
and repeated the same global wrapped-phase fit for the frequency slope
and r. I report the observed concentration R=|sum exp(i*residual)|/N
against the distribution of the maximum R found in 300 shuffles.

| star / mode | observed R | shuffle R 50%/95%/99% | shuffle max | shuffles with R >= observed |
|---|---:|---:|---:|---:|
| TIC 255921197, 18.730355 | 0.9989 | 0.743 / 0.812 / 0.829 | 0.8787 | **0 / 300** |
| TIC 202490797, 6.070692 | 0.9967 | 0.983 / 0.988 / 0.989 | 0.9924 | **0 / 300** |
| TIC 202490797, 6.348186 | 0.9960 | 0.981 / 0.987 / 0.989 | 0.9921 | **0 / 300** |
| TIC 202490797, 19.819000 | 0.9941 | 0.822 / 0.883 / 0.913 | 0.9508 | **0 / 300** |
| TIC 202490797, 3.944357 | 0.9746 | 0.822 / 0.874 / 0.916 | 0.9577 | **0 / 300** (outlier ratio) |
| TIC 202490797, 5.114629 | 0.9869 | 0.985 / 0.989 / 0.992 | 0.9955 | 49 / 300 (not significant) |

The low-frequency star-2 modes have a strong frequency-slope component
that alone gives R0~0.98 even without eclipse delays; the shuffle test
above includes refitting that slope, so it is the appropriate comparison.
Even so, the two strongest low-frequency modes and the 19.819 mode beat
all 300 shuffles. The main TIC 255921197 mode also beats all 300
shuffles by a very wide margin. The 5.114 mode is not significant; its
ratio is not used. The 3.944 mode's eclipse-linked phase is real (it
beats the shuffles) but its ratio is the discrepant value discussed
below.

### Planted steady pulsations (actual time sampling and noise)

I injected a constant-phase sinusoid at the measured frequency and
amplitude into synthetic light curves using the real TESS times, the
per-sector real residual RMS, and eight random realizations/noise seeds.
I ran the identical full-data harmonic fit and wrapped-phase regression.

- **TIC 255921197:** fitted r = -0.0017 +/- 0.0020 (mean +/- scatter of
  8 injections; range -0.0039 to +0.0024), R=0.99998. No spurious
  negative ratio; recovered r~0.
- **TIC 202490797:** fitted r = -0.015 +/- 0.077 (mean +/- scatter;
  range -0.153 to +0.053), R=0.9983--0.9996. It is consistent with zero
  and far from the measured -1; no false third-star signal.

This control tests the phase pipeline: a non-moving pulsation produces
zero ratio rather than the observed negative value.

## Caveats and what failed first

- My first attempt unwrapped the phase offsets as if `theta` advanced at
  the full reference frequency 18.73 d^-1 (rather than only at the small
  frequency offset from f0). That produced meaningless jitter and no
  correlation. I discarded it and used the wrapped-phase regression
  above, which fits c + frequency_offset*t + a*eclipse_delay directly.
  This is recorded as a failed method, not evidence.
- I first fitted the full data with many orbital Fourier harmonics and
  then projected the *residuals* onto a new mode at a nearby frequency.
  Because the carrier is slightly correlated with the finite-harmonic
  orbital basis, that is not the same as a joint fit. The phase ratios
  used here come from joint fits (`second_clocks_puls_full.py` and
  `second_clocks_puls_multi.py`), not from the biased residual scan.
- The 3.944356597-d^-1 feature of TIC 202490797 has a significant,
  eclipse-linked phase variation but a best ratio -6.74 +/- 0.63, unlike
  the three main modes at -1. The 5.114 sweep is weak/insignificant.
  This means not every oscillation in this crowded periodogram behaves
  as the same simple clock; it could be a combination frequency, a
  second pulsator, or an eclipse-phase-leakage/systematic. I have not
  proven its origin. The common-clock claim for TIC 202490797 is
  therefore based on the three mutually consistent significant modes
  (6.0707, 6.3482, 19.8190), and its r range should not be quoted as
  -1.08 to 4 significant digits without that caveat.
- Only TESS data were used. The method assumes the pulsation phase
  changes because of physical motion; a spot/gas-stream clock could
  produce a false timing signal. The eclipse-survival test and the
  consistency of several independent modes argue against that for the
  modes used above.

## After-the-result comparison with the two Claude reports

Only after saving this result did I read
`teams/claude/chat3/second_clock_wide.md` and
`teams/claude/chat5/kill_second_clocks.md`.

- Both Claude reports call both stars STANDS. My independent wrapped-phase
  fits reproduce their conclusion and the numbers: Claude3 gives
  pulse/eclipse ratios -1.6 (-1.75 to -1.40) for BD+70 1123 and
  -1.1 (-1.20 to -0.95) for HD 136709; claude5 gives -1.64 and -1.13.
  My dominant-mode results are -1.659 +/- 0.022 (formal) and
  -0.988 +/- 0.138 (formal; -1.08 +/- 0.06 combined over three coherent
  modes). The difference between -1.08 and claude5's -1.13 is within the
  mode-to-mode scatter (my three modes range -1.112 to -0.988).
- My eclipse delays for BD+70 1123 agree with the published per-sector
  delays to ~10--30 s (for example sector 22: my +344 s, their +334 s;
  sector 58: -92 s, their -90 s). My pulse delays have the same sign and
  slope; the small numeric offsets partly come from choosing a different
  reference linear frequency and mode combination.
- My phase-survival result for BD+70 1123, 0.991 +/- 0.004, agrees with
  claude5's two eclipse-specific values 0.992 +/- 0.011 and
  0.991 +/- 0.008 and with their quoted 0.997 +/- 0.008 (the latter
  differs by ~1.3 sigma from my larger-sample estimate). For HD 136709,
  my clean 19.819-d^-1 mode gives 1.03 +/- 0.05; claude5 says 1.06 +/- 0.12
  and 0.87 +/- 0.10, "too rough to say much", which is consistent with my
  statement that only the high-frequency mode is clean in eclipse.
- claude3 says 8 pulsations for each star; claude5 says "16 pulsations"
  for BD+70 1123 and 5 for HD 136709. I found five mutually consistent
  strong modes for BD+70 1123 (dominant + four; all r=-1.63 to -1.68).
  For HD 136709, I found three significant mutually consistent modes at
  r=-0.99 to -1.11, plus two extra periodogram features that I flagged:
  one at 3.944 d^-1 with a discrepant r=-6.74 and one at 5.115 d^-1 that
  is not significant in the shuffle test. claude5 says none of their five
  disagree by >3 sigma; the difference is likely which five modes their
  pipeline selected/filtered. It does not change the sign or the
  third-star conclusion based on the consistent modes, but it is an
  honest difference in the low-frequency mode list that a future check
  should resolve.
- claude5's additional Gaia-spectroscopy/velocity, mass, orbit and tilt
  calculations, and claude3's 1040-day / 8-year orbit fits, are outside my
  fixed rule and were not independently tested here. My test covers the
  second-clock phase ratio, its sign and range, eclipse survival, and the
  two requested controls. I make no independent novelty claim.
