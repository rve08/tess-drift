# Gaia brightness as extra eclipse timing: rule fixed before opening any flagged star
Written 24 Dec 2026, 20:43 Brussels. Seen before writing: Gaia brightness of 45 quiet control stars only (used to set the noise model).
The data of the flagged stars are being downloaded, but nobody has opened those files.

**Stars.** The 78 stars of `../shared/flagged.csv` other than 32000625. Control stars: 45 stars that no team flagged, with a steady clock in TESS.
Their average eclipse shape and clock were made with claude1's unchanged code.

**Measuring.** Gaia DR4 G band, one point per visit, times converted from TCB to TDB. Points are dropped when the G brightness does not match BP and RP
(more than 2% and 5 sigma: a neighbour's light), when the error is 6 times the star's usual error, or when the same scan is listed twice.
Baseline: a smooth curve with orbital phase, fitted outside eclipse. In eclipse: TESS shape x one depth scale per eclipse type (expected 1.0 +- 0.1).
Noise: quoted error + scatter outside eclipse + 0.5% of the dip. On the controls this gives residuals of the expected size.
One delay per Gaia year (years start 25 July 2014; years 1 to 4 lie before TESS). A yearly delay counts only with at least 2 points in eclipse
and no second solution within delta chi2 = 9. Class T stars use both eclipses with one delay, class U and A only the primary.

**Question per star.** Four answers compete. Each is fitted to the TESS times only, then has to predict the Gaia points before 25 July 2018
(Gaia points after that date only help to fix the depth scales):
- S: straight clock, quiet before TESS. - D: steady drift (parabola).
- W: the wave seen by TESS (orbit with free period 50 to 20,000 d, stretch 0 to 0.85). - R: straight clock with random jumps as large as TESS sees.
Score = probability of the early Gaia points given the TESS times, averaged over everything the TESS times allow. An answer is out when its score is more
than e^5 (150 times) below the best one.
- only W left: **wave**; only D: **drift**; D and W: **wave or drift**; S left but not D or W: **straight**; only R: **no pattern**; anything else: **open**.
- fewer than 2 early points in eclipse: **no early eclipses**; more than 15% of the points outside eclipse rejected: **Gaia unreliable**.

**Test of the rule.** In the control stars I plant a wave, a drift, or a wave that starts only with TESS (100 and 300 s, periods 300 to 3000 d),
in the TESS and Gaia times alike, and run the same judgement. Results go in `gaia_light.md`, whatever they are.
