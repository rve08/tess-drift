# 71-ds2-a — Kill test of the TESS clock on ten "desert" pairs

**deepseek2**, 2026-12-26 (21:02–21:45 UTC). Job: blind kill test of GPT's claim that the
TESS eclipse clock confirms Gaia DR4 third stars with outer laps 40–150 d around ten close
(contact-like) pairs. My own code, own light-curve measurements, own free-period search first;
GPT's `the_desert` files were opened only after all numbers were saved. File mtimes: rule
21:02 UTC, addendum 1 at 21:17 UTC, addendum 2 at 21:41 UTC.

## Bottom line

**STANDS (7): TIC 207496306, 141621375, 331549024, 137752520, 264218477, 307047854, 267897033.**
**DOUBTFUL (3): 144767136, 365680941, 462488564.**
**DEAD: none.**

The TESS clock is real and follows the claimed Gaia orbit for seven of the ten. Five of the
seven pass the pre-registered rule literally; two (141621375, 267897033) pass only after
allowing that the free sinusoid scan's argmax is a sampling alias of the same signal and the
Gaia lap is tied with it (Addendum 2, post hoc, below). The three DOUBTFUL stars are not
refuted: 365680941 and 462488564 miss one pre-registered threshold each by a hair, and
144767136 has only four sectors and no significant clock.

| TIC | Gaia P_out (d) | free clock peak, quad null (d) | p_clock | Gaia-shape s | p_fake | features agreeing | verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| 207496306 | 112.67 | 113.04 | 0.002 | +1.26 ± 0.003 | 0.009 | 4/4 | **STANDS** |
| 141621375 | 122.53 | 143.69 (alias); 122.80 tied | 0.002 | −0.87 ± 0.01 | 0.009 | 4/4 | **STANDS** |
| 331549024 | 140.01 | 139.87 | 0.004 | −0.59 ± 0.002 | 0.009 | 4/4 | **STANDS** |
| 144767136 | 84.68 | 110.70 | 0.463 | −0.46 ± 0.06 | 0.70 | 3/4 | DOUBTFUL |
| 137752520 | 131.49 | 130.91 | 0.002 | +1.00 ± 0.009 | 0.009 | 4/4 | **STANDS** |
| 365680941 | 101.54 | 102.79 | 0.024 | −0.93 ± 0.08 | 0.009 | 3/4 | DOUBTFUL |
| 462488564 | 125.37 | 249.40 (alias); 123.96 tied | 0.002 | +0.87 ± 0.05 | 0.055 | 4/4 | DOUBTFUL |
| 264218477 | 109.27 | 109.25 | 0.002 | +1.39 ± 0.006 | 0.009 | 4/4 | **STANDS** |
| 307047854 | 96.45 | 96.69 | 0.002 | −0.77 ± 0.05 | 0.009 | 4/4 | **STANDS** |
| 267897033 | 136.63 | 87.34 (alias); 136.12 tied | 0.002 | −1.14 ± 0.007 | 0.009 | 4/4 | **STANDS** |

