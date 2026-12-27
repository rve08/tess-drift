STANDS

# V339 Cas | The fades recur. Their cause is open.

Gaia 427087807010098048. I recover a 36% sharp loss every **240.487 days**, a variable shallower depression near day +41, a recovery near +57 and a broad minimum near +81. The broad minimum has become appreciably shallower. These are properties of the light curve. They do not establish a dark companion, a disc, three separate bodies or novelty.

## Observing plan as of 25 December 2026

|Cycle|Approximate midpoint UTC|Statistical shift in days, central 95% of refits|Monitor nightly, inclusive UTC dates|
|---|---|---|---|
|10|2 Mar 2027, 21 h|−0.57 to +0.72|22 Feb – 11 Mar 2027|
|11|29 Oct 2027, 09 h|−0.62 to +0.78|21 Oct – 6 Nov 2027|
|12|25 Jun 2028, 20 h|−0.66 to +0.84|17 Jun – 4 Jul 2028|

**Allow ±3 days for each actual midpoint** as a planning margin. This is deliberately wider than the statistical interval. Start at least eight days before and continue at least eight days after the nominal midpoint. That leaves about four to five days on each side for the event itself and at least a night of baseline. Extend if still faint. Concentrate several measurements per night around days −3 and +3, in matched bands with stable comparison stars. For the first event prioritize 25 Feb – 8 Mar in Belgium, with the wider dates above for baseline. These are calendar windows, with no weather or local horizon assumptions. The hour just identifies the centre of the model.

I fitted only optical data within 10 days of the sharp trough, on both sides. A linear clock and symmetric logistic edges give JD 2459062.5045 + 240.48657 E. Width at half loss 6.19 d (bootstrap 5.60–6.73), nominal 10–90% transition 2.13 d, loss 35.95% (33.9–38.1). Whole-cycle resampling, seed 339, 999 converged of 1,000, gives P = 240.435–240.547 d central 95%. This propagates clock uncertainty under a fixed profile. It excludes future shape changes. Separate ASAS-SN and ZTF fits give 240.524 and 240.440 d. Trapezoid, asymmetric, Gaussian, relaxed flags and fixed baseline move the last prediction by up to 0.47 d. Fitting only through 2020 and sliding that template over later data gives offsets +0.17, −0.21, −0.74, −0.45, −2.07 and +0.02 d for E=2,3,5,6,8,9. E=8 has **one** clean low night, so this is a stress test, not a measured two-day drift. The ±3 d budget rounds that extreme plus the largest bootstrap excursion up. It cannot cover arbitrary period changes.

## Event ledger

[All 57 optical windows](v339_events.csv) give the sampled date, flux loss, number of nights, and the actual inside and outside half-depth brackets for each of the three features in every cycle from 2014 to 2026. [Individual measurements](v339_night.csv) include WISE and Gaia colours. Below, each entry gives the **deepest sampled night / loss in percent / span in days**. A range runs from the observed span above half that loss to the separation of the two outer measurements. A plus gives only the observed span. A question mark means unresolved. A dash means no sampling. Parentheses are weak or edge measurements. Dates are MM-DD in the sharp event's year unless marked with the next year. Peaks can be biased high by noise or low by gaps. Bounds assume a continuous trough between observations, and individual notches can shorten a run. They are sampling brackets, not confidence intervals or contact times.

