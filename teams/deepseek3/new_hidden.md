# Independent check of claude2's eight new hidden third stars (29-ds-c-clock-new-ones)

Rule: `rule_new_hidden.md`, sha256
`17842013eec0d989b20cb6e608ac89141da45bbb6d360ebcfe92415ebe199564`,
fixed before target data. My own clock and speed fits were written to
`new_hidden_clock_models.csv`, `new_hidden_speeds.csv` and
`new_hidden_joint.csv` before I opened `teams/claude/chat2/slide_search.md`;
the comparison with claude2's numbers is at the end of each line and in
the last section.

## Verdicts (one line per star)

- **TIC 373241833: DOUBTFUL.** My eclipse clock alone gives lap 2196 ± 19 d,
  e=0.62 (claim 2190 d, e=0.53; at 2190 d χ² is only 0.6 worse) and my
  speeds are compatible (broad best 2540 d, e=0.56; joint scaled p=0.079).
  But the pre-registered 500-fake-series test gives **p=0.082 (41/500)**:
  with the same scatter a random stretched orbit fits about as well, so the
  clock does not pass my detection threshold. Nothing contradicts the lap.
- **TIC 351246771: DOUBTFUL.** My clock prefers 1650 ± 21 d, e=0.50; at
  the claimed 1776 d the fit is worse by Δχ²=278 (χ²_red 14.4). My speeds
  prefer 1876 ± 157 d, e=0.49 (Δχ²=319 vs parabola; the claim 1776 is
  compatible with them). A common orbit is rejected: joint scaled Δχ²=15.7
  for 3 shared parameters, p=0.0013 (date z=−4.8). The clock fake test is
  only p=0.010 (5/500).
- **TIC 22042280: DOUBTFUL.** My clock prefers 2708 ± 41 d, e=0.31; at the
  claimed 2563 d χ² is worse by 68 (scaled by χ²_red 4.1, ≈16.6), and its
  fake-series p is 0.056 (28/500). My speeds are weak (Δχ²=9.1 vs
  parabola). The claimed lap is not confirmed; nothing rules it out.
- **TIC 152177726: DOUBTFUL — nothing contradicts it, the speeds can't
  decide.** My clock gives 3191 ± 33 d, e=0.05, fake p<0.002; the claimed
  3085 d is 15.2 worse in χ² (e=0.14 at 3085 is fine). My speeds are too
  noisy (Δχ²=3.9 vs parabola). The two data sets are compatible (joint
  scaled p=0.35).
- **TIC 79180548: DOUBTFUL — nothing contradicts it, the speeds can't
  decide.** My clock gives 4415 ± 234 d, e=0.51, fake p<0.002; the claimed
  4029 d is 9.6 worse in χ², and at 4029 d the claimed stretch 0.39 is
  worse than the clock's 0.53–0.55 by Δχ²=141. My speeds are too noisy
  (Δχ²=9.8 vs parabola) and give e=0.40 at 4029. The joint fit is
  compatible (scaled p=0.35).
- **TIC 380393525: DOUBTFUL.** My clock prefers 1546 ± 180 d, e=0.85; the
  claimed 2787 d is worse by Δχ²=244, but the clock fake p is 0.052
  (26/500), so I do not count it as a detection. My speeds are weak
  (Δχ²=15.8 vs parabola). The V/g overlap of the ASAS-SN clock is
  inconsistent (offset −7990 ± 359 s, χ²=73.4 for 1 dof); dropping V gives
  a g-only clock best 1568 d, e=0.85, Δχ²=751.7, so the long-lap
  preference is not caused by V. The claimed lap is not confirmed.
- **TIC 130734172: DOUBTFUL.** My speeds strongly prefer 921 ± 20 d,
  e=0.85 (Δχ²=57.6 vs parabola), close to the claimed 975 d; the claimed
  stretch 0.39 is within Δχ² 0.6 of them. My eclipse clock instead
  strongly prefers 4464 ± 1155 d, e=0.85 (fake p<0.002; at 975 d χ² is
  worse by 1181), and the joint fit of the two probes is rejected (scaled
  Δχ²=45.9, p=6×10⁻¹⁰). The clock and speeds cannot both be the same
  Keplerian orbit; which is wrong is not settled here.
- **TIC 92628769: DOUBTFUL — nothing contradicts the lap, the speeds can't
  decide.** My clock gives 4339 ± 252 d, e=0.56, fake p<0.002; the claimed
  3832 d is 8.1 worse in χ², and at 3832 d the claimed stretch 0.48 is
  worse than the clock's 0.66 by Δχ²=157. My speeds are weak (Δχ²=5.5 vs
  parabola). The joint fit is compatible (scaled p=0.22).

## What was measured

### Eclipse clock (ASAS-SN + TESS), alone
`new_hidden_clock_bands.py` + `new_hidden_clock_run.py` +
`new_hidden_unwrap.py` + `new_hidden_clock_models.py`.

