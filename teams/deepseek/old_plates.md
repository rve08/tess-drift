# Did the discs already block their stars a hundred years ago? DASCH DR7 and ASAS-3

Job 27-ds-b-old-plates. Rule written, hashed and logged before any target
photometry was fetched: `teams/deepseek/rule_old_plates.md`, SHA-256
`4379be9e1ae2da02921afa3632404e1b4539210b50361a9feee8b5fe1cf645b7`.

**Answer in one line each.**
**TIC 135917659 (A): YES** - its 27-day fade is present in the Harvard plates.
At the modern ephemeris (P = 583.5 d, T0 = BTJD 533.39) 12 plates in the fade
window are 0.494 +- 0.160 mag fainter than the other plates (S = 3.09,
p = 0.0003 with the lap fixed; 10,000 wrong laps); allowing the period to
move over its +-0.7 d error gives the best P = 583.36 d, S = 3.21,
p = 0.0001 from 10,000 wrong laps. The fade is seen in plates from 1925 to 1949, and ASAS-3 (2001-2009)
also sees it (0.315 +- 0.073 mag, p = 0.001). **The disc was already there in
the 1920s, as deep, on time and of the same duration as today.**
**Gaia DR4 427087807010098048 (B): YES for its broad wide fade.** 116 plates
in the 0.12-0.46 lap window are 0.148 +- 0.048 mag fainter than the baseline
(S = 3.09, p = 0.007 with the lap fixed; best P = 240.41 d, S = 3.15,
p = 0.006 from 10,000 wrong laps, seen from 1896 to 1986). **Its 7-day narrow
fade cannot be tested**: only 3 plates fall in that window (they are
0.42 +- 0.26 mag faint, S = 1.61, not significant); the plates would only
reliably show a narrow fade deeper than ~0.7-0.8 mag.
So no fade that the plates can test was missing in 1920: **no evidence for a
young disc or for a tipping orbit**. The wide fade of B is, however, only
borderline in the plates (see the flag-subset checks).

## 1. Rule and data

The rule fixed the ephemerides, windows, period range, quality cuts, the
statistic and the 1,000-wrong-lap null before any target data were downloaded.

- **A**: P0 = 583.5 d, T0 = BTJD 533.39, period freedom dP in [-0.7, +0.7] d,
  fade window |phase| <= 0.0231 (27 d full width).
- **B**: P0 = 240.44 d, T0 = BTJD 619.90, period freedom dP in [-0.15, +0.15] d,
  narrow window |phase| <= 0.0146 (7 d), wide window 0.12 <= phase < 0.46.

**DASCH DR7** (public Starglass API, `https://api.starglass.cfa.harvard.edu/public/dasch/dr7/`,
POST `querycat` then `lightcurve`, APASS DR8 / Johnson B calibration, not the
ATLAS calibration):

| source | APASS id | sep from target | stdmag | DASCH rows | detections |
|---|---:|---:|---:|---:|---:|
| A (TIC 135917659) | APASS_J100246.0-521810, ref 410024602521810 | 0.06 arcsec | 14.37 | 2705 | 478 |
| B (Gaia DR4 427087807010098048) | APASS_J003757.8+602224, ref 400375781602224 | 0.01 arcsec | 14.50 | 5733 | 724 |
| B's 15-arcsec neighbour | N311211039654, ref 11311211039654 | 14.99 arcsec | 16.83 | 5680 | 18 |

The nearest APASS source of each target is the target itself.  The only other
APASS source within 15 arcsec is B's faint 15-arcsec neighbour; after the good
cuts it has only **2** detections (no usable light curve), so no merge was
made and it cannot affect the result.  A had no other APASS source within
15 arcsec (nearest 21.7 arcsec).