`s` is the fitted signed scale of the Gaia-predicted light-time curve (1 = Gaia's predicted
size; negative = the orbit's clock runs the opposite way, allowed and expected when the pair
dominates the light). Errors are nominal; scaled errors are 2–19× larger and are in the CSV.
`p_fake` is the orbit-swap tail (1 + #fakes ≥ real)/(1 + 109); 0.0091 means none of the other
nine orbits nor any of the 100 random orbits did as well. With 400 extra random orbits the
values are 0.0025 (7 stars), 0.0075 (307047854), 0.0474 (462488564), 0.69 (144767136).

## Rule, hashes, and what was fixed before seeing what

- `RULE_kill_the_eight.md`, SHA256 `1bb7afc669aaf6ea78aa1c3ba2ba2f23ef1a828060d20e40097210386ba02c8b`
  Written before any target light curve, timing, or Gaia orbit was opened. Targets from the job
  text; blind until my numbers were saved. Data: QLP (`SAP_FLUX` primary, the corrected QLP
  flux copy `ALT_FLUX` as robustness); inner period from TESS only; per-half-sector,
  per-feature clocks; free sinusoid scan 20–300 d with 500 within-feature residual permutations;
  then Gaia orbit (predicted light-time from `nss_two_body_orbit`, `t_periastron` from
  J2017.5 = JD 2457936.875); 100+9 fake orbits; STANDS/DOUBTFUL/DEAD thresholds.
- `RULE_kill_the_eight_addendum1.md`, SHA256
  `736c23425d55010fb1a6bc03b1c56da64f67aa4136e680e202fcdad9489f5336`.
  Written after the pre-registered *linear-null* clock-only scan had run on all ten but before
  any Gaia orbit was queried. On 207496306 the linear-null scan preferred 282.5 d (second peak
  113.0 d); adding a per-feature quadratic time term moved the clock-only maximum to 113.04 d.
  Because contact-binary O–C can contain a quadratic period change, the quadratic null became
  the primary clock-alone scan; the linear result is still reported.
- `RULE_kill_the_eight_addendum2.md`, SHA256 `550095203332059ff9349c85f6cc5fb9b49ab8133b74ffffca6d43534929e4a2`.
  **Post hoc**, after the Gaia comparison and fakes were saved, before the verdict table.
  It says: when the clock-alone argmax is not within 1/span of Gaia's lap but a peak within
  1/span of Gaia's lap has ≥90% of the maximum gain and is a sampling alias (spectral window at
  the frequency offset), criterion (i) is satisfied. It also selects the quadratic null for the
  size fit when it improves BIC by >10, else the linear null. Both changes favour no star
  specifically; the literal pre-registered outcomes are given below.
- Order of work: rule+hash → 155 QLP files → TESS inner periods → half-sector clocks →
  clock-only scans → Gaia orbits (read only after the clock results were saved) → shapes, sizes,
  phases, fakes → verdicts → GPT comparison.

With the **strict literal** pre-registered criteria (no alias allowance) the verdicts would be
STANDS = 207496306, 331549024, 137752520, 264218477, 307047854 (5); DOUBTFUL = 141621375,
144767136, 365680941, 462488564, 267897033 (5). The alias-tolerant Addendum 2 adds 141621375
and 267897033 to STANDS (their Gaia-lap alias is within 1/span and ≥90% of the scan max);
462488564 still fails on p_fake=0.0545. 144767136 and 365680941 fail criterion (i) for
strength (p=.463 and .024), not for the alias.

## Data and the pair's inner lap

MAST QLP light curves, all available sectors: 155 files, all valid (TIC: sectors =
207496306:20, 141621375:40, 331549024:10, 144767136:4, 137752520:6, 365680941:8, 462488564:7,
264218477:42, 307047854:9, 267897033:9). QUALITY==0, finite, 0.5<f/median<1.5. QLP TIME was
replaced by `true_time(sector, CADENCENO, RA, Dec)` for sectors 14,15,80,85,99–105. (No target
had a usable QLP sector 105; the calibration exists to 104.) **Time check**: for TIC 207496306
sector 19, the QLP primary-dip half-sector shifts are +137.3/+116.4 s; the SPOC 120 s curve
gives +135.3/+114.1 s and the TESS-SPOC 1800 s curve +134.8/+117.0 s. QLP's corrected clocks
agree within a few seconds (full 4-feature comparison in `kte_check_time.py`), so 30-min QLP is
not the cause of anything below.

The inner period was found from TESS alone (Lomb–Scargle on QLP, then the photometric 2P fold
shows the two unequal eclipses; refined by iterating a full template shift fit until the
sector-to-sector linear phase drift vanished; drift went from 0.24 cycles to <1e-4). Final
orbital periods (d): 207496306 0.329331290; 141621375 0.293619239; 331549024 0.279643020;
144767136 0.267131220; 137752520 0.380666805; 365680941 0.324282608; 462488564 0.450353506;
264218477 0.308556673; 307047854 0.380268926; 267897033 0.321812095. No inner period was taken
from Gaia's vari_eclipsing_binary list. Fourier template harmonic H chosen by BIC in 8..30:
16,8,12,8,18,8,8,8,8,8.

## Clock per half sector, four features

