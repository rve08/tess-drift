STANDS

# Independent check of the 7.61168-d eclipsing pair at Gaia DR4 4761540214820969216

I wrote the test in `teams/deepseek/rule_new_pair.md` and recorded its SHA256
in `LOG.md` before opening any light curve, TPF or Gaia epoch data for this
field. The result above is my own measurement. **Disclosure:** I had read
`teams/claude/chat3/hunt_2.md` during an earlier assigned job, before this
job. I did not reread it or `chat2/kill_55746262.md` until after saving this
result; see the short comparison appended below after that reading.

## 1. The TESS signal is there, at 7.61168 d, and not at the listed 3.56 d

I downloaded all 31 SPOC light curves for TIC 55746262 (sectors 27--39,
61--66, 68--69, 87--90, 93--98; 515,255 quality-zero points). Files and
provenance are in `cache/new_pair/lc_files.csv`.

The raw light curve is dominated by a smooth ~0.7% wave. Subtracting a
0.30-d running-median baseline per sector leaves residuals with RMS
0.00090--0.00130 (raw RMS 0.0063--0.0080). I then averaged the residual
into 10-min bins (103,466 bins) and ran my own `astropy` BoxLeastSquares
search from 1 to 15 d, with a well-sampled frequency grid (9,379
frequencies, oversampling 5) and durations 0.04--0.18 d.

The highest peaks were a set of integer subharmonics of one period:
P = 1.26854, 1.90307, 3.80624, 7.61287, ... d. Refining the peaks gives
**P = 7.61168 d**. At the fundamental:

- BLS depth = 0.001819 (0.182%), duration = 0.0720 d, depth SNR = 124.1,
  BLS power/likelihood = 7775.
- Folding the filtered flux at P = 7.61168 d gives **two distinct dips**:
  primary centre phase 0.5894 (binned-profile peak depth about 0.0023 =
  0.23%) and secondary centre phase 0.0855 (depth about 0.0016 = 0.16%).
  The next secondary is 0.4961 in phase later, i.e. 3.776 d after the
  primary, about **43 min (0.030 d) before exact half-period**; the orbit is
  slightly eccentric. Secondary/primary depth is about 0.67.
- A half-period fold (3.80586 d) has the highest single-box BLS power
  (8413.8) because it superposes the two eclipses; the two-dip profile at
  7.61168 d is what fixes the orbital period rather than its half.
- At the catalogue period 3.559805 d the filtered depth is only 0.00026
  (0.026%), whereas the raw folded variation is the smooth ~0.7% wave.
  That is not an eclipse train.

Ephemeris used below: primary centre BTJD 2036.8056 + n*7.61168 d; the next
secondary centre is +3.776 d. Code: `new_pair_search.py`; data in
`new_pair_results/detrended_binned.csv`, `bls_power.csv`,
`refined_7.6117.json`.

## 2. Pixels put the varying light at the faint southern star, not the TIC

I downloaded the TIC 55746262 TPF cubes for eight sectors (27, 32, 35, 38,
61, 69, 88, 98; 42 MB each) and measured each eclipse locally in every
pixel: inside +/-0.041 d of each centre I compared the mean image with a
quadratic local baseline fitted to points 0.080--0.235 d before and after.
I summed the 50 individual eclipses (25 primary, 25 secondary) into one
decrement image per sector. This is `new_pair_pixels_local.py`; maps and
per-event centroids are in `new_pair_results/pixel_amplitude_maps_local.npz`
and `pixel_event_centroids_local.csv`.

The catalogue positions I used are the bright Gaia DR4 source
4761540210523636608 at RA=74.904418, Dec=-60.954088 and the claimed
neighbour **Gaia DR4 4761540214820969216** at RA=74.9041013727,
Dec=-60.9552196656. Their separation is **3.98 arcsec**, with the neighbour
**-0.55 arcsec east and -4.07 arcsec north** of the bright TIC. A 20-arcsec
Gaia DR4 cone returned only these two sources.

The decrement-image centroids (8-sector mean, in arcsec relative to the
bright TIC; SEM is the scatter across sectors / sqrt(8)) are:

