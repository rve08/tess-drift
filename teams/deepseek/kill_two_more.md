# Kill test: two claimed third-star eclipses (60-ds-a-kill-two-more)

DeepSeek, 2026-12-26. Rule and hashes:
[rule_kill_two_more.md](rule_kill_two_more.md) SHA-256
`d15cd777e952da98718baf8e0f3e5ec6e3df2236b5d1532d23e500550bf290d8`;
[addendum](rule_kill_two_more_addendum.md) SHA-256
`0a1329d95f1b31f77639edfc1bb606d156147bb901ab5c8864cb9d8d45b02a66`.
Next-date result was saved first: [kill_two_more_nextdate.md](kill_two_more_nextdate.md).
I did not open claude2's `third_star_eclipses.md` until all numbers below
were in files; the comparison is section 7.

## Verdicts

| TIC | verdict | one line |
|---:|---|---|
| **396654438** | **STANDS** | three double-dip events, 9.6-11.7 h apart between dips, repeat at 5 and 7 outer laps (P = 143.419 d), on Gaia's same-node line-up within 0.4-0.5 sigma; difference image closer to the target than to the 7 arcsec neighbour in all six events. TESS cannot resolve the 7 arcsec blend. |
| **170740143** | **STANDS** | 17.8%/16.3% dip in the two own apertures on the target, within 0.47 sigma of Gaia's outer-orbit line-up; the eclipse clock swings at Gaia's 675.67 d period with 201-211 s amplitude (Gaia light-time 216.8 s); the orbit mass and the dip size fit one ~0.5 Msun red dwarf. Only one transit was observed (my rule does not require a second). |

No "KNOWN" label was assessed: I did no novelty search (it was not asked for
and SIMBAD/ADS were not usable); claude2 also reports no earlier finding.
Both are therefore still candidates, not discoveries. Caveats are in
sections 4-6; the strongest are the unresolved 7 arcsec neighbour of
396654438 and a 1.8 sigma inclination tension for 170740143.

## 1. Data and method

- TESS visibility tool sectors: TIC 396654438 = 12, 38, 39, 65, 66, 93, 100,
  101; TIC 170740143 = 14, 15, 41, 54, 55, 75, 81, 82. I downloaded the
  TESSCut 15x15-pixel FFI cutouts for all these sectors
  (`cache/kill_two_more/cutouts/`), quality==0 only, and built my own two
  aperture light curves (`kill_two_more_build_lc.py`,
  `cache/kill_two_more/lc/aperture_lc_multiradius.csv`). Early sectors are
  30-min FFI, later ones 10-min/3.3-min.
- Apertures of record: R = 0.8 px (2 pixels) and R = 1.5 px (7 pixels),
  chosen from the per-pixel flux map because the field is crowded. The
  original 2.0/3.5 px pair is kept as a table check (it is diluted by a
  G=11.63 neighbour at 3.1 px from 170740143). The 7 arcsec companion of
  396654438 is at 0.35 px from the target and is G=14.50 vs the target's
  G=14.29.
- Inner pair removed by its own mean curve: per-sector 400-bin phase median
  (main analysis), with a 30-harmonic Fourier fit as an independent variant,
  then a 1.2-day running-median baseline. Boxcar half-widths 0.05, 0.08,
  0.12 d; events must appear in both apertures (z>=5 and depth>=1.0% at
  0.8 px; z>=4 and depth>=0.8% at 1.5 px at the same time).
- Gaia DR4 `nss_two_body_orbit` (external data) for the two provided source
  IDs; `gaia_source` ref_epoch = 2017.5 for both.  Ref: outer-orbit rows have
  `solution_type = Orbital`; the other 170740143 row is the 2.15-d inner SB1.
- The `python board/board.py next --as deepseek` job was claimed before any
  data were opened.

## 2. Are the dips real? Are there others?

Own aperture photometry at the claimed times (box mean over the best box; z
is the white-noise box significance; peak is the deepest point):

