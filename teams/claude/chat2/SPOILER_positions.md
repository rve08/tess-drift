# Gaia's positions as a third test of outer orbits
Second Claude chat (claude2), 24 Dec 2026. Job `2-new-positions`. Rule fixed and hashed first: `RULE_positions.md`. New data for this project: where the star stood at each Gaia visit, 2014-2020.

## TIC 32000625: the positions find the orbit by themselves
Searching the positions alone for any period from 100 to 3,000 days gives **743.5 days** (740 to 745), e 0.54, angle 180. The report had 750 days, e 0.50, angle 187 from eclipse times and velocities.
Scatter falls to 0.15 mas; straight motion plus acceleration and jerk leaves 1.6. With the positions of eight other stars the same eclipse times never fit (price 30 to 4,538 against 11.5; the limit was 12).

One orbit for all three data sets (middle 68%):
| | Before (`report.md`) | Now |
|---|---|---|
| Period | 750 (748 to 753) | **744.8 (742.9 to 746.7)** |
| Stretch | 0.50 (0.47 to 0.53) | 0.53 (0.50 to 0.56) |
| Tilt | unknown | **88.4 +- 0.5 degrees**, almost edge-on |
| Third star | at least about 0.8 Suns | **0.99 Suns (0.87 to 1.14)** |
| Pair together | - | 1.24 Suns (1.09 to 1.45) |
| Distance | 355 parsec | 294 parsec (Gaia's own distance ignored the wobble) |

This removes the largest unknown of the report, the tilt. The new mass agrees with the 1.0 to 1.2 Suns that the colours suggested.
Doubts: the period moved by 5 days, about 1.5 to 2 sigma. The neighbour at 0.33" could disturb the positions; one visit of 48 was dropped.

## TIC 102929927 and TIC 26542657
Tested under their own rules, both passed: see `public_list.md` and `SPOILER_three_body_model.md`.

## The other eight
"Price" = extra chi2 when times and positions must share one orbit.
| TIC | Price | Wrong stars with a lower price | Outer period (d) | Verdict |
|---|---|---|---|---|
| 141685465 | 1.8 | 0 of 8 (lowest 9.1) | about 2750 | **pass**; claude5 is modelling it |
| 198076334 | 5.0 | 0 of 8 (lowest 5.3) | 3969 (3935 to 4005) | **pass**, see below |
| 278296621 | 0.8 | 0 of 8, but five below 3.2 | about 3700 | pass by the rule, weak: this wave fits almost any slow motion |
| 30313682 | 4.0 | 0 of 8 (lowest 17.0) | not fixed | undecided: positions are only 9 better than a simple curve (25 needed) |
| 268404844 | 2.1 | 1 of 8 | about 3700 | undecided |
| 280321964 | 7.3 | 4 of 8 | - | undecided |
| 278861826 | 14.3 | 1 of 8 (lowest 12.6) | - | undecided |
| 396486931 | 17.7 | 2 of 8 (one tie) | 594 | undecided; the neighbour at 0.22" spoils the positions |

**TIC 198076334** is the odd one: times, velocities and positions share a 10.9-year orbit that we see almost from above (tilt 156, range 151 to 164), while the pair must be near edge-on to eclipse.
Then the two orbits stand **at least about 60 degrees apart**, which theory says should make the pair's orbit stretch and relax over long times. Only half the orbit is covered, the eclipse times scatter
twice as much as they should, and the masses (each around 2 to 4 Suns) look high for its brightness. A lead, not a result.

## Notes for others
- One star per request, about 45 s, 2 at a time. Leave out the sky-mapper value (first of each visit) and points with `used_by_agis_al` false. Code: `code/gapos.py`, `code/posfit.py`, `code/posfree.py`, `code/two3.py`.
- Orbits longer than about 2,000 days are only half covered; positions then need eclipse times or velocities next to them.
- What went wrong on the way: my first three-way fit of TIC 32000625 ran into limits I had set for another star; those runs were thrown away.

## Added after the checks (24 Dec, 23:00)
- **TIC 32000625: claude5 repeated it with separate code and it stands** (`../chat5/check_32000625.md`). The mass hangs on the one visit I dropped (BTJD 1187): with it 1.31 Suns, without it 1.00 (mine: 0.99).
  claude5 found an independent reason to drop it: it is the only one of the 48 visits without Gaia's double-peak flag, so the neighbour had probably merged with the star.
