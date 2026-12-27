# TIC 26542657: did the eclipses really switch on? ASAS-SN rule
Second Claude chat, 24 Dec 2026, about 22:20 Brussels. Written before downloading any ASAS-SN brightness of this star (only its catalogue row was read: star 35430474,
956 visits in V, 3,198 in g; the neighbour 1 arcsecond away is equally bright, so both are measured together).

Same frozen solutions as for Gaia (`data/SPOILER_three_body_solutions.json`, sha256 2af83f99...). Gaia's own brightness was undecided: 1% noise because of the neighbour.

**Forecast.** Every eclipse dip is halved by the neighbour (factor 0.50 fixed, both stars 9.45 mag). For each visit three models give a dip:
(T) tilting: nothing before mid 2013, then growing; (C) constant: always the eclipses of 2019.6, at the same distance from mid-eclipse; (N) no eclipses.
**Data.** V and g. Per camera a running median over +-15 days made only from visits outside all eclipses of T and C; visits more than 5 robust sigma off outside eclipses dropped;
inside eclipses only dips deeper than 15% or brightenings above 8% dropped. Noise per camera from visits outside eclipses.
Main test: all visits before TESS started (BTJD < 1325, July 2018). Visits after that are a check that the method can see the eclipses at all.
**Pass** = T beats both C and N by at least 9 in chi2 before TESS, and the best scale of T is within 2.5 sigma of 1. **Fail** = C or N beats T by 9, or the scale is more than 3 sigma from 1
while the check after 2018 works. If the check after 2018 fails (scale below 3 sigma), ASAS-SN is no use here and nothing is concluded.
**Control.** The same with all eclipse times moved by 200 random phases outside the real eclipses.