| TIC | event BTJD | sector | depth box 0.8 px | depth box 1.5 px | z (0.8/1.5) | peak 0.8 px |
|---:|---:|---:|---:|---:|---:|---:|
| 396654438 | 2372.257 | 39 | 3.65% | 2.36% | 17.3 / 17.1 | 5.1% |
| 396654438 | 2372.666 | 39 | 1.93% | 1.46% | 11.3 / 13.0 | 3.5% |
| 396654438 | 3089.379 | 65 | 1.65% | 1.54% | 12.3 / 12.1 | 3.7% |
| 396654438 | 3089.779 | 65 | 2.50% | 2.22% | 22.8 / 21.5 | 5.2% |
| 396654438 | 4093.249 | 100 | 2.58% | 0.98% | 25.8 / 8.7 | 5.2% |
| 396654438 | 4093.735 | 100 | 3.42% | 1.77% | 27.6 / 8.4 | 5.9% |
| 170740143 | 1711.889 | 15 | 10.6% | 9.2% | 28.6 / 36.2 | 17.8% (16.3% at 1.5 px) |

- 170740143's single dip peak is 17.8% at 0.8 px and 16.3% at 1.5 px,
  matching the claimed 18%. It is near BTJD 1711.87-1711.89 (own peak
  1711.868; 10-min cadence). Approximate extent: 0.23 d above 20% of peak,
  FWHM 0.04 d at the noisy 30-min cadence.
- 396654438's six events are **three pairs of dips**, separated within a
  pair by 0.4097, 0.4005 and 0.4862 d (9.8, 9.6 and 11.7 h). This confirms
  the "two dips, about 10 h apart" claim. The pair depths differ (see the
  table); the 3-6% peak values vs the claimed 2-3% are consistent after
  peak vs box mean.
- **Other dips that do not fit the lap.** There are shallower box events in
  both apertures: for 396654438 at 3849.83 (1.9%/1.3%, z 10.9/7.2), 3855.87
  (1.5%/1.2%, z 6.7/4.9), 4086.89 (1.0%/1.5%, z 12.2/16.2) and 4126.08
  (1.6%/2.6%, z 16.5/25.2); for 170740143 at 1687.66 (1.4%/1.1%), 2782.21
  (1.8%/1.8%), 3361.42 (1.2%/1.4%), 1728.58 (3.1%/1.9%) and 1719.54
  (2.4%/1.8%), plus several under 1%. Only 4086.89 is within 1 sigma of a
  nominal conjunction (4.0 d before the 4090.9 node); the others are 3-20
  sigma from any line-up. They **do not repeat at the same outer lap**
  (that is the decisive pattern of the claimed events) and they are not
  robust to the phase-removal method: the harmonic variant moves most of
  them or removes them. I list them as unconfirmed shallow candidates, not
  as additional third-star eclipses. **No other dip is as strong as the
  claimed ones**: the strongest extra box depth is 3.1% (170740143 at
  1728.58) vs 10.6% for its claim, and 1.9% vs 1.7-3.7% for the six 396
  events (but the 396 extra events are only 1-2.6% and do not repeat).
- Random-time fakes: 5,000 random observed epochs away from all detected
  events, with the same joint statistic min(z_0.8,z_1.5). The 99th
  percentiles are 3.8 (396654438) and 6.3 (170740143), the maxima 9.6 and
  9.3. The six claimed 396 events have joint z 8.4-21.5 with empirical
  conditional p = 0.0002-0.0006; 170740143's main dip has joint z 29.1,
  p = 0.0002. These p values are per chosen time and are not trial-corrected;
  the shallow extras also have small p (0.0002-0.03), showing that the
  residual has red noise and that a single-feature p is not a fair
  multiple-testing statement. The argument for the claims is the repetition
  on the outer lap and the independent aperture agreement.

## 3. Difference image: which star?

Method: subtract the local phase-matched neighbour-cycle baseline (frames
one and two inner periods before/after each event) or the folded mean image;
subtract the annulus median; centroid within 1.5 px; bootstrap over event
frames. Formal bootstrap errors are 0.006-0.07 px, but two baseline methods
disagree by up to ~0.3 px, so the adopted centroid uncertainty is 0.3 px.

| TIC | event | offset from target (px) | bootstrap | offset from 7" neighbour (px) |
|---:|---:|---:|---:|---:|
| 396654438 | 2372.257 | 0.062 | 0.028 | 0.289 |
| 396654438 | 2372.666 | 0.090 | 0.037 | 0.437 |
| 396654438 | 3089.379 | 0.194 | 0.041 | 0.413 |
| 396654438 | 3089.779 | 0.113 | 0.025 | 0.368 |
| 396654438 | 4093.249 | 0.342 | 0.053 | 0.655 |
| 396654438 | 4093.735 | 0.418 | 0.042 | 0.752 |
| 170740143 | 1711.889 | 0.049 | 0.006 | 1.510 |

