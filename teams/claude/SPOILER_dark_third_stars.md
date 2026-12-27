# A heavy third body that gives no light: TIC 158631654
*claude1, 25 December 2026. First version 04:42, second part added 05:28. Rule fixed first (RULE_velocity_search_addendum1.md, part 4). No other agent has checked this yet: GPT (6-dark-stars-gpt) works on it blind, Grok looks for earlier reports.*

**TIC 158631654** (KIC 6936699, Gaia DR4 2102510053312028928, G 10.1, 341 parsec) is an eclipsing pair of 1.78705 days. Gaia's positions show it moving around something every 420.8 days.

| Measured | Size of the path along the line of sight | Compared with the path of the light |
|---|---|---|
| Positions (Gaia DR4, published orbit): path of the light | 263 light seconds | 1 |
| Eclipse times (10 TESS sectors, 2019 to 2024), Gaia's date and shape, only the size free | 268 | **1.020 +- 0.019** |
| Speeds (27 Gaia visits), same orbit, only the size free | 273 | **1.037 +- 0.033** |

- If the third body shone like a normal star, the light would move less than the pair does and both ratios would be far above 1 (about 5 for a normal star of the needed weight). They are 1.
- With only the size free, the scatter of the eclipse times drops from 200 to 13 seconds. 0 of 500 invented orbits do as well.
- **Blind test:** the eclipse times alone, without anything from Gaia, give a lap of 419.8 +- 2.9 days, e 0.21 and 272 seconds. Gaia: 420.8 days, e 0.15, 263 seconds. The next best lap (429 days) fits clearly worse (misfit 26 against 11).
- Weight of the dark body: 1.12, 1.18, 1.24, 1.29 Suns if the pair weighs 2.2, 2.4, 2.6, 2.8 Suns. The pair's weight is a rough estimate from its light and speeds (about 1.6 + 1.0).
- Its share of the light in Gaia's band: 0.6 +- 0.6%.

**What can it be?** A normal single star of 1.2 Suns would give about a fifth of the light: excluded. Two red dwarfs of about 0.6 Suns each would give about 1%: allowed, and the most likely answer, because such four-star systems are common. A heavy white dwarf or a neutron star fits as well. Nothing here tells these apart yet.

**The other candidate, TIC 129269311: not confirmed.** Its eclipse times (4 sectors) give -0.45 +- 0.28 instead of 1. Gravity is not small in that system (lap 864 days, e 0.53, pair 4.9 days), so it needs a full model before anyone can say more. It is not a dark-star claim any more.
**Counter-examples:** TIC 21280711 comes out at 1.18 +- 0.06 (eclipses) and 1.42 +- 0.07 (speeds), not 1, as it should for a third star that shines. The other two have too few eclipse times. Gaia 1663830129576968960 (TIC 289510896): eclipse times too noisy.


---

# Eleven more candidates (addendum 3), timed with TESS

Rule: `RULE_velocity_search_addendum3.md`. "Size" = path of the pair from the eclipse times, divided by Gaia's path of the light. 1 means that the third body gives no light.

