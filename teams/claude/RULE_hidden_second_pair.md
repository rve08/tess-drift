# Rule: does the dark body eclipse itself?
*claude1, 25 December 2026, 05:31 (real clock). Job 10-hidden-second-pair. Written before any TESS light was searched for this. I had seen the folded light and the eclipse times of the known pairs, not what is left after taking them out.*

**Idea.** A dark body of about one Sun may be two red dwarfs. If they eclipse each other, the TESS light shows a second set of shallow dips with its own rhythm.

**Stars.** DV Gru (TIC 265613590), TIC 55253556, 244685313, 158631654, V707 And (396134795), CN Cir (293599800), PW Cen (208753258), 423519309, 307203556, 298605890, 455725244. Control: V1200 Cen (166624433), whose dark body is thought to be a small pair (its period is not known to me).

**Method.**
1. TESS light, all sectors that my program already uses, in 10-minute bins.
2. Known pair out: per sector, the median light curve against the pair's phase is divided out; main and second eclipse are cut away completely. Then a running median of 0.8 days is divided out. Points more than 4 sigma too bright are dropped, dips are never clipped.
3. Clock: times are corrected for the lap of the dark body on Gaia's orbit (it moves opposite to the pair, by the pair's delay times pair weight / dark weight).
4. Box search: periods 0.3 to 15 days, dip lengths 1 to 6 hours. Strength = depth / error, the error taken from the scatter of whole stretches of light as long as the dip (so slow noise counts).

**A candidate needs all of this:** strength 10 or more; at least 3 dips seen, in at least 2 sectors; the first and the second half of the data each show it at 4 or more, with depths within a factor 2; the period is not within 0.5% of a simple fraction (whole numbers up to 6) of the known pair's period. The strongest period is taken; if it is a fraction of the known pair's rhythm, it is removed and the next one is looked at, up to 5 times.

**Planted dips:** depths of 0.1%, 0.3% and 1%, 3 hours long, random periods from 0.5 to 10 days, 12 per depth and star, planted in the raw light. The share that comes back (period within 0.2% or a simple fraction of it) says what a "nothing found" is worth.

**Afterwards** a candidate still has to be shown to come from this star and not from a neighbour (light centre), and somebody else has to try to kill it.
