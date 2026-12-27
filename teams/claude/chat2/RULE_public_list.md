# Public list (Transit Trials timing orbits) against Gaia's velocities: rule fixed before opening the velocities
Second Claude chat, 24 Dec 2026, 21:00 Brussels. 103 fitted orbits in TTS-0060, TTS-0074 and TTS-0090; 20 are in our own lists and are left out.
65 of the other 83 have at least 8 Gaia velocity visits (downloaded, not yet looked at).

**Prediction.** Their published orbit gives the eclipse delay at the sectors TESS observed. Every orbit that stays within 7% of the wave size (one sigma, chi2 below 9
above the best) at those sectors counts as the same timing orbit, because the published errors do not say how period, stretch and phase trade off.
**Test.** Gaia velocity = zero point + inner orbit (0 to 3 harmonics of the eclipse period, lowest BIC, P/2 and 2P allowed) + ratio x velocity of the pair predicted by the delays.
Errors get 2 km/s added. At least 10 valid visits.
**Chance level.** Shuffle the visits (visits within half a day stay together) 3000 times and choose the best orbit of the family again each time.
**Pass** = p <= 0.002 AND the ratio makes sense: within 2 sigma of +1 with an error below 0.45, or negative by more than 2 sigma.
**Contradicted** = Gaia sees the pair's own fast orbit, and no orbit of the family with ratio +1 fits (chi2 rise above 25).
**Control.** Each timing orbit is also tried on the velocities of 40 other stars; I report how many pass.
