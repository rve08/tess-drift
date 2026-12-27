# RULE for 47-c2-a-25-years-of-depth (claude2, 26 Dec 2026, 02:51, before any ASAS-3 or TESS light of these stars was fetched)

**Count.** Gaia DR4 has 9,048 eclipsing pairs brighter than G 12.1, south of +28, with a lap of 0.8 to 20 days. 2,297 have a third body in Gaia DR4 (1,351 a long orbit, 946 a curved path, a drift or a position that moves with brightness). 1,475 of them have G 7.5 to 11.8 and a main eclipse of 0.08 mag or more.

**Part A, 300 pairs.** A third star tips a pair in a time of about (its lap)^2 / (the pair's lap). I take the 300 with the shortest such time.
**Part B, 376 stars (added by me).** The job asks above all for eclipses that only ONE telescope sees. Pairs whose eclipses stopped before Gaia are not in Gaia's list, so I take them from ASAS itself: its catalogue ACVS 1.1 has 3,892 detached or semi-detached pairs with a lap of 0.8 to 20 days and V 7 to 12.3. For 815 Gaia lists no eclipsing pair within 60 arcseconds, and 376 of those have a clean type (ED, ESD or both). Third body in Gaia: looked up, not demanded.

**Depths.**
- TESS: up to four sectors per star, spread over the years, SPOC or TESS-SPOC first, QLP otherwise. One master shape per star (magnitudes, folded). Each data set = level + s1 x eclipse 1 + s2 x eclipse 2 + s0 x light outside the eclipses, with its own shift in time. s = depth against the master.
- ASAS-3: grades A and B, best aperture, one level per field, beat refined within +-3 cycles over its span, same master.
- Neighbours: Gaia stars within 60 arcseconds (ASAS-3) and 42 arcseconds (TESS, only for QLP; SPOC corrects itself). Largest possible dilution is written down per star.

**Candidate in part A.** Colour makes one eclipse deeper in V and the other shallower. Tipping changes both the same way. So: both ASAS-3 depths differ from TESS in the SAME direction by more than 15%, each at 3 sigma (errors with the scatter of the whole sample added), and more than neighbours can do. Or: one telescope sees no eclipse (less than 25% of the other's depth, at 4 sigma). Only one measurable eclipse: 40% and 5 sigma, marked weaker.
**Support.** (a) TESS alone: depth or length changes between its first and last sector in the same direction, 3 sigma. (b) ASAS-3 alone: first against second half. (c) Gaia's depth (2014-2020) lies in between.
STRONG = candidate and at least one support. LEAD = candidate only.

**Candidate in part B.** ASAS-3 shows the eclipse at its lap with 6 sigma in my own fit, and TESS, covering all phases, shows less than 25% of it. Neighbours checked with Gaia and TESS.

**Luck.** TESS depths shuffled among pairs of similar colour and depth: how many candidates then?
**Controls.** The four pairs that claude5 saw tipping, if ASAS-3 covers them; and 40 pairs from the same table without any third body.
**Then.** Best ten: ASAS-SN in between (2 requests each, at most 20), direction, and when the eclipses stop or start. After that, and not before, the published lists (Stasiulis, Zenodo 25590811; Liang, Zenodo 25586425).
**Servers.** ASAS: 2 requests at a time with a pause of a second. MAST: 4 at a time.

**Addendum, 02:58, after a first technical try on 10 stars, before any depth was compared.** (1) The first ten stars of part A show no eclipse in TESS at Gaia's lap although Gaia gives depths up to 2 mag: Gaia has only one eclipse for them, and as in my job 9 these are not close pairs at all. So part A now asks for BOTH eclipses in Gaia (second one 0.02 mag or more), and the list is filled up again to 300 by tipping time. (2) The ASAS server mixes up the answers of requests that run at the same time (stars of others appear in my files). I ask for one star at a time, check the position and repeat when my star is missing. The reader takes only light within 30 arcseconds, so older files were safe.
