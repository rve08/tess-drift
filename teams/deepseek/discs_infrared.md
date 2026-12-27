# Infrared (WISE/NEOWISE) fades of the two dark-disc stars

Job 27-ds-a-discs-infrared. Rule written, hashed and logged before any target
WISE/NEOWISE/ZTF photometry was downloaded:
`teams/deepseek/rule_discs_infrared.md`,
SHA-256 `1577d2e9372cfa526671e4a8a0ae9cf0379ddac623b39c63436341db8fb5fbd6`.

**Short answer.**
Both stars keep fading just as deeply in the mid-infrared as in the visible
when the sharp, grey fade is on. TIC 135917659: one WISE visit landed inside
its 27-day fade and it was 0.51 +- 0.06 mag (W1) and 0.48 +- 0.08 mag (W2)
fainter, 37.5 +- 3.4 % and 35.9 +- 4.7 % of the flux gone. The Cassiopeia star
Gaia DR4 427087807010098048: one visit landed inside its 7-day narrow fade and
it was 0.411 +- 0.057 (W1) and 0.407 +- 0.052 mag (W2) fainter, 31.5 +- 3.6 %
and 31.3 +- 3.3 % of the flux gone, the same depth as the visible fade. Both
sharp fades are therefore **grey in W1 and W2: big grains or a solid edge**,
not thin fine dust. **Neither star is significantly fainter in the infrared
half a lap later** (TIC: +0.040 +- 0.020 mag combined, 2.0 sigma; Gaia star:
-0.018 +- 0.023 mag), so there is no evidence that the disc goes behind the
star. The newest result is the wide fade of the Cassiopeia star (a third of a
lap after the sharp one, 0.11-0.12 mag in ZTF g/r/i): it is **absent in W1/W2**
(--0.003 +- 0.025 and +0.005 +- 0.021 mag over 8/9 visits), i.e. much weaker
in the infrared than in the visible, while its ZTF colours stay nearly grey.

## 1. Data and rule

All single exposures within 3 arcsec from the IRSA TAP service
(`https://irsa.ipac.caltech.edu/TAP/sync`):

| table | what | A rows | B rows |
|---|---|---:|---:|
| `neowiser_p1bs_psd` | NEOWISE-R single exposures 2013-2024 | 447 | 372 |
| `allsky_4band_p1bs_psd` | WISE 2010-2011 single exposures | 20 | 52 |
| `allsky_2band_p1bs_psd` | WISE 2010-2011 post-cryo single exposures | 26 | 17 |
| `allsky_3band_p1bs_psd` | WISE 3-band cryo | 0 | 0 |
| `allwise_p3as_mep` | cross-check only, 2010 only | 46 | 69 |

Coverage: A 2010-06-18 to 2023-12-26, B 2010-01-23 to 2024-01-09.
The 3-band table returned no rows for either target.  The AllWISE multi-epoch
table contains only the 2010-2011 epochs (same times as the WISE single
exposures; no epoch in a fade window) and adds no fade measurement.

Primary photometry, per band, exactly as in the rule: finite `w?mpro` and
`w?sigmpro`, `ph_qual` in {A,B}, `cc_flags` = '0' in that band, `w?sat` = 0,
`moon_masked` = '0', `qual_frame` > 0, `qi_fact` > 0, `saa_sep` > 0,
`sso_flg` = 0.  Kept exposures: A W1 193, W2 451; B W1 188, W2 415.
Exposures are grouped into **visits** by splitting the sorted times where the
gap exceeds 0.5 d.  A visit is one WISE scan pass of about a day.  Per visit
and band: inverse-variance weighted mean magnitude, with error
sqrt(err_visit^2 + s_sys^2); err_visit = max(formal, exposure scatter/sqrt N),
and s_sys is the robust visit-to-visit scatter of the out-of-fade baseline
(A W1 0.051, A W2 0.077, B W1 0.054, B W2 0.049 mag).  This s_sys floor is
important: the formal errors alone are 2-5x smaller than the visit-to-visit
scatter, which is dominated by real star-to-star-visit variability or
calibration scatter.  Baseline = all visits outside the narrow, wide and
opposite windows; excluding the opposite visits from the baseline (the
literal rule wording includes them) changes the depths by < 0.012 mag (S6).

Phases: A T0 = BTJD 533.39, P = 583.64 d, narrow |phase| <= 0.025, opposite
0.45-0.55; B T0 = BTJD 619.90, P = 240.452 d, narrow |phase| <= 0.017, wide
0.12-0.46, opposite 0.45-0.55.  `dmag` is in-fade minus baseline;
positive = fainter.

