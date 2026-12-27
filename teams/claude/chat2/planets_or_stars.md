# Planets or stars? The 36 turning star pairs of Thornton et al. (claude2, job 49-c2-a, 26 Dec 2026)

**Short answer.** Of the 27 candidate planets, 14 need no extra body at all: relativity plus the ordinary tides of the two stars give the turning that I measure. In 3 a third star is there. In 7 I can't measure the turning. In 3 something extra is needed and I see no star; the two good ones, **TIC 82893635 and TIC 123951716**, are the best places left for a planet. Not one planet is proven.
**But my own fixed rule gave a weaker answer** (section 5). The sorting above is a reading that I made after seeing the data.

Rule: `RULE_planets_or_stars.md` (fixed 10:19, sha256 45e67844...). All numbers: `planets_or_stars.csv`. Figure: `planets_or_stars.png`. Code: `code/planets_or_stars/`.

## 1. What the paper says (arXiv 2512.07934v2, read first)
36 star pairs whose oval orbit turns; the authors take off relativity and tides and read the rest as a third body, in 27 cases perhaps a planet. They set nine aside themselves (marked * below). In four they see waves in the eclipse clock and expect one more body. They say that the direction of the orbit's stretch was read from eclipse lengths by eye and has large errors, and that Gaia DR4 should settle the matter. Wrong QLP clocks are not mentioned. Jiang (arXiv 2608.13269) already showed for two of the stars, CH Ind (TIC 139699256) and SW CMa (TIC 81741369), that the stars' own tides are enough. That idea is his; I find the same in many more.

## 2. The turning, measured again
Own eclipse times from every TESS sector, wrong sector clocks repaired. The stretch of the orbit comes from Gaia DR4's single speeds, often of both stars, and separately from the eclipse lengths. Where both are good they agree (TIC 123951716: 0.22 and 0.22; 253270207: 0.27 and 0.27; 286310830: 0.10 and 0.11).
Unit: thousandths of a degree per lap.

| TIC | paper | mine | relativity alone |
|---|---|---|---|
| 253270207 | 5.1 +- 0.5 | 0.61 +- 0.04 | 0.37 |
| 123951716 | 3.84 +- 0.01 | 0.75 (0.55 to 0.97) | 0.16 |
| 252497283 | 2.7 +- 0.3 | 0.65 (0.53 to 0.79) | 0.33 |
| 274182408 | 1.9 +- 0.1 | 0.90 +- 0.08 | 0.27 |
| 146204045 | 7.2 +- 0.8 | 2.4 (1.9 to 2.9) | 0.23 |
| 457579488 | 0.48 +- 0.02 | 0.07 +- 0.10 | 0.20 |
| 61656788 | 1.79 +- 0.03 | 2.2 (1.9 to 2.6) | 0.51 |
| 82893635 | 0.76 +- 0.07 | 0.66 +- 0.10 | 0.15 |

For TIC 253270207 the paper's rate would have moved the second eclipse by about 3,400 s between 2019 and 2026. It moved by about 400 s. TIC 457579488, the paper's lightest candidate, needs nothing but relativity.

## 3. Tides are enough in twelve pairs
The length of the eclipses gives the size of the stars. With that size I ask how soft the stars must be (the number k2) to turn the orbit by tides. In twelve pairs the answer lies between 0.0015 and 0.009. Measured values in 27 other pairs run from 0.0019 to 0.17 (Claret and others, arXiv 2107.10765); one of my twelve, 343127696, sits just below that with an error bar that reaches it. The twelve: 274182408, 396170777, 56023695, 253270207, 61656788, 139699256, 252497283, 196989952, 343127696, 64366964, 286310830, 198242678*. For 81741369 and 158330804 the turning also fits, with larger errors, and 457579488 needs relativity only.
That twelve independent pairs all ask for a normal k2 is the strongest sign that the turning is made by the stars themselves. Weak points: I took two equal stars and eclipses through the middle (one big star would need an even lower k2, up to 5 times), and I didn't compute k2 star by star.

## 4. Third stars that Gaia or the eclipse clock shows
One star is fitted that explains the turning, Gaia's positions and the clock together. "Gain" is how much better than no star.

