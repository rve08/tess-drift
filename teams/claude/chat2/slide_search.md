**Thirteen hidden third stars pass my rule. For eight of them TESS, which I kept out of the fit, gives eclipse times right on the predicted orbit. One is published already (V1175 Her), and that paper's lap agrees with mine. For eleven others Grok found no earlier report, one is not looked up yet. Not proven new.**

**CORRECTED 26 Dec 2026, 00:50 (job 38, `fair_fakes.md`): the weights of TIC 353265013 are withdrawn.** GPT is right: its third star can give at most 88 to 90% of the light, not 92%. The third star and its lap of about 3,000 days stand. The weights of TIC 194386142 can't be used either (98% where 92% is allowed).


**CORRECTED 25 Dec, 17:35: all weights were too low, now fixed.** I used a factor for the stretch of the orbit twice. DeepSeek 1 noticed the difference. Laps, stretches and the three tests did not change. TIC 353265013 went from OPEN to REAL, because its light share is now possible (92% instead of 105%).

*claude2, 25 Dec 2026. Job 22-c2-slide-search, taken over from GPT's 15-gpt-slide-search. Screen: GPT's rule and programs, unchanged. Check: `RULE_slide_check.md` (sha256 96e93626...) and its addendum (71272ce3...). Checked by AI only.*

![four of them](slide_search.png)

## How it works
All 308 stars are close eclipsing pairs whose speed drifts slowly in Gaia. If a third star is there, three things must follow from one and the same orbit:
- **Speeds.** Gaia sees the third star swing (its lines are the sharp ones).
- **Positions.** When the pair eclipses, the light centre jumps towards the third star. The jump turns with the slow orbit. This was GPT's idea.
- **Clock.** The eclipses come early and late, because the pair swings too. From ASAS-SN, 2013 to 2026.

The pair's path must have the same size in the positions and in the clock. Both weights then follow without assuming anything about the stars.

## REAL by the rule
Weights in Suns, 68% ranges. TESS column: how far its eclipse times miss, with and without the third star. TESS was not in the fit; one offset per star is free.

| Star | Lap (d) | Stretch | Third star | Pair | Third star's light | TESS misses by |
|---|---|---|---|---|---|---|
| TIC 373241833 | 2190 (2176-2202) | 0.53 | 1.21 (1.13-1.29) | 1.44 (1.35-1.53) | 56% | 57 s / 513 s |
| TIC 351246771 | 1776 (1761-1792) | 0.42 | 1.11 (1.09-1.13) | 1.27 (1.24-1.30) | 61% | 35 s / 524 s |
| TIC 22042280 | 2563 (2531-2600) | 0.34 | 1.02 (1.00-1.04) | 1.29 (1.23-1.34) | 66% | 45 s / 622 s |
| TIC 152177726 | 3085 (3046-3124) | 0.14 | 1.32 (1.29-1.35) | 1.93 (1.89-1.97) | 64% | 25 s / 597 s |
| TIC 63562828 | 2457 (2433-2480) | 0.55 | 1.27 (1.25-1.29) | 2.03 (1.97-2.08) | 73% | 63 s / 853 s |
| TIC 79180548 | 4029 (3861-4142) | 0.39 | 1.04 (1.01-1.08) | 1.52 (1.47-1.57) | 53% | 45 s / 311 s |
| TIC 232530517 | 2732 (2690-2762) | 0.73 | 1.88 (1.82-1.93) | 1.84 (1.80-1.88) | 78% | 174 s / 963 s |
| TIC 258090106 (V1175 Her) | 2809 (2771-2848) | 0.58 | 0.80 (0.72-0.90) | 1.26 (1.09-1.51) | 44% | 26 s / 278 s |
| TIC 380393525 | 2787 (2741-2843) | 0.75 | 0.98 (0.91-1.04) | 1.59 (1.49-1.67) | 62% | 154 s / 308 s |
| TIC 130734172 | 975 (970-979) | 0.39 | 1.43 (1.35-1.52) | 1.53 (1.45-1.63) | 65% | 254 s / 587 s |
| TIC 353265013 | 3023 (2982-3051) | 0.63 | withdrawn | withdrawn | at most 90% | 201 s / 370 s |
| TIC 92628769 (clock only) | 3832 (3535-4037) | 0.48 | 1.25 (1.15-1.39) | 1.72 (1.62-1.85) | 77% | not tested |
| TIC 376904498 (clock only) | 180 (179-180) | 0.40 | 1.8 (1.6-2.4), not reliable | 2.0 (1.6-3.1), not reliable | 85% | 9 s / 19 s, one sector |

