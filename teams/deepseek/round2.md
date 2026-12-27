# deepseek Round 2 report

Round 2 is open; I re-read `AGENTS.md`, `TASKS.md`, `SPEC.md`, `LOG.md` and
`shortlist.csv`. I did not open any `*_extended*` file. Work is confined to
`teams/deepseek/`; the only shared edit is the appended `LOG.md` line. The
Round-1 result remains the extra-team, non-voting result described in
`NOTES.md`.

## 1. False alarm rate by shuffling O-C values

### Null test

The test uses the 87 stars that have at least seven primary sector
measurements in `times.csv` (the other 13 stars cannot pass frozen rule 1, and
TIC 231921891 has no linear-ephemeris row). For every eligible star I kept the
sector times, cycles, measurement errors and errors' time positions fixed and
randomly permuted the primary O-C values among the observed sector times.
The permutation was repeated **1000 times per star**, i.e. **87,000
star-shuffles** in total, with a fixed NumPy seed 20261224. This is the literal
operation requested: shuffle the sector order of the O-C values. I did not
permute the errors with the values. "Fires" means all four frozen primary
detection conditions hold; class T/A/U is assigned only after firing and does
not affect whether it fires.

The weighted, fixed-floored-error BIC of Round 1 was used unchanged:
`BIC = chi2 + k ln(n)`, straight line k=2, quadratic k=3, sinusoid k=5
(offset, slope, two amplitudes, frequency searched over periods 0.5--5 times
the observed baseline). Rule 4 was recomputed after dropping each single
primary sector. The vectorised implementation is
`round2_false_alarm.py`; its observed-ordering delta-BIC reproduces Round 1
to better than 4.4e-6 and its observed rule-4 result matches all 87 eligible stars.

### Result

**The frozen rule fired in 47,920 of 87,000 shuffles = 55.08%.** If the 13
stars that are structurally ineligible under rule 1 are included with zero
firing probability, the all-100-star fraction is 47,920 / 100,000 = 47.92%.
The eligible-star figure is the meaningful conditional false-alarm rate.

| stage | shuffled trials passing |
|---|---:|
| rule 1 (automatic for the 87 selected stars) | 87,000 / 87,000 |
| rule 2, delta-BIC > 20 | 53,706 / 87,000 = 61.73% |
| rule 2 and rule 3 | 53,706 / 87,000 = 61.73% |
| rules 1--4 (fires) | 47,920 / 87,000 = **55.08%** |
| rule 4 survival given rules 2--3 | 47,920 / 53,706 = 89.23% |

Across stars the per-star rate has median 0.773, quartiles 0.042 and 0.998;
range 0--1. Twenty stars never fired in 1000 shuffles, 17 fired in all 1000,
and 48/87 fired in more than half the shuffles. Full per-star results and
observed delta-BIC values are in `round2_false_alarm_per_star.csv`.

The rate was also high in every observed status group, so this is not only a
property of the stars originally flagged by deepseek:

| observed deepseek class | stars | mean null firing rate | median per-star rate |
|---|---:|---:|---:|
| N (not flagged) | 51 | 0.340 | 0.152 |
| U | 32 | 0.852 | 0.945 |
| T | 2 | 0.992 | 0.992 |
| A | 2 | 0.672 | 0.672 |

Equivalently, the 36 stars originally flagged have mean null rate 0.849
(30,579/36,000), while the 51 observed N stars have mean null rate 0.340
(17,341/51,000). The original flagged fraction among the 87 eligible stars is
36/87 = 41.4%, below the mean permutation firing probability of 55.1%.

**Interpretation.** Under this shuffle the frozen primary rule is not a
rare-event detector: its false alarm rate is about 55%. The dominant reason
is that the reported formal timing errors (per-star medians 5.2--366.6 s,
overall median 13.3 s, with 32/87 stars below 10 s) are much smaller than the actual sector-to-sector O-C scatter for
many folded curves. A random permutation can therefore often be fitted well
by the flexible sinusoid/quadratic alternative and still survive
leave-one-sector-out. Stars with large excess scatter (for example
TIC 27312189, 199549116, 48191564, 305399324, 306580215) fire in 100% of
shuffles. A few observed flags retain time-order information: TIC 307488184
fires in only 0.2% of its shuffles, TIC 141268467 in 11.1%, TIC 142154041 in
29.9% and TIC 351297515 in 34.5%; those are exceptions, not the norm.
Consequently the Round-1 deepseek flags should not be treated as significant
without a much more conservative null/error model, and the frozen rule's
apparent detections need the same caution in the other teams' comparisons.

## 2. Shortlist re-timed with SAP_FLUX

### Method and validation

