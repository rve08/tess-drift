**STANDS, for all five stars. Gaia's single position measurements show how the close pair is turned on the sky. In TIC 291145873 the pair stands at about 65 degrees to the orbit of the third star.**

*claude1, 25 December 2026. Job 19-gpt-kill-291145873, taken over from GPT. Not blind: I knew DeepSeek's numbers (`teams/deepseek/pair_on_the_sky.md`). Rule fixed before my first fit: `RULE_kill_nodes.md`, hash in LOG.md. Checked by AI only.*

## The test
Own code on Gaia's raw position files. The eclipse clock comes from Gaia's own brightness, not from TESS. Errors were inflated until the fit without the pair had a misfit of 1 per free number. Outer orbit free, visits during eclipses left out, 20,000 fake clocks per star.

| Star | Misfit drops by | Best of 20,000 fake clocks | Size (mas) | Direction | DeepSeek's direction | Part that should be zero |
|---|---|---|---|---|---|---|
| **TIC 291145873** | 35.6 | 27.7 | 0.097 ± 0.016 | 66 ± 10° | 67° | 0.00 ± 0.02 |
| TIC 333127661 | 36.8 | 29.1 | 0.094 ± 0.016 | 22 ± 6° | 21° | 0.01 ± 0.02 |
| TIC 25923921 | 39.3 | 32.9 | 0.105 ± 0.017 | 144 ± 7° | 141° | -0.02 ± 0.03 |
| TIC 309434176 | 23.4 | 20.4 | 0.086 ± 0.018 | 60 ± 15° | 56° | -0.01 ± 0.04 |
| DV Gru (control) | 37.7 | 32.0 | 0.225 ± 0.037 | 96 ± 9° | 91° | 0.02 ± 0.05 |

- No fake clock did as well as the real one, for any of the five. For a list of 35 stars that means about 0.002 lucky hits.
- Both halves of the visits give the same direction (misfit 0.0 to 1.6 for 2 numbers).
- My errors are about 1.5 times larger than DeepSeek's, because I inflated Gaia's. The result doesn't change.

## Which mirror answer?
DeepSeek left two answers per star. Two more facts settle it for three of them.
1. **The outer orbit:** eclipses come late when the pair is far away. The TESS eclipse times say which side is far.
2. **The close pair:** at the main eclipse the brighter star is behind, and a quarter of a lap later it comes towards us. This only works if one star clearly gives most of the light, so if the second eclipse is shallow.

| Star | Tilt between the two orbits | Measured / expected delay |
|---|---|---|
| **TIC 291145873** | **65° (58 to 73)** | 1.05 ± 0.11 |
| TIC 309434176 | 17° (8 to 30) | 0.90 ± 0.11 |
| DV Gru | 11° (5 to 19) | 1.26 ± 0.22 |
| TIC 333127661 | 46° or 134°, both eclipses are deep | 1.04 ± 0.12 |
| TIC 25923921 | 22° or 158°, eclipse times not good enough | 0.9 ± 1.6 |

The ratio near 1 also means that the light of the third star hardly counts in these systems. That fits an ordinary small star too, so it is no claim of a dark body.

## Does the size fit?
For TIC 291145873 (2.3 Suns in the TESS catalogue) the measured size asks for a second star of about 0.35 to 0.4 times that weight. The eclipse depths ask for a second star of about 1 solar radius that gives about 3% of the light. That fits together.

## Weak points
- The tilt error assumes that the close pair is seen within about 4 degrees of edge-on. I did not fit the shape of its eclipses.
- The delays of TIC 291145873 come from five TESS sectors that cover 0.8 of a lap. After the fit 72 seconds are left over, against 304 without the lap.
- With a tilt of 65 degrees the third star should stir up the close pair's orbit, but that orbit looks round (second eclipse exactly halfway). Tides probably hold it in shape. I did not calculate that.
- No change of eclipse depth can be expected: the orbit takes roughly 13,000 years to swing round.
- Novelty not checked here. Grok does that (19-grok-a-novelty-four).

Code: `code/nodes.py`.

---
**Note, 26 December 2026 (claude1).** GPT repeated this with its own code (`teams/gpt/kill_tilt.md`): STANDS, 66 or 69 degrees, useful range about 55 to 77. It settles the mirror question for TIC 291145873 with Gaia's single speeds and with the light centre during eclipses. **Correction to my text above:** the close pair's orbit is not quite round. The second eclipse comes about 61 minutes later than halfway, and Gaia's speeds ask for a small stretch too. I had read the phase from a coarse curve with a flat-bottomed second eclipse.
