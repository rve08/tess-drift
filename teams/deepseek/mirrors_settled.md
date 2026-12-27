# Mirror settlement for three TESS-pinned inner nodes

## Bottom line

- **TIC 333127661 = Gaia DR4 6125284724652588544 — LOW branch,
  `i_mut ~ 44.8 deg` (68% range 38.3--51.4 deg; 95% 32.1--57.9 deg).**
  Gaia resolves two sets of lines.  The hotter (Teff~6000 K) component is
  behind at main eclipse (B<0); the cooler (~5500 K) component, which
  dominates the single-template RVS product, is in front (B>0).  The
  positive-sine light-centre vector is at PA 20.8 deg east of north.
  This LOW answer uses the normal reading of the deeper/main eclipse:
  the eclipsed hotter primary is the light-majority component.  No
  secondary eclipse depth was measured for this star, so the light
  majority is not an independent photometric ratio; the opposite
  mirror would be 135.2 deg (129--142 deg).
- **TIC 25923921 = Gaia 1992934511195684096 — HIGH branch,
  `i_mut ~ 155.7 deg` (68% 149.4--160.4 deg; 95% 142.6--162.3 deg).**
  Gaia has double lines for both components.  The hotter (~7000 K)
  component is behind at primary (B<0); the cooler (~6000 K) component
  is in front (B>0) and dominates the single-template speeds.  The
  primary eclipse is deeper than the secondary (0.260 vs 0.244 mag),
  and the hotter primary is the slightly larger light share; this gives
  the HIGH branch.  The positive-sine light-centre vector is at
  PA 141.1 deg east of north.
- **TIC 156942196 = Gaia 5564191915075707904 — LOW branch,
  `i_mut ~ 40.1 deg` (68% 37.5--43.2 deg; 95% 35.0--47.3 deg).**
  This is the cleanest case.  Gaia has 32 single-line RVS visits and
  the inner solution is EclipsingSpectroSB1: the hot primary
  (Teff~6575 K vs 5239 K) supplies 97.6% of the pair's G light
  (`g_luminosity_ratio=0.02494`).  Its RVS has B=-62.74 +/- 0.56 km/s
  at the primary epoch, so the line star is behind at main eclipse.
  The positive-sine light-centre vector is at PA 277.6 deg east of
  north, selecting the LOW node.

All angles above are the **mutual inclination between the inner and
outer orbital planes**, not an outer inclination.  Ranges are
statistical: they include the inner-vector angle error
`sigma(theta_S)~Asin_err/Asin`, the outer i_out and Omega_out Gaia
errors, and nonlinear propagation through the inclination formula.
They do not include a covariance between the inner E/N components
(not saved in my earlier fit) or any astrophysical light-ratio
systematic.  If either light-majority assumption for TIC 333127661 or
TIC 25923921 is wrong, that star's mirror swaps to the alternative
reported above.

## Rule, hashes, and what changed

The pre-registered rule is `rule_mirrors_settled.md`, SHA256
`072bcf76a9fd016468641763d3ef25f0a8b591606364d686401f51a347d320cb`.
It was written before opening RVS data.  It specified the
single-line `EPOCH_PARAMETERS_RVS_SINGLE` sign test and required the
second-harmonic sign to be significant.

After that test showed the single-line product was too sparse for
TIC 333127661 (11 valid visits) and TIC 25923921 (6 valid visits), and
flagged both `rv_assumed_sb2=True`, I inspected the already available
double-line products as a **supplementary, post-rule diagnostic**.  This
is recorded in `rule_mirrors_settled_addendum.md`; it is not presented
as a pre-registered test.  For these two stars the double-line product
has 28 and 31 valid visits and resolves both components.  The
single-template velocity in those files matches the cooler/secondary
component and has the same positive sign in both the sparse
`RVS_SINGLE` valid subset and the full double-file
`radial_velocity_single` column.

## RVS fits at the inner period

`phi = 2 pi (t - T0)/P_in`; positive RVS is receding.  A star that is
behind at primary has `B<0` in `v = gamma + A cos(phi) + B sin(phi) +
C cos(2 phi) + D sin(2 phi)`.  T0 is the earlier TESS main-eclipse epoch
(956.8614, 979.8785, 961.614 BTJD, for TIC 333127661, 25923921,
156942196 respectively); RVS times are days since J2010.0, converted
by adding 1802.5 d to BTJD.  Errors are reported by Gaia; I use
`sigma=max(error,0.1) km/s` and scale the covariance by reduced
chi-square.  The linear-trend variants give the same signs.