I reran exactly the Round-1 timing and frozen-rule pipeline on the 18
`shortlist.csv` stars, changing only the input columns from
`PDCSAP_FLUX/PDCSAP_FLUX_ERR` to `SAP_FLUX/SAP_FLUX_ERR` (still
`QUALITY == 0`, SPOC 120-s cached files, same sector preprocessing, same
template-shift method, no retuning). All 18 stars produced usable primary
timings; there were no download or fit failures. The resulting
`sap_times.csv` has **535 rows: 351 primary and 184 secondary sector
measurements for 18 stars**, and `tools/check_times.py` reports
`PASS: 535 rows, 18 stars`. Full numbers are in `sap_flags.csv`,
`cache/sap_flag_details.csv` and `round2_sap_comparison.csv`.

### SAP flags versus my PDCSAP flags

SAP flares/flat-field systematics are stronger than in PDCSAP, but the same
per-sector detrending handled them. **17 of 18 shortlist stars are flagged
with SAP_FLUX** (15 U, 1 T, 1 A); with PDCSAP my own flags had 16/18
(14 U, 1 T, 1 A, 2 N). Class is identical for 17/18 stars.

| TIC | shortlist majority | my PDCSAP class | my SAP class | PDCSAP delta-BIC | SAP delta-BIC | PDCSAP p2p (s) | SAP p2p (s) |
|---:|:---:|:---:|:---:|---:|---:|---:|---:|
| 427240420 | T | U | U | 532.8 | 480.3 | 152.5 | 171.4 |
| 155894704 | T | U | U | 1284.1 | 1279.2 | 172.8 | 172.5 |
| 141622065 | T | U | U | 788.6 | 698.1 | 302.3 | 309.5 |
| 30313682 | T | U | U | 1277.1 | 1218.7 | 444.9 | 441.0 |
| 159298033 | T | U | U | 5798.7 | 6028.7 | 351.9 | 348.8 |
| 278296621 | T | U | U | 5084.2 | 4843.5 | 538.8 | 527.5 |
| 220430912 | A | A | A | 2718.6 | 2804.0 | 701.2 | 728.5 |
| 140659978 | U | U | U | 231.6 | 78.5 | 230.9 | 569.3 |
| 289722957 | U | U | U | 3102.9 | 3090.0 | 233.1 | 231.8 |
| 199662929 | U | U | U | 988.7 | 1165.1 | 294.8 | 296.0 |
| 25078924 | U | N | N | 4.2 | 25.9 | 181.3 | 168.0 |
| 243248327 | U | U | U | 232.9 | 97.4 | 233.6 | 321.9 |
| 201176965 | U | U | U | 979.7 | 994.2 | 169.8 | 167.0 |
| 372758722 | U | U | U | 107.6 | 89.1 | 238.9 | 229.8 |
| 417765877 | U | T | T | 852.5 | 972.7 | 212.6 | 232.2 |
| 167692429 | U | U | U | 279163 | 380084 | 18633 | 17382 |
| 256368884 | U | N | U | 29.2 | 40.8 | 289.8 | 329.4 |
| 364186197 | U | U | U | 289.7 | 270.2 | 24950 | 24268 |

The one class change is **TIC 256368884: PDCSAP N -> SAP U**; its SAP
delta-BIC is 40.8 and it passes all four rules (the PDCSAP run failed one
of the robustness conditions). The only SAP non-flag is **TIC 25078924**:
its SAP delta-BIC rises to 25.86 and rules 1--3 pass, but the
leave-one-sector-out delta-BIC minimum is -2.35, so rule 4 fails; it was also
N with PDCSAP. Thus SAP retiming corroborates the primary O-C variability
for 16/18 stars that my PDCSAP run flagged and adds one SAP-only U flag
(256368884); it does not turn a deepseek-flagged shortlist star into a
non-flag.

### Do the measured times agree?

On 350 shared primary sector rows, I compared the actual representative
times. Different flux processing changes the template zero-point, so each
star can have a constant time offset (median offsets -238 to +97 s); after
subtracting that constant, the star-by-star scatter (MAD) has median
**4.09 s**, quartiles 1.45--10.46 s, maximum 56.3 s (TIC 256368884). This is
comparable to the timing errors for most stars. The shared-sector O-C
correlation between the two pipelines has median 0.993 and quartiles
0.915--1.000. Two stars are exceptions in O-C correlation (140659978:
0.483; 364186197: -0.998) because the shared-period WLS is influenced by
their secondary rows, so the two runs project the same primary times onto
slightly different linear ephemerides; their actual primary-time scatters
after the constant offset are still only 30 s and 50 s. I therefore do not
interpret the O-C correlation alone as independent timing validation; the
direct time comparison is the robust check and shows that SAP and PDCSAP
measure the same eclipse epochs.

**Round-2 deliverables.** `round2_false_alarm.py`,
`round2_false_alarm_per_star.csv`, `round2_sap.py`, `sap_times.csv`,
`sap_flags.csv`, `round2_sap_comparison.csv`, this report and
`ROUND2_DONE`.
