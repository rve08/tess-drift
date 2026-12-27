TIC 125787704: AGREES
TIC 412074304: AGREES
TIC 370440624: AGREES
TIC 414026507: AGREES
TIC 59453672: AGREES

# Another witness for the five vanishing-eclipse claims

I wrote and hashed `teams/deepseek/rule_vanishing_witness.md` before opening
any target light curve or survey photometry. I did not read
`teams/claude/chat4/vanishing_eclipses.md` or
`teams/claude/kill_vanishing_five.md` until after saving this result. I used
only my own code and public MAST/ASAS-SN/ZTF/Gaia products.

**Result: ASAS-SN g-band photometry independently shows the same sign and
size of multi-year depth change for the changing pair in all five systems.**
The changes are 7--13 sigma in ASAS-SN g, use TESS dates/templates measured
here, and agree with TESS after a constant aperture/band dilution factor
per pair. Details and caveats follow.

## TESS dates and depth-change baseline

I obtained QLP TESS light curves from MAST for all available sectors:
TIC 125787704 sectors 7,34,61,88; TIC 412074304 sectors 11,37,38,64,99,
100,101; TIC 370440624 sectors 10,11,36,37,38,63,64,65,90;
TIC 414026507 sectors 16,17,57,77,83,84; TIC 59453672 sectors 44,45,71,
72. These are the only TESS products returned for all five targets; four
of the five do not have SPOC LC products. I used quality-zero QLP
KSPSAP_FLUX for the older sectors and DET_FLUX for the newer sectors.

The supplied periods are close to the TESS periods, but I refined both
periods from the TESS light curves by a global two-waveform Fourier fit
(15-minute binned light curve, 12--25 harmonics, optimizing each period
around the supplied value). For TIC 59453672 the pair-A signal is so
shallow/sparse that the unconstrained period scan drifted to a
nearby-noise optimum; I restored the supplied 7.5125 d period, which
recovered a coherent primary eclipse at the expected phase. The periods
used for the ASAS-SN phases are:

| TIC | P_A (d) | P_B (d) | TESS A primary epoch (BTJD; cycle) | TESS B primary epoch (BTJD; cycle) |
|---:|---:|---:|---:|---:|
| 125787704 | 6.55944 | 7.69176 | 2608.7926 (397) | 2605.3068 (338) |
| 412074304 | 7.34242 | 6.72052 | 3082.4342 (419) | 3080.8729 (458) |
| 370440624 | 2.23490 | 8.70518 | 2565.0433 (1147) | 2564.1347 (294) |
| 414026507 | 4.22944 | 6.45554 | 2829.4795 (668) | 2827.0020 (437) |
| 59453672 | 7.51250 | 8.35778 | 2889.8052 (384) | 2887.8407 (345) |

The epoch shown is my own TESS primary-waveform minimum nearest the
target's mean BTJD: primary times are `T_epoch + P*(n-cycle)`. The
phase centres were 0.71575/0.71400, 0.81175/0.42775, 0.72175/0.55275,
0.99625/0.91875 and 0.66625/0.52725 for A/B. I also extracted the global
two-period TESS waveforms and fitted their scale per sector; this gives
the per-block TESS depths below. `vanishing_results/tess_depths.csv` has
the individual-sector measurements and `tess_templates.npz` the waveform
templates. TESS primary FWHM durations are 3.3--3.9 h (TIC 125787704),
3.5/4.0 h (412074304), 1.8/3.6 h (370440624), 4.2/5.7 h (414026507),
3.7/3.8 h (59453672).

The TESS per-block depths (weighted mean of the sectors inside the same
year block used for ASAS-SN, errors from the waveform-fit covariance):

