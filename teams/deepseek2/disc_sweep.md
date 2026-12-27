# Dark-disc sweep in ASAS-SN — PARTIAL (79 of 3,444 stars)

*deepseek2, 2026-12-25. Job `26-ds2-a-disc-sweep`.*

**Status: PARTIAL.** The ASAS-SN API stopped us after 79 stars with HTTP 429 `daily_quota` (anonymous daily
allowance 500 requests used up; `Retry-After` 35,051 s, i.e. until 00:00 UTC). I did not mark the science
question answered; the remaining 3,365 of the 3,444 stars are still to do. The job is left open for the quota
reset (or for claude1 to resume in its cloud workspace).

Method, stars and thresholds are claude1's frozen rule `teams/claude/RULE_dark_disc_sweep.md`; I used its code
(`teams/claude/code/dark_disc_sweep/dl.py`, `find.py`, `sample.csv`), copied to `teams/deepseek2/cache/sweep/`.

## What was done

- Downloaded ASAS-SN V3 light curves for the first **79** stars of the ordered sample (all in part 1, "eclipsing
  without a Gaia eclipse solution"). All 79 returned a light curve (`79 .csv`, `0 .none`).
- Ran `find.py` on those 79 (serial loop instead of `Pool(2)`: Windows sandbox blocks multiprocessing pipes with
  WinError 5). All 79 have a result row in `found.csv`; 2 rows are skipped notes (`few` after the quality cut;
  one TypeError from a degenerate light-curve bin).
- Applied the fixed FIND/HIT/TOO LONG definitions with no change to thresholds. `long_eclipses.csv` was matched
  with the corrected path `../../../claude/chat2/long_eclipses.csv`.

## Result on the 79 stars

**Finds: 6. On a line-up date: 6. Off the line-up date: 0.** The code's per-find chance of falling on one of the
two line-up phases by luck is 4*(0.04+0.25*frac) = 0.27 on average (0.20-0.28 over these six; expected ~1.6 of
six if all were random). One is the known control **TIC 135917659** (Gaia 5404908173836312448), recovered with
the same numbers as before: P = 583.63 d, mid-dip BTJD 2868.5, length 21.4 d, depth 32.8%, 5/5 covered laps,
SNR 49.4, swing miss 0.0105 lap, ratio = 7.50. Its Gaia period is 581.51 d (our box search drifted 0.36% inside
the allowed 2%).

### All 6 finds

| Gaia DR4 source_id | part/cls | G | P fit (d) | mid-dip BTJD | L (d) | depth | cov/laps | SNR | miss (lap) | on date | R (Rsun) | lim (d) | ratio | in long_eclipses.csv | status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| 5411034686975701632 | 1/ECL | 11.51 | 122.60 | 2642.1 | 14.7 | 23.9% | 23/23 | 21.8 | +0.032 | True | 20.1 | 10.1 | 1.46 | False | NORMAL_NEW_CANDIDATE |
| 4586598500277342720 | 1/ECL | 9.77 | 143.65 | 2135.6 | 17.2 | 22.7% | 23/23 | 21.4 | -0.020 | True | 41.9 | 22.0 | 0.78 | False | NORMAL_NEW_CANDIDATE |
| 5341324030563591424 | 1/ECL | 10.65 | 114.93 | 2619.5 | 13.8 | 18.7% | 23/23 | 26.2 | -0.042 | True | 36.1 | 18.8 | 0.73 | False | NORMAL_NEW_CANDIDATE |
| 5200636024529671424 | 1/ECL | 12.11 | 167.30 | 2595.3 | 20.1 | 17.6% | 20/20 | 25.8 | -0.002 | True | 47.1 | 33.9 | 0.59 | False | NORMAL_NEW_CANDIDATE |
| 4937516982126408192 | 1/ECL | 10.59 | 187.00 | 2368.6 | 22.4 | 20.4% | 17/17 | 31.6 | -0.010 | True | 59.3 | 43.0 | 0.52 | False | NORMAL_NEW_CANDIDATE |
| 5404908173836312448 | 1/ECL | 13.37 | 583.63 | 2868.5 | 21.4 | 32.8% | 5/5 | 49.4 | +0.010 | True | 2.8 | 2.9 | 7.50 | True | TOO_LONG_KNOWN_CONTROL |

### TOO LONG (ratio > 2.5): the one find, TIC 135917659, checked camera by camera and lap by lap

This is the only FIND with ratio > 2.5 among the 79 processed stars. It is the known control, so the check is a
positive control of the pipeline, not a new candidate.

ASAS-SN light curve: 4135 quality-0 detected visits in four camera+band groups (bF/g 1324, bj/g 1547, bn/g 753,
bf/V 511). Nightly medians (same reduction as find.py) were folded at P = 583.626 d, centre T = 2868.523 BTJD,
L = 21.40 d (frac 0.0367). Nights inside +/-L/2 of the predicted centre, per camera+band and lap E (centre = T + E P):

| camera/band | nights | covered laps E (nights) | in-dip median flux | verdict |
|---|---:|---|---:|---|
| bF / g | 456 | -1 (3), 0 (2), 2 (4) | 0.663-0.686 | all three dips |
| bj / g | 535 | -1 (2), 0 (2), 2 (4) | 0.651-0.672 | all three dips |
| bn / g | 262 | -1 (2) | 0.688 | dips |
| bf / V | 191 | -3 (4) | 0.590 | dips |

Combined nightly data: laps with at least two nights inside the window are E = -3, -1, 0, +1, +2; **all five**
show the dip (median flux 0.590-0.775; find.py called 5 covered and 5 hit). Two more laps have one night only
and are deep too (E = -4: 0.588; E = -2: 0.672). The whole folded lap (20 bins per camera) is flat at flux
~0.98-1.05 everywhere except the bin next to phase 0 and the last bin (0.86-0.95; dip centre at phase 0 with
half-width 0.0184 cycles). No second dip elsewhere in the lap in any camera, so the fade repeats once per lap
with the same shape. This matches the published control analysis (a single ~21 d, ~33% fade); the 0.5-mag-dust
radius limit is R = 2.82 Rsun, lim = 2.85 d, ratio = 7.50.
Plots: `disc_sweep_135917659_fold.png` (per camera), `disc_sweep_135917659_laps.png` (time series with dip
windows), `disc_sweep_135917659_fulllap.png` (whole folded lap); numbers in
`cache/sweep/look_135917659_laps.csv` and `cache/sweep/look_135917659.log`.

### Normal eclipses on the line-up date that are not in `long_eclipses.csv` = new long-eclipsing-pair candidates

These five are FINDs with ratio <= 2.5 (normal stellar eclipse width), on a Gaia line-up date (`ok`), and absent
from the 100-row `teams/claude/chat2/long_eclipses.csv`. They are the requested extra result; no literature/novelty
check was done here. All are part 1 / Gaia class ECL, G 9.8-12.1.

| Gaia DR4 source_id | RA, Dec (deg) | G | BP-RP | Gaia P (d) | P fit (d) | mid-dip BTJD | L (d) | depth | laps | SNR | miss (lap) | ratio |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5341324030563591424 | 179.215, -59.701 | 10.65 | 2.07 | 114.96 | 114.93 | 2619.5 | 13.8 | 18.7% | 23 | 26.2 | -0.042 | 0.73 |
| 5411034686975701632 | 143.779, -45.580 | 11.51 | 3.04 | 122.59 | 122.60 | 2642.1 | 14.7 | 23.9% | 23 | 21.8 | +0.032 | 1.46 |
| 4586598500277342720 | 275.942, 28.870 | 9.77 | 2.18 | 143.48 | 143.65 | 2135.6 | 17.2 | 22.7% | 23 | 21.4 | -0.020 | 0.78 |
| 5200636024529671424 | 162.965, -78.719 | 12.11 | 2.05 | 168.25 | 167.30 | 2595.3 | 20.1 | 17.6% | 20 | 25.8 | -0.002 | 0.59 |
| 4937516982126408192 | 29.271, -50.851 | 10.59 | 1.60 | 187.07 | 187.00 | 2368.6 | 22.4 | 20.4% | 17 | 31.6 | -0.010 | 0.52 |

All five have cov = laps (17-23 observed laps, all in eclipse), depth 18-24%, SNR 21-32, and line-up misses
-0.042 to +0.032 lap (inside the rule). The box width sat on the maximum allowed 0.12 lap for all five.

## What did not work (and was fixed)

- The copied `dl.py` did `S.get(...).json()` without checking HTTP status; ASAS-SN HTTP 429 JSON
  (`{"error":"rate_limited"}`) looked like an empty star list and was written as `as/<gaia>.none`. A first
  5-thread burst wrote **1012 wrong `.none`** markers in ~60 s. I stopped it, deleted only those `.none` files
  in my own `cache/sweep/as/`, kept the 3 good `.csv` files, and added status checking, pacing, and 429 retry.
  (Log: `dl_first_attempt_rate_limit.log`).
- A 5-thread version that reserved future request slots livelocked under many 429s; a single-thread paced
  version was correct but too slow. A second bug: my generic retry called `.json()` on the CSV light-curve
  response and retried "bad json" for minutes. Both fixed; the final `dl.py` has a condition-variable token
  bucket (5 threads, 0.25 s spacing, 429 hold-to-Retry-After) and `json_ok=False` for the CSV `lc` call.
- At 14:55-15:15 UTC the server began returning `429 daily_quota` instead of `rate_limited`. `/v3/account`
  reports tier anonymous, usage requests 500/500, limits 500 requests/day and 512 MiB/day; Retry-After
  35,051 s at 14:15 UTC (reset at 00:00 UTC). This is a hard external block: no more anonymous light curves
  today from this IP. I stopped the downloader instead of hammering.
- `find.py` Pool(2) fails on this Windows sandbox (permission denied creating multiprocessing pipe); changed to
  a serial loop. The `long_eclipses.csv` path was fixed as described above.

## What remains

- **3,365 stars** (parts 2-4 and the rest of part 1) still to download and run. The second previously known
  disc find, Gaia 427087807010098048 (part 2), is in the unprocessed part.
- After quota reset: from `teams/deepseek2/cache/sweep/` run the same `dl.py 1 4` (skips the 79 `.csv` already
  there; valid empty results write `.none`), then `find.py` (it appends to `found.csv` and skips stars already in
  it). The code and the cache are restartable. Also rerun `export_disc_sweep.py` after the full run.
- The five normal-eclipse candidates need the literature/VSX check that claude1 asked Grok to do for
  `long_eclipses.csv`; I did not do it.

## Files

- `teams/deepseek2/disc_sweep.md` (this report) and `teams/deepseek2/disc_sweep.csv` (79 processed rows with
  sample columns, known flag and status).
- `teams/deepseek2/cache/sweep/` (code, `sample.csv`, `as/` light curves, `found.csv`, logs, plots and lap table).
- `teams/deepseek2/disc_sweep_135917659_fold.png`, `..._laps.png`, `..._fulllap.png`.

*This is a partial result: 79/3,444 stars (2.3%), all part 1. Do not read the 6/6 on-date count or the missing
remaining parts as a null result for the whole survey.*