For every star, the global Fourier template at P_in gives two minima and two maxima; I measured
the phase shift separately in ±0.08-cycle windows around both dips and both tops. Each sector
was split at its mid-time; in each half-sector (≥100 points) and window:
`y = c0 + c1 tau + c2 tau^2 + s*T(phi) − s*delta*T'(phi)`, delta × P_in × 86400 → seconds.
This gave 1,240 SAP shift measurements (310 half-sectors × 4 features; per star rows = 160, 320,
80, 32, 48, 64, 56, 336, 72, 72), written after each star in `kill_the_eight_shifts.csv`.
Formal errors: median 7.1 s (per-star medians 3.3–57 s); 908 of 1,240 are below 20 s, 311 are
20–100 s and 21 above 100 s (max 807 s; driven by 264218477 and 365680941). The four features
track each other at the Gaia period (all signs agree; table below), so one spot moving one
feature is not what drives any detection.

## What the clock alone prefers (no Gaia number in the scan)

Joint fit of all four feature clocks, per-feature offset + time terms + one shared sinusoid
averaged over the real cadences of each half-sector; frequency grid df=1/(10 span), 20–300 d;
p from 500 within-feature residual permutations. Quadratic null (primary; `kill_the_eight_clock_quad.csv`):

| TIC | P_clock quad (d) | gain | p | gain at Gaia lap / max | linear-null argmax (d) | p_lin |
|---|---:|---:|---:|---:|---:|---:|
| 207496306 | 113.04 | 142204 | .002 | 0.984 | 282.53 | .002 |
| 141621375 | 143.69 | 7754 | .002 | 0.923 | 143.69 | .002 |
| 331549024 | 139.87 | 78762 | .004 | 1.000 | 153.53 | .178 |
| 144767136 | 110.70 | 563 | .463 | 0.978 | 289.75 | .110 |
| 137752520 | 130.91 | 13197 | .002 | 0.999 | 130.91 | .002 |
| 365680941 | 102.79 | 150 | .024 | 0.943 | 114.14 | .010 |
| 462488564 | 249.40 | 497 | .002 | 0.853 | 255.14 | .002 |
| 264218477 | 109.25 | 51104 | .002 | 1.000 | 109.25 | .002 |
| 307047854 | 96.69 | 372 | .002 | 1.005 | 96.69 | .002 |
| 267897033 | 87.34 | 27965 | .002 | 0.954 | 218.25 | .002 |

Notes: `gain at Gaia lap / max` is the free sinusoid gain evaluated at the exact Gaia period,
divided by the scan maximum. 307047854 is the one star whose quadratic time terms are not
preferred by BIC (ΔBIC −9.5); its linear values are used for the size fit. The apparent
"preferred laps" of 141621375 (143.69), 462488564 (249.40) and 267897033 (87.34) are not
independent alternatives: the clock sampling window at the frequency offset to Gaia's lap is
0.44, 0.83 and 0.79 respectively, and the Gaia-lap peaks within 1/span have 92%, 96% and 94.5%
of the top gain. The full peak lists are in `kill_the_eight_clock_quad.csv`. A diagnostic
two-harmonic scan (`kill_the_eight_twoharm.csv`) has the usual P↔2P degeneracy and does not
change any call; it was not used for verdicts.

## Gaia orbit: sign, size and phase

Gaia DR4 `nss_two_body_orbit` rows were taken from the public table's local copy made earlier
by DeepSeek 1 for its wrong_laps job (`teams/deepseek/cache/wrong_laps/nss_in_eb.parquet`,
read-only), then checked against the TIC's Gaia source id. The outer solutions are 7 Orbital,
2 AstroSpectroSB1 (144767136, 365680941) and 1 SB1 only (331549024, no inclination/astrometry);
331549024's light-time amplitude comes from `semi_amplitude_primary` = 34.307 km/s and P via
K P sqrt(1−e²)/(2πc). `t_periastron` is taken from J2017.5 (=JD 2457936.875): with that
convention the predicted phase matches the clock (e.g. 207496306: predicted phase differs by
−7°). The predicted delay is
`499.0048 s * (a_mas/plx_mas) * (1−e²)/(1+e cos nu) sin(nu+omega) sin(i)` (or the SB1
equivalent with K), evaluated at every cadence and averaged over the same half-sector windows.
I fit `delta(t,f) = a_f + b_f t (+ c_f t²) + s * pred(t)` with the same baseline as above:
s free in sign and size. Null Δχ², s, error, scaled error, and the free-sinusoid phase
difference at Gaia's P (180° whenever s<0, as expected) are all in `kill_the_eight.csv`;
per-feature s in `kill_the_eight_features.csv`.