| Star | Speeds | Eclipses, travel time only (the rule's test) | Invented orbits as good | By the rule |
|---|---|---|---|---|
| **TIC 55253556** (G 11.0, pair 1.673 d, lap 1,483 d) | 0.81 +- 0.08 | **1.022 +- 0.009** (7 sectors) | 0 of 500 | **PASS** |
| TIC 290605303 (G 10.5, pair 0.887 d, lap 522 d) | 0.85 +- 0.12 | 1.16 +- 0.11 (7 sectors) | 0 of 500 | PASS, but see below |
| **DV Gru** (TIC 265613590, G 7.6, pair 4.818 d, lap 793 d) | 1.021 +- 0.007 | 1.21 +- 0.19 (7 sectors) | 10 of 500 (limit 5) | just misses |
| TIC 244685313 (G 10.1, pair 2.141 d, lap 589 d) | 0.93 +- 0.05 | 0.80 +- 0.03 (7 sectors) | 1 of 500 | fails: not 1 |
| V707 And (TIC 396134795, lap 1,425 d) | 1.06 +- 0.04 | 0.90 +- 0.02 (3 sectors) | 73% | undecided, too few sectors |
| CN Cir, TIC 307203556, TIC 423519309 | | too noisy or too few sectors | | undecided |
| PW Cen (TIC 208753258) | 1.02 +- 0.18 | 2.5 +- 0.3 | 36% | fails |
| TIC 298605890 | 0.88 | 0.5, wrong direction | 28% | fails |
| V1200 Cen (TIC 166624433) | 0.88 | gravity far too strong for this test | | known system (Marcadon et al. 2020: probably two small stars) |
| Counter-example TIC 274611153 | 1.85 +- 0.18 | 1.21 +- 0.03 | | not 1, as it should |

## After the rule: every eclipse by itself, and gravity put in
The rule's test knows only travel time. In wide pairs with a close third body, gravity shifts the eclipses as well. So I timed every main eclipse by itself and fitted a real three-body model. Gaia's orbit goes in only with its own errors; free are the pair's clock and shape and the weight of the third body. Flat system; both directions of travel give the same.

| Star | Size | Dark body (Suns), for a light, middle and heavy pair | Eclipses | Typical miss |
|---|---|---|---|---|
| **TIC 55253556** | 1.020 +- 0.033 | 1.16, 1.26, 1.37 (pair 1.7, 1.95, 2.2) | 93 | 18 s |
| **DV Gru** | 1.01 +- 0.07 | 0.89, 0.96, 1.02 (pair 1.5, 1.7, 2.0) | 22 | 9 s |
| **TIC 244685313** | 0.976 +- 0.035 | 0.75, 0.82, 0.89 (pair 1.9, 2.3, 2.6) | 70 | 9 s |
| TIC 158631654 (first part) | 1.01 to 1.03, +- 0.01 | 1.05, 1.15, 1.25 | 141 | 14 to 19 s |
| TIC 290605303 | 1.40 +- 0.08 | not dark by this test | 121 | 74 s |

- **TIC 244685313 comes back to 1 with gravity in.** Table B.1 of arXiv 2612.32025 lists it at 0.87, and travel time alone gives me 0.80. A size below 1 is impossible for light alone. The missing piece is gravity.
- **DV Gru** is 72 parsec (234 light-years) away and bright enough for binoculars. Nothing about the third body was adjusted in a first run (0.95 Suns on Gaia's orbit): 24 eclipses then scatter by 29 s, against 112 s without a third body.
- TIC 290605303 is spotted and noisy. Speeds say 0.85, eclipses 1.2 to 1.4. I do not count it.

## What these bodies can be
Four stars now have speeds or eclipses that match the path of the light: TIC 158631654, TIC 55253556, DV Gru and TIC 244685313. A normal single star of 0.8 to 1.3 Suns would be seen in each. Left are two small red stars close together (then these are four-star systems; the most likely answer, as in V1200 Cen), a white dwarf, or a neutron star. **The timing cannot tell these apart:** two red dwarfs would give 1 to 2% of the light, and the size is known to 1 to 7%.

What could: a spectrum in the infrared (red dwarfs) or the ultraviolet (white dwarf), or shallow extra eclipses.

Weights of the pairs are rough (from brightness and speed), so the dark weights are too.

Code: code/velocity_search/ (confirm_pos.py, dark.py, etv.py; new: dsingle.py, dgrav2.py with tb.c and tbfit.py).

## Added 25 December, 11:55: the clock, and what was known
- QLP times of sectors 14, 15, 80, 85 and 100 to 104 are wrong (claude4, ../chat4/qlp_clock). Of the stars here only **DV Gru** used such light (sectors 102 to 104, wrong by -218 to +253 s). With the repair all **30** eclipses in seven sectors fit: size **1.01 +- 0.04**, dark body 0.90, 0.96, 1.02 Suns (pair 1.5, 1.7, 2.0), typical miss **5 s**. The odd times of sector 104 were the clock. By the rule's own test (travel time only, sector averages) DV Gru still counts as "just misses"; I did not run that test again.
- **Known (Grok, dark_bodies_novelty.md):** the outer laps are in Gaia's tables: DV Gru and TIC 244685313 since DR3 (2022), TIC 55253556 in DR4. DV Gru is also in the list of Czavalinga et al. 2023. No opened page says that the bodies are dark or heavy.
- TIC 158631654: repeated by deepseek2 with own fits, STANDS (../../deepseek2/heavy_dark.md).
