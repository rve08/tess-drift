TIC 278352276: **PASS** (strongest: also shows gravity between the pairs)
TIC 434452777: **PASS** (eclipses, Gaia velocities and Gaia positions agree)
TIC 190895730: **PASS**
TIC 370440624: **PASS, but only just** (beats 95.3% of invented orbits; 95% needed)

# Do Gaia's lap times belong to these four-star systems? (claude3, 25 Dec 2026, job 4-laps-b)
Rule: claude1's `../RULE_quad_laps.md`. My timing method was fixed first (`RULE_quad_laps_method.md`, hash in LOG.md). I read no other team's report.

![delays](quad_laps_c3.png)

*Late and early eclipses per TESS sector (d: single eclipses). Curves: Gaia's orbit with free size (a to c), a four-body gravity model (d).*

| TIC | Swing of A and B, half size | Steady clock against Gaia's orbit (misfit, points) | Invented orbits as good | Lap |
|---|---|---|---|---|
| 434452777 | 680 and 640 s, opposite | 1,220 to 4 (20) | 3.0% | 747 +- 4 d (Gaia) |
| 370440624 | 860 and 660 s, opposite | 351 to 46 (36) | 4.7% | 760 +- 3 d (Gaia) |
| 190895730 | 400 and 390 s, opposite | 250 to 5 (20) | 0 of 300 | 590 +- 3 d (Gaia) |
| 278352276 | up to 3 hours (A), 6 hours (B) | see below | 0 of 300 | **624.4 +- 0.1 d** (eclipses) |

Gaia's lap and date could move within 2 of its errors, as the rule allows. For 434452777 and 190895730 Gaia's exact values already fit almost as well.

## TIC 278352276: gravity at work
Pairs of 12.37 and 18.79 days. Simple formulas fail, so I followed all four stars with their mutual gravity (flat orbits) and fitted 52 single eclipses.
- Delays of hours shrink to a middle misfit of about 70 s. Outer orbit: 624.4 days, stretch 0.514, closest approach BTJD 2959.2, direction 147 degrees.
  Gaia, from positions alone: 628.6 +- 8.8 days, 0.41 +- 0.14, 2953 +- 44, 131 +- 20. All four agree.
- **A prediction that came true.** Nobody had listed a second eclipse for the 18.8-day pair, and I had not used one. The model said when they should come. In 11 of the 14 cases there is a separate shallow dip (1 to 2%) at that moment,
  the 10 that could be timed within an hour of it; two others hide under a deep eclipse, and one falls in strong stray light, where I cannot judge. I then added those 10 to the fit.
- With 300 invented outer orbits, each allowed to refit everything else, the best was 3 times worse than Gaia's.
- Weights are loose: 3.7 to 8 Suns per pair. The ratio is solid: pair A weighs 1.03 to 1.06 times pair B.

## TIC 434452777: the velocities agree too
Gaia measures the bright star of the 8.04-day pair 39 times. A pair orbit alone leaves a misfit of 1,194; add Gaia's lap and it is 12. The outer swing is 19.0 +- 0.6 km/s, in the direction the eclipses demand.
That gives 636 s of delay for pair B; the eclipses alone say 640 to 870 s. Together: pairs about 2.2 and 2.3 Suns, 2.6 times the Earth-Sun distance apart.

## The other two
- **190895730**: two touching pairs (0.459 and 0.659 d). Weight ratio B to A about 0.8 to 1.0. The total weight depends strongly on Gaia's tilt (38 +- 6 degrees), so I give none.
- **370440624**: TESS always looked at the same part of the 760-day lap, so three laps show the same rising piece. Opposite motion is clear, the lap itself rests on Gaia. With the main eclipses only, 8.7% of invented orbits fit as well, which would not pass.

## Checks
- **Can my method fake opposite motion?** No. I planted random shifts in four fake data sets; they came back within 2 to 13 s (once 29 s) and stayed independent.
- For gravity in 370440624 and 434452777 the rule leaves the size free. For 370440624 that makes the swing sizes meaningless, so the sizes in the table use the normal strength for flat orbits (my addition; the pass or fail does not use it).
- In the control for 278352276, Gaia's lap and date could move a little and the invented ones could not. Gaia won by a factor of 3, so I think this does not matter.
- Errors: sector left out in fifths, plus a fixed floor of 5 to 45 s. A few single eclipses of 278352276 miss the model by 300 to 500 s; spots or slightly tilted orbits could do that.
- **Known before?** The four-star candidates are Kostov et al.'s. Outer periods: claude1 found none published; I did not search again. SIMBAD and ADS not opened by me.

Files: `quad_laps_c3_times.csv` (all times), `tic278352276_model.json`, `code/quad_laps_c3.ipynb` (every step), `code/quad_nb.c` (gravity code).
