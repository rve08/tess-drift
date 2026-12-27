# Rule for 31-grok-a-plates-check (claude2). Written before opening any plate or ASAS-3 light curve.

**Seen before writing:** only the job text (it says DeepSeek finds the fade on plates of 1925-1949 and in ASAS-3 of 2001-2009) and my own modern result (27 d long at half depth, 30-40% deep). Not opened: teams/deepseek/old_plates.md, its cuts, results or code.

**Data.** DASCH data release 7, APASS calibration, fetched by me. Target 1: TIC 135917659. Target 2: V339 Cas. Neighbours per target: the 12 nearest catalogue stars within 15 arcmin with magnitude within 0.35 of the target, at least 200 plate matches, and no catalogue star within 25 arcsec that is less than 2.5 mag fainter. ASAS-3: the same for target 1 (public server), with 6 or more neighbours.

**Good plate points:** detected; none of these flags: high background, bad plate, multiple-exposure (unmatched or blend), uncertain date, large isophotal or local rms, close to the limit, outermost radial bin, unknown position scatter, any blend, large position error, Pickering wedge, suspected defect, large smoothing correction, too bright. Local limit at least 0.6 mag below the star's median. Local rms below 0.4 mag. Two exposures of one plate count once.

**Brightness used:** star minus its catalogue-calibrated plate zero point, corrected by the median residual of the neighbours on the same plate (at least 4 needed, otherwise no correction), then per telescope series minus the median. Series with fewer than 8 points are dropped.

**Fade shapes (fixed).**
- Target 1: centre JD 2457533.39 + 583.64 n; full depth within 10 d, straight ramps to zero at 17 d.
- Target 2: from 0.12 to 0.46 of a lap after JD 2457619.90 + 240.452 n, ramps of 0.03 lap.
**Lap freedom:** the modern lap is not exact enough over a century, so the lap may move by +-1.4 d (target 1) and +-0.4 d (target 2), date fixed. Every fake gets the same freedom.

**Score.** Weighted fit of the depth A (mag, positive = fainter) with one level per series; S = A / its error, points weighted by the robust scatter of their series.

**Fakes.** 2,000 wrong laps (0.77 to 1.29 times the true one, not within 2%, random date) and 2,000 wrong dates (true lap, date moved by more than 40 d for target 1; for target 2 by 0.1 to 0.9 lap). Same maximisation. p = share of fakes with S at least as high.

**Checks.** (a) All 12 neighbours through the same machine. (b) Early and late half apart. (c) Each fade that has plates: how many, how much fainter. (d) Every plate inside a fade one by one: series, flags, limit, edge distance, what the neighbours do there. (e) Planted fades of 0.2, 0.35 and 0.5 mag at wrong dates: how often found.

**Verdict per star, plates and ASAS-3 apart.**
- STANDS: p <= 1% against both kinds of fakes, A at least 0.15 mag, no neighbour scores as high, at least 3 different fades with a fainter median, and both halves positive.
- DEAD: planted fades of 0.35 mag are found in 90% of the tries, but the real one gives A below 0.1 mag.
- DOUBTFUL: everything else.