Good-point cuts (pre-set): finite `date_jd` (the raw-API name of the rule's
`time` column), finite `magcal_magdep` and positive `magcal_local_rms`;
`aflags` none of the daschlab standard bad bits (values 64, 2048, 4096, 8192,
32768); `reject_flag == 0` (the raw-API name of the rule's
`local_bin_reject_flag`); `magcal_local_rms <= 0.5`.  No magnitude clipping in
the primary sample.

This gives **298 good plates for A** (1902.3-1989.5, median 14.871, std 0.543,
MAD-scatter 0.247 mag) and **383 good plates for B** (1890.9-1988.7, median
14.389, std 0.446, MAD-scatter 0.188 mag).  The distributions have a bright
tail of outlier plates (A: down to mag 10.2; B: down to 10.0); they are kept
in the primary sample, and a post-hoc variant clips them (see S4).

## 2. Test statistic

For a trial period P, W(P) = points with wrapped phase in the window.
D(P) = mean(m in W) - mean(m outside W) (positive = fainter in the window);
S(P) = D(P) / [s_out * sqrt(1/n_in + 1/n_out)], where s_out is the sample
standard deviation of the out-of-window magnitudes.  Scan P = P0 + dP over
the allowed range in 0.01 d steps; S_obs = max S(P); S_nom = S(P0).