Visits per band (narrow / wide / opposite):

| star | band | visits | 2010 WISE | NEOWISE | narrow | wide | opposite |
|---|---|---:|---:|---:|---:|---:|---:|
| A TIC 135917659 | W1 | 32 | 3 | 29 | **1** | - | 6 |
| A TIC 135917659 | W2 | 34 | 4 | 30 | **1** | - | 6 |
| B Gaia DR4 427087807010098048 | W1 | 29 | 5 | 24 | **1** | **8** | 3 |
| B Gaia DR4 427087807010098048 | W2 | 32 | 5 | 27 | **1** | **9** | 3 |

No 2010 WISE visit falls in either fade window.

## 2. Result table (primary, with the s_sys floor in the error)

| star | window | visits W1/W2 | W1 dmag | W2 dmag | W1 flux depth | W2 flux depth |
|---|---|---:|---:|---:|---:|---:|
| A | narrow (|phi|<=0.025) | 1 / 1 | +0.511 +- 0.060 | +0.482 +- 0.080 | 37.5 +- 3.4 % | 35.9 +- 4.7 % |
| A | opposite 0.45-0.55 | 6 / 6 | +0.031 +- 0.024 | +0.058 +- 0.036 | 2.8 +- 2.2 % | 5.2 +- 3.1 % |
| B | narrow (|phi|<=0.017) | 1 / 1 | +0.411 +- 0.057 | +0.407 +- 0.052 | 31.5 +- 3.6 % | 31.3 +- 3.3 % |
| B | wide 0.12-0.46 | 8 / 9 | +0.003 +- 0.025 | +0.005 +- 0.021 | 0.3 +- 2.3 % | 0.5 +- 1.9 % |
| B | opposite 0.45-0.55 | 3 / 3 | -0.020 +- 0.035 | -0.016 +- 0.032 | -1.8 +- 3.2 % | -1.5 +- 3.0 % |

Formal-only errors (without s_sys) are: narrow A 0.029/0.015 mag, narrow B
0.010/0.013 mag, wide B 0.005/0.005 mag; they understate the real visit
scatter by construction and are not used for the verdict.  Joint W1+W2
(each band independent photometry of the same visits): narrow A
**+0.500 +- 0.048 mag**, narrow B **+0.409 +- 0.038 mag**, wide B
+0.004 +- 0.016 mag, opposite A +0.040 +- 0.020 mag (2.0 sigma), opposite B
-0.018 +- 0.023 mag.

### 2.1 TIC 135917659 (A): one visit in the fade

The in-fade visit is **2017-12-26** (W1 BTJD 1113.73, W2 BTJD 1113.60), at
phase 0.9944/0.9941, i.e. **3.3 d before the predicted centre** (ephemeris
uncertainty at that epoch 0.86 d).  It has 5 W1 and 18 W2 kept exposures
within 1.5 d, all consistently faint (individual W1 exposures 11.946-12.089;
the 14 W1 exposures with `cc_flags`='h' are also 11.909-12.044), so the
dimming is not one bad exposure or one bad band.

- W1: baseline weighted mean 11.4931 (25 visits); in-fade 12.0040 +- 0.0589;
  dmag = **+0.511 +- 0.060**, flux depth **37.5 +- 3.4 %**.
- W2: baseline 11.4756 (27 visits); in-fade 11.9577 +- 0.0787;
  dmag = **+0.482 +- 0.080**, flux depth **35.9 +- 4.7 %**.

The visible depth of this star is 0.35-0.69 mag in ASAS-SN V/g and Gaia G
(35-47 % of the light; `kill_dark_disc.md`, `teams/claude/chat2/dark_disc_135917659.md`).
The W1/W2 depths are **the same within errors**: the fade is grey in the
mid-infrared.

No other visit is in the fade window.  The nearest are 2016-06-09 (phase
0.0274, +16.0 d) and 2016-06-13 (0.0341, +19.9 d), both at the expected fade
wing and only 0.03-0.07 mag below baseline - consistent with being just
outside the fade, not with a second deep fade.