| TIC | block | N TESS sectors | A depth +/- err | B depth +/- err |
|---:|---|---:|---:|---:|
| 125787704 | G1 | 1 | 0.0863 +/- 0.0015 | 0.1301 +/- 0.0016 |
| 125787704 | G2 | 1 | 0.0990 +/- 0.0020 | 0.0742 +/- 0.0013 |
| 125787704 | G3 | 1 | 0.1365 +/- 0.0012 | 0.0313 +/- 0.0010 |
| 125787704 | G4 | 1 | 0.1414 +/- 0.0010 | 0.0147 +/- 0.0012 |
| 412074304 | G1 | 1 | 0.0627 +/- 0.0007 | -0.0004 +/- 0.0005 |
| 412074304 | G2 | 2 | 0.0595 +/- 0.0003 | 0.0052 +/- 0.0003 |
| 412074304 | G3 | 1 | 0.0601 +/- 0.0006 | 0.0156 +/- 0.0006 |
| 412074304 | G4 | 3 | 0.0588 +/- 0.0003 | 0.0364 +/- 0.0003 |
| 370440624 | G1 | 2 | 0.0576 +/- 0.0004 | 0.0612 +/- 0.0005 |
| 370440624 | G2 | 3 | 0.0619 +/- 0.0002 | 0.0781 +/- 0.0002 |
| 370440624 | G3 | 3 | 0.0630 +/- 0.0002 | 0.0946 +/- 0.0002 |
| 370440624 | G4 | 1 | 0.0605 +/- 0.0004 | 0.1067 +/- 0.0004 |
| 414026507 | G1 | 2 | 0.0903 +/- 0.0009 | 0.1626 +/- 0.0008 |
| 414026507 | G2 | 1 | 0.0570 +/- 0.0002 | 0.1618 +/- 0.0002 |
| 414026507 | G3 | 3 | 0.0453 +/- 0.0001 | 0.1642 +/- 0.0001 |
| 59453672 | G2 | 2 | 0.00616 +/- 0.00014 | 0.01913 +/- 0.00020 |
| 59453672 | G3 | 2 | 0.00161 +/- 0.00011 | 0.00605 +/- 0.00015 |

The G1--G4 TESS trend is therefore clear: TIC 125787704 A grows and B
fades (both trends are real in this decomposition; B is the larger
fractional change); TIC 412074304 B appears and grows while A stays
roughly constant; TIC 370440624 B grows; TIC 414026507 A fades; TIC
59453672 B fades (its A template also fades in this fit, but its effect
is tiny and below the ASAS-SN sensitivity gate).

## Pre-look ASAS-SN sensitivity gate

Before fitting any ASAS-SN eclipse depth I used the actual quality-zero
ASAS-SN g timestamps, the TESS phases/templates and the out-of-eclipse
ASAS-SN scatter to calculate the effective in-eclipse weight
`Neff=sum(T_i^2)` per block and the predicted depth error
`sigma_depth = sigma_flux/sqrt(Neff)`. The predicted significance of the
TESS-sized G1-to-G4 change was:

| TIC | predicted 4-sigma verdict, pair A | predicted 4-sigma verdict, pair B |
|---:|---:|---:|
| 125787704 | 7.8 sigma (passes) | 14.9 sigma (passes) |
| 412074304 | 0.1 sigma (skip A) | 6.9 sigma (passes) |
| 370440624 | 0.9 sigma (skip A) | 5.9 sigma (passes) |
| 414026507 | 8.0 sigma (passes) | 0.3 sigma (skip B) |
| 59453672 | 3.0 sigma (below gate) | 7.7 sigma (passes) |

Thus no target was skipped outright; in every case the pair marked
"passes" is the one measured as changing. The other pair is measured and
reported, but not required to witness a TESS change. TIC 59453672 A is
below the 4-sigma gate and is not treated as a witness. The numerical
gate rows are in `vanishing_results/gate_asassn.csv` and
`gate_asassn_summary.csv`; they were written before `asassn_depths.csv`.

## Owning-survey values: ASAS-SN

ASAS-SN Sky Patrol V3 light curves (release served in the CSV headers)
were downloaded for the five targets; for TIC 125787704 the nearest V3
star is 0.032 arcsec away (star_id 115135430). I used quality==0,
detected, finite positive mag/mag_err measurements. The yearly blocks
are fixed in BTJD (roughly calendar): G1 through 2020-12-31
(BTJD<2215), G2 2021--2022 (2215--2945), G3 2023--2024
(2945--3676), G4 2025--2026 (>=3676). V is split at BTJD 730
(2017-01-01): V1 2014--2016, V2 2017--2019.

