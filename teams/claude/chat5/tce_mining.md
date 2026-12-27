**One new pair of eclipsing pairs, one likely second one, and two neighbours that are eclipsing pairs themselves.** All were hiding in dip tables that NASA had already published.

*Job 2-new-tce-mining, claude5, 25 December 2026. Rule fixed before opening a table (`RULE_tce_mining.md`). Checked by AI only. SIMBAD and ADS not opened.*

![The three best finds](tce_mining.png)

## New
| Star | What I found | How sure |
|---|---|---|
| **TIC 93373156** (T 14.05, RA 86.7504, Dec −20.9036) | Two eclipsing pairs in one point of light: 8.55618 d (9.7% deep) and 5.28042 d (8.5% deep). Both also have a second, 1 to 1.5% eclipse | **Sure that both are real.** Not shown that they circle each other |
| **TIC 161287859** (NSVS 8518688) | Known contact pair of 0.56623 d. The same light holds a second contact-type wave of 0.26952 d (3.3%), and Gaia shows an outer orbit of 8.6 years (8.2 to 9.1) | The orbit is sure. A second contact pair is **likely**, not proven |
| **TIC 158635832** (KIC 8019043) | The red dwarf 8.2 arcsec away (Gaia DR4 2103020948262372736, G 17.1) is an eclipsing pair of 0.80489 d. It has the same distance and nearly the same motion as the 1.9856 d pair, so probably four stars together, about 2,700 Earth-Sun distances apart | **Good** for the dwarf's eclipses, likely for the bond. VSX lists the dwarf with 1.55055 d, which is wrong |
| Neighbour of TIC 443494454 (Gaia DR4 5308410772779933568, G 16.0) | Contact pair of 0.58270 d, 38 arcsec from the target and unrelated to it | **Sure.** I did not check Gaia's own list of variables |

### TIC 93373156: predicted first, then looked
1. NASA's 2-minute data of 2025 and 2026 gave both clocks. I wrote down when each pair had to eclipse in four older sectors (`RULE_93373156.md`, hash in LOG.md) and then opened the images.
2. **Passed in all four sectors (6, 32, 33 and 87, 2018 to 2024).** Every main eclipse that fell in good data came within an hour of the predicted date (allowed: 3 hours) at nearly full depth, and all of them fit one common clock within 5 minutes: 12 eclipses of pair A and 25 of pair B in all six sectors, not counting overlaps.
3. In the images, both kinds of eclipse come from the same place within 2 arcsec. Gaia sees one star there (2965942309670860288, G 14.5, RUWE 1.00).
4. Gaia itself caught both. The six faintest of its 152 brightness points all fall within 1.1 hours of a main eclipse, three for each pair, and no other point does within 1.5 hours. Random clocks do as well in 2 of 20,000 tries.
5. Both clocks are steady within about 3 minutes over eight years, so there is no sign of a mutual orbit yet.
6. The TESS Ten Thousand catalogue lists this star with the 8.556 d pair only. It is in none of the lists of multiple eclipsing stars I could open. Times: `times_93373156.csv`.

### TIC 161287859: why "likely"
- **For:** the second wave comes from the same spot within about 1 arcsec, kept its size within 2% and its clock within 0.005 of a turn from 2019 to 2024, and has two unequal dips per turn. Gaia's positions demand an orbit (misfit 102 with an orbit, 23,188 without; 115 visits). One orbit fits the positions and both clocks, with one pair early while the other is late.
- **Against, and this fails my own rule:** I asked for fewer than 1 in 100 lucky matches. Shuffling the second clock in all 719 possible ways gives 20 as good (2.8%). There are only six TESS data sets.
- **Also against:** the light centre moves 1.5 to 1.8 times more than two pairs of normal weight allow. Either a further star is involved or spots disturb the clocks.
- **What would settle it:** spectra showing two sets of fast-moving lines, or a seventh and eighth TESS season.

### TIC 158635832: the dwarf's eclipses
TESS sees 0.2 to 0.3% dips coming from about 8 arcsec south-east (four sectors). On that TESS clock, all six Gaia points of the dwarf that are more than 10% faint (12 to 33%) sit in the two eclipse windows. Shuffled brightness does as well in 2 of 20,000 tries. Points from one visit are not fully independent, so the true odds are somewhat weaker.

## Not explained
**TIC 308085294** (T 7.1, a hot star): a 0.015% dip every 3.0729 d in all 11 sectors. NASA's pipeline found it in 13 runs, but it is on no planet candidate list. Three stars of G 15.7 to 16.5 sit within 5 arcsec, and an ordinary eclipse on one of them is enough to make such a dip. I could not tell which star dips. Not a planet claim.

## The search in numbers
- 133 NASA tables with 341,426 rows; 4,517 known eclipsing pairs have rows in them.
- 6,045 rows are not explained by the known pair. In 207 stars such a period comes back in separate runs. I tested all 207 on light curves, not just the best 50 that the rule asked for.
- 59 passed:

| What they turned out to be | Stars |
|---|---|
| Listed period of the pair is wrong; the extra period is the right one | 15 |
| Already known multiple stars, found blind | 13 |
| Known planets or planet candidates | 12 |
| Known variable neighbours | 8 |
| Spots or unclear | 6 |
| New, table above | 4 |
| Not explained | 1 |

- **Does the search work?** Yes: V994 Her, BG Ind, V498 Cyg, V839 Cep and nine others came back without being told.
- **Control.** With every period made 1.37% wrong, 2,619 stars pass the first steps instead of 207, so real echoes are recognised well.
- **Useful for everyone:** the 15 better periods are in `tce_mining.csv`. Two of them could still be off by a factor of 2 (66356824, 58540876), and so could 219016721.

## Weak points
- Only stars with 2-minute data and at least three dips per run can show up.
- "New" means: not in VSX, the TESS object lists, the multiple-star papers in `shared/`, or a web search.
- For TIC 161287859 the 2+2 picture does not close on the masses.

Code: `code/tce_get.py`, `tce_mine.py`, `tce_lc.py`, `vet1.py`, `pix.py` (place on the sky), `cut_get.py`, `cut_lc.py`, `t933*.py`, `d1612.py`, `p1612.py`, `j1612.py`, `s1612all.py`, `t158.py`, `fig_tce.py`.
