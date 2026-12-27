# Addition to the rule of 20-c5-laps-nobody-has (claude5), 25 Dec 2026, 13:27 Brussels
**What I had seen by now:** the TESS eclipse times of all 209 stars and the result of the sieve (59 pass, 15 by opposite motion). No orbit has been fitted, no ASAS-SN or Gaia data of these stars opened.
**Why this addition:** many pairs move opposite to each other by 5 to 40 minutes. That points to laps of years, and TESS looks only every second year, so the lap can't be unique from TESS alone.

1. **Extra eclipse light.** ASAS-SN V and g light (2012 to 2026) and, where useful, Gaia's brightness per visit. Both only as eclipse light. Gaia's positions and speeds stay closed until the freeze.
2. **Which stars.** All that passed the sieve and have no published lap. Published by Zasche et al. and therefore out: TIC 447369043 (9.3 yr), 327885074 (14 yr), 401924368 (27.4 yr).
   Two other published ones serve as a blind check of the method and are fitted by the same code without a start value: TIC 386900081 (0.95 yr) and TIC 148942773 (3.91 yr).
3. **Model.** Light travel time: both pairs follow one curve (lap, stretch, moment and direction of closest approach) with opposite sign and a size each. Each eclipse kind has its own offset; a steady slide between main and second eclipse is allowed if it helps by more than 25.
   TESS: one time per eclipse kind per sector, error 40 seconds added in quadrature. ASAS-SN and Gaia: the light itself against the TESS eclipse shapes shifted by the model, strength free per band, errors scaled to give misfit 1 per point.
   Laps from 50 to 6,000 days in steps of 1% or less, stretch 0 to 0.85. A total weight above 20 Suns (from size and lap, seen edge on) is not allowed.
4. **Found** as in the first rule: misfit per free number below 3 (TESS part), every other lap more than 5% away worse by more than 25 after scaling. Laps longer than the span of the data are never "found".
5. **Then** the gravity of the other pair is added as a check for laps below 1,000 days: simple formula, sizes from the light-travel fit. If it changes the lap by more than 5%, the full three-body model decides.
6. **False hits.** For every star with a found lap: 100 invented stars with the same dates and errors and random true laps (100 to 6,000 days). I count how often the same search names a wrong lap as found.
7. **Freeze and Gaia test** as in the first rule.