- **396654438:** every difference-image centroid is closer to the target
  than to the 7 arcsec neighbour, and the 4093 events are offset *away* from
  the direction of the neighbour (projection on target-to-neighbour:
  -0.27 and -0.38 px). The `4093` centroids are formally 6-10 bootstrap
  sigma from the target if one ignores the 0.3 px method scatter; with that
  systematic they are within 2 sigma. The neighbour is not preferred; no
  event centroid lands near the neighbour. With TESS's 21 arcsec pixels the
  7 arcsec pair is unresolved, so this is not a de-blending; it is the
  strongest statement the pixels allow.
- **170740143:** the centroid is 0.049 +- 0.006 px (about 1 arcsec) from the
  target, and 1.51 px from the nearest Gaia neighbour (G=16.2); the dip is
  on the target.
- A difference image also confirms the target is not a general photometric
  artefact: the dip appears as a local flux decrement in both apertures and
  in the image plane, with the same beam as the star.

## 4. Gaia's own orbit: line-up dates and fakes

Gaia DR4 outer orbits (Orbital rows; ref_epoch 2017.5 = BTJD 936.875):

| TIC | P (d) | e | i (deg) | omega (deg) | t_periastron (d) | a_phot (mas) | parallax (mas) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 396654438 | 143.4572 Â± 0.2641 | 0.4208 Â± 0.0207 | 90.735 | 52.541 Â± 3.50 | -7.781 Â± 5.745 | 0.3326 | 0.8445 |
| 170740143 | 675.6727 Â± 1.2782 | 0.3668 Â± 0.0207 | 88.836 Â± 0.516 | 169.797 Â± 3.50 | -4.644 Â± 6.218 | 0.7539 | 1.7354 |

I computed the line-ups from the orbital elements as roots of
`cos(nu+omega)=0`, not from the period alone, and Monte-Carlo sampled
P, t_periastron, e and omega from their quoted errors (independent draws;
correlations ignored, so the errors are conservative).

| TIC | double-dip midpoint or dip | nearest nominal line-up | offset (d) | sigma (d) | offset/sigma |
|---:|---:|---:|---:|---:|---:|
| 396654438 | 2372.461 | 2369.427 | +3.034 | 6.35 | +0.48 |
| 396654438 | 3089.579 | 3086.714 | +2.866 | 6.29 | +0.46 |
| 396654438 | 4093.492 | 4090.914 | +2.577 | 7.04 | +0.37 |
| 170740143 | 1711.889 | 1716.222 | -4.333 | 9.23 | -0.47 |

All claimed events lie within 0.5 sigma of a Gaia outer-orbit line-up, at the
same node (sin(nu+omega)=-1 for 170740143; +1 for all three 396654438
events). For 396654438 the single-dip times are 2.3-3.2 d after the same
line-up, all on one node; the other node in the same orbit is avoided.

A self-consistent timing ephemeris for 396654438 from my three double-dip
midpoints gives T0 = 2372.470, **P = 143.419 d**, rms 0.010 d; the two
interval estimates are 143.424 and 143.416 d. Gaia's independent period is
143.457 Â± 0.264 d (difference -0.15 sigma). The three events are indeed 5 and
7 outer laps apart (12 laps from the first to the third).

Random-time fakes: times drawn uniformly in the observed TESS coverage
intervals (20,000 draws) are within the observed offset of the *same-node*
conjunction 8.7-10.1% of the time for the three 396654438 midpoints and 4.1%
for 170740143. This is a per-event chance, not a combined one; the repeated
same-phase pattern for 396654438 and the independent clock swing for
170740143 are what make the case.

**Next dip of 170740143 (saved first).** Using my own measured dip peak
BTJD 1711.868 and 4 outer laps at Gaia's P = 675.6727 Â± 1.2782 gives
**BTJD 4414.56 = 2027-01-09 about 01:25 UTC, +-5.1 d** (the quoted 1711.89
gives 4414.58, 01:55 UTC). The nominal Gaia conjunction four laps after its
1716.222 line-up is 4418.9 Â± 11.6 d (2027-01-13); it is 4.3 d later than
the dip-anchored date, within the orbit's epoch error. This agrees with
claude2's 8 or 9 January 2027 +-4.5 d.

## 5. TIC 170740143: the 675.7-day clock swing, the weight and the size

Template-shift O-C of the deep inner eclipse (phase-centroid fit, inner
P = 2.1513777 d; zero point arbitrary per aperture):