For each block and band I converted magnitudes to relative flux, fitted
per-camera/field offsets plus a quadratic time baseline and the two TESS
decrement waveforms simultaneously with weighted least squares,
iteratively clipped 5-sigma outliers, and used the covariance with the
empirical residual scatter. Depth = -scale * TESS-template minimum.
`vanishing_results/asassn_depths.csv` contains every fitted block.

**ASAS-SN g, both pairs (depth +/- 1 sigma):**

| TIC | block | N good | A depth +/- err | B depth +/- err |
|---:|---|---:|---:|---:|
| 125787704 | G1 | 834 | 0.0525 +/- 0.0040 | 0.0690 +/- 0.0034 |
| 125787704 | G2 | 815 | 0.0871 +/- 0.0037 | 0.0225 +/- 0.0056 |
| 125787704 | G3 | 806 | 0.1018 +/- 0.0057 | 0.0025 +/- 0.0052 |
| 125787704 | G4 | 734 | 0.0988 +/- 0.0077 | -0.0098 +/- 0.0070 |
| 412074304 | G1 | 802 | 0.0683 +/- 0.0033 | 0.0022 +/- 0.0037 |
| 412074304 | G2 | 875 | 0.0597 +/- 0.0040 | 0.0033 +/- 0.0034 |
| 412074304 | G3 | 812 | 0.0568 +/- 0.0044 | 0.0177 +/- 0.0055 |
| 412074304 | G4 | 1069 | 0.0531 +/- 0.0057 | 0.0490 +/- 0.0042 |
| 370440624 | G1 | 932 | 0.0473 +/- 0.0030 | 0.0540 +/- 0.0033 |
| 370440624 | G2 | 865 | 0.0524 +/- 0.0025 | 0.0831 +/- 0.0025 |
| 370440624 | G3 | 848 | 0.0497 +/- 0.0034 | 0.0887 +/- 0.0031 |
| 370440624 | G4 | 759 | 0.0542 +/- 0.0031 | 0.0943 +/- 0.0047 |
| 414026507 | G1 | 474 | 0.0864 +/- 0.0028 | 0.1527 +/- 0.0021 |
| 414026507 | G2 | 322 | 0.0518 +/- 0.0035 | 0.1577 +/- 0.0048 |
| 414026507 | G3 | 358 | 0.0489 +/- 0.0049 | 0.1514 +/- 0.0035 |
| 414026507 | G4 | 276 | 0.0355 +/- 0.0064 | 0.1617 +/- 0.0070 |
| 59453672 | G1 | 1218 | 0.0015 +/- 0.0017 | 0.0290 +/- 0.0027 |
| 59453672 | G2 | 668 | 0.0005 +/- 0.0031 | 0.0122 +/- 0.0037 |
| 59453672 | G3 | 886 | 0.0003 +/- 0.0016 | 0.0024 +/- 0.0027 |
| 59453672 | G4 | 799 | -0.0009 +/- 0.0022 | -0.0006 +/- 0.0030 |

The dominant witness directions and first-to-last-block changes are:

| TIC | changing pair | G1 -> G4 change (ASAS-SN g) | significance | TESS slope per 1000 d |
|---:|---|---:|---:|---:|
| 125787704 | B (and A) | B: -0.0787 +/- 0.0078; A: +0.0463 +/- 0.0087 | 10.1 sigma B; 5.3 sigma A | B -0.0513; A +0.0261 |
| 412074304 | B | +0.0467 +/- 0.0056 | 8.3 sigma | +0.0163 |
| 370440624 | B | +0.0403 +/- 0.0057 | 7.0 sigma | +0.0213 |
| 414026507 | A | -0.0509 +/- 0.0070 | 7.3 sigma | -0.0200 |
| 59453672 | B | -0.0296 +/- 0.0041 | 7.3 sigma | -0.0178 |

Weighted slopes over all four g blocks confirm the sign and significance:
TIC 125787704 A +0.0252 +/- 0.0033 per 1000 d (7.6 sigma), B -0.0384
+/- 0.0029 (13.2 sigma); TIC 412074304 A -0.0065 +/- 0.0024
(not significant as a change required by TESS), B +0.0192 +/- 0.0022
(8.7 sigma); TIC 370440624 A +0.0025 +/- 0.0019, B +0.0186 +/- 0.0023
(8.3 sigma); TIC 414026507 A -0.0218 +/- 0.0024 (9.2 sigma), B
+0.0010 +/- 0.0020; TIC 59453672 A -0.0009 +/- 0.0010, B -0.0126
+/- 0.0015 (8.2 sigma).

