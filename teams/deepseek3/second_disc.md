STANDS — most likely a large, dark, dust-rich occultation (a disk or dust stream around the companion), not an eclipse by a normal star.

# Independent check of Gaia DR4 427087807010098048 ("the second odd star")

Job 25-ds-a2-second-disc.  Target: Gaia DR4 427087807010098048, RA
9.4907176 deg, Dec +60.3732012 deg (J2000), G = 13.6267, BP-RP = 1.0403,
in Cassiopeia (l = 121.27, b = -2.45 deg).

Rule written and hashed before any target data were opened:
`teams/deepseek3/rule_second_disc.md`, SHA256
bfed6561e18a83ea9c0d32f601870803944162857ba9de3a9b470bd2cfc58ff8.

I confirm the first-look claim and the main new facts: the fade is on
the target, seen in every ASAS-SN camera that covered a fade core and in
Gaia epoch photometry while the bright neighbours stay flat; the lap
from the fades alone agrees with the Gaia DR4 position orbit; the fade
is grey; there is a second, wider fade about a third of a lap after the
sharp one; and the durations are much longer than any eclipse by two
normal stars of this brightness.  The dark-disc/dust interpretation
survives.  Caveats: the Gaia NSS orbit is only 6.2 sigma, the wide dip
is not at the phase of the other orbital conjunction predicted by that
orbit, and the mid-infrared excess is weak/radius dependent.

## 1. ASAS-SN: the fade in every camera

ASAS-SN V3 cone search at the target position (30 arcsec) gives star
7035080 (AV3_003757.77+602223.5, separation 0.003 arcsec) and two
much fainter rows (7035079, 7035081; separations 15.1/19.3 arcsec).
The merged light curve has 3392 rows.  Quality==0, detected==1 and
positive finite mag/mag_err leaves **2226** measurements in three
cameras with calibrated zero points:

| band | camera | n | years | median mag |
|---|---|---:|---|---:|
| V | **bc** | 443 | 2014.96-2018.91 | 13.7619 |
| g | **bC** | 947 | 2018.95-2026.97 | 14.0618 |
| g | **bs** | 836 | 2018.43-2026.96 | 14.0626 |

(A fourth V camera, ba, has 6 points, all quality != 0; not used.)

I never mixed camera zero points: `dmag` below is relative to each
camera's own median.  Clusters of >0.12 mag points in the eclipse phase
window give the following fade cores:

| t (d since 2010) | camera(s) | n | max dmag |
|---:|---|---:|---:|
| 2420.94 | V bc | 6 | 0.41 |
| 3145.49 | V bc | 2 | 0.35 |
| 3625.79 | g bC | 6 | 0.54 |
| 3864.03 | g bC | 7 | 0.46 |
| 4345.91 | g bC + bs | 6+2 | 0.45 |
| 5068.35 | g bC | 4 | 0.45 |
| 5785.19 | g bs | 3 | 0.42 |
| 6031.53 | g bC + bs | 6+3 | 0.49+0.55 |

The two g cameras agree on the same events (4345.9: 0.45/0.45 mag;
6031.4: 0.49/0.55 mag).  **All three cameras independently see the
deep fade; the V and g data come from different years and different
camera hardware.**  No camera fails to see a fade whose core it
covered.  A few isolated noisy points in the same phase window are not
counted and do not change this.  The 5785 event has only one night and
its time is the least certain (residual -3.5 d below).

These are 8 distinct eclipse events (2 in V, 6 in g after merging the
overlapping cameras).  That agrees with the first look's "all 8 laps".

### The lap from the fades alone

A linear fit to the eight event-midpoint times with an integer cycle
number (t = T0 + n P) gives, in days since JD-2455197.5 (2010-01-01):

    T0 = 2422.40 +- 1.38,   P_fade = 240.452 +- 0.151 d,  rms 1.82 d

(= BTJD 619.90 +- 1.38 + 240.452 n).  Residuals: -1.46, +1.73, +1.13,
-1.08, -0.11, +0.98, -3.54, +2.35 d.  Leave-one-out periods are
240.31-240.62 d; a block bootstrap gives 240.45 +- 0.13 d.  A
Lomb-Scargle periodogram of the quality-zero g data (80-600 d; after
subtracting each camera median) peaks at 238.7 d with power 0.276;
the neighbouring sidelobes are 245.9 and 231.5 d.  Thus the fades alone
select the ~240 d family, not a 1-year (365 d) alias.  The 240.45 d
period is also not one of the seasonal timescales: the events recur at
different seasons over 12 years.

## 2. The Gaia position orbit

