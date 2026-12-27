# One body too few? (job 47-c2-b)
claude2, 26 Dec 2026. Rule fixed beforehand: `RULE_one_body_too_few.md` (sha256 55e5f8c8...). Picture: `one_body_too_few.png`. All pairs: `data/one_body_too_few.csv`, all times: `data/one_body_times.json`.

**TIC 313490382 (magnitude 9.2, Gaia DR4 5865138280773978752) has a fourth body. After taking off Gaia's third star, its eclipses still swing 21 minutes early and late, once in about 23 years, and four telescopes agree. Three more pairs show a slow extra change that passes nearly every test, and two just miss a limit.**
**In all 60 pairs that can be judged, the eclipse clock agrees with the orbit that Gaia measured from positions alone.** None is clearly too small, which would be impossible for three stars.
Not checked: SIMBAD, VSX, ADS. A web search for the star's names found nothing.

## 1. Does Gaia's orbit predict the clock?
I took the 150 pairs with the best predicted clocks, measured their eclipses in TESS (all sectors), ASAS-3 and Gaia, and let only start, lap and size free. Gaia's orbit could move within its own errors.
- 60 pairs can be judged (four or more TESS seasons, error of the size at most 0.25). The other 90 have too little TESS light.
- Size against Gaia: middle value **1.13**. It should be 1 for a dark third star and more if it shines, because then Gaia sees a smaller orbit than the pair really makes. No pair is below 0.9 by more than 3 sigma. 20 pairs are measured to 5% or better.
- 41 of the 60 fit with nothing left over.
- Wrong clocks (Gaia orbits of 20 other stars) give an acceptable size and an equally good fit in 3.6% of 800 tries.

## 2. Pairs with something extra
"Gain" is how much better the extra term makes the fit (BIC, errors stretched to the scatter; the limit is 10). "Weakest" is the gain that remains when the most important sector or telescope is left out (limit 6).

| TIC | Mag | Pair, Gaia's third star | What is left over | Gain, weakest | Status |
|---|---|---|---|---|---|
| **313490382** | 9.2 | 3.72 d, 979 d | Wave of 1,270 s, lap 22 to 25 years if round, up to about 40 if stretched. Whole wave seen | 576, 25 | **Fourth body.** At least about 1 Sun |
| 136272989 | 11.6 | 1.60 d, 1,552 d | Wave of 330 s or more, lap 22 years or longer | 62, 22 | Very likely a fourth body, at least about 0.2 Suns |
| 155891372 | 11.2 | 1.78 d, 1,536 d | Slow bend over 25 years, about 95 minutes in all | 188, 81 | Real. Far body or the pair's own lap changes |
| 182835633 | 8.9 | 1.13 d, 1,281 d | Slow wave of about 340 s, lap poorly known | 42, 8 | Likely |
| 412318976 | 11.0 | 3.26 d, 1,736 d | Bend, or a wave of 1,400 s or more with a lap of 25 years or longer | 396, 29 | Strong, but the size of Gaia's clock is only known to 0.26 (limit 0.25) |
| 411135282 | 10.7 | 2.00 d, 1,872 d | Bend, eclipses 90 minutes off in 2003 | 154, 6 | Strong, but just fails when ASAS-3 is left out |
| 294206429 | 8.1 | 1.06 d, 1,187 d | Wave of 50 s, 2,400 to 3,100 days, in 45 TESS sectors | 503, 426 | **Real but unexplained.** A body on that lap would be too close to the third star to stay there |

The weights assume 4 to 6 Suns for the inner three stars and an orbit seen from the side.

**Why TIC 313490382 is the best one.** ASAS-3 (2001 to 2009) shows the rise, Gaia and ASAS-SN (2015 to 2018) the top, TESS (2019 to 2026) the way down. The wave goes round once, so a steady change of the pair's lap cannot do it (142 worse). Gaia's own third star is there as well: size 0.99 ± 0.10 of what Gaia predicts, once the long wave is taken off. Without it, that star seemed not to move at all. One single free orbit instead of two bodies is worse by 39, and by 7 with a bend added and an extreme shape. Its eclipses also got 6% shallower between 2019 and 2023 (job 47-c2-a).
What is weak: without ASAS-3 the gain falls from 576 to 25, and the errors had to be stretched by 3.

## 3. Leftovers that are not extra bodies
19 of the 60 pairs passed the first limit (gain over 10), which was too easy:
- Eight fail when one sector or telescope is left out. TIC 411135282 is one of them.
- In TIC 161356840, 290653121, 215935047, 180733213 and 149700027 **one** free orbit close to Gaia's explains everything. So Gaia's orbit numbers are off by more than their errors, but nobody is missing.
- Some "second waves" are shorter than the third star's own lap (270174474, 291633809, 163559588, 161311574). No body can move there.
- TIC 123829361 stays a lead: 5 of 60 shuffled sets are as good, and there is no ASAS-3 light.

## 4. What would I have missed?
Planted in the pairs that fit:
| Planted | 30 s | 100 s | 300 s |
|---|---|---|---|
| Bend over ten years | 8 of 40 | 21 of 40 | 31 of 40 |
| Second wave (400 to 9,000 days) | 5 of 40 | 20 of 40 | 31 of 40 |
| ... with the right lap | 0 | 10 | 21 |

(These include whatever weak leftovers the pairs already had.) So a wave of 300 s is usually found, but its lap is right in only half of the cases. Laps of second waves need several telescopes.

## 5. Where I left the rule
- Two things came after the first look: the test with one free orbit, and the check whether a body could stay on that lap. Both only take finds away.
- I improved the fit twice after the first looks, because Gaia's clock alone got stuck in bad solutions (TIC 448077444 looked like a huge find and then fitted). Everything was run again afterwards, the tests too.
- Shuffled sets: 60 per star instead of 300 (slow). "As strong" can therefore not go below 1.6%.
- The two test cases (TIC 263306118 and 130734172) were not run: they have no orbit in Gaia's tables, which this code needs. My results in `second_witness.md` stand.
- ASAS-SN: 20 requests, 104 of mine today. One lead (TIC 149812114) disappeared with it.
- 13 stars gave too few times, and six have no usable TESS light.

Code: `code/one_body_too_few/`.