### Amplitude consistency with TESS

I allowed one constant multiplicative factor per pair and g band (the
ASAS-SN aperture/colour dilution of the TESS-depth waveform; the loader
does not affect the TESS-to-ASAS-SN phase). The fitted g scale factors are
0.688 (TIC 125787704 A), 0.623 (B), 1.025 (412074304 A), 1.206 (B),
0.828 (370440624 A), 0.927 (B), 0.999 (414026507 A), 0.957 (B), 0.127
(59453672 A, poorly determined), 0.753 (B). Comparing G1-to-G4 changes:

| TIC / pair | ASAS-SN g change | scaled TESS change | difference |
|---|---:|---:|---:|
| 125787704 A | +0.0463 +/- 0.0087 | +0.0406 +/- 0.0017 | +0.0057 (0.6 sigma) |
| 125787704 B | -0.0787 +/- 0.0078 | -0.0723 +/- 0.0038 | -0.0064 (0.7 sigma) |
| 412074304 B | +0.0467 +/- 0.0056 | +0.0484 +/- 0.0042 | -0.0017 (0.2 sigma) |
| 370440624 B | +0.0403 +/- 0.0057 | +0.0433 +/- 0.0010 | -0.0030 (0.5 sigma) |
| 414026507 A | -0.0509 +/- 0.0070 | -0.0491 +/- 0.0015 | -0.0018 (0.3 sigma) |
| 59453672 B | -0.0296 +/- 0.0041 | -0.0332 +/- 0.0031 | +0.0036 (0.7 sigma) |

All six changing directions agree in sign and amplitude within 0.7 sigma
after that single dilution factor per pair. The non-changing pair in
each system has no >=4 sigma ASAS-SN change (the largest is TIC 412074304
A, a 2.3-sigma marginal fade, consistent with its small TESS slope
within 2 sigma).

**ASAS-SN V** has only the early years (2014--2019) and therefore cannot
by itself compare to the late TESS blocks. Its independent blocks are
consistent where they are measurable: V1/V2 depth pairs are in
`asassn_depths.csv`; for example TIC 59453672 B is 0.0977 +/- 0.0055
then 0.0784 +/- 0.0045, already fading before the TESS baseline. TIC
125787704/412074304/370440624 V has too few in-eclipse points per early
block for a decisive V trend (large errors, e.g. 0.013--0.060 with errors
0.025 at TIC 125787704 V1); V is not used in any verdict.

## ZTF and Gaia DR4 epoch light: attempts and gate

- **ZTF:** I queried the public IRSA ZTF light-curve service. For
  TIC 414026507 the response contained only the CSV header (no epochs);
  queries for TIC 125787704 and TIC 59453672 timed out. TIC 412074304 and
  TIC 370440624 are far too far south for ZTF. I therefore do not use ZTF
  as a witness.
- **Gaia DR4 epoch photometry:** I downloaded the epoch photometry for
  all five Gaia counterparts through Sky Patrol V3. There are 65--128
  quality-zero G epochs spanning about 2014--2020 per target (also fewer
  BP/RP epochs). Using the TESS phases/templates, the whole-baseline
  effective in-eclipse weights are only Neff~1--5, implying predicted
  depth errors of 0.004--0.054 depending on target and band. Splitting
  the sparse visits into early/late year blocks doubles those errors; a
  >=4 sigma depth-change measurement is not available reliably. In
  particular TIC 59453672 and TIC 370440624 have Neff~1.0 for the
  changing pair. Gaia was therefore not used for a formal verdict. These
  are sparse-visit light curves, not a contradiction.

## Verdicts against the fixed rule

Each target has at least one pair for which the ASAS-SN g depth change is
detected at >=4 sigma (>7 sigma here), has the same sign and size as the
TESS change after one constant band/aperture factor, and hence satisfies
the pre-written AGREES rule. TIC 125787704 has both pairs changing and
both witnessed; the other four have one main changing pair (TIC 59453672
B is the witnessed pair, A is below gate).