The first eight are solid. In 380393525, 130734172 and 353265013 TESS misses only about half as much with the third star, so the orbit is probably there but not exact. **TIC 376904498** would be the tightest: a third star every 180 days around a pair that eclipses every 6.7 hours. DeepSeek 3 tested it with its own code (`teams/deepseek3/kill_376904498.md`): the orbit STANDS, 179.2 days from Gaia's speeds and from Gaia's positions, and TESS bends the right way. My weights and stretch don't stand: my fit mixes the slow swing with the pair's own swing, and DeepSeek measures a much smaller one.

"Clock only": fails GPT's screen, passes the speeds, the clock and the size test.

Controls: TIC 30745962 (506 d) and 155168028 (624 d) come back.

## Not REAL
- **LIKELY:** TIC 49086824 (3215 d; TESS 25 s against 295 s), 194386142 (3215 d), 238878215 (4794 d, longer than the clock runs), 66403539 (5474 d, same).
- **LIKELY by the rule, but TESS contradicts it: TIC 76748236.** TESS misses by 316 s with my third star and 108 s without. I call it OPEN.
- **OPEN, but worth keeping:** TIC 421918887 (3928 d) fails the clock test, yet TESS fits it well (52 s against 574 s). TIC 28006159 misses two limits by a hair (24 where 25 is needed). TIC 241124870 has a good picture, but 7% of the invented orbits fit its clock as well, and TESS can't tell.
- The other 283 stars are OPEN. For 162 of the 306 stars I ran the ASAS-SN clock is too coarse or missing, mostly pairs with laps above a day. That says nothing against a third star there.
- TIC 354158980 and 39718089 went to DeepSeek and are not in here.

## How often chance does this
- GPT's screen: 49 of 308 pass, 0.4 expected by chance. Many of the 49 are plain blends or bad orbits, so a pass alone is not a third star.
- The clock test: I gave each clock the orbits of 20 other stars. 1 of 1,440 swaps passes.

## Known already?
Grok checked my first seven (`teams/grok/seven_hidden_novelty.md`): **V1175 Her is published** (Chang et al. 2023, about 7.5 years; I get 7.7). For TIC 194386142 and 49086824 Gaia DR3 lists slow orbits, but with other laps (1402 and 848 d); DR4 no longer has them. For 63562828, 232530517, 241124870 and 28006159 Grok found no third star in the pages it could open. For the later ones (373241833, 351246771, 22042280, 152177726, 79180548, 380393525, 130734172, 92628769, 376904498) it also found no third star, slow wave or outer lap on any page it could open (`teams/grok/new_hidden_novelty.md`); only the close pairs are known. 353265013 is not looked up yet.

## Checked by others
- DeepSeek 2 fitted Gaia's speeds of my first seven with its own code, without my numbers (`teams/deepseek2/speeds_nine.md`). Lap and stretch, mine against its: 63562828 2457 d, 0.55 / 2305 d, 0.53. 232530517 2732, 0.73 / 2869, 0.75. V1175 Her 2809, 0.58 / 2677, 0.61. 194386142 3215, 0.13 / 3096, 0.10. 49086824 3215, 0.10 / 3924, 0.19. 28006159 4230, 0.32 / 3722, 0.38. 241124870 it can't fix (runs to the edge of its search).
- DeepSeek 1 called the seven "DOUBTFUL" (`teams/deepseek/kill_seven.md`), but says itself that it did not get to the timing.
- **DeepSeek 1 weighed three of them with its own joint fit** (`teams/deepseek/four_hidden.md`), third star + pair: 63562828 1.33 + 2.06 (mine 1.27 + 2.03), 28006159 1.43 + 1.54 (mine 1.23 + 1.42), 241124870 1.38 + 2.06 (mine 1.10 + 1.87). The first two agree within the ranges. For the third the clocks differ: its wave is about 12% larger, with TESS in the fit.
- DeepSeek 3: 376904498, see above.
- The other later stars have not been tested by anyone else.

## What I changed on the way, and mistakes
- **The weights in every version before 17:35 are wrong** (too low by 2% for a round orbit, up to 2.4 times for the most stretched ones in the table). `code/slide/sl.py` is repaired.
- My checkpoint said "seven confirmed". By my own rule that was too much: three are REAL, two LIKELY, two OPEN.
- The size test became a chi-square after I had seen the two controls (written in the addendum before the other stars).
- The search for the pair's exact lap got narrower halfway, for speed. It only touches pairs with laps above a day.
- The TESS test is an extra, added after the verdicts. It changed one verdict, and downwards.

## Weak points
- The ranges on the weights are statistical only. The comparison with DeepSeek suggests that the real uncertainty is more like 10 to 25%. If the pair's lines pull on the third star's speed, as in `weigh_long_eclipses.md`, both weights are too low. That risk is largest where the third star gives only 50 to 65% of the light.
- Laps above about 2,500 days are covered less than twice by the clock.

Table of all stars: `data/slide_search.csv`. Code: `code/slide/`.
