# Alternating orbits in TESS binaries

**No exact alternating clock passed among 54 usable binaries.** The most informative result came from the controls. TIC 220430912 and TIC 141622065 have coherent variations close to 6.5 and 7.5 cycles per orbit. Over the observations they drift by **13.4 and 15.3 whole cycles** relative to those ratios. The signals can masquerade as several orbital features when eclipse data are masked. Neither is evidence for an exact lock.

|TIC|Test frequency per day|Nearby fitted frequency per day|Cycles per orbit|Early / late semiamplitude, ppm|Phase difference at fitted frequency|
|---|---:|---:|---:|---:|---:|
|220430912|3.197759|3.202743|6.51013|1050 / 1089|1.2°|
|141622065|2.561522|2.567375|7.51714|462 / 515|2.2°|

These are exploratory local fits using the full baseline to choose frequency. The two halves check consistency, with no independent prediction implied. Frequencies are printed to reproduce the fit, not as errors. A [published table for TIC 220430912](https://events.camk.edu.pl/event/86/contributions/543/attachments/321/937/Eze_Annual_Report_Feb1_2024.pdf#page=4) already lists 3.2028 per day. [Figure 7 of the TESS pulsator survey](https://doi.org/10.3847/1538-4365/aca284) includes TIC 141622065. I could verify that inclusion in the indexed text, but could not open the publisher's full tables to establish priority for the exact frequency. No new pulsator or physical origin is claimed.

## Why the control hits matter

I refitted the original quality-zero two-minute samples after removing a separate orbital waveform per sector (256 phase bins, same projection applied to the sine and cosine columns). For TIC 220430912 fitting three frequencies individually, at the central peak and ±2 orbital frequencies, gives 638, 1070, 603 ppm in increasing frequency order. Fitting them together gives **61, 1065, 32 ppm**. The strong outer peaks largely follow from the observing window. For 141622065 the corresponding values are 190, 490, 229 separately and 125, 569, 86 jointly. Additional variability is plausible there. Including all three exact and all three displaced terms together leaves 53 ppm at each exact central frequency, against 1067 and 555 ppm at the displaced ones. No pixel localization was attempted. [Original-cadence fit log](own_alias.txt)

## Fixed search and failure tests

The [one-page prior check](own_prior.md) covers project jobs, arXiv and Zenodo through 25 December 2026. The [rule](RULE_own.md) and [SHA-256](RULE_own.sha256) preceded extraction. I used the 100 pilot stars and 1,453 cached TESS SPOC sectors. No new survey requests. The photometry, eclipse parameters and sample were already known to this team. This test of alternating out-of-eclipse flux was new here.

At each unmasked phase take half the middle orbit's flux minus a quarter of each adjacent orbit. This cancels a steady binary waveform and linear changes at that phase. A sign reversal from orbit to orbit survives with unit gain. Reverse the sign on odd centre orbits, then fit a sine and cosine at each of 12 fixed ratios from 1.5 through 12.5. The 128-point grid uses only short bracketing interpolation. Both eclipses are masked. Coefficients are averaged equally across sectors. For n sectors with complex coefficients z the coherence score is −(n−1) ln[1−|Σz|²/(n Σ|z|²)]. The cut is 14 plus amplitude, phase agreement and leave-one-sector-out checks described in the rule. No optimization of the period in the detection step.

Of 877 sectors with enough triples, 763 belong to the 54 eligible stars. Their periods range from 0.725 to 4.720 d and the shortest baseline is 1,120 d. **46 targets failed coverage**, all with fewer than eight sectors passing, including 19 with none. Long periods are particularly disadvantaged. TIC 300932479 used the frozen catalogue fallback. This measures exact ratios relative to the adopted clock. A wrong binary period, variable delays, spot evolution or a changing signal could hide real variability.

|Injected semiamplitude|1.5 cycles per orbit|6.5 cycles per orbit|
|---|---:|---:|
|200 ppm|14/54 (26%)|25/54 (46%)|
|1000 ppm|41/54 (76%)|50/54 (93%)|
|3000 ppm|49/54 (91%)|53/54 (98%)|

Each of 324 synthetic examples adds a random-phase sinusoid at original timestamps by linear superposition, retaining the actual TESS flux, timing, masks and gaps. One realization per star, ratio and amplitude. Passing required the planted ratio and phase within 30°. The faint end is incomplete. No occurrence rate follows without modelling that selection and the 46 exclusions.

* In 5,000 sign-randomized catalogues keeping all frequencies together per sector, **0 false star hits in 270,000 star trials**, 0 catalogues with a hit. This null destroys inter-sector coherence.
* In 100 nearby-frequency controls, **3 star hits in 5,400 trials**, 2 catalogues with a hit. TIC 220430912 accounts for one and TIC 141622065 for two. Six frequency hits collapse to those three star hits. These trials rotate sector coefficients by a random offset of 3–30 cycles over the time span, approximating each sector at its midpoint. Real displaced signals survive that control. Neither experiment gives a universal false-positive probability.
* The original maximum among 648 tests was 6.04. Sign randomization reached at least that in 3,294/5,000 catalogues. The strongest miss, TIC 299091036 at 7.5, has 109 ppm and a 6.5° early/late difference but individual sectors scatter strongly. Reducing or enlarging both masks gives scores 4.93 and 4.95. Doubling grid density gives 50 ppm and 1.91. A local scan reaches just 6.13. In the original samples the exact single-frequency amplitude is 34 ppm. Simultaneously fitting nearly coincident frequencies is ill-conditioned (condition number 883), so I discard that decomposition. Nearly equal eclipse depths invite a period ambiguity, but using the pilot period changes the tested phase by only 0.043 cycles over the span.
* The next two scores, 5.73 for TIC 354926863 and 5.11 for TIC 179440289, both have amplitudes below 60 ppm. Doubling grid density reduces them to 1.16 and 0.82. For 179440289 the adopted period differs enough from the catalogue to move the tested signal by 21 cycles. No robust inference about a precise lock for that star.

## Audit trail

From teams/gpt run the team venv Python on [own_run.py](own_run.py), [own_check.py](own_check.py) and [own_alias.py](own_alias.py) in sequence. The first verifies the rule hash, runs injections and controls, then scores the original series. The second reconstructs scores from saved coefficients, replays the displaced controls and uses actual sample phases to scan ±30 cycles in 0.05-cycle steps for the strongest misses and displaced hits. The third checks the two control stars and top miss without the phase-grid sampling. Seed 382026.

[Coverage](own_coverage.csv) · [Exclusions](own_failed.csv) · [Planted examples](own_plants.csv) · [Sign controls](own_sign.csv) · [Offset controls](own_near.csv) · [Sector fits](own_sector.csv) · [All scores](own_results.csv) · [Run log](own_run.txt) · [Checks](own_check.txt)