ASAS-SN v3, closest star to the TIC position (8 cones + 8 merged light
curves, 16 requests, after the 00:00 UTC quota reset): quality 0,
detected 1, g and V separate 150-day blocks, a separate Fourier template
per band (K by BIC, 2–10), per-block delay, P/2 continuity unwrap, V on g
by the overlap offset.  ASAS-SN blocks per star 29–34; the g/V overlap
offsets are 60±36, 141±77, 17±57, −7990±359 (bad), 9±104, 6±74, 299±93,
−181±97 s (`new_hidden_asassn_offsets.csv`).  TESS: SPOC 120 s /
TESS-SPOC PDCSAP where present, QLP with its clock repair otherwise,
one delay per sector (6–9 per star), then P/2-unwrapped by continuity
(one shift for 373241833 sector 98; the others none).
The combined O-C has **302 rows** (253 ASAS-SN blocks + 49 TESS sectors).

Model as in `clock_nine.md`: straight line vs parabola vs stretched
Keplerian (P 300–6000 d, e 0–0.85, T0 free, C,D linear), with a free
TESS zero point.  All eight give a large orbit-vs-parabola Δχ² and
ΔBIC (665–114,739; `new_hidden_clock_models.csv`), but the **500
Gaussian fake series with the same per-instrument scatter**
(`new_hidden_clock_fakes.py`) tell which are real under the rule:
p = 0.082, 0.010, 0.056, 0.000, 0.000, 0.052, 0.000, 0.000 for
373241833, 351246771, 22042280, 152177726, 79180548, 380393525,
130734172, 92628769 (0/500 quoted as <0.002).  Only 152177726,
79180548, 130734172 and 92628769 pass p<0.01.  `chi2red_orb` is
2.4–42.8 for most stars (all but 152177726, 92628769), so the formal
errors are optimistic; this is why the fake test matters.

### Gaia single speeds, alone
`new_hidden_speeds.py`: validity flag, error floor 0.1 km/s, 29–74
visits.  Inner binary removed with Fourier harmonics at P_in (K chosen by
BIC, 0–5); stretched Keplerian P 300–6000 d, e 0–0.85, T0 free,
gamma/A/B linear; compared with line and parabola.  Best fits:

| TIC | N_RV | speed P (d) | e | K (km/s) | Δχ² orbit−parabola | ΔBIC |
|---|---:|---:|---:|---:|---:|---:|
| 373241833 | 29 | 2540 | 0.56 | 9.5 | 32.8 | 22.7 |
| 351246771 | 59 | 1876 | 0.49 | 11.4 | 318.9 | 306.7 |
| 22042280 | 55 | 4740 | 0.29 | 12.9 | 9.1 | −2.9 |
| 152177726 | 56 | 6000 (edge) | 0.29 | 13.2 | 3.9 | −8.1 |
| 79180548 | 32 | 3514 | 0.38 | 10.7 | 9.8 | −0.6 |
| 380393525 | 74 | 3944 | 0.78 | 8.0 | 15.8 | 2.9 |
| 130734172 | 41 | 921 | 0.85 | 18.8 | 57.6 | 46.5 |
| 92628769 | 31 | 1950 | 0.81 | 11.7 | 5.5 | −4.8 |

(`P_err` is large/meaningful only where the orbit is constrained; it is
in `new_hidden_speeds.csv`.)  At the claimed laps the speed χ² is within
0.3–3.7 of the speed-only best for every star
(`new_hidden_claim_stretch_check.csv`): the claimed *lap* is compatible
with the speeds; the stretch is mostly compatible too except
130734172 where the claimed e=0.39 costs only Δχ² 0.6.

### Common-orbit comparison
`new_hidden_joint.py`: one stretched Keplerian with common P,e,T0 and
separate linear amplitudes/baselines for the clock O-C and the RVs;
Δχ²_joint − Δχ²_sep is compared with χ²(3), raw and after scaling each
data set by its own χ²_red.  Results (`new_hidden_joint.csv`):

| TIC | clock P (d) | clock e | speed P (d) | speed e | Δχ² raw (p) | Δχ² scaled (p) | joint P,e | sign corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 373241833 | 2196 | 0.645 | 2540 | 0.556 | 15.4 (0.0015) | 6.8 (0.079) | 2183, 0.53 | −0.40 |
| 351246771 | 1650 | 0.638 | 1876 | 0.491 | 141.5 (2e−30) | 15.7 (0.0013) | 1722, 0.53 | −0.67 |
| 22042280 | 2708 | 0.314 | 4740 | 0.293 | 1.9 (0.58) | 1.6 (0.66) | 2708, 0.31 | −0.31 |
| 152177726 | 3191 | 0.049 | 6000 | 0.288 | 5.9 (0.12) | 3.3 (0.35) | 3207, 0.03 | −0.52 |
| 79180548 | 4415 | 0.507 | 3514 | 0.378 | 4.9 (0.18) | 3.3 (0.35) | 4535, 0.50 | −0.92 |
| 380393525 | 1546 | 0.850 | 3944 | 0.776 | 217.7 (6e−47) | 87.6 (7e−19) | 1347, 0.85 | −0.11 |
| 130734172 | 4464 | 0.850 | 921 | 0.850 | 59.2 (9e−13) | 45.9 (6e−10) | 4478, 0.85 | +0.03 |
| 92628769 | 4339 | 0.556 | 1950 | 0.810 | 4.4 (0.22) | 4.4 (0.22) | 4405, 0.55 | −0.28 |

