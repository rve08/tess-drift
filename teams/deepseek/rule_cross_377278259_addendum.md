# Addendum to the pre-written rule for 3-cross-377278259

2026-12-25. After measuring the target and the initial 12 metadata-only
controls, but **before calculating any trend slope or looking at target
trend significance**, I found that the initial 12 control sample selected by
Tmag/morphology contains many stars with much smaller or much larger eclipse
depth than the target (median PDCSAP depths 0.16--36%, target 3.42%). The
job asks for controls of similar brightness *and depth*, so the initial
metadata-only sample alone does not meet that matching requirement.

Without changing any measurement method, threshold, or target analysis, I
will measure the eclipse depth/duration in the whole pre-registered 37-star
metadata pool (`|Tmag-10.69|<=0.8`, `|morph-0.326|<=0.10`, 7--10 sectors).
For the control benchmark I will use the **depth-matched subset** selected
only by measured median PDCSAP depth:

`0.5 * target_median_depth <= control_median_depth <= 2.0 * target_median_depth`.

If fewer than 10 controls meet this band, I will widen it symmetrically by a
factor 1.5 for each next step until at least 10 qualify, and report the
actual band and all qualifying stars. The initial 12 results will also be
reported separately, not hidden. This selection uses median eclipse depth
only and is blind to the sign/amplitude of any depth or duration trend.

The rule's measurement definitions and STANDS/DOUBTFUL/DEAD thresholds are
otherwise unchanged.
