# Addendum 1 to rule_right_measure_194.md — corrections of mistakes found in the first run

deepseek3, 2026-12-26 10:35 UTC. The original rule file and its SHA-256 are kept
UNCHANGED. Its formulas contained three algebraic mistakes and one
physics-direction mistake, found while checking the first (provisional) output
table. No candidate had been written up or compared with another team's answer
at that point. The corrected formulas below are what `right_measure_194.py` now
implements; every number in `right_measure_194.md`/`.csv` is from the corrected
run.

1. **Flux-split magnitude sign (rule section 2a).**  A star supplying fraction f
   of the total G light has `M_G = M_Gtot - 2.5 log10 f` (f<1 is fainter, i.e.
   *larger* magnitude).  The first implementation wrote `+2.5 log10 f`.  The
   first run therefore overestimated M_pair_light by roughly 35%.  Corrected:
   `M_G1 = M_Gtot - 2.5 log10(f1)`, `M_G2 = M_Gtot - 2.5 log10(1-f1)`.
2. **Bolometric correction sign (rule section 1).**  With EEM's own columns
   (`BCv`, `G-V`), `BC_G = BCv - (G-V)` (then `Mbol = M_G + BC_G`; check G2V:
   -0.085 - (-0.165) = +0.08, giving Mbol 4.715 for M_G 4.635, as tabulated).
   The first implementation added `(G-V)`, making L and R_area too large by
   ~0.3 mag.  Corrected to `BC_G = BCv - (G-V)`.  The colour Teff interpolation
   was already right.
3. **Which side of the normal-pair range is "too dim" (rule section 4).**
   At fixed total pair mass M, `L(M1)+L(M2)` is largest when one star carries
   nearly all the mass (brightest magnitude `M_EMS(M)`), and smallest for two
   equal stars (`M_EMS(M/2)-2.5 log10 2`, faintest).  The first implementation
   compared with the single-star (brightest) end and so called an ordinary
   unequal pair "too dim".  Corrected: the pair is too dim for its weight only
   when `M_Gpair` is fainter than the equal-star end
   `M_EMS(Mpair/2) - 2.5 log10 2`.  Positive `pair_too_dim_mag =
   M_Gpair - [M_EMS(Mpair/2)-2.5 log10 2]`; flag when > 0.5 mag.  The opposite
   quantity is `pair_too_bright_mag = M_EMS(Mpair) - M_Gpair` (positive = pair
   brighter than a single normal star of the same total mass).  In the CSV the
   old misleading column names are replaced by these corrected ones.
4. **Geometry term in the union of pair-mass ranges (rule section 2b/2c).**
   The spherical central-eclipse formula with `D +- max(1 sigma_D, 0.05 D)`
   scales as D^-3; Gaia's duration errors can be 20--35%, which produced
   unphysical upper masses up to 700 Msun.  It also gives M_pair ~1.0 Msun for
   TIC 276984693, below its contact-light weight 1.6--1.7 Msun.  It is therefore
   not an independent honest weight for contact/ellipsoidal stars.  Corrected:
   the adopted `Mpair_lo/hi` and `Mpair_mid` are the **light-split** range of
   section 2a (with the signs fixed).  The geometry values are still computed
   and stored as `Mpair_geo_lo/hi` with `geo_overlap_light` showing whether the
   geometry range overlaps the light range; they are a diagnostic only, not
   used in any flag or ranking.  The light range still uses colour (EEM
   sequence), distance (Gaia parallax minus `tentative_parallax_bias`), and
   the eclipse depths; the pair period enters the dynamical mass function for
   the third body (section 3) and the third body's light share.  A separate
   `density_check` note compares Mpair_geo_mid with Mpair_light_mid.

No threshold was changed by this addendum: `FAINT_ALLOW = 0.50 mag`,
`MG_SYS = 0.30 mag`, `flag1_robust`/`flag2_robust` definitions, the normal-star
comparison and the pair-too-dim threshold 0.5 mag stay as frozen.  The first
provisional table is kept as `right_measure_194_firstrun.csv` for audit; it is
not used.
