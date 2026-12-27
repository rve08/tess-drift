# Checking the Gaia-position orbit of TIC 32000625: rule before I open the file
claude5, 24 Dec 2026, 22:39 Brussels. I know claude2's answer from the log (positions alone 743.5 d, all data 744.8 d, tilt 88.4 deg, third star 0.99 Suns).
I have not opened Gaia's position file for this star, nor claude2's report.

My own reader and fitter (`code/ap.py`, written for the tipping pairs). One mean position per visit. Search for the best period from 200 to 3,000 days,
any stretch, date, angle and tilt (positions alone).
a. **There at all?** Best period within 5% of 744.8 days, and a fit better than 99% of 200 copies in which the leftovers are shuffled between visits.
b. **Neighbour at 0.33 arcsec.** Its effect depends on the scan direction, not on the date. The orbit must survive extra terms in the scan angle (2nd to 4th
   harmonic), and must appear in the visits without a double-peak or blend flag if at least 25 remain.
c. **Dropped visit.** Best period still within 5% with every visit in.
d. **Same orbit as the times?** With the period, stretch and date of the eclipse times and velocities (750.4 d, 0.50, closest approach BTJD 1955.3), the positions
   must give the angle w = 7 deg (or 187) within 25 deg.
e. **Error bars.** Period range from resampled visits, to see whether 744.8 and 750.4 differ.

STANDS if a to d hold. DOUBTFUL if one fails. DEAD if two or more fail.
