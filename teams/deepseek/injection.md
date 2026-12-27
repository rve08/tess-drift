# Injection-recovery test (deepseek Round 1)

## What was injected

The test used the **20 quietest unflagged (`N`) stars that had at least seven
usable primary sectors** in my real Round-1 measurement
(TIC 387562256, 272467271, 268383780, 352979549, 316450573, 266920154,
256640207, 358018612, 343326909, 260269456, 158988347, 470085533, 164781045,
259589049, 299091036, 284457791, 351287412, 275259749, 261332760, 48356677).
Their baseline O-C peak-to-peak was 7--78 s (median 35 s), their median
errors 5.2--23.4 s, and all were unflagged in the unmodified analysis. This is
a sensitivity test on well-behaved light curves, not an unbiased estimate of
the population recovery rate.

For each star I added a smooth time shift to every sector's time stamps,
constant within a sector and equal to the drift evaluated at that sector's
centre. For each amplitude `A` in **20, 60 and 200 s**, the drift shape was
calibrated so that its peak-to-peak **after removal of a straight line over
the observed sectors** was exactly `A` (the injected effective p2p in the
primary sectors used was 19.98--20.04, 59.99--60.12 and
199.98--200.4 s). Two shapes were tested:

* quadratic in time (slow acceleration);
* sinusoid, one full cycle across the observed sector-time span.

I then reran the complete pipeline from the FITS files -- folding, baseline
removal, template shifts, shared linear ephemeris and all four frozen
detection conditions. **"Recovered" means all four frozen conditions fired**
(class T, A or U); no class was required. The 120 individual outcomes are in
`injection_results.csv`.

## Results

| drift shape | amplitude (s) | recovered / 20 | median measured p2p (s) | recovered with p2p within 0.5--1.5x of A |
|---|---:|---:|---:|---:|
| quadratic | 20 | **2** | 44.2 | 0 |
| quadratic | 60 | **15** | 78.4 | 10 |
| quadratic | 200 | **18** | 212.6 | 18 |
| sinusoid | 20 | **2** | 34.1 | 0 |
| sinusoid | 60 | **15** | 71.9 | 10 |
| sinusoid | 200 | **19** | 206.3 | 18 |

The injected timing shifts were generally measured, but at 20 s the O-C
excursion is comparable to the quiet-sample scatter and to the frozen rule's
5x-median-error threshold: only 2/20 passed the full rule for either shape
(median measured p2p was 34--44 s because baseline structure is included in
the p2p). At 60 s, 15/20 passed; the main remaining failures were the
leave-one-sector-out condition (rule 4), with a few failing rule 2 or 3. At
200 s, 18/20 quadratic and 19/20 sinusoid injections were recovered; the
unrecovered quadratic cases (TIC 272467271 and 343326909) and the unrecovered
sinusoid case (272467271) were stopped by rule 4, despite large delta-BIC
values. No recovered injection was class A; recovered classes were U or T
(T only where secondaries existed and correlated).

Only 18/20 of the 200-s recovered cases (and 10/20 of the 60-s cases) also
had measured p2p within a factor 1.5 of the injected amplitude, because
natural baseline O-C structure contributes to the absolute p2p even in this
quiet sample. Thus the **frozen detection rule is sensitive mainly to
>=60 s drifts in this sample; 20 s is below its practical threshold for most
of them**, while 200 s is recovered almost always except where one sector is
essential to the signal (rule 4). These are recovery counts, not a false
alarm rate; the latter belongs to Round 2.