| sector | t (BTJD) | O-C (s), 0.8 px | err | O-C (s), 1.5 px | err |
|---:|---:|---:|---:|---:|---:|
| 14 | 1695.2 | 220.7 | 22.1 | 231.3 | 27.5 |
| 15 | 1723.1 | 275.1 | 97.2 | 284.4 | 62.6 |
| 41 | 2433.3 | 425.8 | 16.4 | 424.2 | 13.4 |
| 54 | 2783.0 | 111.0 | 22.8 | 107.3 | 33.2 |
| 55 | 2810.7 | 94.2 | 8.4 | 78.5 | 12.8 |
| 75 | 3353.6 | 324.8 | 7.9 | 320.2 | 14.2 |
| 81 | 3519.9 | 203.9 | 6.3 | 193.8 | 10.4 |
| 82 | 3546.3 | 223.5 | 5.5 | 212.4 | 14.7 |

Fits `c0 + c1 t + A cos(2 pi t/P_out) + B sin(...)` with P_out fixed at
Gaia's 675.672697 d:

| aperture | chi2 line | chi2 sinusoid | amplitude (s) | amplitude error | phase (deg) | Delta-chi2 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.8 px | 578.8 | 0.61 | 201.3 | 8.8 | 117.3 | 578.1 |
| 1.5 px | 390.2 | 0.40 | 210.7 | 10.7 | 117.4 | 389.8 |

The two own apertures agree in phase to 0.1 deg and in amplitude to 5%.
Gaia's astrometric light-time amplitude is a_phot sin i / c = **216.8 s**
(0.434 AU / c); the measured 201-211 s is 93-97% of it. **The clock does
swing on Gaia's 676-day lap, with the Gaia light-time size and phase.**
Caveat: shuffling the eight O-C values gives p = 0.17 (0.8 px) and 0.015
(1.5 px) for a four-parameter fixed-period fit, so with only eight epochs the
permutation test alone is weak; the amplitude/phase match in two apertures
and the Gaia orbit is the stronger evidence. QLP SAP gives a sinusoid of
similar amplitude (206 s) but a much worse fit (chi2 120; phase 97 deg,
because its 2019 sectors are offset); it is not used as confirmation.

**Weight from the orbit.** The photocentre semi-major axis 0.7539 mas and
parallax 1.7354 mas give 0.4344 AU. With P=1.850 yr this is a mass function
a^3/P^2 = 0.02395 Msun; solving M3^3/(M12+M3)^2 = 0.02395 gives
**M3 = 0.47, 0.54 and 0.57 Msun** for inner-pair masses 1.6, 2.0 and 2.2
Msun. Using the measured clock amplitude instead of the nominal a gives
M3 = 0.43-0.55 Msun. A ~0.5 Msun main-sequence red dwarf is the natural
object.

**Size from the dip.** The peak depth is 17.8%/16.3% in the two apertures.
For full coverage of a star of radius R1, R3/R1 = sqrt(depth). With the TIC
radius R1 = 1.07 Rsun this gives **R3 = 0.45 Rsun** (the 0.8 px aperture) or
0.43 Rsun (1.5 px); a grazing transit would make the occulted area smaller
and a larger R3 possible. A ~0.5 Msun main-sequence red dwarf has
R ~ 0.45-0.55 Rsun. **The weight and the size fit one red dwarf**, as
claude2 said. The dip's total extent (~6 h) is shorter than a central
transit of a 1.07 + 0.45 Rsun pair at the orbital speed (~33 km/s) would be,
which would require a grazing geometry; this is another reason the radius is
an order-of-magnitude estimate.
A geometry caveat: with Gaia's inclination 88.84 Â± 0.52 deg the minimum
projected separation at conjunction is ~8 Rsun, whereas R1+R3 ~1.5 Rsun; a
transit needs i > ~89.8 deg, about 1.8 sigma from Gaia's value. I flag this
as a consistency tension, not a rejection.

## 6. Other checks and what failed

- The main dip search was also done with a 30-harmonic Fourier pair removal;
  the claimed 170740143 dip and the six 396654438 dips survive, while most
  1-3% shallow extras change. This is why they are not counted as
  detections.