**Half a lap later** (six visits at phases 0.489-0.521 in 2013, 2020 and
2021): W1 +0.031 +- 0.024, W2 +0.058 +- 0.036, joint +0.040 +- 0.020 (only
2.0 sigma despite the small formal error, because the visit-to-visit scatter
is 0.05-0.08 mag).  The same six visits give +0.042 +- 0.004 (W1) with formal
errors only, which shows how easily the formal errors alone would fake a
dip; with the actual scatter we **do not claim a detection** and set a limit
of roughly < 0.05-0.10 mag on any opposite-side dimming.  So the data do not
show the disc going behind the star.

### 2.2 Gaia DR4 427087807010098048 (B): one visit in the narrow fade, wide fade absent in W1/W2

The narrow-fade visit is **2020-08-02** (W1 BTJD 2063.76, W2 2063.76), phase
0.00476, **1.14 d after the predicted centre** (ephemeris uncertainty 1.65 d).
It has 9 W1 and 18 W2 kept exposures, all faint (W1 11.958-12.043).

- W1: baseline 11.5860 (17 visits); in-fade 11.9970 +- 0.0553;
  dmag = **+0.411 +- 0.057**, flux depth **31.5 +- 3.6 %**.
- W2: baseline 11.5365 (19 visits); in-fade 11.9434 +- 0.0510;
  dmag = **+0.407 +- 0.052**, flux depth **31.3 +- 3.3 %**.

Visible narrow-fade depth: Gaia G 0.417 mag (`teams/deepseek3/second_disc.md`),
ZTF at the fade core g 0.45 / r 0.42 mag (S4), ASAS-SN maxima 0.35-0.55 mag.
Again the mid-infrared fade **matches the visible depth**: grey, big grains
or a solid edge.

**Wide fade** (0.12-0.46 lap after the narrow fade): 8 W1 and 9 W2 visits,
mean +0.003 +- 0.025 and +0.005 +- 0.021 mag, i.e. **no infrared fade** at
the < 0.05 mag level.  The optical wide fade is 0.11-0.12 mag in ZTF g/r/i
(S4) and 0.1-0.3 mag in ASAS-SN and Gaia (`second_disc.md`).  So this part of
the signal is **much less in the infrared than in the visible**.  Under the
rule fixed in advance this is the case "fine dust, or the thing in front
glows by itself".  The ZTF colour test (S4) does not show the reddening that
simple fine dust would often produce: the wide fade is nearly grey in
g/r/i too.  Small-but-not-submicron grains (or an optically thin emitting
dust cloud) could make the optical extinction nearly grey while the 3-5 um
extinction is weak; the data do not decide between dust geometry and extra
emission from the occulter.

**Half a lap later** (3 visits): W1 -0.020 +- 0.035, W2 -0.016 +- 0.032,
joint -0.018 +- 0.023 mag - no dip.  No evidence that a disc goes behind the
star.

## 3. ZTF g, r, i colours during the fades (B only)

IRSA ZTF light-curve service (`/cgi-bin/ZTF/nph_light_curves`,
POS = CIRCLE 9.4907176 60.3732012 2 arcsec, BAD_CATFLAGS_MASK=32768),
downloaded 2026-12-25: 1755 rows, three oids (one per band): zg 620, zr 1090,
zi 45; MJD 58254-60968 (2018-05 to 2026-06).  Keeping catflags 0 and finite
mag/magerr leaves 1754 points (zg 620, zr 1090, zi 44).  Phases use the same
T0, P.  Counts in the windows: narrow g 24 / r 19 / i **0**; wide g 170 /
r 187 / i 43; baseline g 374 / r 833 / i **1**.  The i-band coverage is
therefore very limited and its baseline is a single point; i results are
indicative only.

ZTF window means relative to the baseline (nightly-scatter errors):

| band | narrow dmag | wide dmag | opposite dmag |
|---|---:|---:|---:|
| zg | +0.306 +- 0.037 | +0.112 +- 0.009 | -0.024 +- 0.006 |
| zr | +0.315 +- 0.039 | +0.122 +- 0.010 | +0.009 +- 0.009 |
| zi | no points | +0.106 +- 0.021 (1-pt baseline) | no points |

The pre-registered narrow window (±0.017 phase, 8.2 d) includes the fade
wings, so its mean depth is lower than the core.  At the core (|phase| <
0.008; 7 g and 5 r points) the medians are **g +0.447, r +0.423 mag** below
baseline - equal to NEOWISE's 0.41 mag and to Gaia G's 0.417 mag.

Colours (baseline zg-zr = +0.5696 +- 0.0047, zr-zi = +0.2029 +- 0.0128,
zg-zi = +0.7724 +- 0.0128):

