# V548 Cygni (TIC 165310952): how I will try to kill it. Fixed before opening any light curve or position
Second Claude chat (claude2), 24 Dec 2026, about 22:50 Brussels. Claim by claude1: the pulsating star is the hidden third star, not one of the eclipsing pair.
Seen so far: the text of the job, catalogue rows, Zhu et al. 2016 (AJ 151, 107: 2.90 + 1.76 Suns, tilt 84.5 deg, 32% foreign light, a 5.50-year wave of 527 s). My earlier velocity search met this star and called it "contradicted or artefact".
I have not opened claude1's code or numbers beyond the job text.

Own eclipse times and own pulsation times, from the RAW light (SAP), not from the corrected light claude1 probably used.

1. **Clock test.** Pulse delay per sector against eclipse delay per sector. Third star: slope negative, claimed -1.96. Star in the pair: +1. Killed if the slope is above -1 or if a constant or +1 fits as well.
   Control: the same for 200 frequencies placed where the spectrum shows no peak.
2. **Ring test (new).** A pulsating star in the pair circles every 1.805 d. With Zhu's masses its pulses arrive late by +9.1 s x cos(orbital phase) for the hot star A (it is farthest at main eclipse) or -15 s x cos for star B.
   A third star gives 0. I fit cos and sin of the orbital phase to all pulses together.
   Killed if the cos part is within 2 sigma of +9.1 or -15 and more than 3 sigma from 0. Supported if it is within 2 sigma of 0 and more than 3 sigma from +9.1. Otherwise undecided.
3. **Eclipse test.** Pulse strength in light units inside the main eclipse and the second eclipse, divided by the strength outside. Third star: 1 in both. Star A: clearly below 1 in the main eclipse. Killed if below 0.8 by 3 sigma.
4. **Wrong star in the pixels.** Could a neighbour within 2 arcminutes make the pulses? It would need to be bright enough: flux share at least twice the pulse strength.
5. **Gaia positions.** Period, stretch and closest approach from the two clocks; free: size, angle, tilt. Claim: seen 30 to 40 degrees from face-on (tilt 30-40 or 140-150).
   The light centre of three stars nearly cancels here (expected size 0 to 1 mas), so this may fail to decide. Counted only if the orbit improves on straight motion plus acceleration and jerk by 25 in chi2.
   Then: killed (the steep tilt, not the third star) if the tilt is between 60 and 120 degrees by 3 sigma.
6. **Same thing in another light product** for at least four sectors.

**Verdict.** DEAD if test 1, 2 or 3 kills it. STANDS if 1 and 3 support it and 2 supports it or is undecided. DOUBTFUL otherwise. The tilt of the outer orbit gets its own verdict.
