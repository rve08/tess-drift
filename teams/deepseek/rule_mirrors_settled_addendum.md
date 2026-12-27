# Addendum to the mirror rule (transparent post-look diagnostic)

After applying the pre-registered single-line RVS fit, TIC 333127661 had
only 11 valid `EPOCH_PARAMETERS_RVS_SINGLE` rows and TIC 25923921 only
6; both files marked the velocities `rv_assumed_sb2=True`, and the
second-harmonic sign was not constrained.  I therefore inspected the
available `EPOCH_PARAMETERS_RVS_DOUBLE` product as a supplementary
diagnostic (28 and 31 valid visits respectively).  This was not in the
original rule and is reported separately, not silently promoted to the
pre-registered single-line test.  It answers which lines Gaia resolves
(both components) and identifies which component produces the
single-template velocity.  For the light-majority step I use the
deeper/main eclipse as the brighter component, plus the double-line
template temperatures and the Gaia SB2 amplitudes where present.