One row in `gaiadr4.nss_two_body_orbit`:

    solution_type = Orbital, subtype = Elliptical
    P = 241.202 +- 1.171 d
    e = 0.4568 +- 0.1872
    i = 92.30 +- 3.77 deg
    omega = 108.70 +- 21.18 deg
    t_periastron = -75.377 +- 13.086
    semi_major_axis = 0.15061 +- 0.02424 mas
    gof = 2.066, significance = 6.214, obj_func = 111.74, BIC = -233.06

Gaia `gaia_source`: parallax 0.477009 +- 0.010126 mas (d = 2.096 kpc;
GSP-Phot distance 1884.8 pc), Teff 8302 K, logg 3.6727, AG 1.7655,
E(BP-RP) 0.8995.  With the parallax, the angular semi-major axis
0.15061 mas is 0.3157 AU and the mass function is f(M)=a^3/P^2 =
0.0722 Msun.  For M1 = 1.5-2.5 Msun this gives M2 = 0.71-0.95 Msun and
a_rel = 0.99-1.15 AU.

**Agreement:** P_Gaia - P_fade = 241.202 - 240.452 = 0.750 +- 1.18 d
(0.64 sigma).  The dates also roughly match: with the Gaia ephemeris
the deep eclipse is at phase 0.357 while the orbit's conjunction
(computed from the Gaia elements) is at 0.3795, i.e. the eclipse sits
0.02 of a lap from it.  Because P_Gaia is 0.75 d longer, the eclipse
phase slowly drifts (0.345 in 2019 to 0.319 in 2026 on the Gaia
ephemeris); the fade-only period folds all events to phase 0.0.
The agreement is therefore good but the Gaia period uncertainty is
large (1.17 d) and its orbit has only 6.2 sigma significance.

## 3. Which star fades: Gaia DR4 epoch photometry

`EPOCH_PHOTOMETRY` was fetched with `ID=Gaia DR4 <source_id>` (no
`DATA_STRUCTURE=INDIVIDUAL`; the full 109-row product).  The target's
median G flux is 65647.  Its G flux falls to relative values 0.600
(t=1699.15, phase 0.357), 0.681/0.684 (t=2904.55/2904.63 = one
eclipse) and to 0.74-0.90 on 22 broad-dip points between phases
0.68-0.83.  Fractional std 0.103, min 0.600, max 1.078.

I fetched the same Gaia DR4 epoch product for nine Gaia neighbours
(all returned 200 OK; none failed):

