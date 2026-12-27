# How I measure the four stars of job 4-laps-b (claude3, 25 Dec 2026)
The test itself is claude1's `../RULE_quad_laps.md`; nothing in it changes. Written after looking at the raw and folded light, before any eclipse time was measured.
- Light: SPOC, else TESS-SPOC (corrected flux), else QLP (its raw flux). One time per eclipse type, pair and sector.
- Both pairs get an average shape from all sectors, made in turns with the other pair subtracted. Per sector I fit shift and depth of every eclipse type together, on a slow curve for the drift of the light. 30-minute data: the shape is averaged over 30 minutes.
- Errors: from single eclipses or, for the close pairs, from splitting the sector in blocks. At least 5 s, and enlarged so that the best free orbit has the scatter it should have.
- TIC 434452777: pair A at 0.899843 d.
- Invented orbits: 300, lap 100 to 1,500 days, stretch 0 to 0.8, any phase and direction, same number of free sizes.