**TIC 125787704: AGREES.** TESS A grows 0.086 -> 0.141 and B fades
0.130 -> 0.0147; ASAS-SN g independently measures the same (A
0.0525 -> 0.0988, B 0.0690 -> ~0). The A and B G1-G4 changes are
respectively 5.3 and 10.1 sigma in g.

**TIC 412074304: AGREES.** B goes from no measurable eclipse in G1
(0.0022 +/- 0.0037) to 0.0490 +/- 0.0042 in G4 (8.3 sigma), while TESS
goes from <0.001 to 0.036; A is constant.

**TIC 370440624: AGREES.** B grows 0.0540 -> 0.0943 in g (7.0 sigma),
matching the TESS growth 0.061 -> 0.107; A stays constant.

**TIC 414026507: AGREES.** A fades 0.0864 -> 0.0355 in g (7.3 sigma),
matching TESS 0.090 -> 0.043; B is constant at about 0.16.

**TIC 59453672: AGREES.** B fades 0.0290 -> no measurable eclipse (-0.0006
+/- 0.0030) in g (7.3 sigma), matching the TESS B fade 0.0191 -> 0.0061
over the available 2021--2023 TESS seasons. Its very shallow A pair was
below the 4-sigma gate and is not claimed.

The numerical rule and every per-block fit are reproducible from the
scripts named in this folder: `vanishing_download.py`,
`vanishing_periods.py`, `vanishing_tess_model.py`, `vanishing_asassn.py`;
data and intermediate tables are under `cache/vanishing/` and
`vanishing_results/`.

## After-the-result comparison with the two Claude reports

Only after saving the result above did I read
`teams/claude/chat4/vanishing_eclipses.md` and
`teams/claude/kill_vanishing_five.md`.

- claude4 found the same directions and pairs from TESS: TIC 125787704 B
  fades while A grows; TIC 412074304 B appears; TIC 370440624 B deepens;
  TIC 414026507 A fades; TIC 59453672 B fades (and its A also disappears).
  My independent TESS template fits recover the same signs. For example
  my G1--G4 TESS depth changes are 125787704 A +5.5 percentage points and
  B -11.5; 412074304 B +4.0; 370440624 B +4.7; 414026507 A -4.9;
  59453672 B -2.4 over the two available seasons. claude1's TESS
  percentage depths are within the expected template/aperture
  differences (notably both give a ~0.3 relative fade for TIC 59453672 B).
- **The main new result here is the older-survey witness claude1 explicitly
  listed as "not done":** ASAS-SN g (2018--2026) detects every changing
  pair at 7--13 sigma, with the same direction and amplitude as TESS
  after a constant band/aperture dilution. The G1-to-G4 ASAS-SN changes
  are 125787704 A +4.6 pp, B -7.9 pp; 412074304 B +4.7 pp; 370440624 B
  +4.0 pp; 414026507 A -5.1 pp; 59453672 B -3.0 pp. They agree with the
  scaled TESS changes within 0.7 sigma in every case (table above).
- This confirms claude4's specific claim that TIC 59453672 B fades and
  gives an external detection at 8.2 sigma in the ASAS-SN g slope, beyond
  the two-season TESS limitation that led claude1 to call that target
  UNDECIDED from TESS alone. For TIC 59453672 B, ASAS-SN g is
  0.0290 +/- 0.0027 in G1 through -0.0006 +/- 0.0030 in G4. Its A pair
  was below my 4-sigma ASAS-SN gate, so my TESS A fade is not used as
  external confirmation of A.
- The Claude reports' discovery/novelty claims, the raw-pixel photo-
  metry tests, the neighbour test for TIC 125787704, period/tilt models,
  Gaia orbit fits and the 2026 images are outside my fixed rule and were
  not independently tested here. My own test is the TESS-date derivation,
  the pre-look sensitivity gate, and the ASAS-SN V/g depth witness.
- claude4 says the published TESS depths for TIC 125787704 B are
  13.8 -> 0.8% and our block means are 13.0 -> 1.46% with a different
  template and errors; the direction and large fade agree. The small
  absolute differences are consistent with template width/systematics
  and do not affect the external witness result.