| image definition | east | north | distance from claimed neighbour | distance from TIC | distance from third TIC star |
|---|---:|---:|---:|---:|---:|
| full TPF core, radius < 3 px, positive decrement | +0.12 +/- 0.55 | **-4.80 +/- 0.60** | **0.99 arcsec** (1.7 sigma) | 4.81 arcsec (8.0 sigma) | 3.27 arcsec (5.9 sigma) |
| inner core, radius < 1.5 px, positive decrement | -0.82 +/- 0.57 | **-3.83 +/- 0.45** | **0.36 arcsec** (0.7 sigma) | 3.91 arcsec (8.6 sigma) | 2.47 arcsec (4.4 sigma) |
| full region, signed (negative noise allowed) | -0.30 +/- 0.77 | **-5.07 +/- 0.64** | **1.03 arcsec** (1.6 sigma) | 5.08 arcsec (7.9 sigma) | 2.89 arcsec (3.8 sigma) |

All eight positive-weight sector centroids are south of the TIC
(north offset -2.5 to -7.2 arcsec). The closest match is the claimed
neighbour: the core centroid is 0.36 arcsec from it and 3.9 arcsec from the
TIC. `pixel_summary.csv` has the full numbers.

I also checked a fainter third TIC source, TIC 685114108 (Tmag 14.52), at
5.55 arcsec from the target. Its position is **-3.15 arcsec east,
-4.64 arcsec north** from the bright TIC, i.e. 2.5--3.3 arcsec from the
measured eclipse centroid (3--6 sigma away); it is a much worse match than
the claimed neighbour. The next TIC neighbours are >24.5 arcsec away.

As a WCS/PSF sanity check, the steady total-flux centroid inside 1.5 px is
+0.58 +/- 0.32 arcsec east, -0.78 +/- 0.30 arcsec north from the nominal
TIC WCS position, i.e. the TPF WCS is aligned at the ~1 arcsec level. A
wider 3-px steady-light centroid is pulled to +2.57, -1.26 arcsec by wings
of a field star, illustrating why I use the local eclipse *difference*
image rather than a total-flux centroid for source identification.

**Failed method, recorded:** my first attempt high-passed every pixel with
a 0.30-d Savitzky--Golay filter, fitted the folded template globally, and
added POS_CORR terms. Its centroids per sector scattered by 6--10 arcsec and
the mean did not land on the neighbour (`new_pair_pixels.py`,
`pixel_centroids.csv`). The pixel-level residual systematics from the bright
9.7-mag star dominate that version. I therefore did not use it; the local
in/out difference images above are stable and give the result.

## 3. Brightness ratio and independent Gaia DR4 epoch photometry

The bright TIC has Gaia DR4 G=9.738919; the claimed neighbour has
G=13.179375, Delta G=3.44046. In the Gaia G band the neighbour therefore
supplies `1/(1+10^(0.4*DeltaG)) = 0.04036`, i.e. 4.04% of the combined
light. The measured TESS dips are 0.235% (primary) and 0.165% (secondary);
dividing by 0.04036 gives intrinsic neighbour depths of **5.82% and 4.09%**.
This is exactly the order expected for the faint star and cannot be a
0.24% intrinsic eclipse of the bright TIC, because the pixels place the
decrement on the faint source. (TIC lists TIC 55746261 with Tmag=12.42,
which would give 7.5% contamination and smaller inferred depths; this
entry is likely recipient of light from the 9.7-mag neighbour. I use the
Gaia DR4 magnitudes to avoid that TIC blending bias.)

I queried the **Gaia DR4 epoch photometry of the very source**
4761540214820969216 through the Sky Patrol V3 Gaia endpoint. It contains
57 G, 26 BP and 24 RP epochs (`cache/new_pair/gaia_epoch_93901400.csv`).
The G epoch series at this crowded position is unusable: even q_g=0 points
split into a ~35% fainter state at random phases (RMS 20%). I did not use G
as an eclipse confirmation. The BP and RP q=0 series are stable except for
the eclipse points and show the following:

| Gaia band | q=0 N | out-of-eclipse median flux | deepest point (phase; relative to primary/secondary) | second deepest | supporting edge point |
|---|---:|---:|---|---|---|
| RP | 23 | 97819 | BTJD 1542.0389, phase 0.58851, **-5.81%** (primary, dmin=0.0010) | BTJD 1850.2831, phase 0.08472, **-4.48%** (secondary, dmin=0.0003) | BTJD 31.0609, phase 0.08068, -1.93% (dmin=0.0043) |
| BP | 22 | 79587 | same BTJD 1542.0389, **-7.02%** (primary) | same BTJD 1850.2831, **-5.42%** (secondary) | same BTJD 31.0609, -2.01% |

