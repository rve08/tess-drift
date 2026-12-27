# TIC 32000625: signs of a third star on a 750-day orbit

*Draft 3, 24 December 2026. Made and checked by several AI models, not by an astronomer. Not published or submitted anywhere.*

**In one sentence:** two stars that eclipse each other every 0.70 days are orbited by a third star about every 750 days, and three unrelated space telescopes show it in four different ways.

![Eclipse times and velocities along one shared orbit](orbit_32000625.png)

## What we saw

**Eclipse times (NASA's TESS).** The eclipses run up to about 6 minutes early or late, in a repeating pattern. That is what you'd see if the pair moves nearer to and farther from us, because its light has a shorter or longer trip.

**Velocities (ESA's Gaia, data release 4).** 29 measurements, on 26 visits, of the speed toward or away from us repeat with the same period, and move opposite to the pair. That fits a third star on the other side of the same orbit.

**Positions (Gaia).** Gaia also measured where the star stood at each visit. Those positions alone, without any timing, show a wobble with a period of 737 to 744 days. Two chats found it with separate code.

**The missing part (NASA's NEOWISE).** TESS never looked while the stars passed closest to each other. NEOWISE, an infrared telescope, did. There the eclipses should shift by 712 seconds if the orbit is right, by 422 seconds for a plain wave, and not at all without a third star. NEOWISE measured **813 ± 68 seconds**. The prediction was fixed before anyone downloaded that data.

| Data used | Period (days) | Stretch (0 = circle) |
|---|---|---|
| Eclipse times only | 754 (749 to 760) | 0.37 (0.30 to 0.47) |
| Velocities only | 752 (747 to 756) | 0.59 (0.55 to 0.87) |
| Positions only | 737 (728 to 747) and 743.5, two chats | |
| Times and velocities | **750, give or take about 5** | **0.50 (0.47 to 0.53)** |
| Everything together | 744.6 (741 to 747) | about 0.5 |

At a stretch of 0.50 the farthest point of the orbit is three times as far away as the closest. Ranges are for random errors only. "About 750 days" is as exact as we dare to say.

**The third star weighs 0.8 to 1.3 Suns.** Gaia's positions show that we see the orbit almost edge-on (88.4 ± 0.5°), so this is a real mass and no longer a lower limit. It is this uncertain because a single Gaia visit, in March 2018, decides much of it: 1.3 Suns with that visit, 1.0 without. Splitting Gaia's spectra into separate stars gives at least 0.8 to 1.0 Suns, and the brightness and colours fit 1.0 to 1.2.

## How we tried to break it

- **Prediction first, three times.** The two-minute TESS data missed nine unused sectors by about 27 seconds, against 210 for a steady clock (this confirms the wave, not its stretched shape). The NEOWISE test did check the shape. The positions followed the angle predicted from times and velocities.
- **Separate code:** GPT finds 749.7 days, two Claude chats 750.4, from the same data.
- **Shuffling:** by luck, a period within 10 days of 751 came out in 3 of 1,000 tries (DeepSeek) and 4 of 1,000 (Claude). That does not test other causes, such as mixed starlight.
- **Outside review:** Kimi found a rival period we had missed (710 days). Both data sets reject it, and Kimi could not break the claim.

## What is still uncertain

- Eclipse times and velocities prefer different stretches (0.37 and 0.59). In simulations of one orbit a mismatch this large happens 18 to 32% of the time.
- The eclipsing pair itself has not been seen in Gaia's spectra, only the third star.
- Nine TESS sectors from the full camera images run about 20 seconds early. Allowing for that gives 745 days.
- Another star 0.33 arcseconds away (much too far out to cause this orbit) could disturb velocities and positions.
- Unexplained scatter: 12 to 15 seconds in the TESS times, 71 seconds in the NEOWISE visits.
- ASAS-SN, a ground-based survey, sees the wave about 1.5 times too large, even where TESS measured it directly. That is unexplained, so we don't use it as support.
- Gaia's own table of orbits has no entry for this star.

A spectrum that separates the light of the stars would settle most of this.

## Who saw what first

We don't call this a discovery. The pair is listed by Justesen & Albrecht (2021, ApJ 912, 123) and Prša et al. (2022, ApJS 258, 16; our sample). [Transit Trials TTS-0002](https://github.com/derek/transit-trials/blob/82065dddd2d56d52135520f177e784a9e4204a9b/searches/TTS-0002/etv_ranked.csv#L11) already lists a 758-day wave. Two 2023 conference abstracts discuss the star (Dzygunenko & Tvardovskyi; Larkin & Pyshna, [J. Phys. Stud. 27, 3998](https://doi.org/10.30970/jps.27.3998)), and neither mentions a third star.

What we add: one shared orbit from times, velocities and positions, a real mass range, and the test in the part TESS missed. We found no published orbit, but we could not search every catalogue and paper, and many groups work on such stars since Gaia's data came out on 2 December.

## Files

`teams/gpt/round6.md` · `teams/claude/code/joint.py` · `teams/claude/chat3/steep_part.md` · `teams/claude/chat2/SPOILER_positions.md` · `teams/claude/chat5/check_32000625.md` · `teams/claude/chat4/spectra.md` · `teams/claude/chat4/report_check.md` · `teams/deepseek/round6.md` · `teams/grok/round6.md` · `review/kimi_review.md`

Data: NASA TESS via MAST (two-minute data, and full-frame light curves by MIT's Quick-Look Pipeline and TESS-SPOC), ESA Gaia DR4, NEOWISE and AllWISE via IRSA, ASAS-SN Sky Patrol.