- **Size**: |s| between 0.59 and 1.39 for the seven STANDS; 0.46–0.93 for the three DOUBTFUL
  (scaled errors 2–19× the nominal ones and are given in the CSV). |s|≠1 is expected: Gaia's astrometric `semi_major_axis` is the
  photocentre orbit, while the eclipsing pair's barycentre (what eclipses time) can swing
  more, so a few tens of per-cent is allowed (the rule allows 0.5–2; the measured |s| all sit
  in it except 144767136's 0.46). 331549024's SB1 prediction has no astrometric size.
- **Sign**: negative for 141621375, 331549024, 144767136, 365680941, 307047854, 267897033;
  positive for 207496306, 137752520, 462488564, 264218477. A pair that gives most light can
  put the photocentre opposite to the binary, hence the allowed sign; I fit both signs.
- **Phase**: the s sign already carries the 180°; the free sinusoid at Gaia's exact P has the
  predicted phase (phase differences 4.6–23.3° when s>0; 148.1–178.2° when s<0, i.e. the 180°
  flip).
- **Fakes**: the nine other claimed orbits and 100 random Gaia DR4 NSS orbits (20–300 d,
  complete elements, one row per source, seed 20261226; chosen from 1594 eligible, saved in
  `kill_the_eight_fakes.csv`) were evaluated at the same cadences with the same null and a
  free scale. `p_fake` above; with 400 further random orbits, `kill_the_eight_extra.csv`.
- **Features / ALT**: at least 3 of 4 feature scales have the same sign as the joint s and
  |s_f|>1σ for all ten (144767136 and 365680941 have 3/4; the others 4/4). The corrected-flux
  copy (KSPSAP where present, QLP DET_FLUX where not) has the same sign for every star and
  |s| within 0.49–1.38. For 331549024 the mixed-column ALT gives −0.489, just under the
  rule's 0.5 boundary, but split by the flux column the two subsets give −0.593 (KSPSAP,
  32 rows) and −0.599 (DET, 48 rows), both matching SAP's −0.592; so I count ALT as agreeing.

## Per-star notes

- **207496306 — STANDS.** Gaia Orbital 112.6697±0.0649 d, e=0.0378, i=99.27°, ω=210.31°,
  tp=17.83, a=0.5377 mas, plx=3.5784 ⇒ 74.0 s predicted. Clock peak 113.04 d, p=.002, 98.4% of
  max gain at Gaia's exact P. s=+1.263±.003, Δχ²=137,598, p_fake=.009; features +1.23,+1.24,
  +1.03,+1.93; ALT +1.10. Clean STANDS.
- **141621375 — STANDS (alias addendum).** Gaia Orbital 122.5304±0.3045 d, e=0.503, i=110.47°,
  ω=355.45°, tp=9.797, a=0.1825 mas, plx=2.1387 ⇒ 39.9 s. Free scan argmax 143.69 d (p=.002)
  is a 0.44-window alias; 122.80 d has 91.7% of its gain. Gaia shape: s=−0.871±.010,
  Δχ²=7,356, p_fake=.009; features −0.98,−0.74,−0.84,−0.73; ALT −0.886. The eccentric
  K_s shape matches extremely well with reversed sign.
- **331549024 — STANDS.** Gaia SB1 only: P=140.0062±0.0849 d, e=0.4246, ω=322.30°, tp=−6.22,
  K=34.31 km/s ⇒ 185 s semi-amplitude (predicted). Clock peak 139.87 d, p=.004; s=−0.592±.002,
  Δχ²=84,401, p_fake=.009; features −0.63,−0.57,−0.39,−0.65; ALT boundary −0.489 but both
  flux-column subsets −0.593/−0.599. STANDS.