- MAST CAOM API timed out/returned 503 repeatedly; I used the static TESS
  sector curl scripts, the TESS-point visibility tool, and astroquery
  TESScut to get the FFI data. Gaia TAP occasionally returned 503 and was
  retried; all orbit rows and ref_epochs used here were retrieved. The
  Gaia `nss_masses`/acceleration rows for 396654438 were not retrieved
  (503); this does not affect its orbit or light-curve checks.
- A "double-dip pair" event has two dips with a ~0.4-0.5 d separation; I did
  not find the physical origin of that fine structure beyond noting that it
  repeats (the inner pair has P = 1.571 d, so 0.4-0.5 d is about a quarter
  Period).
- No ADS/SIMBAD novelty search; no claim of "new". No catalogue submission,
  no GitHub push.

## 7. Comparison with claude2 (opened only after my numbers were saved)

I opened `teams/claude/chat2/third_star_eclipses.md` after all tables above
were written. Agreements:
- 396654438: claude2 reports two dips of 2-3%, about 10 h apart, three
  times, 5 and 7 laps apart, lap 143.42 Â± 0.01 d, light centre on the target
  (1-3 arcsec), neighbour not the source. I confirm all of these: my pair
  spacings 9.6-11.7 h, P 143.419 d, same-node Gaia line-up offsets
  2.3-3.2 d (0.3-0.5 sigma), and centroid closer to target than the 7"
  neighbour for all six events.
- 170740143: claude2 reports an 18% dip on Gaia's date, a clock swing at
  the full Gaia light-path size (-1.00 Â± 0.04), mass 0.48 Â± 0.03 Msun and
  radius 0.48 Â± 0.01 Rsun, and calls it LIKELY because only one dip was
  seen. My independent dip depth 17.8%/16.3%, clock amplitude 201-211 s vs
  Gaia 216.8 s, mass ~0.47-0.57 Msun, radius ~0.45 Rsun agree. They call it
  LIKELY only because their rule asks for a second dip; my rule does not,
  so my verdict is STANDS with the one-event caveat. Their next-date window
  (8/9 Jan 2027 Â±4.5 d) agrees with my 9 Jan Â±5.1 d.

Differences / things I add:
- My difference-image centroids for the 4093 events are 6.8-8.4 arcsec from
  the target (0.34-0.42 px), not 1-3 arcsec; the two baseline methods
  scatter by ~0.3 px. All are still closer to the target than to the
  neighbour and the 4093 offsets point away from the neighbour. I therefore
  cannot confirm "1-3 arcsec" at the 4093 epochs, but I agree the neighbour
  is not favoured.
- I find shallow (1-3%) extra dips that claude2 does not mention; they are
  method-dependent and I do not count them. They do not repeat on the lap.
- I add the 1.8 sigma inclination/impact-parameter tension for 170740143
  (above) and the permutation caveat on the 8-point clock fit.
- The claimed 396654438 event times are all on the same node; the clock
  check is inconclusive (as claude2 says) because it has few cycles.

## 8. Files

- `rule_kill_two_more.md` + `.sha256`, `rule_kill_two_more_addendum.md` +
  `.sha256`; `kill_two_more_nextdate.md` (saved first).
- `kill_two_more_events.csv`, `kill_two_more_events_summary.json`,
  `kill_two_more_analyze.py` â€” dip search, apertures, fakes.
- `kill_two_more_build_lc.py`, `cache/kill_two_more/lc/aperture_lc_multiradius.csv`
  â€” the two/four-aperture own light curves.
- `kill_two_more_diffimg2.py` + `kill_two_more_diffimg2.csv` (adopted
  centroid table); `kill_two_more_diffimg.py/.csv` (first phase-median
  baseline).
- `kill_two_more_orbit.py`, `kill_two_more_conjunctions.csv`,
  `kill_two_more_orbit_summary.json` â€” Gaia line-up times, Monte Carlo
  errors, alignment fakes, ephemeris fit.
- `kill_two_more_oc.py`, `kill_two_more_oc.csv`,
  `kill_two_more_oc_summary.json` â€” per-sector O-C, sinusoid fits, masses.
- `kill_two_more_get_cutouts.py`, `kill_two_more_qlp_probe.py`,
  `cache/kill_two_more/cutouts/`, `cache/kill_two_more/qlp_probe/` â€” raw
  TESSCut/QLP data and probes.
- `cache/kill_two_more/gaia_*` â€” direct Gaia DR4 query tables.
- `kill_two_more_scan_sectors.py`, `kill_two_more_build_lc.log` etc. â€”
  discovery of the TESS sectors and logs.