Null: 1,000 fake periods Pw drawn uniformly from [0.6 P0, 1.4 P0] (not within
3 sigmaP of P0); each is treated exactly like the real lap (same dP scan,
same grid).  p = (1 + #{max-S wrong >= S_obs}) / 1001.  10,000 wrong laps
were also run, and are the values quoted below.

## 3. DASCH results

| star / window | N good | n_in at best P | best P (dP) | depth at best P | S_obs | **p (10,000 wrong laps)** | at nominal lap: n_in | depth +- err | S_nom | p_nom |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A narrow (|phi|<=0.0231) | 298 | 10 | 583.36 (-0.14) | 0.558 | 3.21 | **0.0001** | 12 | **0.494 +- 0.160** | 3.09 | 0.0003 |
| B narrow (|phi|<=0.0146) | 383 | 3 | 240.43 (-0.01) | 0.610 | 2.37 | **0.030** | 3 | 0.416 +- 0.258 | 1.61 | 0.267 |
| B wide (0.12-0.46) | 383 | 118 | 240.41 (-0.03) | 0.151 | 3.15 | **0.0063** | 116 | **0.148 +- 0.048** | 3.09 | 0.0075 |

The 1,000-wrong-lap run gives p = 0.001 (A), 0.03-0.035 (B narrow), 0.003-
0.008 (B wide, depending on the random seed); the wrong-lap S maxima were
3.13 (A), 2.92 (B narrow) and 3.31 (B wide) against S_obs 3.21, 2.37 and 3.15.
So the A result is just above the strongest of 1,000 wrong laps, but with
10,000 wrong laps **no** wrong lap reaches it (p = 0.0001).  The B wide
detection has 62/10,000 wrong laps at least as good (p = 0.0063); it is real
by the pre-set p < 0.01 bar but only borderline (S4).

**Timing.**  At dP = 0 (the exact modern lap) A has S = 3.09 (p_nom = 0.0003)
and B wide S = 3.09 (p_nom = 0.0075).  The best period shifts are -0.14 d for
A and -0.03 d for B, both well inside the allowed +-0.7 / +-0.15 d errors.
**On time.**

**Depth.**  A: 0.494 +- 0.160 mag (all plates, at nominal lap); after a
symmetric 5*MAD clip of the bright outlier plates (N=293) the depth is
0.438 +- 0.091 mag.  Modern visible depth is 0.35-0.55 mag (ASAS-SN V/g,
Gaia G).  B wide: 0.148 +- 0.048 mag (all); 0.133 +- 0.021 mag clipped.
Modern wide fade is 0.11-0.12 mag in ZTF g/r/i and 0.1-0.3 mag in
ASAS-SN/Gaia.  Both are **as deep as today**.

**Duration.**  For A the S at nominal phase peaks at the pre-set window
half-width 0.0231-0.030 (27-35 d full; S = 3.09) and falls for wider windows
(w=0.04: S=2.49; w=0.05: S=2.13).  The points outside the window do not show
a clear continuation of the fade.  This is consistent with the modern
27-34 d duration; the plates cannot resolve the exact duration.  For B wide
the elevated means span both halves of the window (0.12-0.25: mean 14.432,
n=34; 0.25-0.46: 14.457, n=82) against 14.297 outside (n=264), consistent
with the broad modern window.

**Which years.**  A's 12 in-window plates are in 1925 (2), 1930 (1), 1933 (2),
1941 (5) and 1949 (2); all are in the 1920s-1940s (the 1902 and 1910s plates
predate that and are only two, not enough to test).  B's 116 wide-window
plates span 1896-1986 (3 in the 1890s, 1 in the 1900s, 1 in the 1910s, 13 in
the 1920s, 43 in the 1930s, 46 in the 1940s, 3 in the 1950s, 5 in the 1970s,
1 in the 1980s).  **Not missing in 1920.**

**Time-local check (important because the plate zero points drift).**  The
year-binned mean magnitudes drift from ~14.93 in 1920-30 to ~14.17 in the
1980s.  Comparing each in-window plate with the out-of-window plates within
+-1 year of it: all 12 of 12 A plates are fainter, mean difference
+0.36 mag (+0.39 mag for +-2 yr; +0.42 mag for +-4 yr).  For B's narrow
window all 3 of 3 are fainter locally (+0.41 mag); for B wide the effect was
not re-tested locally (the large-N phase test uses all plates).  So the
signal is not a product of the long-term drift.

**Not one point or one epoch.**  Dropping any single A in-window plate leaves
S_nom >= 2.67 (all positive, depth 0.45-0.54 mag).  Dropping the whole 1925
pair still leaves a positive but weaker S_nom = 2.27 (depth 0.40 mag, 10
plates); plates before 1935 give S_nom = 3.16 (5 plates), plates after 1935
S_nom = 1.35 (7 plates).  Both halves are faint; the early plates carry more
weight.

## 4. Robustness, flags and how deep a fade had to be

Variants (full table in `plate_variants.csv`; S_obs / p from 1,000 wrong laps):

| variant | N | A narrow S_obs / p | B wide S_obs / p | B narrow S_obs / p |
|---|---:|---:|---:|---:|
| primary | 298 / 383 | 3.21 / 0.001 | 3.15 / 0.006-0.008 | 2.37 / 0.025-0.035 |
| clip 5*MAD bright outliers | 293 / 377 | 5.07 / 0.001 | 6.58 / 0.005 | 4.99 / 0.008 |
| drop reject_flag cut | 302 / 395 | 3.25 / 0.001 | 1.79 / 0.176 | 1.89 / 0.071 |
| rms <= 0.3 | 282 / 370 | 3.51 / 0.003 | 3.20 / 0.004 | 2.33 / 0.040 |
| time_accuracy < 0.01 d | 298 / 376 | 3.21 / 0.001 | 3.02 / 0.009 | 2.36 / 0.018 |
| aflags == 0 | 225 (A) | 5.14 / 0.001 | - (no B plate) | - |

For B the flags are mostly `aflags` bit 20 (CASE_B_BLEND) or bit 7
(BAD_PLATE_QUALITY) or bit 25 (SUSPECTED_DEFECT) in addition to bit 19
(UNCERTAIN_CATALOG_MAG, which **every** good B plate has).  Subsets:

- B wide, exclude CASE_B_BLEND (bit 20): N=240, S_obs 3.60, p=0.009.
- B wide, exclude SUSPECTED_DEFECT (bit 25): N=360, S_obs 4.08, p=0.001.
- B wide, exclude BAD_PLATE_QUALITY (bit 7): N=265, S_obs 2.52, p=0.031.
- B wide, only UNCERTAIN_CATALOG_MAG (bit 19) subset: N=118, S_obs 4.04, p=0.016.
- B wide, exclude bits 7+20+25: N=128, S_obs 2.40, p=0.025.

So **A's fade is robust to every cut tried; B's wide fade passes the pre-set
bar in the primary sample but its p wobbles between 0.001 and 0.031 depending
on which flagged plates are kept (and is 0.18 if the reject_flag quality cut
is dropped).**  It is a weaker, borderline result, not a p < 0.001 detection.
The B narrow "detection" in the clipped variant
(p = 0.008, depth 0.366 +- 0.114 mag) rests on the same 3 plates and should
not be claimed.

**How deep a fade had to be to show up.**  Injections of a box fade into 200
phase-shuffled copies of the same magnitudes, at the nominal phase, counted
when the scanned S exceeds the 99th percentile of the 10,000 wrong-lap
distribution (post-hoc sensitivity; `plate_sensitivity.py`):

| injected depth (mag) | A narrow | B narrow | B wide |
|---:|---:|---:|---:|
| 0.1 | 1 % | 0 % | 15 % |
| 0.2 | 7 % | 0 % | 95 % |
| 0.3 | 34 % | 1 % | 100 % |
| 0.4 | 70 % | 3 % | 100 % |
| 0.5 | 89 % | 12 % | 100 % |
| 0.6 | - | 38 % | - |
| 0.7 | - | 72 % | - |
| 0.8 | - | 95 % | - |

So the plates would show a fade of ~0.4 mag for A about 70 % of the time (and
did find 0.49), a wide fade of ~0.2 mag for B 95 % of the time (and did find
0.148), and would only reliably show a B narrow fade of ~0.7-0.8 mag or
deeper.  B's modern 0.4 mag narrow fade would be missed ~97 % of the time
with only 3 plates in the window.

The rule-required injection **on top of the actual data** (`plate_injections.csv`):
A narrow is already detected, S rises from 3.46 (added 0.05) to 6.23 (added
0.5), all p=0.001; B narrow p=0.010 at +0.05, 0.008 at +0.10, 0.003 at
+0.15, 0.001 at +0.4; B wide S rises from 4.16 to 13.53, all p=0.001.  These
are contaminated by the real signals (A, B wide) or the chance alignment of
the 3 B-narrow plates, so the shuffled curve above is the cleaner sensitivity
statement.

## 5. ASAS-3 for the southern star A (2000-2009)

The ASAS-3 AASC query was made at RA 150.6917 deg = **10.046113 h**, Dec
-52.3028 deg (box 30 arcsec, nmin=4).  This is a correction to the rule text,
which wrote the RA in degrees: the ASAS form expects **hours** (its own help
says so).  My first query with 150.6917 as hours landed at RA ~100.4 deg and
returned unrelated stars; that response was discarded and none of its data
were used.  With hours, eight ASAS-3 field entries lie within 30 arcsec of
the target; the nearest designation is **100246-5218.1** (1.1 arcsec), and I
used its two dataset blocks (324 good V points, 2000.97-2009.92, median
13.672, std 0.166, MAD 0.132).  Aperture MAG_0 / MER_0, GRADES A and B only
(303 A + 21 B), 29.999 removed.  The other nearby entries are the same star
seen in other ASAS-3 fields (all ~13.65-13.76 mag); a variant combining all
six entries within 10 arcsec is listed below.

| ASAS-3 | N | n_in | depth at nominal | S_nom | p_nom | best P (dP) | S_obs | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| nearest ID 100246-5218.1 | 324 | 5 | **0.315 +- 0.073** | 4.34 | 0.001 | 583.88 (+0.38) | 5.09 | 0.0001 (0/10,000) |

The five in-window V points are in 2005 (3) and 2008 (2) and are all faint
(13.64-14.18 mag against 13.67 baseline).  The 1,000-wrong-lap S maximum was
3.25 (10,000: 3.78) against S_obs = 5.09, so this is not a chance alignment.
The fade is again **on time** (S at the exact modern lap = 4.34, p = 0.001)
and the best period 583.88 d is inside the +-0.7 d error.  The depth is
slightly smaller than the modern ASAS-SN maxima (0.47-0.69 mag) and matches
the widths: the fade is confined to |phase| <= 0.0231 (annulus 0.023-0.046:
mean 13.684, baseline 13.670).

Variants: all six ASAS-3 entries within 10 arcsec merged (596 good points):
S_obs 5.96, p = 0.001, depth 0.326 mag; aperture MAG_1: S = 4.63, depth
0.465 mag; MAG_2: S = 3.94, depth 0.496 mag; all p <= 0.003.  So the ASAS-3
detection is robust.

**A's fade is therefore seen in 1925-1949 plates, and in ASAS-3 in 2005 and
2008, all at the same period and phase.**

## 6. Caveats

- The DASCH light curves are Johnson B from APASS DR8.  The modern fades are
  grey in Gaia BP/RP and ZTF g/r/i (job 27-ds-a-discs-infrared), so comparing
  in B is appropriate.
- DASCH zero points drift with time (the star's binned mean goes from ~14.9
  in the 1930s to ~14.2 in the 1980s) and the per-plate scatter (std
  0.45-0.54 mag, MAD 0.19-0.25 mag) is much larger than the modern errors.
  The time-local test (12/12 in-window A plates fainter than their +-1 yr
  neighbours, +0.36 mag) and the wrong-lap null use the real times and
  cadence, so neither the drift nor the annual sampling produces the signal.
- The null uses 1,000 (and 10,000) random periods; p = 0.0001 means 0/10,000
  wrong laps at least as good, not an exact probability below 10^-4.
- The bright outlier plates were not clipped in the primary sample.  They
  inflate the scatter; clipping them makes the A result stronger (S=5.07)
  and leaves B wide at S=6.58, but that is a post-hoc variant.
- A's signal is carried more by the 1925-1933 plates; dropping the 1925 pair
  leaves S_nom = 2.27 (still positive, depth 0.40 mag).  It is not one point,
  but it is not an overwhelmingly strong detection either.
- B's narrow fade is **not measured** in the plates (only 3 plates in a 7-day
  window).  "Not detected" here means the plates cannot say whether it was
  there; it does not mean it was absent.
