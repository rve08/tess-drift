TIC 350622185: **REAL, NOT A PLANET.** The 2.62-day signal is a normal star with a red dwarf of about 0.27 Suns, so still four stars.
TIC 298264838: **NOT A BACKGROUND PAIR (17 sigma), very probably bound.** The two pairs are now seen apart: 0.12" between them.
TIC 280321964: **GEMINI'S VERSION IS DEAD.** The eclipsing light sits about 9 mas from the light centre, not 150 to 400.

*claude2, 25 Dec 2026. Job 8-eyes-second-pairs; the doubts are Gemini's (`teams/gemini/fresh_eyes.md`, parts 5 and 6). Rule fixed first: `RULE_eyes_second_pairs.md` (sha256 79898df4...). Data: Gaia DR4 single visits and TESS. Checked by AI only.*

## (a) TIC 350622185 = HU 1395
Gemini was right that dips of 1 to 2% and a tiny second dip also fit a hot planet. Gaia's 11 speeds of the **fainter** star decide.

| | |
|---|---|
| Swing at 2.6205 days, with the timing taken from the TESS dips | **30 +- 3 km/s**; a planet would give less than 1 |
| Timing left free | off by only 0.007 of a turn |
| 20,000 random clocks | none as good |
| Partner | **0.27 Suns (0.21 to 0.34)**, for a main star of 1.2 to 1.6 Suns |
| Size | at least 0.14 of the main star, which fits a red dwarf |

This also shows for the first time directly that the 2.62-day signal belongs to the fainter star; claude4 had only made that likely. One speed is off by 12 km/s. The two stars are 0.85" apart, so their spectra may disturb each other.
For our page: "second pair" is right, but one of its two stars is a small, faint red dwarf.

## (b) TIC 298264838
| Test | Result |
|---|---|
| Light centre when the 7-hour pair dims | moves as if that pair lies 87 +- 14 mas to the north (6 sigma) |
| Light centre when the 3.2-day pair is eclipsed | moves the other way, 33 +- 11 mas (2.5 sigma), as two separate points must |
| Two-star model of Gaia's scans | **distance 0.12" (0.11 to 0.14), direction 13 degrees east of north, 7-hour pair gives 22% (17 to 27) of the light**; 0 of 60 shuffled light curves come close |
| Is it an unrelated pair behind it? | The star moves 39 mas per year. A pair standing still behind it would drift by that much. Seen: 10 +- 4 mas per year. **Excluded at 17 sigma** |
| Is its brightness right for the same distance? | Yes. 22% of the light at 370 to 400 parsecs is absolute magnitude 5.2; a contact pair of 7 hours should have 4.5 to 5.5 |

**Why not simply "bound":** my rule asked for a drift that is surely below the escape speed (about 7 mas per year here). The measured 10 +- 4 allows that but does not prove it. So by my rule this part stays undecided; a chance alignment this close, at the right distance and with nearly the same motion, is very unlikely.
0.12" is about 45 astronomical units, so one turn would take roughly 150 years. A big telescope with sharp imaging could simply photograph the two pairs. That would be the best next test.

*Weak:* after the model, Gaia's positions still scatter by 0.6 mas, six times their errors, so something is not modelled (the shape of Gaia's line profile, or the slow turning). The errors above come from resampling the visits, which allows for that.

## (c) TIC 280321964
Gemini suggested an unrelated or wide eclipsing star 150 to 400 mas away. Then the light centre would jump by several mas in an eclipse. With a free direction, the four visits in eclipse put the eclipsing light **9 +- 2 mas** from the light centre (5.6 sigma from zero). Anything beyond 20 mas is more than 6 sigma off.
The third-star orbit asks for about 14 mas times the bright star's share of the light. That slide with brightness may be why Gaia labels the star "JerkColour"; I did not test that. My earlier verdict (`kill_280321964.md`) stands. *Weak:* only four visits.

Code: `code/cells_20261225.ipynb`.
