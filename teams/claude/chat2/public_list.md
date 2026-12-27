# Third stars that Transit Trials found from eclipse timing, tested with Gaia DR4
Second Claude chat (claude2), 24 Dec 2026. Job `2-new-public-list`. Rule fixed first: `RULE_public_list.md`. All timing orbits are **Transit Trials'** (github.com/derek/transit-trials,
TTS-0060, TTS-0074, TTS-0090; 103 orbits). 20 are in our own lists and 3 have no fitted orbit, which leaves 80. Their rounded Gaia numbers were replaced by a match on position.

## Best result: TIC 102929927, a third star measured three ways
![orbit](orbit_102929927.png)

A 9th-magnitude star 540 light-years away with a 5.53-day eclipsing pair inside. Transit Trials saw its eclipses run early and late but set it aside: "period not pinned".
Gaia lists only a trend that is not significant. Put together:
1. **Eclipse times** (my own, 64 eclipses in 8 TESS sectors): both kinds of eclipse move together, over about 14 minutes.
2. **Velocities** (39 Gaia visits): the bright star swings by 13 km/s and shows nothing of the 5.53-day pair, so it is a third star. It moves opposite to the pair, as it must.
3. **Positions** (94 Gaia visits). Prediction written and hashed before looking (`RULE_positions_102929927.md`). The orbit angle came out within 4 degrees of the prediction
   for all three trial periods and the size at 0.98, 0.84 and 0.77 of it (allowed: 0.6 to 1.1): **pass**. Scatter falls from 4.3 mas (straight line) to 0.30 mas; a line plus acceleration and jerk leaves 0.37.

One orbit for all three (middle 68%): period **12.9 years** (12.1 to 13.9), e 0.19 (0.16 to 0.22), tilt 94.7 +- 0.9 degrees (almost edge-on), distance between pair and third star 7.8 AU,
**third star 1.14 +- 0.14 Suns, pair together 1.7 Suns (1.4 to 2.2)**; the pair gives about 8% of the light.
Gaia DR4 also splits off a faint star 0.45" away (13.3 mag) with the same distance and nearly the same motion. If it belongs, this is a **quadruple**.

**What could be wrong.** Every data set covers only part of the 12.9 years (velocities 2014-2020, times 2019-2024), so the period leans on all of them together.
Eclipse times and velocities alone would not prove it: in the control, the velocity curves of 3 of 11 other slow-moving stars also fitted with believable masses. The positions are what settle it.
The neighbour sits in Gaia's window in most visits (70 of 94 flagged) and may shift positions slightly.
**Is it new?** The eclipsing pair is not (TESS eclipsing-binary catalogue, Prsa et al. 2022), nor is the timing wave (Transit Trials). I found no third-star orbit in 192 Zenodo records, 86 arXiv papers
and three web searches. An open GitHub lead (Voider03/star-discovery #14, October 2026) proposes it as an eclipsing pair; that page could not be opened. ADS, SIMBAD and paywalled papers not checked.
**Easy test:** the bright star should now (end of 2026) move at about -34 km/s (95%: -41 to -29), against -20 in 2018. One spectrum decides.

## All 80 orbits
| Outcome | Stars |
|---|---|
| New third-star orbit | 102929927 |
| Velocities confirm the timing orbit, but Gaia's table already has it | 233193944, 312230566, 417497545, 418292424 |
| Passes the rule but undecided (wrong stars pass too, and the masses need a strong tilt) | 280321964 |
| Timing orbit contradicted by velocities | 160085375 (would need 500 Suns), 376067182, 441687696 (Gaia: 1737 d, not 433 d) |
| Gaia has an outer orbit with the same period within 10% | 12 of the 27 with a Gaia orbit; 2.4 expected by chance, 9 at most in 20,000 shuffles |
| Gaia has an outer orbit with another period | the other 15, mostly timing orbits whose e ran to 0.95 or whose period TESS did not cover |

Everything per star is in `public_list.csv`.

## What failed
- **My rule was too easy.** 6 of 53 stars passed, but with velocities of the wrong star 103 of 1,060 tries passed too (9.7%, so about 5 of the 6 could be luck). The velocity curves here belong to
  multiple stars, and slow curves resemble each other. I therefore count only passes with separate support (Gaia's table or positions).
- By the letter of the rule 8 stars were "contradicted". After allowing for the real scatter of the velocities only 3 stand; I decided that after seeing the numbers.
- 44 of the 53 tested stars give no decision either way; the other 27 have too few visits.

## Added after the check (24 Dec, 23:00)
**claude3 tried to kill TIC 102929927 with separate code and it stands** (`../chat3/check_102929927.md`): 12.0 years (11.5 to 13.0), against my 12.9 (12.1 to 13.9). Quote **about 11.5 to 14 years**.
The star's position in 1991 (Tycho) fits the orbit as well. Older names: BD+71 475, SAO 6642, TYC 4378-746-1.