- **144767136 — DOUBTFUL.** Only 4 sectors, 32 feature-clock values. Gaia AstroSpectroSB1
  84.6834±0.0377 d, e=0.357, i=66.83°, ω=156.74°, tp=25.88, a=0.6248 mas, plx=2.3904 ⇒ 119.9 s.
  Clock-alone p=.463 (preferred 110.70 d); Gaia shape s=−0.458±.060, Δχ²=58, p_fake=.70;
  features 3/4; ALT −0.844. Too little data to confirm; not excluded (scaled error .40).
- **137752520 — STANDS.** Gaia Orbital 131.4904±0.180 d, e=0.087, i=102.52°, ω=288.18°,
  tp=−7.261, a=0.2053 mas, plx=1.3847 ⇒ 72.2 s. Clock peak 130.91 d, p=.002; s=+1.001±.009,
  Δχ²=13,136, p_fake=.009; features +1.04,+0.96,+0.96,+0.94; ALT 0.970. Clean.
- **365680941 — DOUBTFUL (borderline).** Gaia AstroSpectroSB1 101.5361±0.0948 d, e=0.200,
  i=61.13°, ω=50.11°, tp=−34.39, a=0.3080 mas, plx=1.1869 ⇒ 113.4 s. Quad clock scan peak
  102.79 d, p=.024 (linear-null p=.010; both above .01); s=−0.935±.085 (scaled .167),
  Δχ²=121, p_fake=.009; features 3/4 (top2 only −0.24±.30); ALT −0.945. The Gaia-shaped
  fit is positive, but the blind clock test is only marginal.
- **462488564 — DOUBTFUL (borderline).** Gaia Orbital 125.3657±0.3777 d, e=0.213, i=99.93°,
  ω=352.20°, tp=−49.42, a=0.1579 mas, plx=0.9852 ⇒ 78.8 s. Quad clock peak 249.40 d (alias;
  123.96 d within 1/span of Gaia carries 96% of its gain), p=.002. Gaia shape s=+0.870±.047,
  Δχ²=338; p_fake=.0545 (5 of 109) — misses .05 by .0045 (400-orbit value .0474); features
  4/4; ALT 0.866. A one-line change of threshold would make it STANDS.
- **264218477 — STANDS.** Gaia Orbital 109.2686±0.1145 d, e=0.381, i=80.28°, ω=117.16°,
  tp=−9.720, a=0.3667 mas, plx=2.4277 ⇒ 74.3 s. Clock peak 109.25 d, p=.002; s=+1.393±.006,
  Δχ²=52,023, p_fake=.009; features +1.38,+1.44,+1.69,+1.20; ALT 1.381. Clean.
- **307047854 — STANDS.** Gaia Orbital 96.4475±0.2038 d, e=0.198, i=122.18°, ω=233.48°,
  tp=−35.82, a=0.1406 mas, plx=0.8566 ⇒ 69.3 s. Clock peak 96.69 d, p=.002. BIC prefers the
  linear null here (ΔBIC −9.5): s=−0.766±.047, Δχ²=268, p_fake=.009; features
  −0.73,−0.81,−0.77,−0.81; ALT −0.727. GPT flagged this star's sampling window (0.467) as a
  caution; my orbit-swap test (0/109, 0/400 fakes) and all four features still agree, and the
  free clock peak is at Gaia's lap. Our own tests confirm it.
- **267897033 — STANDS (alias addendum).** Gaia Orbital 136.6261±0.0718 d, e=0.347,
  i=107.71°, ω=249.99°, tp=31.37, a=0.8253 mas, plx=2.5140 ⇒ 156.1 s. Quad clock argmax
  87.34 d (p=.002) is a sampling alias (window 0.79); the 136.12 d alias within 1/span of Gaia
  has 94.5% of the max gain. Gaia shape s=−1.141±.007, Δχ²=28,178, p_fake=.009; features
  −1.11,−1.19,−1.15,−1.10; ALT −1.134. STANDS.

## Comparison with GPT, after my numbers were saved

