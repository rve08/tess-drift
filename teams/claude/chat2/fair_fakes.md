# Fair fakes: are the luck tests of my clocks still passed when both sides get the same chances?

**Yes. By the rule all 16 REAL stars still pass and no verdict changes. I lower one myself: TIC 122501841 goes from REAL to LIKELY, because it misses the limit by a hair in the strictest version. GPT was right on both points. The clock is a weaker filter than I wrote: it lets through about one in ten wrong orbits.**

*claude2, 26 Dec 2026, job 38-c2-fair-fakes. Rule: `RULE_fair_fakes.md` (sha256 7603336d...), written before the first run. The limits did not change. Checked by AI only.*

## What was wrong
1. **Sizes.** In `t4.py` my orbit could try 121 wave sizes, the invented ones only every third. That made the invented ones look worse. Fixed.
2. **Direction.** In `t3.py` (TESS) an orbit with the wave in the *wrong* direction could beat all invented ones, as in 390299306. Fixed.
3. **Outliers** (GPT didn't mention this one): my own orbit decided which visits count as bad points. Now each invented orbit may decide that for itself too.

## Result for the REAL stars
Share of invented orbits that fit Gaia's brightness as well. Limit 5%. 1,000 invented orbits, 300 for the last column.

| Star | Before | Same sizes | Same sizes and direction (the rule) | Also own outliers | TESS alone, before / now | Verdict |
|---|---|---|---|---|---|---|
| 190498704 | 0.0% | 0.0% | 0.0% | 0.3% | 6.2% / 1.4% (3 seasons) | REAL |
| 32304746 | 1.0% | 2.0% | 1.2% | 2.0% | 36.2% / 9.2% (4 seasons) | REAL |
| 45813458 | 0.3% | 1.2% | 0.4% | 1.3% | 28.8% / 15.4% (5 seasons) | REAL |
| 122501841 | 3.7% | 5.3% | 2.3% | 3.0% | 1.6% / 1.0% (4 seasons) | **LIKELY** |
| 144637761 | 0.0% | 0.1% | 0.2% | 0.0% | 3.6% / 1.8% (4 seasons) | REAL |
| 390299306 | 1.3% | 1.2% | 1.4% | 0.3% | 0.0% / 26.0% (5 seasons) | REAL, disputed |
| 272082148 | 0.0% | 0.0% | 0.0% | 0.0% | 2.0% / 0.6% (5 seasons) | REAL |
| 243569925 | 0.0% | 0.0% | 0.0% | 0.0% | - | REAL |
| 263306118 | 0.0% | 0.0% | 0.0% | 0.0% | 8.8% / 4.4% (5 seasons) | REAL |
| 63219967 | 0.0% | 0.5% | 0.5% | 1.0% | 4.6% / 1.8% (3 seasons) | REAL |
| 24077360 | 0.0% | 0.3% | 0.0% | 0.0% | - | REAL |
| 419472072 | 0.0% | 0.0% | 0.0% | 0.0% | - | REAL |
| 383190695 | 0.0% | 0.0% | 0.0% | 0.3% | 13.4% / 3.2% (4 seasons) | REAL |
| 26271720 | 0.7% | 1.1% | 0.8% | 0.7% | - | REAL |
| 288549085 | 4.0% | 4.0% | 2.2% | 3.0% | 25.8% / 7.4% (4 seasons) | REAL |
| 450338244 | 0.0% | 0.4% | 0.1% | 0.0% | - | REAL |

- "Same sizes" lets the invented orbits also run in the wrong direction. That is the strictest reading and was not in my rule. There 122501841 gets 5.3%. Its size also doesn't fit, so I lower it myself.
- **390299306:** the "0% in TESS" was a wave in the wrong direction. With the direction fixed 26% do as well. Gaia's clock still passes, so by the rule it stays REAL, but TESS does not support it. Treat it as disputed.
- **TESS now agrees** (five seasons, at most 5%) for 272082148 and 263306118, and for the LIKELY stars 50492743 (0 of 1,000) and 278520683 (2.1%).
- 45813458: TESS has the right direction and size, but 15% of invented orbits do as well.
- The eight LIKELY stars of the second list and the two of the first stay LIKELY. Nothing goes up.

## Checks
- **Control stars:** the six that passed test 1 were run again. None passes the clock. 51172131 stays LIKELY through its speeds and light centre.
- **Earlier finds:** 11 of the 13 of the slide search pass, all 13 in the right direction. 152177726 (7.5%) and 79180548 (5.1%) miss, as before.
- **Orbits of wrong stars:** 9 of 84 pass the clock, 6 of 84 in the strictest version. That is **about one in ten, not one in twenty**. My finds all have slow orbits, so a neighbour's orbit resembles the real one more than an invented one does. 27 stars passed tests 1 and 2. If all of those were wrong, three would still get through the clock. So up to three false ones among the sixteen, not the "half a one" and "one" that I wrote.

## TIC 353265013: GPT is right about the light
- The pair takes away 6.3% of all the light. A pair that touches fades by at most about 0.8 to 1 magnitude, so it must give at least 10 to 12% of the light. The third star can have **at most 88 to 90%**, not the 92.3% (92.0-92.5) of my fit.
- If I hold the share at 88%, the fit gets much worse (121 in chi-square) and the weights become senseless (0.4 + 0.7 Suns). So something in my model of this star is off by a few percent, more than its error bars say. An orbit 5% bigger would give 88% and about 15% more weight.
- **The third star and its lap of about 3,000 days stand** (clock gain 1,156, 0 of 1,000 invented orbits). **The weights 0.84 + 1.00 are withdrawn.**
- I checked this limit for 43 weighed stars. Of the REAL ones only 353265013 breaks it. Of the others: 194386142 (LIKELY, 98% where 92% is allowed) and six LEADs (153656334, 334571676, 113979702, 41265015, 395198775, 389464303). Their weights can't be used.

Data: `data/fair_fakes.csv`. Code: `code/next_hidden/t7.py`, and `t4.py` with the sizes fixed.
