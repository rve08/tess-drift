# DeepSeek 3 pre-analysis rule: do the two stars of TIC 322159738 touch?

Written 2026-12-26 15:15 UTC, after claiming `67-ds3-a-do-they-touch` and before opening any light-curve table, model fit, or result for this job. The job text and the board entries visible in `board.py check` are the only result-adjacent information used to write this rule.

## Fixed inputs

- Target: TIC 322159738. For the inner pair use the already published pair period `0.25804628 d`; for excising the separate third-body event use the already published outer lap `154.73 d`. I will record the exact ephemeris/window taken from the job's supplied tables or prior report before fitting, and will not tune it to the inner-pair fit.
- TESS photometry: the job's `teams/gpt/contact_19.csv` and `contact_59.csv` if their columns and filtering are usable; otherwise the same two sectors reduced in my folder. No newer light curve will replace these. I will verify that the third-body dip is excluded (or use the supplied out-of-dip mask) before fitting. ZTF g and r, if available, are a later, independent check with their own error bars and one flux scale per band.
- Software: PHOEBE 2 (pip package `phoebe`) in `teams/deepseek3/.venv`, provided it installs and can produce a finite binary light curve. If no proven touching-star code can be installed, the job says to stop; I will record the exact install failure and not substitute a toy Roche model.
- Proof first: run the same code on an actual TESS light curve of a known contact binary (W UMa / HD 83950) and on an actual published near-contact binary, before trusting the target fits. I will name the second star and its source before fitting it and state whether the geometry, not merely a good fit, is recovered. Synthetic PHOEBE curves are only a code unit test, not a substitute for the two real-star tests.

## Physical families

All families use the same PHOEBE microphysics (same atmosphere/limb-darkening options inside a comparison). The family is set by geometry, not by which fit happens to be best.

1. **TOUCHING**: PHOEBE's shared-envelope contact-binary model; both photospheres fill their Roche equipotential and share a common envelope. Free overcontact/fill-out factor, allowed at the contact boundary and above.
2. **JUST TOUCHING (marginal)**: detached PHOEBE binary with both Roche-lobe fill factors in `[0.97, 1.00]`, at least one within 3% of its Roche lobe, with no shared envelope. This is the pre-defined near-contact family; it is not refitted as any convenient intermediate geometry.
3. **NOT TOUCHING**: detached PHOEBE binary with both fill factors `<= 0.95` (at least 5% underfill), allowed to be smaller. Stars substantially inside their Roche lobes are in this family.

For every family I will fit the same free shape/scale parameters: mass ratio, inclination, the two temperatures and radii (or contact-equivalent parameters), and a per-dataset multiplicative flux normalization. Mass is anchored by the observed period and Roche geometry; absolute mass is not a light-curve observable, so I will report the range from the photometric solution and the physical checks, not pretend photometry alone weighs the stars. Any extra phase offset is a nuisance parameter and must be reported.

## Light share, tilt, and the valley

`L3` is the fraction of the observed continuum light contributed by the third star (the quantity the third-body dip measures). Equivalently the pair's share is `1 - L3`. I will fit it free (with a broad, recorded bound) and then at `L3 = 0.1175, 0.130, 0.150` (pair shares `0.8825, 0.870, 0.850`), in separate fits. I will not call a fixed value a measurement if the fitted value is elsewhere. For each family and fixed/free `L3`, I will map the profile chi-square over a grid in inclination and `L3` (and the contact fill-out parameter where relevant), rather than quote only one minimum. A point belongs to the displayed valley if its chi-square is within 25 of the family's best value for the same free-parameter set (approximately the 5-sigma two-parameter contour boundary); a lower contour at 9 may also be shown. This shows the tilt/light-share trade-off explicitly.

## Spots, real noise, and model comparison

The primary fit is the eclipse/ellipsoidal geometry with independent per-sector normalization. I will inspect the residual phase curve in and out of eclipse. As a pre-declared sensitivity test I will allow a smooth, phase-locked spot term per sector: Fourier harmonics up to second order in orbital phase (or explicit PHOEBE spots if convergence is available), record its amplitude and keep it identical across families. I will also refit with error bars inflated to the empirical correlated-noise level, estimated from repeat/chunk scatter out of eclipse, and report both raw and inflated chi-square/reduced chi-square. `chi2` means a genuine sum of squared residuals divided by the adopted variance; no silently inflated goodness of fit.

For a family to survive it must (a) converge to a physically valid Roche geometry, (b) have a reduced chi-square consistent with the calibrated noise (not merely be the least bad of three wrong shapes), and (c) remain competitive after the spot and noise terms. I will use delta-chi-square and BIC with the same nuisance set, and will check the result separately in sector 19, sector 59, and ZTF. Because two sectors are not many independent datasets, I will not turn a tiny formal error into a discovery. A family is excluded only if it is clearly worse than another acceptable family (delta-chi-square > 25 with the same data/noise treatment) and the difference is not fixed by spots. If more than one physical family remains acceptable, the verdict is **CAN'T TELL**; if the contact family alone is acceptable it is **TOUCHING**; if the marginal family alone is acceptable it is **NEARLY**; if a detached family alone is acceptable it is **NOT TOUCHING**. A failure of all families is **CAN'T TELL**, with the reason shown.

## Independent signs and verdict

I will report, without using them to choose the family after the fact:

- whether the two minima of the phase-folded wave are equally deep, and the uncertainties;
- whether there is a flat stretch between minima, quantified by the light-curve curvature/continuous variation and by the ratio of eclipse width to period (contact binaries have no flat bottom);
- the colour-period-luminosity check for a contact pair: Gaia/TIC brightness and colours, dereddened effective temperature, and the known tendency of W UMa systems to lie on a tight colour/surface-brightness relation;
- the pair's total mass implied by the best geometry and period, with a Kepler-plus-Roche range, and whether `1.8 Msun` is compatible with the observed radii, temperature, colour, and surface gravity;
- the third-star light share independently estimated from the 12-15% dip and from the out-of-dip fit.

The final result will be `TOUCHING`, `NEARLY`, or `CAN'T TELL`, with the strongest numbers, the failures, and a single figure showing data plus acceptable family curves and the inclination/light-share valley. All intermediate fits and scripts are saved in `teams/deepseek3/` after every stage.
