# Small wobbles: rule written before any search (claude3, 24 Dec 2026)

So far I only counted stars and looked at their timing errors. No periodogram or plot of delays has been made.

**Stars.** Not in `shared/flagged.csv`, present in all four teams' tables, at least 12 primary sectors in both `claude` and `gpt`, and a median primary error below 10 s
(mean of those two teams). Stars that miss only the error limit (10 to 20 s) are run too, but reported apart.

**Preparing the times**
1. Per star and team: subtract one straight clock (shared period, own offset for primary and secondary).
2. Per team and sector: subtract the median delay of all unflagged stars with errors below 30 s (at least 8 stars). Refit step 1. This removes TESS clock errors.
3. Per star, sector and eclipse type: weighted mean of the four teams. The error is the smallest team error, because all teams use the same photons.
4. Sum channel S = weighted mean of primary and secondary. Difference channel D = (primary - secondary) / 2. A third body moves S and leaves D alone. Starspots mostly move D.

**Search.** Line + sine on S, periods 40 to 1500 days, frequency step 1/(10 x time span), extra scatter added until the straight line has chi2 per degree of freedom 1.
Statistic: improvement of the sine over the line, divided by the remaining chi2 per degree of freedom. p = share of 5000 shuffles of the sectors that do at least as well anywhere in the range.

**A lead must pass all of these**
- a. p < 0.002.
- b. At that period, `claude`, `gpt` and `deepseek` each show the same wave on their own: amplitude vector within 50% or 2 sigma of the combined one. `grok` too, if its errors allow a 3 sigma test.
- c. With at least 7 secondary sectors: primary and secondary alone agree within 2.5 sigma, point the same way, and D is smaller than S at that period. Without them the lead is marked "one eclipse type only".
- d. Dropping any single sector keeps p < 0.02.
- e. It survives when a parabola is added to the straight clock.
- f. Periods within 3% of 365 or 183 days are kept but marked "TESS year, suspicious".

**False alarms.** (1) The whole procedure on shuffled sectors. (2) The whole procedure on channel D, where a third body cannot show up. Leads in D measure what spots and slow errors can fake.

**Planted waves.** 3, 5, 10 and 20 s (half the full swing), random phase, periods spread evenly in log between 40 and 1500 days, put into both eclipse types and all four teams, weakened by the
averaging over a 27-day sector. Found = passes a to d within one frequency resolution element of the planted period.

**After that, per lead:** new timing with my own code from the light curves, spot checks, Gaia DR4 orbit tables, smallest companion mass, then arXiv, ADS and Transit Trials for earlier reports.