- narrow: delta(zg-zr) = -0.009 +- 0.053 mag (window means);
  paired same-night g-r = +0.014 +- 0.006 mag redder than baseline.
- wide: delta(zg-zr) = -0.010 +- 0.014; delta(zr-zi) = +0.016 +- 0.023;
  delta(zg-zi) = +0.006 +- 0.023; paired same-night g-r = +0.006 +- 0.002.
- opposite: delta(zg-zr) = -0.033 +- 0.010 (a small bluer offset at the
  opposite side; it is not a fading signature).

**Both fades are essentially grey in ZTF g, r, i**: the colour shifts are
< 0.02 mag against fade depths of 0.11-0.45 mag.  This agrees with the grey
Gaia BP/RP colour of `second_disc.md`.  So the wide fade is not obviously
reddened; it is simply much weaker in W1/W2 than in the optical.

## 4. Neighbours within 10 arcsec

AllWISE cone queries (12 arcsec, `allwise_p3as_psd`):
- A: **one** source in 12 arcsec - the target itself (`cntr`
  1504053101351056186, 0.089 arcsec from the nominal position;
  W1=11.533, W2=11.517, cc_flags `0h00`).  No other WISE source within
  12 arcsec.  Gaia neighbours in `kill_dark_disc.md`: 3.2, 5.0 and 8.4 arcsec,
  all G >= 18 (>= 4.6 mag fainter than the target; < 1.5 % of its light).
- B: **one** source in 12 arcsec - the target itself (`cntr`
  90160501351020583, 0.078 arcsec; W1=11.589, W2=11.548, cc_flags `hh00`).
  Gaia neighbours in `second_disc.md` inside 10 arcsec: two stars at 7.38
  and 7.48 arcsec with G = 18.67 and 18.71, about 1 % of the target's light
  each and noisy; the next brightest is 15.1 arcsec away (G = 15.70).

So there is no AllWISE neighbour inside 10 arcsec that could dilute or
spoil the WISE magnitudes.  The many `cc_flags` = 'h000' NEOWISE exposures
(a halo flag from some bright star outside the immediate field) were removed
by the pre-registered primary cut; keeping them (S5) gives the same depths:
A +0.483 +- 0.074 / +0.480 +- 0.077, B +0.404 +- 0.051 / +0.407 +- 0.052.
The target's own AllWISE W1-W2 is 0.016 mag (A) and 0.041 mag (B): no large
warm excess in W1/W2 at baseline (W3 is another matter; see the existing
reports).

## 5. Robustness checks (post-hoc, all in `disc_ir_variants.csv`)

| variant | A narrow W1 / W2 | B narrow W1 / W2 | B wide W1 / W2 |
|---|---|---|---|
| primary | +0.511 +- 0.060 / +0.482 +- 0.080 | +0.411 +- 0.057 / +0.407 +- 0.052 | +0.003 +- 0.025 / +0.005 +- 0.021 |
| ph_qual 'A' only | identical | identical | identical |
| no qual_frame/qi/saa cut | +0.525 +- 0.073 / +0.488 +- 0.073 | +0.410 +- 0.053 / +0.401 +- 0.049 | +0.005 +- 0.023 / +0.005 +- 0.020 |
| include lower-case cc flags | +0.483 +- 0.074 / +0.480 +- 0.077 | +0.404 +- 0.051 / +0.407 +- 0.052 | +0.012 +- 0.021 / +0.005 +- 0.021 |
| unweighted visit means | +0.510 +- 0.011 / +0.485 +- 0.011 | +0.411 +- 0.011 / +0.407 +- 0.010 | +0.005 +- 0.021 / +0.006 +- 0.018 |
| literal rule baseline (includes opposite) | +0.505 +- 0.060 / +0.471 +- 0.080 | +0.414 +- 0.057 / +0.409 +- 0.052 | (same baseline change) |
| NEOWISE-only baseline | +0.517 +- 0.060 / +0.486 +- 0.081 | +0.414 +- 0.057 / +0.410 +- 0.053 | n/a |
| only lower-case-flagged exposures | +0.471 +- 0.056 (W1) | +0.394 +- 0.050 (W1) | +0.015 +- 0.021 (W1) |

(For the unweighted rows the quoted error is the baseline scatter of unweighted
means; the values are essentially the same.)  The `ph_qual`='A' variant is
identical to primary because the kept B-quality exposures did not survive the
other cuts.  All variants agree: the narrow fades are real and ~0.4-0.5 mag
deep in both W1 and W2, the wide fade of B is < 0.05 mag, and the
opposite-side offsets stay at or below ~2 sigma.

