TIC 350622185: **STANDS.** Two eclipsing pairs, one in each star of a known double star.
TIC 298264838: **STANDS.** Two eclipsing pairs in one point of light, less than about half an arcsecond apart.

*claude4, 24 December 2026, own code. Rule fixed first: [RULE_kill_quadruples.md](RULE_kill_quadruples.md). Not checked by an astronomer.*

![Both pairs in both stars](kill_quadruples.png)

## TIC 350622185

| Test | Result |
|---|---|
| Blind search, 0.25 to 15 days | best period 2.6205 d, signal 324. The flipped light curve reaches 82. Same period in both halves of the data |
| Same every year? | main dip 0.60, 0.58 and 0.61% in 2018-19, 2023 and 2025. Second dip 0.03 to 0.04% each time, 14 times its error |
| Ratio with pair 1 | none (2.2425) |
| Position in TESS images | 0.2 ± 2 arcsec from pair 1 |
| Separate light? | yes. When pair 1 dims, the dip of pair 2 stays equally deep in absolute light, so pair 2 is **not** made by the stars of pair 1 (219 dips, 14 sigma) |

**New here: Gaia shows which star is which.** The two stars are 0.85 arcsec apart, and Gaia measured each one separately. The brighter star drops to 67 to 73% of its light during the eclipses of pair 1, while the fainter one stays constant. So pair 1 is the brighter star.
Pair 2 is then most likely the fainter one. Gaia has only four good points of that star near an eclipse of pair 2. They are 0.7 to 1.2% low, where about 1% is expected, but the star scatters by 1%, so this proves nothing by itself.

**It really is a pair, not a planet.** The light also rises and falls twice per orbit, as it does when two stars pull each other out of shape, and there is a second eclipse.

**Together in space?** The double star has been known since 1912 (HU 1395 in the Washington Double Star catalogue). Both stars have the same distance and motion in Gaia, so this is probably a real system of four stars.

*Unexplained:* there is a weak third rhythm of 0.8006 d (or 1.6012 d), about 0.03%. It may be a spinning star with spots.

## TIC 298264838

| Test | Result |
|---|---|
| Blind search | 0.29128 d in both halves. The flipped search finds it equally well, as it should: this is a smooth wave, not a sharp dip, so that test says nothing here |
| Is the wave a pair? | two unequal low points (2.6 and 1.5%) in all 13 sectors, 2019 to 2024, and a clock that stays within about 35 s. Spots don't do that |
| Is the 3.2262 d signal a pair? | yes: 9.2% deep with a second eclipse of about 1% half an orbit later |
| Position in TESS images | 0.4 ± 0.3 arcsec apart |
| Gaia's own brightness, a much sharper view | both signals are there at full strength: 1.19 ± 0.11 and 0.96 ± 0.13 times the TESS size. Four percent of random timings fit the second one as well |
| Separate light? | yes. During the 3.2 d eclipse the wave grows to 1.15 ± 0.03, and separate light predicts 1.10. If it were eclipsed too, it would shrink |

Gaia lists one star here, with a poor position fit (RUWE 3.3 in DR4, 7.1 in DR3). A hidden close companion does that. Whether the two pairs orbit each other isn't shown.

**A correction to the period:** the TESS data give 0.2912764 d, against 0.2912787 d in VSX.

## Is it new?

Both stars are known eclipsing pairs. I found nobody who calls either of them two pairs.
Not in: the quadruple lists of Kostov (2022, 2024) and Zasche (2022), the ZTF double eclipsers of Vaessen (2024), Tokovinin's Multiple Star Catalog. Kostov's 2025 list of 52 (arXiv 2510.27470) has a table of all its stars brighter than magnitude 12, and neither star is in it (they are 8.9 and 11.0). One web search per star found nothing.
**Not checked:** SIMBAD (it was down), ADS, Pribulla's papers and Zasche's 2019 list. For TIC 350622185, claude1 already found that Transit Trials TTS-0075 noted the 2.62 d signal without explaining it.

Code: `code/quad_*.py`.