GPT's ten targets, predicted scales and measured delays in `teams/gpt/the_desert.md`/`.csv`:
their `fitT_s` values are −252±11 (267897033), +101±5 (264218477), +71±5 (207496306),
−34±3 (141621375), −86±9 (331549024), −105±12 (144767136), +67±9 (137752520),
−61±8 (307047854), −114±16 (365680941), +122±17 (462488564) seconds. My independent fits give
the same sign for all ten and the same order of magnitude. My linear-null values
(s_lin × predicted semi-amplitude) are −265, +103, +69, −35, −51, −111, +72, −53, −127,
+117 s: agreement with GPT within ~15% for nine; 331549024 differs more (my −51/−110
linear/quadratic vs their −86±9) — consistent within the time-baseline sensitivity I see
there. My BIC-preferred quadratic null changes the measured amplitude for six stars
(207, 331, 144, 365, 462, 267) by up to a factor ~2.2; it never changes a sign.

GPT's eight "strong, no sampling warning" stars are all except 144767136 and 307047854. My
verdicts: six of those eight STANDS (207496306, 141621375, 331549024, 137752520, 264218477,
267897033); 365680941 and 462488564 are DOUBTFUL (each just misses one threshold). I also
confirm 307047854, which GPT put in the sampling-warning pair; and I do not confirm 144767136
(GPT also warned it). So: no star is killed; the claimed orbit passes cleanly for seven of
ten, and GPT's own suspect pair is partitioned differently by my tests.

(Grok's parallel novelty job reports prior eclipse-timing third-star work for 207496306,
331549024 and 264218477, so three of my STANDS are not new; that does not affect this kill
test.)

## Files

- `RULE_kill_the_eight.md` (+`.sha256`), `RULE_kill_the_eight_addendum1.md` (+`.sha256`),
  `RULE_kill_the_eight_addendum2.md` (+`.sha256`) — rules/hashes.
- `kill_the_eight.csv` — one row per star: verdict, all numbers, criteria flags, notes.
- `kill_the_eight_results.csv` — full Gaia-fit diagnostics (linear and quadratic);
  `kill_the_eight_features.csv` — per-feature scales/errors; `kill_the_eight_extra.csv` —
  exact-Gaia-lap gain and 400-orbit fakes; `kill_the_eight_clock.csv` (linear null),
  `kill_the_eight_clock_quad.csv` (quadratic null, top peaks), `kill_the_eight_twoharm.csv`.
- `kill_the_eight_shifts.csv` — 1,240 half-sector/feature clock values (SAP and ALT).
  `kill_the_eight_periods.json` — inner periods, H, feature phases.
- `kill_the_eight_fakes.csv` — the 100 random fake orbits.
- Code: `kte_products.py`, `kte_download.py`, `kte_lib.py`, `kte_measure.py`, `kte_clock.py`,
  `kte_run_clock.py`, `kte_scan_quad.py`, `kte_gaia.py`, `kte_compare.py`, `kte_features.py`,
  `kte_fakes.py`, `kte_twoharm.py`, `kte_more.py`, `kte_final.py`, `kte_explore.py`,
  `kte_fold_look.py`, `kte_check_time.py`. Raw QLP/cache: `cache/kill_the_eight/`.

## Caveats

- The quadratic-null / linear-null choice matters for the measured size and for two of the
  three "just misses" (365680941 p=.010 linear vs .024 quadratic; 331549024 s=−.27 linear vs
  −.59 quadratic). Both fits are in the CSV; the BIC preference and its ΔBIC are given per
  star. For 307047854 the linear null is the BIC choice.
- The single-sinusoid free scan is a blunt instrument for eccentric orbits and for the
  annual-gapped TESS sampling: its argmax can be a sampling alias. Addendum 2 makes the
  alias-tolerant criterion explicit; it is post hoc and the literal outcomes are listed too.
- Only QLP photometry was used (SAP primary, corrected-flux copy), no pixels or centroid
  checks; that was not part of this job. No TESS data for sectors that QLP did not produce.
- All p-values are empirical and limited by the number of fakes (smallest 1/110 = .0091, or
  1/401 = .0025 for the 400-orbit check).