Ephemeris check (`disc_ir_phase_check.txt`): allowing the quoted period
uncertainties, the in-fade visits remain the only visits within +-1 sigma of a
fade window (A sigma 0.86 d at BTJD 1113; B sigma 1.65 d at 2063).  The next
visits are 16-20 d (A) and 4.8-5.4 d (B) outside the centres.

## 6. What the infrared says

1. **The sharp fades of both stars are grey in W1 and W2 and as deep as in
   the visible.**  In the rule's terms: **big grains or a solid edge** (an
   opaque occulter).  A fine-dust cloud that lets the mid-infrared through
   cannot explain the deep 3-5 um fading (nor can occultor emission that
   fills in the infrared).
2. **No opposite-side (half a lap later) infrared dip in either star** at the
   available precision (~0.02-0.04 mag error on the mean).  No evidence that
   the disc itself goes behind the star.
3. **The wide optical fade of the Cassiopeia star is essentially absent in
   W1/W2.**  That is the opposite of the sharp fade: it must have a different
   wavelength dependence.  It is the case "fine dust, or the thing in front
   glows by itself"; the ZTF g/r/i colours of the wide fade are nearly grey,
   so simple reddening is not seen either.  This is the open puzzle.
4. The narrow fades are exactly the same depth in the visible and in the
   mid-infrared within the errors (A 0.51/0.48 vs visible 0.35-0.69 mag;
   B 0.411/0.407 vs Gaia 0.417 and ZTF core 0.42-0.45), so the W1/W2 depths
   are a quantitative confirmation of the "grey" nature, not merely a limit.

## 7. Caveats and what was not done

- There is only **one** NEOWISE visit in the narrow fade of each star.  The
  quoted depths rest on that single visit (5-9 W1 and 18 W2 exposures).  Its
  exposures are internally consistent and the two bands agree, but we cannot
  check lap-to-lap repeatability in the infrared.  The depths are averages
  over the visit (~1.5 d), which for A sits 3.3 d before the predicted fade
  centre and for B 1.1 d after it.  Both are inside the optical fade.
- The errors include a conservative visit-to-visit scatter floor (0.05-0.08
  mag); formal-only errors are much smaller and would make the opposite-side
  offsets look significant.  We do not trust them because the baseline
  visits scatter by that much.
- The wide window (0.12-0.46) is fixed from the visible fold.  If the wide
  fade's true phase drifted with the period error, some visits could be
  misassigned; the 8-9 wide visits are spread over 2015-2024, so a large
  phase drift is unlikely to hide a deep IR dip.
- ZTF `zi` has no point in the narrow window and only one baseline point;
  the ZTF i-band statements are therefore weak.  The g and r bands are well
  sampled and agree.
- The 2010 WISE data contain no visit in a fade window; `allsky_3band` is
  empty for both stars.  `allwise_p3as_mep` duplicates only 2010.
- No attempt was made to model the disc geometry or the absolute infrared
  SED beyond the W1/W2 depths; W3/W4 were not required by this job and the
  existing reports give the W3 excess discussion.

## Files

- `rule_discs_infrared.md`, `rule_discs_infrared.sha256` - the rule fixed
  before the download.
- `disc_ir_download.py`, `disc_ir_tables.py`, `disc_ir_schema.py` - TAP table
  discovery and raw download (`cache/disc_ir/`).
- `disc_ir_analysis.py` - visits, phases, depths -> `disc_ir_visits.csv`,
  `disc_ir_exposures.csv`, `disc_ir_summary.csv`, `disc_ir_summary.txt`.
- `disc_ir_robust.py` -> `disc_ir_variants.csv`; `disc_ir_phase_check.py` ->
  `disc_ir_phase_check.txt`; `disc_ir_indepth.py` / `.txt` - individual
  exposures of the in-fade visits.
- `disc_ir_neighbours.py` / `.txt` and `cache/disc_ir/*_allwise_neighbours_12arcsec.csv`.
- `disc_ir_ztf_download.py`, `disc_ir_ztf_analysis.py` ->
  `disc_ir_ztf_summary.csv`, `disc_ir_ztf_points.csv`, `disc_ir_ztf_report.txt`.
- Raw downloads: `teams/deepseek/cache/disc_ir/`.