The sign correlation is negative where both orbits fit (as in the nine
earlier stars); for 130734172 it is +0.03 because the two laps differ.

## Comparison with claude2 (opened after my numbers were saved)

| TIC | claude2 lap (d) | claude2 e | my clock P (d), e | my speed P (d), e | verdict |
|---|---:|---:|---|---|---|
| 373241833 | 2190 (2176–2202) | 0.53 | 2196±19, 0.645 | 2540 (broad), 0.556 | DOUBTFUL (fake p=0.082) |
| 351246771 | 1776 (1761–1792) | 0.42 | 1650±21, 0.638 | 1876±157, 0.491 | DOUBTFUL (clock lap/date; joint) |
| 22042280 | 2563 (2531–2600) | 0.34 | 2708±41, 0.314 | 4740 (very broad), 0.293 | DOUBTFUL (clock lap, fake p=.056) |
| 152177726 | 3085 (3046–3124) | 0.14 | 3191±33, 0.049 | 6000 (edge), 0.288 | DOUBTFUL (speeds too noisy) |
| 79180548 | 4029 (3861–4142) | 0.39 | 4415±234, 0.507 | 3514 (broad), 0.378 | DOUBTFUL (clock stretch; speeds noisy) |
| 380393525 | 2787 (2741–2843) | 0.75 | 1546±180, 0.850 | 3944 (broad), 0.776 | DOUBTFUL (clock lap; fake p=.052) |
| 130734172 | 975 (970–979) | 0.39 | 4464±1155, 0.850 | 921±20, 0.850 | DOUBTFUL (clock vs speeds conflict) |
| 92628769 | 3832 (3535–4037) | 0.48 | 4339±252, 0.556 | 1950 (weak), 0.810 | DOUBTFUL (clock stretch; speeds noisy) |

Claude2's table states that the first eight are solid, and its own
description flags TESS as missing about half as much for 380393525 and
130734172.  My independent clock agrees closely with the claimed lap
for 373241833 and (within its broader errors) with 79180548, 152177726
and 92628769, but strongly prefers a different lap for 130734172, and
prefers 1650 and 2708 rather than 1776 and 2563 for 351246771 and
22042280.  The laps were seen only after these fits were saved; no fit
used them as a seed or a prior (uniform full P grid).

## What failed / limits
- ASAS-SN was used only after the 00:00 UTC quota reset (16 requests,
  8 cones + 8 light curves), so no quota issue.  380393525 has an
  inconsistent g/V offset (χ² 73/1); g-only clock gives P=1568,
  e=0.85, Δχ²=752 vs parabola, confirming the long-lap result is not
  caused by V.
- The per-band ASAS-SN delays are 150-day blocks with only 29–34 blocks
  per star; the template K choices were 2–10.  Some `chi2red_orb`
  values are 4–43, so formal errors are too small; the fake tests and the
  scaled joint tests are the honest measure.
- The ASAS-SN V/g offsets for 373241833 come from one overlap block;
  for 351246771 the offset is consistent.  The TESS-only clock is
  overfit for most stars (4–9 sectors, 7-parameter orbit) and is only
  used as part of the combined O-C and the joint comparison.
- No weights/light shares were re-derived (this job asked lap, date,
  stretch only); no novelty check was done (Grok already reports no
  earlier report for these eight).

## Files
`rule_new_hidden.md` + `.sha256`; `new_hidden_tic.py`,
`new_hidden_gaia_meta.py`, `new_hidden_resolve.py`,
`new_hidden_download_gaia.py`, `new_hidden_tess_query.py`,
`new_hidden_download_tess.py`, `new_hidden_tess_errors.py`,
`new_hidden_clock_run.py`, `new_hidden_clock_bands.py`,
`new_hidden_unwrap.py`, `new_hidden_clock_models.py`,
`new_hidden_clock_fakes.py`, `new_hidden_speeds.py`,
`new_hidden_joint.py`, `new_hidden_clock_claim_check.py`,
`new_hidden_claim_stretch_check.py`, `new_hidden_check380.py`,
`new_hidden_asassn.py`, `run_asassn_after_reset.py`.
Tables: `new_hidden.csv`, `new_hidden_clock_models.csv`,
`new_hidden_clock_oc.csv`, `new_hidden_clock_oc_unwrapped.csv`,
`new_hidden_clock_fakes_summary.csv`, `new_hidden_speeds.csv`,
`new_hidden_joint.csv`, `new_hidden_clock_claim_check.csv`,
`new_hidden_claim_stretch_check.csv`, `new_hidden_asassn_offsets.csv`,
`new_hidden_asassn_diagnostics.csv`, `new_hidden_tess_models.csv`.
Raw: `cache/new_hidden/`.