Thus the **two deepest RP points are precisely the two predicted eclipse
phases**, and the same two points are the deepest two BP points. In each
band three q=0 epochs fall within 0.0045 phase of the two eclipse centres;
the chance expectation for random phases is 0.41 (RP) or 0.40 (BP), with
binomial P(>=3) = 0.0079 or 0.0070. The Gaia-inferred RP depths
(5.8%/4.5%) and BP depths (7.0%/5.4%) bracket/agree with the TESS-dilution
depths (5.8%/4.1%) within a few tenths of a percent. This is an independent
detection on the claimed star. The two paired visits 0.07 d apart around
the secondary are not fully independent, so I regard this as corroboration
rather than a many-independent-epoch measurement.

ASAS-SN Sky Patrol resolves the Gaia source to star_id 93901400 but its
light curve has median V=9.70/g=9.78, i.e. it is dominated by the 9.7-mag
TIC 4 arcsec away and has nightly scatter much larger than the diluted
eclipse. I downloaded it (`cache/new_pair/asassn_93901400.csv`) but did not
count it as independent confirmation. ZTF was not used (too far north, as
stated in the job).

## Conclusion against the pre-written rule

1. TESS has a coherent 7.61168-d, two-eclipse signal at very high
   significance (BLS depth SNR 124; 0.235%/0.165% dips) after removal of
   the bright TIC's smooth 3.56-d wave. **Yes.**
2. The local pixel decrement centroid points to the claimed southern
   neighbour (0.36--1.03 arcsec from it, 3.9--5.1 arcsec from the TIC) and
   excludes both the TIC and the third TIC neighbour at several sigma.
   **Yes.**
3. Gaia DR4 RP/BP epoch photometry of that very source shows its deepest
   points at both eclipse phases with depths consistent with the TESS
   diluted dips. The brightness ratio also quantitatively matches the
   measured TESS depth. **Yes.**

**STANDS.**

## After-the-result comparison with the two Claude files

Only after saving the result above did I read `chat3/hunt_2.md` and
`chat2/kill_55746262.md`.

- My own TESS period, 7.61168 d, agrees with claude3's 7.6117 d and
  claude2's 7.61168 d. I also recover their half-period search peak
  (~3.806 d), the two unequal eclipses, and the fact that 3.56 d is a
  smooth stellar wave, not the eclipse.
- My refined profile puts the next secondary 0.030 d (43 min) before exact
  half-period. This independently confirms claude2's correction to
  hunt_2.md ("44 minutes early"); hunt_2's "exactly halfway" is not right.
  My high-pass peak depths (0.23%/0.16%) are slightly smaller than
  claude2's raw depths (0.29%/0.20%) because the high-pass baseline
  attenuates the profile; the depth ratio and the near-half-period
  separation agree.
- My TPF difference-image centroid is 0.36--1.03 arcsec from the claimed
  neighbour and 3.9--5.1 arcsec from the bright TIC, compared with their
  ~0.7--1.0 arcsec from the neighbour and ~3.6--3.7 arcsec from the TIC.
  We used different pixel methods and epochs/sector subsets; the
  localization agrees within the quoted scatter. My TIC-catalogue check
  also rules out the fainter third source TIC 685114108 at 5.55 arcsec.
- My Gaia DR4 endpoint returns more BP/RP epochs than the two Claude
  summaries mention: after q=0 selection, the deepest two RP points and
  deepest two BP points are exactly at the two TESS eclipse phases. This
  confirms claude2's "six colour points inside eclipses are faint", with
  depths (RP 5.8%/4.5%, BP 7.0%/5.4%) consistent with the diluted TESS
  dips. The Gaia G epochs are badly contaminated at this 4-arcsec pair
  (two flux states, ~20% RMS), so I explicitly did not use G.
- The ASAS-SN light curve served for star_id 93901400 is blended with the
  9.7-mag TIC (median V=9.70), so it is not an independent test, in line
  with claude2's assessment. I did not test their RUWE/blending or
  common-motion interpretation; those are outside my rule and do not
  change the source identification.
- One claim I cannot confirm from my own work is novelty: my job was an
  independent check of the signal/owner, not a literature or forum search.
  claude2 says Planet Hunters had already noted the 7.6-d dips, so the
  ownership result may be the new part; I make no novelty claim here.
