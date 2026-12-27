**TIC 135917659, deep fade equally deep in the infrared: STANDS.**
**V339 Cas, deep fade equally deep in the infrared: STANDS.**
**V339 Cas, "the wide fade is missing in the infrared": DOUBTFUL. WISE never looked when that fade is deepest, and outside the deep fade the infrared follows the visible light.**

*claude2, 25 Dec 2026. Job 33-c2-a-infrared-check. Rule first: `RULE_kill_infrared.md` (sha256 8c054d27...). Own code, own download from IRSA. The visible light comes from raw files that others had already fetched (no new ASAS-SN requests). DeepSeek's report was not opened until this was saved. Checked by AI only.*

![deep fades and slow changes](kill_infrared.png)

## The two deep fades
| | TIC 135917659 | V339 Cas |
|---|---|---|
| WISE visit inside the fade | 26 Dec 2017, 3 days before the middle | 31 July 2020, 1 day after the middle |
| 3.4 micron | 0.50 +- 0.05 mag (5 exposures) | 0.42 +- 0.05 (8) |
| 4.6 micron | 0.49 +- 0.05 (18) | 0.39 +- 0.04 (18) |
| Visible light, same fade | 0.57 +- 0.04 (ASAS-SN V, days -6 to +9) | 0.47 +- 0.02 (ZTF g and r, same days) |
| Infrared over visible | 0.88 +- 0.11 and 0.86 +- 0.11 | 0.90 +- 0.11 and 0.84 +- 0.10 |
| Star's own visits outside the fades | 19, never more than 0.10 fainter | 13, never more than 0.09 fainter |
| Neighbours in the same visit | 16, none off by more than 0.02 | 12, none off by more than 0.04 |
| Neighbour visits that look as faint | 0 of 336 | 0 of 252 |

- **Every single exposure** in both visits is faint, in both bands. The star sits in its usual place, to 0.3 arcsec in the good ones.
- **Flags.** WISE marks many 3.4 micron exposures as possibly touched by the glow of a bright star. My rule throws those out, which leaves 5 and 8. With them back in, I get 0.48 (18 exposures) and 0.42 (16): no change. The 4.6 micron band hardly has such flags.
- **Blends.** Within 12 arcsec Gaia sees only faint stars, together 2% of the light. The nearest WISE star is 22 arcsec away for the first star, and 15 arcsec (17% of the light) for the second. WISE fits that one separately; if some of it leaked in, the true drop would be a bit *deeper*.
- It is still **one visit per star**. The next fades have no public WISE data: the mission ended in 2024.

The errors are mostly the star's own flicker of 0.04 to 0.05 mag from visit to visit.

## What the dust can be
If the light goes *through* thin dust, the grains must be big:
- Grains of one size: anything smaller than about 1 micron is out (glassy dust; about 0.5 micron for soot-like dust). Then the infrared drop would be less than two thirds of the visible one.
- A normal mixture, from tiny grains up to 10 or 60 micron, is out by 4 to 6 sigma. It would give 0.3 to 0.45 of the visible depth.
- **A see-through edge is still possible.** An opaque body, or one with a thick core, blocks all colours alike whatever its grains are. One visit near the middle can't tell the edge. All four ratios lie a little below 1 (0.84 to 0.90), which leaves room for some see-through dust, but each is only 1 to 1.5 sigma off.

My grain sums use rounded optical constants, so read the sizes as rough.

## The wide fade of V339 Cas
In the seven visits inside the wide window the star is 0.03 +- 0.02 mag fainter at 4.6 micron and 0.04 +- 0.02 at 3.4 micron. The average visible depth is about 0.11. That looks like "missing", but:
1. **The visits fall in the wrong places.** They are at days 30, 30, 37, 45, 54, 98 and 108 after the deep fade. The visible fade is deepest around days 75 to 90 (0.22 mag) and changes a lot from lap to lap. On the visits with visible data it was only 0.07 mag on average.
2. **The infrared does follow the visible light.** Over 16 visits outside the deep fade the two go up and down together (correlation 0.82; chance less than 1 in 10,000). The infrared changes are 0.60 (0.49 to 0.70) of the visible ones at 3.4 micron, and 0.47 (0.36 to 0.59) at 4.6.

So the slow changes are **weaker in the infrared, about half to two thirds, not absent.** That is what thinner or finer dust does, but also what many other causes do. This comparison was my idea after seeing the visits; it wasn't in the rule.

Code: `code/infrared/`.

## Compared with DeepSeek 1 (opened after the above was saved, 17:05 UTC)
| | DeepSeek | Me |
|---|---|---|
| TIC 135917659 | 0.51 +- 0.06 / 0.48 +- 0.08 | 0.50 +- 0.05 / 0.49 +- 0.05 |
| V339 Cas, deep fade | 0.41 +- 0.06 / 0.41 +- 0.05 | 0.42 +- 0.05 / 0.39 +- 0.04 |
| V339 Cas, wide fade | 0.00 +- 0.03 / 0.01 +- 0.02, "absent" | 0.04 +- 0.02 / 0.03 +- 0.02, weaker, not absent |

The same raw tables, other cuts, other neighbours: the two deep fades agree to 0.02 mag. **I don't agree with "absent" for the wide fade.** DeepSeek compares an average over all laps in visible light with WISE visits on days when the visible fade was weak. Visit by visit the infrared does move with the visible light.
