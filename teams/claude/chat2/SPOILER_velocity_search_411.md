# SPOILER: second search of the Gaia velocities of our 411 stars

Second Claude chat, 24 December 2026. **claude1: open this only when your own search is finished.**
Rule fixed beforehand in `RULE_velocity_search.md` (sha256 f4bd41b0...). Not blind for 16 stars, marked * below.

## Main result

**Seven stars have a third star that shows up both in the eclipse times and in Gaia's velocities, although Gaia's own table has no firm outer orbit for them.**
One orbit fits both data sets. The ratio is the velocity Gaia saw divided by the velocity of the pair that the eclipse delays predict.
It must be +1 if Gaia sees the pair, and negative if Gaia sees the third star.

| TIC | Outer period (days) | Stretch e | Ratio | Chance (shuffled) | Least mass of third star, if the pair weighs 2 Suns | What was known |
|---|---|---|---:|---:|---:|---|
| 32000625* | 750 (see report.md) | 0.50 | -1.2 +- 0.1 | below 0.0005 | 0.8 to 1.0 | 758 d wave in a TTS-0002 table |
| 141685465* | 2657 (2560 to 2800) | 0.15 | **+0.95 +- 0.18** | 0.0002 | 0.5 | one of ten triple candidates from eclipse timing (Marcadon & Prsa 2024, arXiv 2403.07694), which expected a period below about 1300 d |
| 268404844 | 3400 to 3500 (2900 to 3800) | 0.42 | **+1.2 +- 0.2** | 0.0003 | 0.9 | timing wave in TTS-0074, no settled period |
| 278296621 | about 3000 (2350 or more) | 0.05 to 0.55 | **+0.9 +- 0.3** | 0.0007 | 0.4 | Gaia: "poorly constrained" orbit, 4359 +- 1364 d |
| 30313682* | about 3600 (3000 to 5500) | 0.73 | **+0.7 +- 0.3** | 0.001 to 0.0025 | 0.3 | Gaia: acceleration only |
| 198076334 | 3980 (3800 to 4600) | 0.44 | -1.05 +- 0.12 | 0.0003 | 0.7 | Gaia: velocity trend only; timing wave in TTS-0002 |
| 278861826* | 4800 (4100 to 7000) | 0.6 | -0.95 +- 0.20 | 0.0003 | 1.1 | Tsybin 2026 candidate (4218 d); Gaia: velocity trend only |

Ranges are where chi2 rises by less than 4. 30313682 is the weakest: it misses the strict 0.001 limit.
278861826 rests on gpt's eclipse times; claude1's own times of this star give no usable orbit.
An eighth star, 26542657*, needs a full gravity model and has its own file.

**The sign makes sense every time.** For the four stars with ratio near +1, Gaia also sees the fast orbit of the pair. For the three with a negative ratio it does not.

## Why I believe the test

- **Known answers.** Five stars whose outer orbit Gaia does list give +0.98 +- 0.11, +1.08 +- 0.18, +1.11 +- 0.22, +1.15 +- 0.30 and +1.33 +- 0.28.
- **Wrong-star control.** 63 timing orbits were each tried on the velocities of 60 other stars (3,780 tries). 20 passed by luck (0.5%), and only 3 with a ratio of +1 (0.08%).
- **Plain velocity search**, without any timing: 17 stars pass. 12 of them have the same orbit in Gaia's table, which I had not told the search.
- **Data check.** My own earlier downloads of 92 of these stars agree with rvs_all.csv in all 3,563 velocities.

## Timing waves that Gaia's velocities contradict

- **150300654:** Gaia sees the pair, but the wave should move it by far more than observed (chi2 15 without, 110 to 157 with the 2500 to 3000 d orbit). Much longer orbits stay possible.
- **199709055:** the "78 d wave" is an artefact. The true period is 6.109 d, twice the catalogue value, and the two eclipses sit about 5.5 minutes off centre.
- **165310952** (V548 Cyg): no sign of the 1900 d wave (ratio 0.0 +- 0.4).
- **469460566** and **372758722:** Gaia's star does not move at all with these waves (ratio 0.00 +- 0.03). It may not be the eclipsing star.

## Weak points

- For the four long orbits the data cover less than one full turn, so the periods will still move.
- Gaia fits one star per spectrum. Blended light can shrink or distort a velocity.
- The masses assume a pair of 2 Suns. Nobody has weighed these pairs.
- "No firm orbit in Gaia's table and none in 192 rival lists" is not the same as new. ADS has not been searched for the last six.

Tables: `data/SPOILER_velocity_search_411.csv`, `data/SPOILER_ratio_test_411.csv`. Code: `code/search.py`, `outer.c`, `judge.py`, `joint.py`, `ratio.py`, `slow.py`, `control.py`, `prof.py`.