|E, year|Sharp|Middle|Broad|
|---|---|---|---|
|−9 2014|08-27 / 42 / ?|—|11-24 / 29 / 9.9+|
|−8 2015|(05-01 / −3 / ?)|06-09 / 11 / 9–17|07-21 / 25 / 9+|
|−7 2015|—|2016-02-10 / 18 / ?|2016-03-10 / 25 / ?|
|−6 2016|08-19 / 33 / 3–11|10-08 / 17 / 13–18|11-04 / 29 / 17–32|
|−5 2017|—|06-01 / 14 / 9+|07-08 / 25 / 7–17|
|−4 2017|12-14 / 35 / ?|2018-02-05 / 11 / ?|2018-03-11 / 22 / ?|
|−3 2018|08-12 / 28 / 5–7|09-29 / 29 / 3–11|10-27 / 25 / 15–20|
|−2 2019|—|05-28 / 26 / 10+|06-29 / 28 / 21–23|
|−1 2019|12-05 / 36 / 5–11|2020-01-23 / 15 / 3–15|2020-02-26 / 14 / 18+|
|0 2020|08-02 / 37 / 5–7|09-16 / 16 / 17–20|10-18 / 21 / 10–13|
|1 2021|—|(05-13 / 7 / ?)|06-18 / 30 / 13–21|
|2 2021|11-24 / 35 / 3–6|2022-01-14 / 15 / 5+|2022-02-12 / 26 / 7+|
|3 2022|07-25 / 35 / 2–7|09-07 / 16 / 3–11|10-12 / 32 / 18–23|
|4 2023|—|—|06-02 / 16 / ?|
|5 2023|11-17 / 41 / 6–8|(12-31 / 6 / ?)|2024-01-31 / 18 / 17–28|
|6 2024|07-11 / 35 / 5–13|08-11 / 7 / 1–4|10-02 / 22 / 18–22|
|7 2025|—|—|06-03 / 11 / 4+|
|8 2025|11-03 / 29 / ?|12-22 / 12 / 24+|2026-01-12 / 9 / 12+|
|9 2026|07-06 / 36 / 2+|08-19 / 14 / 16–20|09-16 / 14 / 7–18|

Windows are −5..+5, +22..55 and +60..106 d. Brackets require a sampled peak ≥15%, 7%, 7% respectively and adjacent spacings ≤6, 10, 12 d. These are descriptive cuts. In particular E=6 middle is marginal. Earlier WISE coverage is sparse and supplies no other sampled sharp core. Relaxed ASAS-SN cuts recover a possible E=−7 sharp point (JD 2457378.792, ~33%, quality 1280) and extra E=8,9 points. I excluded those flagged data from the ledger. Gaps do not count against recurrence.

## Attempts to break the clock and the interpretation

* The free-phase seven-day box scan (235–246 d, 0.01 d grid) peaks at 240.54 d in ASAS-SN and 240.48 in ZTF. With fixed survey baselines, nine cycles meet the two-night, ≥15% loss rule within ±6 d. ASAS-SN alone has six such cycles, ZTF five, Gaia G two single-night detections. Even and odd median central losses are 34.9% and 35.0% by cycle. At the extra half-period crossings 38 optical rows have median loss 0.35%, none above 25%. Dividing the period by 3–6 also predicts many missing sharp fades. A longer orbit with identical repeated features remains possible.
* Gaia sees the target 0.55 and 0.41 mag below its median at the two sharp events. Four nearby control series change by ≤0.011 mag. The faint 7.48 arcsec neighbour has erratic measurements but all listed neighbours inside 10 arcsec together supply just 2.2% of target G flux. A closer unresolved blend survives. WISE W1 and W2 lose 32.3% and 31.9% near the 2020 centre, one visit only. There is no comparable WISE coverage at +72..91. No infrared null can be claimed there.
* Across +50..105 the cycle median loss is 9.4% versus −0.5% at −110..−15. At +72..91 all 19 optical cycles exceed 5%. Median loss early/late is 21.7/13.2% by cycle. The correlation with cycle number is −0.85 (Spearman), still −0.83 requiring three nights. Correcting for phase with the common broad profile and using within-band baselines gives −0.76 in ASAS-SN g, −0.61 and −0.42 in ZTF g and r. Both ASAS-SN g cameras separately give negative trends. Coverage, dilution and moving features can bias amplitudes. The evidence supports a change, not a monotone law.
* At +38..51 the median loss by cycle is 10.7%, against 3.0% at +15..25 and 2.4% at +54..61. Every one of 12 cycles with both middle and recovery data shows a positive contrast (median 8.1 percentage points using one median per night). The broad feature also beats recovery in 13/13. The phase bins were explored on these data. These are replication diagnostics, not discovery probabilities.
* Leaving a cycle out at a time, refitting the clock, then testing on the omitted nights gives the following RMS errors in percentage points of flux. Local baseline calibration uses off-event observations of the tested cycle. The comparison tests shapes conditional on the clock search and those baselines.