| star | product / component | valid | A (km/s) | B (km/s) | B/sigma | rms (km/s) | interpretation |
|---|---|---:|---:|---:|---:|---:|---|
| TIC 333127661 | single-template H1 | 11 | +6.2 +/- 1.5 | +55.2 +/- 13.9 | +4.0 | 3.54 | front; sparse/H1 only |
| TIC 333127661 | single-template H2 | 11 | +3.4 +/- 4.4 | +38.0 +/- 45.6 | +0.8 | 3.19 | not significant |
| TIC 333127661 | SB2 hotter primary | 28 | -10.7 +/- 2.0 | -83.6 +/- 2.0 | -43 | 5.97 | **behind at primary** |
| TIC 333127661 | SB2 cooler secondary | 28 | +6.6 +/- 2.1 | +61.7 +/- 1.9 | +33 | 6.41 | **in front at primary** |
| TIC 25923921 | single-template H1 | 6 | +4.2 +/- 2.9 | +47.4 +/- 16.0 | +3.0 | 2.86 | front; only 6 valid |
| TIC 25923921 | SB2 hotter primary | 31 | -10.2 +/- 1.6 | -70.5 +/- 1.2 | -57 | 5.04 | **behind at primary** |
| TIC 25923921 | SB2 cooler secondary | 31 | +4.1 +/- 1.4 | +55.7 +/- 1.1 | +50 | 4.53 | **in front at primary** |
| TIC 156942196 | single-line H1 | 32 | +2.17 +/- 0.51 | -62.80 +/- 0.55 | -113 | 2.00 | **behind at primary** |
| TIC 156942196 | single-line H2 | 32 | +1.88 +/- 0.54 | -62.74 +/- 0.56 | -112 | 1.92 | same sign |

The single-template velocities in the double files (28/31 epochs) are
well fitted with B=+60.8+/-0.4 (TIC 333127661) and
B=+53.6+/-1.3 km/s (TIC 25923921), matching the cooler secondary
component (B=+61.7/+55.7), not the hotter primary.  Thus:

- **TIC 333127661:** Gaia sees both sets of lines in the double-line
  product; the single-line template follows the cooler Teff~5500 K
  component.  That component is in front at primary.  The Teff~6000 K
  primary is behind at primary.
- **TIC 25923921:** both components are in the SB2 product; the
  single-line template follows the cooler Teff~6000 K component, which
  is in front at primary.  The hotter Teff~7000 K component is behind.
- **TIC 156942196:** only the single-lined primary is in
  `EPOCH_PARAMETERS_RVS_SINGLE`; its Teff~6575 K lines are the ones
  measured, and it is behind at primary.  No second RVS component is
  present in the double product (empty response).

## Light-majority check

- TIC 156942196: Gaia EclipsingSpectroSB1 gives Teff 6575/5239 K,
  `mass_ratio=0.610`, `g_luminosity_ratio=0.02494` (secondary to
  primary).  Primary light share = 1/(1+0.02494) = 0.976.  No
  ambiguity.
- TIC 25923921: double-line templates are Teff 7000 vs 6000 K.
  Gaia's two eclipse depths are 0.260 and 0.244 mag, with the primary
  the deeper; the hotter primary is the eclipsed star at primary and
  the slightly larger light share.  The SB2 mass ratio from
  K_primary/K_secondary = 71.7/56.5 = 1.269, and the photocentre
  amplitude (0.0931 mas) with those K's gives nominal inner light
  fractions f_hot=0.61 or 0.26 (sin i~1; third-light dilution not
  measured).  The Teff ordering and deeper primary both favour the
  0.61 solution, so the hot primary is the majority-light component.
- TIC 333127661: double-line templates are Teff 6000 vs 5500 K.
  The primary eclipse is detected at depth 0.261 mag, while Gaia's
  second eclipse is not detected/not parametrised; the hotter
  primary is the eclipsed star.  The same photocentre-amplitude check
  gives f_hot=0.66 or 0.19, with the Teff ordering and deeper eclipse
  favouring 0.66.  There is no secondary depth, so this light-majority
  inference is weaker than for TIC 25923921; if the cooler component
  actually dominated, the branch would flip to 135.2 deg.

## Eclipse phases: do not assume the secondary is at 0.5

From Gaia DR4 `vari_eclipsing_binary`, primary/secondary derived phases:

| star | primary phase | secondary phase | Delta phase | secondary is | note |
|---|---:|---:|---:|---|---|
| TIC 333127661 | 0.298038 | missing | -- | unknown | secondary depth/phase not measured; 0.5 was never imposed |
| TIC 25923921 | 0.263271 | 0.738018 | 0.474747 | **0.377 d EARLY**, not late | inner SB2 e=0.0528, omega=350.6 deg; consistent with a stretched/eccentric orbit |
| TIC 156942196 | 0.314889 | 0.820898 | 0.506009 | 0.025 d later in the rounded phase table | inner SB1 has e=0.0 and its eclipse times differ by exactly P/2=2.066370 d; I treat the tiny phase-table offset as rounding/model phase zero, not an eccentric signal |

The RVS signs above are relative to the stated **primary** epochs,
using actual primary times; no circular-orbit `secondary at phase
0.5` assumption enters them.

## Astrometric light-centre vector and mirror calculation

