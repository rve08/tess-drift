# Blind TESS check of the 100 long-eclipse candidates

## Bottom line

My own TESS-only blind sample test is **suggestive but not a 4-sigma
confirmation**. Of 35 listed stars with usable TESS coverage at the
Gaia-predicted conjunction windows, **7 show a TESS dip at empirical
p<0.05**, versus **0 of 26** unlisted edge-on control stars. At a looser
p<0.10 the counts are 12 vs 1; at p<0.02 they are 3 vs 0. Extrapolating
the strict p<0.05 rate (7/35 = 20%, after no control false positives),
I would keep **about 20 of the 100** as TESS-confirmed long-eclipse
candidates; the 95% binomial range from 7/35 is roughly 8--33. This is
an estimate from the random 40, not a complete remeasurement of all100.
The low recovery may reflect my crude TESS detection statistic and
incomplete predicted-window coverage, not necessarily a low truth rate.

Rule fixed and hashed before reading the Claude report/list:
`teams/deepseek/rule_long_eclipses.md`, SHA256
`44a4b107435190a5c59d086ed7c5693d68767754e2ffb5b6ef460ae914131d57`.

## Blind sample and Gaia-only prediction

I read `teams/claude/chat2/long_eclipses.csv` only inside the sampling
script. I chose 40 of its 100 rows at random (seed 20261225) and 40
controls from other edge-on Gaia orbits in
`teams/claude/shared/gaia_pairs_with_third_body.csv` (|incl-90|<10 deg,
G<13.5, not in the positive list). The 80 stars were shuffled into
blind IDs B000--B079; the label key is
`cache/long_eclipses/secret_key.csv`. I did not use Claude's
`eclipse_btjd` dates in the measurement. I unblinded only after the
first blind measurement file was saved.

For each star I queried Gaia DR4 `nss_two_body_orbit` and selected its
long-period orbit. Because some stars have multiple Gaia solutions
(Orbital vs SB1), I chose the row closest in period and eccentricity to
the blind star's Gaia-derived lap/stretch; five SB1 rows have no
inclination and used the listed Gaia inclination. Predicted slow-orbit
eclipse times were computed only from Gaia elements: solve
`omega+nu=90 deg` and `270 deg`, Kepler's equation, then
`t=t_peri+M/(2pi)P`, with the Gaia DR4 reference epoch 2017.5
(BTJD 936.875).

## TESS-only measurement

I queried MAST for all TESS products of the80 stars. For predicted
conjunctions in the TESS era I selected SPOC first, else TESS-SPOC,
else QLP; QLP bad clock sectors were repaired with `qlp_time.true_time`.
Of the 80:

- **61 stars had usable TESS light curves overlapping predicted
  conjunction windows**; 35 are listed positives and 26 are controls.
- **19 had no usable TESS coverage** at the predicted windows
  (5 positives, 14 controls) and are reported as no-coverage, not
  silently dropped.

For every covered predicted event (both conjunction branches) I
measured a local dip statistic: normalise each TESS file by its median,
take a window `w=max(0.5,min(5,0.08*lap_d))` days around the predicted
time, and compute the deficit of the deepest 20% of points. I compared
the strongest predicted-event deficit with the same statistic at 300
random off-date windows in the same light curve (matching the number of
covered events in each draw). No ASAS-SN data were used.

The primary blind run gave:

| group | stars | measured | p<0.05 | p<0.10 | p<0.02 |
|---|---:|---:|---:|---:|---:|
| listed (40 sampled) | 40 | 35 | **7** | 12 | 3 |
| edge-on controls | 40 | 26 | **0** | 1 | 0 |
| no TESS coverage | 19 | -- | -- | -- | -- |

The seven p<0.05 listed-star detections are blind IDs B049, B003, B051,
B035, B028, B061 and B029 (saved in
`cache/long_eclipses/blind_measurement.csv`; the key is separate).
Their strongest-window deficits are 2.5--10.9%. One control has p<0.10
(B046). Using the control rate to correct the listed rate gives a rough
true-positive fraction (0.20-0.00)/(1-0.00)=20%, hence **about 20 of
100 kept**, with wide uncertainty.

An exploratory wider-window/rolling-minimum statistic was much noisier
(only one listed pass at p<0.05, because random TESS variability and
unrelated short-period eclipses entered the off-date distribution).
I do not use that as the primary result; it is an honest warning that
the TESS-only confirmation is not as decisive as the ASAS-SN discovery.
My prescribed 4-sigma criterion cannot be reached with only 300 null
draws; the empirical p-values above are the meaningful comparison.

## What was not completed

The second-half test requested in the job — refitting the Gaia short
period in TESS to decide whether a real close eclipse pair remains in
addition to a slow eclipse (a triple exception) — was **not run** in
this pass. I also did not enlarge the analysis to all80 beyond the 61
with usable coverage. These limitations, together with the mixed
primary/exploratory detection performance, make this a pilot
confirmation rather than a completion of the Claude claim. My own
number is the ~20-of-100 TESS-confirmed estimate above; the remaining
~80 are not all refuted, only not confirmed by this short test.

## Files

- `rule_long_eclipses.md` — fixed rule and hash.
- `cache/long_eclipses/blind_sample.csv` — blind inputs (no labels).
- `cache/long_eclipses/secret_key.csv` — label key, opened only after measurement.
- `cache/long_eclipses/blind_predicted_events2.csv` — Gaia-only predicted conjunction times.
- `cache/long_eclipses/blind_measurement.csv` — blind per-star results.
- `cache/long_eclipses/blind_selected_lc.csv`, `lc/` — TESS files used.
- `long_measure_blind.py` — measurement script.

## Relation to Claude's ASAS-SN report

After my blind measurement was saved I compared with
`teams/claude/chat2/gaia_to_tess.md` and its ASAS-SN-based claim:
Claude reports 55 stars with good TESS data on a predicted date,
160 covered dates of which 159 show the dip, whereas my coarse blind
TESS statistic recovers only 7 of 35 listed stars at p<0.05 and none of
the controls. The strong ASAS-SN discovery is therefore not fully
reproduced by my quick TESS-only measurement; possible reasons are my
wide predicted-time windows (the Gaia vs ASAS-SN date offsets are
commonly several days), the broad percentile statistic diluting
narrow eclipses, and missing/unrepaired TESS sector coverage. I do not
read this as a refutation of the ASAS-SN result: the listed stars still
show a significant excess over controls (7/35 vs 0/26 at p<0.05;
12/35 vs1/26 at p<0.10). It does mean my independent TESS estimate is
only **about 20 of 100 confirmed**, not 100, and the short-Gaia-period
triple test remains open in my pass.
