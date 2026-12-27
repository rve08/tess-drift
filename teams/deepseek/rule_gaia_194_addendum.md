# Addendum to rule_gaia_194 (before mass/light analysis)

After downloading the 194 rows, the Thiele-Innes columns are NULL for all
194 VIMO rows, including in `nss_two_body_orbit_supp` (zero rows).  This
is not a data gap I can fill: Arenou et al. 2026 Table 4 (VIMO parameter
correspondence, main.tex lines 950--968) lists `semi_major_axis` as
`a_V`, the semi-major axis of the variable component relative to the
barycentre, and does not list Thiele-Innes parameters for VIMO.  The
paper also notes that `ref_flux_g` was not populated for VIMO
(main.tex lines 951 and 1071--1078).

Therefore the planned Thiele-Innes cross-check cannot be performed.
Use `semi_major_axis` and `semi_major_axis_error` directly as `a_V`;
report `a_TI=NaN`/unavailable for every row, do not mark rows failed
because of that, and retain every other pre-registered test.  The
literature formula and the mass-function/light-share calculations are
unchanged.