|Model|Sharp ±10 d|Later +15..110 d|
|---|---:|---:|
|Three Fourier harmonics|14.83|6.65|
|Ten harmonics|11.48|5.23|
|Compact Gaussian alone|5.28|11.58|
|Symmetric softened edges alone|5.00|11.58|
|Edges and one exponentially decaying tail|6.20|9.24|
|Edges and one later Gaussian|5.00|6.97|
|Edges and two later Gaussians|5.00|5.34|
|Unequal edges and two later Gaussians|4.68|5.34|

A uniform opaque circular occulter crossing a uniform star gives 4.81 on the sharp interval alone. Allowing partial opacity gives 5.24 out of sample. Geometric fits assume constant projected speed. The symmetric and asymmetric fits differ little (9 of 15 test cycles favour asymmetry). In 2020 the loss fell from 33% to 2% in 0.80 d, while ingress was more gradual. A sharp rim is plausible. A compact, dense cloud also works. The two later Gaussians fit at +40.6 and +80.9 d with widths about 24 d each and depths 10.6% and 21.1%. Adding the middle feature wins 13/19 cycles after day 15. A single smooth tail misses the re-deepening. Structured material, two or more concentrations, or an eclipsing system with additional variable absorption remain degenerate. The number of flux minima does not count physical objects.

If surface temperature changes dominate, look for a large repeatable colour or spectral-type swing, pulsation velocities or spot-driven variations and drifting phases outside the sharp interval. Instead the paired central g−r change is +0.019 mag (9 pairs), Gaia BP−RP +0.019 (2 nights), with a comparable infrared loss. At the broad event BP−RP reddens by 0.034 mag (8 nights). Nearly grey loss and the repeatable fast edges favour occultation over a smooth temperature wave. A radius change at fixed surface brightness would require about a 20% radius drop for 36% loss. A grey intrinsic process, locked activity, an ordinary luminous eclipse or variable circumstellar matter cannot be eliminated by colours alone. Simultaneous high-cadence colours and line profiles before, through and after both edges could distinguish temperature, velocity and selective obscuration.

## Reproduction and limits

[Prior rule](RULE_v339.md). Run v339_data.py, v339_look.py, v339_time.py, v339_events.py, v339_shapes.py and v339_stress.py in teams/gpt with the team venv. Corresponding text outputs, v339_boot.csv and the two CSVs above are saved. Inputs from teams/deepseek3/cache are asassn_7035080_lc.csv (Sky Patrol V3 release 85548276addd484b, Shappee et al. in prep., Kochanek et al. 2017, Shappee et al. 2014), gaia_neighbours_72arcsec.csv and epoch/42708780* photometry. From teams/deepseek/cache/disc_ir use B_ztf_lightcurve.csv, B_allsky* single exposures and B_neowiser_p1bs_psd.csv. No duplicate AllWISE compilation.

Quality zero and detected for ASAS-SN, catflags zero for ZTF, magnitude errors below 0.08. Gaia uses the modal processing flag 564, ≥6 G CCDs and band S/N >25. WISE uses unmasked A quality, frame quality ≥5, no moving object. ZTF and WISE within 1.5 arcsec. Night medians by band and camera, optical fit uses V, g, zg, zr and Gaia G. Reference magnitudes from −110..−15 d, adjusted in flux by cycle using −70..−6, +6..17 and the phase boundary below −110 or above +113 when ≥4 optical rows exist. Sharp fit uses soft-L1 loss and downweights nights with multiple rows. Gaia time treated as JD−2455197.5, ASAS-SN BJD, ZTF HJD and WISE MJD shifted to JD. Minute-scale time differences are immaterial here. First diagnostic print failed on array dimensions and was corrected before the final run. All results are independent raw-data measurements.