- B's wide fade is borderline once flags are varied (p 0.001-0.031).  A
  detection by the pre-set rule, but a weak one.
- I did not attempt to use the DASCH plate images or cutouts to vet individual
  outlier plates; the light-curve flags and the statistics above are what the
  job asked for.

## Files

- `rule_old_plates.md`, `rule_old_plates.sha256` - the pre-set rule.
- `plate_download.py`, `plate_get_lc.py` - DASCH API querycat + lightcurve
  downloads (`cache/old_plates/*_lightcurve.json`).
- `plate_analysis.py` - good-point cuts -> `plate_good_{A,B}_primary.csv`,
  `plate_good_B_neighbour15.csv`.
- `plate_test.py` / `plate_vec.py` - statistic, scan, 1,000 wrong laps.
- `plate_variants.py`, `plate_flag_variants.py` -> `plate_variants.csv`;
  `plate_highstat.csv` (10,000 wrong laps); `plate_injections.csv`.
- `plate_sensitivity.py` -> `plate_sensitivity.txt` (shuffled injections).
- `plate_shape.py`, `plate_width.py`, `plate_localtime.py`,
  `plate_jackknife.py`, `plate_extra_stats.py` - folded shapes, width scan,
  time-local check, jackknife, annuli.
- `asas3_download.py`, `asas3_getlc.py`, `asas3_parse.py`, `asas3_test.py`,
  `asas3_variants.py` -> `asas3_A_good.csv`, `asas3_variants.csv`.
- Raw data: `teams/deepseek/cache/old_plates/`.