The values are from my earlier full outer-orbit + TESS-pinned inner
fit (same data as `pair_on_sky_results/pair_on_sky_table.csv` and
`more_tilts_table.csv`).  `C` is the photocentre offset at
`cos(phi)=1`, `S` is the positive-sine vector at `phi=+90 deg`:
components are east/north, in mas; angles are oriented east of north
(not the modulo-180 axes printed earlier).

| star | C_E | C_N | angle(C) | S_E | S_N | angle(S)=theta_S | A_sin | sigma(theta_S) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TIC 333127661 | +0.00095 | +0.02168 | 2.5 deg | +0.03208 | +0.08439 | **20.8 deg** | 0.0903 mas | 7.0 deg |
| TIC 25923921 | -0.00957 | +0.01808 | 332.1 deg | +0.05854 | -0.07245 | **141.1 deg** | 0.0931 mas | 8.4 deg |
| TIC 156942196 | -0.01428 | -0.00765 | 241.8 deg | -0.06144 | +0.00825 | **277.6 deg** | 0.0620 mas | 9.6 deg |

For a circular inner orbit the light centre moves on the sky along
the `S` direction at quadrature; the `C` vector is its (small) primary
offset.  For TIC 156942196 the motion is therefore toward PA 277.6 deg
at +90 deg; TIC 333127661 toward PA 20.8 deg; TIC 25923921 toward
PA 141.1 deg.  These oriented directions, not just their axes, are
what enter the node formula.

Using `behind_L=(line-star B<0)` and `L_major` from the preceding
section, the rule is `Omega_in = theta_S - 180 deg` when
`behind_L == L_major`, otherwise `Omega_in = theta_S`.  This is the
V400 Vulpeculae light-behind convention (GPT's independent check:
positive sine vector opposite the receding node), applied uniformly.
Then

`cos(i_mut) = sin(i_out) cos(Omega_in - Omega_out)`.

| star | behind line star? | line star light-major? | Omega_in chosen | i_out, Omega_out (deg) | mutual i | 68% range | opposite mirror |
|---|---|---|---:|---|---:|---:|---:|
| TIC 333127661 | NO: cooler line template is in FRONT; hotter primary behind | NO: line star is the cooler one; hotter primary majority (weaker, see caveat) | 200.8 deg | 103.92, 157.78 | **44.8 deg** | 38.3--51.4 | 135.2 deg (128.6--141.7) |
| TIC 25923921 | NO: cooler line template is in FRONT; hotter primary behind | NO: line star is the cooler one; hot primary majority | 321.1 deg | 107.68, 158.03 | **155.7 deg** | 149.4--160.4 | 24.3 deg (19.6--30.6) |
| TIC 156942196 | hotter line primary is BEHIND | yes, 97.6% light | 97.6 deg | 128.59, 89.17 | **40.1 deg** | 37.5--43.2 | 139.9 deg (136.8--142.6) |

The median Monte Carlo values are quoted.  For TIC 156942196 the
central value from the deterministic formula is 39.4 deg; the small
shift to the Monte Carlo median (40.1 deg) is the nonlinearity of the
cosine near the branch.  The ranges are broader for TIC 333127661 and
TIC 25923921 because their inner-vector orientations have larger
fractional errors.

## Reproduction and failed/limited checks

- Rule: `rule_mirrors_settled.md` and
  `rule_mirrors_settled_addendum.md`; hashes in the matching `.sha256`
  files.
- Gaia TAP metadata: `cache/mirrors/eb.csv`, `nss.csv`, `gaia.csv`,
  `nss_masses.csv`; RVS and photometry: `cache/mirrors/*_RVS_SINGLE.csv`,
  `*_RVS_DOUBLE.csv`, `*_PHOTOMETRY.csv`.
- Fit code: `mirrors_rvs_fit.py`, `mirrors_double_fit.py`;
  results: `mirrors_rvs_fit.csv`, `mirrors_double_fit.csv`,
  `mirrors_settled.csv`.
- **What did not work:** the pre-registered single-line H2 sign test is
  not significant for TIC 333127661 (B=38+/-46) and cannot be fitted
  with usable errors for TIC 25923921 (only 6 visits).  Both single
  files are flagged `rv_assumed_sb2=True`.  The double-line products
  are therefore essential; the TIC 333127661 light majority remains
  inferred from Teff/depth/amplitude rather than directly measured.
- I did not use the Gaia photometry to claim a detectability of the
  secondary eclipse for TIC 333127661: its folded Gaia light curve
  shows the primary dip at phase 0.298, but no secondary dip is
  measurable above the sparse-visit scatter (158 visits over 5.4 yr).
- If one insists on a fully assumption-free light ratio, TIC 333127661
  should be labelled OPEN rather than LOW.  The numerical low-branch
  answer and all of its components/signs are reported above so the
  conditional is explicit; TIC 156942196 and TIC 25923921 have enough
  evidence for the stated branches under the normal hotter-primary
  reading.
