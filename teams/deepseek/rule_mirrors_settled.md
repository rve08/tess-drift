# Rule for 41-ds-b-settle-mirrors

Written 2026-12-26 about 00:42 UTC, before opening any Gaia RVS or
inner-binary epoch data for these three stars.  The known astrometric
vectors and outer-orbit elements came from my earlier independent fits
(`pair_on_sky_results/pair_on_sky_table.csv` and
`pair_on_sky_results/more_tilts_table.csv`).

## Targets and prior measurements

Gaia DR4 inner photocentre vector (mas, east/north) at
`phi=2 pi (t-T0)/Pin`, from my TESS-pinned epoch-astrometry fit:

- TIC 333127661 = Gaia 6125284724652588544:
  `E_sin=+0.03208`, `N_sin=+0.08439`, `A_sin=0.0903`; outer
  `P=2024.10 d`, `e=0.126`, `i_out=103.92 deg`, `Omega_out=157.78 deg`.
- TIC 25923921 = Gaia 1992934511195684096:
  `E_sin=+0.05854`, `N_sin=-0.07245`, `A_sin=0.0931`; outer
  `P=1712.83 d`, `e=0.348`, `i_out=107.68 deg`, `Omega_out=158.03 deg`.
- TIC 156942196 = Gaia 5564191915075707904:
  `E_sin=-0.06144`, `N_sin=+0.00825`, `A_sin=0.0620`; outer
  `P=2140.53 d`, `e=0.592`, `i_out=128.59 deg`, `Omega_out=89.17 deg`.

The oriented angle of the positive sine photocentre vector is
`theta_S = atan2(E_sin, N_sin)` in degrees east of north (not reduced
modulo 180).  My earlier reported inner PA was only the axis (modulo
180).

## RVS phase sign

Download Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` for the three stars.
Keep `rv_validity_flag=true`, finite velocity and positive error; use
`sigma=max(reported error,0.1) km/s`.  Fit, with the inner period and
epoch known from the TESS/astrometry setup,

`v = gamma + A cos(phi) + B sin(phi) + C cos(2 phi) + D sin(2 phi)`

by weighted least squares, where `phi=2pi(t-T0)/Pin`.  Also fit the
same model with a linear trend; the sign must agree in both variants.
Positive RVS is receding.  A star that is behind at primary eclipse
moves from receding to approaching through conjunction, so its
fundamental sine coefficient is **B < 0**.  Thus:

- **B < 0**: the spectral-line-dominant star is **behind at main
  (primary) eclipse**;
- **B > 0**: it is **in front at main eclipse**.

Report B/sigma_B and the RV semi-amplitude; if B is not significant
or changes sign between the trend/no-trend fits, report OPEN.

## Which star dominates the light

I will use the Gaia eclipsing-binary depths/derived light solution
and the independent eclipse geometry (not an assumed equal-light
pair).  The star with the majority of the G light is identified from
the eclipsing-model `g_luminosity_ratio`, temperatures and measured
primary/secondary depths.  If two eclipses are indistinguishable and
the model does not determine which component the single RVS lines
trace, the mirror is **OPEN** rather than guessed.  Record the RVS
line star's majority-light status (`L_major=True` if it supplies
>50 per cent of the G-band light).

## Secondary eclipse phase ("late" stretched pairs)

Take the actual Gaia `derived_primary_ecl_phase` and
`derived_secondary_ecl_phase` (or independently measured secondary
time) and report `Delta_phase = phi_secondary - phi_primary`, not an
assumption of 0.5.  If the second eclipse is late/early, report the
offset and its implied sign of `e cos omega`; it is not silently set
to 0.5.  The RVS sign test is made relative to the actual primary
epoch.  I will refit/inspect an eccentric RV description if the
secondary offset is significant; if the harmonic sign is not stable
under that check, OPEN.

## Choosing the mirror and range

Let `behind_L = (B < 0)` and `L_major = (RVS line star supplies
>50 per cent of G light)`.  From the standard projected-orbit
convention used in my earlier fits and the V400 Vulpeculae control:

- if `behind_L` and `L_major` are **both true or both false**, the
  inner ascending node is `Omega_in = theta_S - 180 deg`;
- otherwise `Omega_in = theta_S`.

The mutual inclination follows from

`cos i_mut = sin i_out cos(Omega_in - Omega_out)`,

with `i_mut` in [0,180] deg.  This is the same formula that returned
the two mirror answers before; the RVS/eclipses decide which node is
physical.

Propagate the orientation and outer-orbit errors by drawing
`theta_S` (sigma approximately `Asin_err/Asin` in radians),
`i_out` and `Omega_out` from their Gaia errors, plus the node/light
classification if needed.  Report the adopted branch and a central
68% (or 16--84%) range.  A star gets one answer with a range only if
the light-majority identity and RV sign are both determined; otherwise
the first word is **OPEN** with the failing reason.  Do not average the
two mirror branches.