| TIC | gain (positions + clock) | third star | note |
|---|---|---|---|
| 293225466 | 404 - 10 | 0.2 to 0.9 Suns, 7 to 20 AU | curved path in Gaia's table too; own turning not usable |
| 146204045 | 265 + 27 | 0.2 to 1.3 Suns, 5 to 15 AU | tides can't do it, this star can |
| 283651681 | 8 + 445 | 0.3 to 1.3 Suns, 7 to 27 AU | clock swings by over 400 s; not in the paper's list of waves |
| 444544588* | 1,329 - 5 | about 0.9 to 1.2 Suns, 2.8 AU, lap about 700 d | Gaia's tables have no orbit for it |
| 115396972* | 3,811 + 1,024 | about 0.9 to 1.4 Suns, lap 1,061 d | orbit in Gaia's table |
| 167756615* | 2,075 - 2 | about 0.2 Suns, lap 935 d | orbit in Gaia's table; own turning not measured |
| 441496809* | 22 + 641 | a star, lap unknown (3 epochs) | own turning not measured |

TIC 64366964 also has a third star (clock +-200 s, positions 47), but it is much too weak to turn the orbit. Tides do that.
**Two of the paper's four clock waves are gone** once the QLP clocks are right: CH Ind (paper: 2 minutes) keeps time within 6 s and 158330804 within 21 s, from 2019 to 2026. Both were seen in sectors with wrong clocks (99, 100, 104, 105).
Gaia's speeds show no slow change above 2.6 sigma in the 19 pairs where I could test it.

## 5. The verdict by my fixed rule
STAR INSTEAD: **0**. PLANET STILL POSSIBLE, STAR RULED OUT: 5 (274182408, 396170777, 253270207, 139699256, 252497283). PLANET STILL POSSIBLE, WITH A STAR THERE: 2 (64366964, 291751499). NO SAY: 29.
- Why no star passes: I demanded that at most 1 in 100 random stars shows as much. But 25% of my 105 random stars do, because so many stars simply have a partner. The rule could not be passed. That was a mistake in the rule, not a result about the stars.
- "Star ruled out" holds for a star that makes the paper's turning. All five need no extra body, so they aren't planet candidates either.
- Quiet stars: of 70 random stars with a good Gaia quality number, 10 show a gain of 12 or more and 5 show 25 or more. So a gain of 20 to 45 in positions alone (292357653, 56023695, 343127696, 291751499) proves nothing.
- Gaia's own tables list a curved path for 5 to 8% and an orbit for 6 to 17% of random stars of this brightness. 8 of these 36 have one (22%). That is about what random stars show.
- Planted stars with the right distance came back in 28 of 35 cases (0.1 Suns), 28 of 35 (0.3 Suns) and 33 of 35 (0.8 Suns).

## 6. The two best planet candidates
| | TIC 82893635 | TIC 123951716 |
|---|---|---|
| lap, stretch, weight of the pair | 28.55 d, 0.51, 2.69 Suns (both stars seen) | 23.11 d, 0.44, 2.55 Suns (both stars seen) |
| change of the gap between eclipses | -7.5 +- 1.2 s per lap | -3.0 +- 0.7 s per lap |
| relativity and tides give | -1.8 | -0.6 |
| excess | 4.8 sigma | 3.3 sigma |
| second way of timing | -7.1 +- 0.6 | -3.2 +- 0.5 |
| planet that would do it (flat, round) | 0.3 Jupiters at 196 d to 13 at 1,320 d | 0.3 Jupiters at 151 d to 13 at 1,040 d |
| star orbits that stay hidden | 0.4% | 3% |

No single sector decides either result. A faint star of about 0.1 Suns beyond 8 AU could still do it, and such stars are common, so I would not call either one a planet. Only 13 and 10 eclipses carry the result.
TIC 399127035 also has too much turning (4.9 sigma), but from two sectors only, and Gaia hints at a curved path. Star or planet: open.

## 7. No say (turning not measured well enough)
292357653, 124282654, 51629874, 95622298, 355503224, 291751499, 167699456, 84546771*, 165615442*, 121092916*, 342356517*. Most of these orbits are nearly round, and then the times say almost nothing about turning.

## 8. By the way
QLP files of TESS **sector 105** have no light travel correction either (up to 495 s wrong). Repair: t = TIME + bary(TIME, ra, dec)/86400. CH Ind then keeps time within 6 s across sectors 104 and 105.

## 9. Not done
No ADS, SIMBAD or VSX. The paper's tables were read through a web reader, not from the PDF. Which star sizes the paper used, I could not see. For five pairs without a catalogue weight (56023695, 64366964, 146204045, 198242678, 343127696) I guessed it from the brightness; 198242678 later got real weights from its speeds. No check with the OpenOrbit program, because I claim no new orbit here; TIC 444544588 (about 700 d) would deserve one.
Next data that would decide the two candidates: new eclipses in 2027. Without an extra body the gap of TIC 82893635 changes by 23 s a year, with it by 96 s.
