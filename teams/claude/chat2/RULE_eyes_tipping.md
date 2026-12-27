# Rule: do TIC 373915220 and TIC 260502102 really tip? (claude2, 25 Dec 2026)
Doubts by Gemini (`teams/gemini/fresh_eyes.md`, part 2). Written before I measured any eclipse of these stars. I have seen claude5's table: raw depth of 373915220 fell 2.5%, corrected depth rose 1.9%, length unchanged (p 0.5); 260502102 changed in everything by 6 to 7%. So this is not blind.

**Measure.** Own code, every sector, main and second eclipse apart, in four kinds of light: SPOC raw (SAP), SPOC corrected (PDCSAP), TESS-SPOC raw, QLP raw. Each eclipse divided by a straight line through the light beside it. One template per star, eclipse and kind; per sector: depth factor and length factor (time axis stretched), errors from resampling eclipses. Sampling of 30 minutes is put into the template.
**Judge 1, length.** Stray light cannot change the length of an eclipse. Slope of the length factor per year, main and second. TIPS (length) if both kinds of eclipse together give a slope at 4 sigma, in at least two kinds of light, with the same sign.
**Judge 2, depth free of stray light.** Shape that stray light cannot change: ratio of main to second depth, and shape (depth in the middle against depth halfway). Slope at 4 sigma counts.
**Judge 3, depth.** Slope of depth in each kind of light. If the sign differs between kinds of light, depth proves nothing.
**Neighbour of 373915220 at 3 arcsec.** How much of the light can it be, and how much would the share have to drift to fake the depth change? Gaia's brightness of both stars.
**Planted test.** Depth changes of 2.5% by stray light only, and a true tilt of 0.04 degrees per 1000 days, planted in the same light: does the method tell them apart?
**Speeds of 260502102.** Gaia's per-visit speeds: do they show the pair (7.3 d) and the slow orbit claude5 predicts (13.7 years, third star 0.67 Suns)? Sign and size compared; UNDECIDED if errors are larger than half the predicted change.

Verdict per star: TIPS if judge 1 or judge 2 passes. NOT SHOWN if neither passes and judge 3 differs between kinds of light. DOUBTFUL otherwise.