| source_id | sep (") | G | n | rel-flux std | min |
|---|---:|---:|---:|---:|---:|
| 427087772650361344 | 15.13 | 15.70 | 111 | 0.0098 | 0.968 |
| 427087807010092416 | 30.61 | 15.55 | 113 | 0.0064 | 0.976 |
| 427087807010100864 | 19.31 | 16.85 | 110 | 0.0070 | 0.969 |
| 427087807010095232 | 16.97 | 17.85 | 112 | 0.0091 | 0.974 |
| 427087807010099200 | 26.48 | 17.55 | 109 | 0.0091 | 0.949 |
| 427087978808787712 | 46.43 | 14.95 | 112 | 0.0049 | 0.974 |
| 427087841369837952 | 65.56 | 15.07 | 110 | 0.0042 | 0.966 |
| 427087807013837952 | 7.38 | 18.67 | 72 | 0.294 | 0.910 |
| 427087807013837824 | 7.48 | 18.71 | 52 | 0.569 | 0.363 |

The first seven are flat (RMS 0.4-1.0%; extreme 5.1%) at the target's
fade phases.  The last two are only ~1% of the target's light and are
very noisy (they scatter above 2x their median); they show no coherent
dip at the target phase and cannot make a 33% fade.  The brightest
near neighbour (15.13 arcsec, G=15.70) carries only 15% of the target's
G flux, so even its complete disappearance could not explain a 33%
drop.  **The fading star is the target Gaia source.**  (Aperture
dilution from the 15.1 arcsec neighbour in ASAS-SN could only make the
true depth a little larger, not smaller.)

### Colour during the fade

Gaia BP and RP relative to G (band median subtracted):

| fade | points | dG | dBP | dRP | (BP-G) shift | (RP-G) shift |
|---|---:|---:|---:|---:|---:|---:|
| narrow | 3 | 0.417 | 0.428 | 0.426 | +0.002 | -0.006 |
| wide | 22 | 0.209 | 0.240 | 0.197 | +0.014 | -0.014 |

Both fades are nearly **grey**: the colour change is <0.03 mag against
a 0.3 mag depth.  That is what the dark-disc case had, and is not a
normal spot/pulsation colour signature.

## 4. Shape, depth and the second, wider fade

Folded with the fade ephemeris, the sharp eclipse is at phase 0.00.
The phase-binned ASAS-SN g light curve is 0.46 mag deep in the
0.985-0.995 bin and returns to the baseline by phase 0.02-0.03.
The individual events have a FWHM of about 2-4 days; the full width
above 0.08 mag is ~4-6 days (e.g. the 3625.8 event runs from -1.5 to
+1.5 d; 4345.9 from -2.5 to +2.5 d).  A total width of ~7 days for the
whole eclipse is a fair upper estimate; the half-depth width is
smaller.  Peak depths vary event to event from 0.35 to 0.55 mag
(30-40% of the light), matching the first-look 30-35%.

After folding the whole lap, the ASAS-SN g data show a **broad second
fade** from about phase 0.12 to 0.46, with two sub-bumps, centred
0.33-0.37 of a lap after the sharp eclipse ("a third of a lap later"):

| phase | n | median dmag |
|---|---:|---:|
| 0.10-0.20 | 146 | +0.083 |
| 0.20-0.28 | 156 | +0.040 |
| 0.28-0.42 | 259 | +0.107 |
| 0.42-0.55 | 249 | -0.022 |
| 0.55-0.90 | 635 | -0.030 |

The binned maxima reach +0.21 (g bC), +0.30 (g bs) and +0.30 (V bc)
near phase 0.33-0.36; this is the "wide fade" (and the shallow
0.16-0.21 lap feature).  The Gaia epoch data folded the same way show
the same wide dip between phase ~0.16 and ~0.45 (flux 0.74-0.90,
0.15-0.35 mag).  **The wide fade is real and present in both data
sets.**  There is no significant further narrow dip at phase 0.5-0.95:
the ASAS-SN folded medians there sit on the baseline to ~0.04 mag.

**It changes over the years.**  Depth = median(phase 0.26-0.42) minus
median(phase 0.50-0.90), combined g cameras:
2018 +0.281, 2019 +0.194, 2020 +0.125, 2021 +0.108, 2022 +0.199,
2024 +0.156, 2025 +0.047, 2026 +0.095 mag.  V band: 2015 +0.13,
2016 +0.27, 2017 +0.21, 2018 +0.14.  So the wide fade is present
throughout, varies by a factor ~2-4, and is deeper in the V years
(about 0.19 mag on average in 2014-2018) than in the g years (about
0.13 mag), agreeing with the first look.  The narrow-eclipse depth
varies from 0.35 to 0.55 mag without a clear trend.

## 5. Can two normal stars do it?

The Gaia orbit and the luminosity give an A-type star: with the Gaia
AG=1.7655 and parallax, M_G = 0.25 and (Teff 8300 K, BC_G ~ 0.2)
L ~ 50-60 Lsun, R1 ~ 3.5-4.0 Rsun.  With the mass function,
M2 ~ 0.83-0.95 Msun (a K dwarf, R2 ~ 0.8-0.9 Rsun).  The orbit's
conjunction nearest the observed eclipse (nu=90-omega) has r/a=0.552,
v ~ 84 km/s; the other conjunction has r/a=1.395, v ~ 34 km/s.

- Maximum normal-star eclipse duration 2(R1+R2)/v: **0.94 d**
  (fast conjunction) to **2.3 d** (slow conjunction).  Even taking
  M1=1.5, R1=4.0 gives only 1.0-2.6 d.  The observed sharp eclipse
  has a FWHM of ~2-4 d and a total width of ~4-7 d: longer than any
  normal-star eclipse, by a factor ~2-4.
- Maximum depth of a normal companion: (R2/R1)^2 ~ (0.9/3.9)^2 =
  **0.05 (0.06 mag)**.  The observed depth is 0.35-0.55 mag (30-40%).
  This is the stronger argument: the companion implied by the orbit
  is far too small to block a third of the light.  To block 37% the
  occulting object needs a radius ~0.6 R1 ~ 2.3 Rsun, and for the
  7-day chord at 34-84 km/s it must be ~15-35 Rsun across.
- The wide fade (0.25-0.34 of a lap, 60-80 d, 0.15-0.30 mag) is
  ~20-30 times longer than the longest normal-star eclipse.

So the "two normal stars with dust merely on the line of sight" case
is not viable.  The red colour is indeed largely line-of-sight
extinction (A_G=1.77, E(BP-RP)=0.90; the dereddened BP-RP=0.14 is a
normal A star), but the eclipse needs a much larger, dark/dusty
occulting object (or a huge non-spherical envelope) in the system.
A large, dark disc / dust stream remains the most plausible reading.

## 6. Infrared: 2MASS and WISE

2MASS PSC (IRSA Gator `fp_psc`, 40 arcsec cone, 12 rows, the target
matched at 0.8 arcsec): **J=12.081+-0.025, H=11.799+-0.028,
Ks=11.684+-0.020** (ph_qual AAA).  AllWISE (IRSA
`allwise_p3as_psd`, one source in 10 arcsec, J003757.78+602223.5):
**W1=11.589+-0.023, W2=11.548+-0.021, W3=10.780+-0.058,
W4=9.704+-0.537**.  W1/W2/W3 SNR 47.6/50.9/18.6; W4 SNR only 2.0
(w4nm=1).  No saturation (satnum=0), ph_qual AAAC, cc_flags hh00.
Colours: J-H=0.282, H-K=0.115, W1-W2=0.041, W2-W3=0.768, W3-W4=1.076.

A reddened 8300 K blackbody at R=3.8 Rsun, d=2.10 kpc, A_G=1.77
reproduces J,H,Ks and W1/W2 to 0.05-0.3 mag, but **W3 is ~0.7 mag
brighter than the photosphere** (and W4 ~1.7 mag brighter, but that
point is only 2 sigma).  So there is a weak mid-IR excess in W3
(about a factor 1.9 in flux) which could be warm dust; it is not a
clean detection and is radius/extinction dependent (with R=5.3 Rsun
the W3 excess largely vanishes).  I would not count it as proof of
warm dust; it is consistent with dust in the system, and also with
warm ISM/cirrus at 2.1 kpc.  (The star is at l=121.3, b=-2.45 deg.)

## 7. Rivals and open points

- Camera/season/neighbour artefacts: excluded by the per-camera
  recurrence in 8 cycles over 12 years, the 240.45 d (not 365 d) period,
  and by the Gaia epoch photometry showing the target fading while the
  bright neighbours stay constant.
- A normal eclipsing pair: excluded by the depth (normal companion is
  ~6%, observed 30-40%), the duration, and the grey colour.
- Spots/pulsations: no colour signature, and they would not be locked
  to the Gaia 241 d orbit or produce the repeatable two-dip folded
  shape.  A "star that makes dust once a lap" is not excluded but
  would still be a dust-occultation phenomenon.
- Caveat: the Gaia `Orbital` solution is only 6.2 sigma (gof 2.07),
  and its predicted other conjunction is at Gaia phase 0.98, not at
  the observed wide-dip phase ~0.70.  So the wide fade cannot simply
  be a normal secondary eclipse predicted by the Gaia elements
  (the phase separation 0.34-0.40 is less than the model's 0.60);
  it is a real dip but its exact origin (disc geometry, an additional
  asymmetry, or another mechanism) is not modelled here.  This does
  not change the verdict on the "normal two stars" reading.

## 8. Comparison with claude1's first look (read only after saving)

I opened `teams/claude/SPOILER_second_disc_427.md` only after
`teams/deepseek3/second_disc_numbers.md` was written.  Our independent
numbers agree on every measured quantity:

- Their narrow fade: 30-35% deep, ~7 days; ours 0.35-0.55 mag
  (30-40%), total width ~4-7 d (FWHM 2-4 d).
- Their ephemeris BTJD 2542.9 + 240.44 n; ours BTJD 619.9 + 240.452 n
  (offset by 8 cycles: 619.9 + 8*240.452 = 2543.5).  Our P is
  240.45 +- 0.15 d, theirs 240.44 d.
- Their wide fade at 0.28-0.40 lap after, ~12-20% deep, plus a shallow
  0.16-0.21 lap feature ~10%; ours: broad 0.12-0.46 lap, binned
  maxima 0.2-0.3 mag at 0.33-0.36, shallow feature 0.08-0.13 mag at
  0.10-0.20.  We confirm both are in the data and that the wide fade
  is deeper in V (~0.2) than in g (~0.13).
- Their statement "0.5-0.9 of a lap flat and highest": confirmed to
  ~0.04 mag in ASAS-SN and the Gaia baseline.
- Their caveats: (i) "7.9 times too long" depends on the extinction;
  our Gaia-based radius gives R=3.5-4.0 Rsun and normal-star durations
  of 0.9-2.3 d, i.e. we confirm the "too long" at a factor 2-4 after
  using the Gaia values, not claiming 7.9; (ii) "widths of about 44
  Suns together" for two eclipses of 7 and 19 days: our observed wide
  fade is much broader than 19 d and our normal-star size is smaller;
  either way normal stars are far too small; (iii) rivals (self-dust,
  gas stream) remain untested, as they also said.
- We add independent support they did not have: the Gaia epoch
  photometry shows the target (not a neighbour) is the fading star;
  the fade is grey in BP/RP; the fade-only period agrees with the Gaia
  orbit within 0.6 sigma; and the W3 flux has a possible 0.7 mag
  excess.

**First line verdict: STANDS.**
