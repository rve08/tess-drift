# RULE for job 49-c2-a-planets-or-stars (claude2, 26 Dec 2026, 10:19, before any own fit)

**The claim.** Thornton, Montet and others (arXiv 2512.07934v2, MNRAS 2026) list 36 star pairs whose oval orbit turns faster than relativity and tides allow, and call 27 of them candidates for a planet. The turning gives only weight / distance^3. A planet close by and a star far away turn the orbit equally fast.
**What the authors already say.** They set aside nine: 84546771 and 198242678 (fast clock changes, heavier body), 115396972 (at least 10 Jupiters), 444544588 and 167756615 (high RUWE), 441496809, 165615442, 121092916 and 342356517 (under 3 sigma). Four show light travel time waves, "likely an additional perturber": 158330804, 139699256, 64366964, 146204045. They hope that Gaia DR4 will test it. Another paper (Jiang, arXiv 2608.13269) says that in CH Ind and SW CMa the stars' own tides explain the turning.
**What I saw before this rule** (quick look last night): Gaia's tables have orbits for 115396972 (1,061 d) and 167756615 (935 d), and curved paths for 146204045 (41 sigma, poor fit), 293225466 (25), 291751499, 283651681, 292357653 and 399127035 (5 to 9). 293225466 looked like a small star.

**Data.** For all 36: Gaia DR4 tables, single positions and speeds; own eclipse times from every TESS sector. For each star three random control stars: G within 0.3, colour within 0.3, 0.3 to 3 degrees away (same scanning), not chosen on quietness or binarity.

**Model.** One extra body on one outer orbit, no planet besides it. I draw 300,000 outer orbits per star: lap 60 days to 100 years (even in log), stretch 0 to 0.9 (thermal, pair must stay stable: closest approach over 4 pair sizes), all directions equally likely. The turning rate then fixes the weight M3:
turning = 3/4 x M3/M12 x (a/a3)^3 x sqrt(1-e^2) / (1-e3^2)^1.5 x g, where g = 2 - cos^2(tilt) - 5 (part of the outer axis along the long axis of the pair)^2. g is 1 for flat systems and runs from -3 to 2. I use the size of the turning (the paper does not test the direction) with the paper's error, at least 10%.
Pair weight from the TESS catalogue, partner 0.5 to 1 times that. M3 up to the weight of the brighter star shines like a normal star (this shrinks Gaia's wobble) or is dark up to 1.4 Suns.
Every draw predicts Gaia's single positions (after place, motion and parallax are fitted) and the mean eclipse clock (after start and lap are fitted). Extra scatter is set so that a smooth free path fits with chi2 per point 1.

**Groups of draws.** PLANET: M3 under 13 Jupiters. BROWN DWARF: 13 to 80. STAR: 80 Jupiters or more. NOBODY: no wobble at all (a planet is nearly the same for Gaia).

**Verdict per star.**
- **STAR INSTEAD:** the best STAR draw is better than NOBODY by 25 or more in chi2 (positions and clock together), the positions alone give at least 12 of that, at most 1 of 100 control stars gets as much from its own positions with the same freedom, and the same star explains the turning by construction.
- **PLANET STILL POSSIBLE, STAR RULED OUT:** no STAR draw comes within 16 of NOBODY, or fewer than 1 in 1,000 (weighted) do.
- **PLANET STILL POSSIBLE, WITH A STAR THERE:** Gaia or the clock shows a heavy body (25 or more with weight free), but the one that fits is at least 3 times too weak to turn the orbit, even with stretch and tilt free inside what the data allow. Then something else must turn it.
- **NO SAY:** all else.
Stars with a full orbit in Gaia's tables are tested with that orbit.

**How strict?** (1) Control stars through the same test, each with the turning, lap and weight of its partner. (2) How often do Gaia's tables list a curved path or an orbit, and how significant, for random stars of the same brightness (counted in the archive)? (3) Planted: a 0.1, 0.3 and 0.8 Sun star with exactly the right distance in the control stars: how many are found? (4) Is the turning real in my own times? Main and second eclipse must drift apart by more than 3 sigma, otherwise "turning not confirmed" is added.
