# Who is right: the published third-star lap or Gaia DR4?

DeepSeek 2, job `69-ds2-a-who-is-right`, 2026-12-26. Results: `who_is_right.csv` (all 41 stars),
`who_models_single.csv`, `who_models_both.csv`, `who_sign.csv`, `who_fakes.csv`,
`who_times_*.csv`, `who_clean.csv` in this folder.

Rule fixed before any target clock was opened: `RULE_who_is_right.md`, SHA-256
`eb8cd87809b4ac63189ea648f31381282b09f052e297b2bc82ef944f7c6cf1ae`.
Addenda: `RULE_who_is_right_addendum.md` (how "another paper agrees" is read), hash
`b5dacbf411c301a0bd4fa53372910b0f0237a9623283cbf3c9c3b5a85681c78d`;
`_addendum2.md` (TESS coverage test before times), hash
`41a0a6e204fde7bedc4c05fcb83ddce9c017a5f809b389f7cd4bbd770afebd1f`;
`_addendum3.md` (corrects the sector count after the metadata check; written after the fits,
changes no selection/method/verdict), hash
`a3a3c12dcfe214c291cc6f41442b6076aa9591464fb32110af4b7e209923fc16`.

## 1. Answer in one line

Of 41 stars where Grok saw a published lap and a Gaia DR4 lap contradict each other, **15 remain
after dropping 19 <=5% near misses and 18 stars where another paper agrees with Gaia (11 in both
groups)**. I timed 12 of the 15 with Kepler/TESS.

**PAPER: TIC 356014478** (strong).
**GAIA: TIC 229910746, TIC 243337122, KIC 4244929, KIC 7506164, KIC 8563964**.
**CAN'T TELL: KIC 9657096, KIC 4078157, KIC 8122124, TIC 230012179, KIC 8143170,
TIC 259168350**. **BOTH (four bodies): none established.**

Five GAIA verdicts need a nuance: for KIC 4244929 and KIC 7506164 the clock fits the paper lap
and Gaia lap about equally (free size and stretch), and the verdict is carried by Gaia's own
astrometric orbit reproducing the sign and size of the clock. TIC 229910746 is also confirmed in
sign-corrected magnitude only: its `s` is -1.00, i.e. exact size but opposite sign (see §5).

## 2. Cleaned contradiction list (job part 2)

Start: 46 `OTHER` rows / **41 unique stars** in `teams/grok/published_third_stars.csv`.
Applying my pre-registered filters (details in `who_clean.csv`):

| filter | unique stars removed | left |
|---|---:|---:|
| none | 0 | 41 |
| <=5% lap gap (`abs(Ppub-Pgaia)/max(Ppub,Pgaia) <= 0.05`) | 19 | 22 |
| another paper agrees with Gaia (same/multiple tolerance of Grok's rule; includes rows that Grok left out only because their lap was >3000 d) | 18 | 23 |
| both (11 stars are in both groups) | 30 | **15** |

The 19 near-miss stars are KIC 10383620, 11042923, 2302092, 3228863, 5264818, 5376552,
5384802, 6669809, 8330092, 8394040, 9994475 and TIC 229762991, 229972643, 232606864,
265274458, 283846096, 288611133, 403916758, 420177014. The 18 "another paper agrees" stars
include the 17 with a `SAME` row plus **KIC 9181877** (Borkovits 2025 = 3652 +- 2 d agrees with
Gaia 3496.62 +- 614.91 d, though Grok's row was labelled LAP_GE_3000). This last one is why I
added the first addendum; without it KIC 9181877 would take the last test place.

**15 real contradictions** (paper lap I rank by; fractional gap):

| star | paper lap (d) | Gaia lap (d) | fractional gap |
|---|---:|---:|---:|
| KIC 9657096 | 1400 | 2194.89 | 0.568 |
| TIC 229910746 | 1199 +- 64 | 1827.10 | 0.524 |
| TIC 243337122 | 1853 +- 70 | 1139.86 | 0.385 |
| KIC 4244929 | 2652 +- 3 (2025; 2016: 1342+-23; Conroy: 1103.1+-38.5) | 1663.54 | 0.373 |
| KIC 4078157 | 1377 +- 26 | 1010.90 | 0.266 |
| KIC 8122124 | 1600 | 1198.67 | 0.251 |
| TIC 356014478 | 328 +- 1 | 248.583 | 0.242 |
| KIC 7506164 | 1300 | 1560.11 | 0.200 |
| TIC 230012179 | 1348 +- 7 | 1575.58 | 0.169 |
| TIC 259271740 | 1865 +- 74 | 1588.16 | 0.148 |
| KIC 8563964 | 1035.2 +- 49.7 | 1188.05 | 0.148 |
| TIC 259168350 | 1158 +- 13 | 1293.52 | 0.117 |
| KIC 8143170 | 1580.5 +- 0.6 (2025; 2016: 1710+-35) | 1458.12 | 0.077 |
| TIC 377105433 | 734 +- 3 | 786.01 | 0.071 |
| TIC 441806190 | 912 +- 3 | 856.68 | 0.061 |

Tested 12: the eight named in the job plus TIC 230012179, KIC 8563964, KIC 8143170,
TIC 259168350. Not tested: TIC 259271740 (only 1 TESS sector), TIC 377105433 and
TIC 441806190 (2 TESS-SPOC sectors each; ranks 13-14).

## 3. Eclipse times (own measurements)

Nothing was invented. Per-star time files are `who_times_kepler_<kic>.csv` and
`who_times_tess_<tic>.csv`; every star was saved before moving on.

* **Kepler (7 stars):** all archived Q0-Q17 long-cadence light curves (plus the one short-cadence
  quarter of KIC 8143170, merged into its quarter); SAP_QUALITY == 0, PDCSAP_FLUX. Inner periods
  were refined on the whole light curve first, then each quarter was folded, a high-SNR template
  fitted and one phase/time shift measured. One time per quarter (11-19 quarters per star).
  Typical formal errors 0.4-27 s (per quarter; 1 s for contact binaries, 20-30 s for long
  period detached ones).
* **TESS SPOC 120 s:** TIC 229910746 (37 sectors, 2019-2025), TIC 259168350 (13 sectors,
  2023-2024), TIC 230012179 (2 consecutive sectors only, 26.8 d). PDCSAP_FLUX, QUALITY == 0.
* **TESS QLP FFI:** TIC 243337122 (35 sectors) and TIC 356014478 (39 sectors) need a multi-year
  baseline, but have SPOC 120-s light curves only in the two consecutive sectors 84-85. I used
  the QLP FFI light curves for the long baseline and applied the known QLP time correction
  (`teams/claude/chat4/qlp_clock/qlp_time.py`) to sectors with bad TIME. A SPOC cross-check of
  sectors 84-85 gives the same relative shift as QLP for TIC 243337122 (within 1 sigma) and
  differs by 0.00039 phase (~320 s) for one sector of TIC 356014478; removing QLP sectors 84-85
  leaves PAPER vs GAIA dBIC 28.1 vs -10.5 for TIC 356014478, so its verdict does not depend
  on those sectors. This QLP choice is a deviation from §3's SPOC-first wording, made for the
  long baseline; it is recorded in the report, not hidden.

`who_clean.csv` has the cleaning flags for all 41; `who_failures.csv` lists download/API
failures (all retried or worked around; no target was left without data except TIC 230012179
has only the two consecutive sectors).

## 4. Clock fits (job part 3)

For each star, primary times `t_i` with errors `sigma_i` and cycles `E_i` were fitted with

`t = T0 + P_lin E_i + sum_k A_k * (1-e_k^2)/(1+e_k cos nu_k) * sin(nu_k + omega_k)`

where each term is a Keplerian light-travel-time curve at a **fixed** outer period
(paper lap or Gaia lap), with free **size** `A_k`, **stretch** `e_k` in [0,0.8], angle
`omega_k`, phase `T_peri,k` and the linear `T0, P_lin`. I fitted (a) the paper lap, (b) the Gaia
lap, (c) both at once (two independent LTTE terms; 10 parameters). All final fits use e <= 0.8.

The measured errors are much smaller than the scatter of a single-lap model, so I show the
**errors-inflated (free error scale) BIC** `BIC_s = N ln(chi2/N) + k ln N`; nominal chi2,
errors and both fits are in `who_models_single.csv` / `who_models_both.csv`. With nominal
errors alone every single-lap model has enormous formal significance, which is not credible
when chi2/dof is 10-10^5. The table is ΔBIC_s = null - model (larger is better); ΔBIC_both =
BIC_s(best single) - BIC_s(two-lap).

| star | N | baseline (d) | best paper lap | paper dBIC | Gaia dBIC | both dBIC vs best single | clock verdict (rule §4) | final |
|---|---:|---:|---:|---:|---:|---:|---|---|
| KIC 9657096 | 18 | 1448 | 1400 | 43.6 | 43.9 | -6.3 | CAN'T TELL | CAN'T TELL |
| TIC 229910746 | 37 | 1955 | 1199 | 57.1 | **129.9** | -11.9 | GAIA | **GAIA** |
| KIC 4244929 | 17 | 1426 | 1342 (other 1103/2652) | 43.4 | 43.5 | -3.1 | CAN'T TELL | **GAIA** (orbit sign/size) |
| TIC 243337122 | 35 | 1947 | 1853 | -1.1 | **79.2** | +17.5 | GAIA / BOTH formal | **GAIA** |
| KIC 4078157 | 11 | 1186 | 1377 | 19.1 | 26.1 | +51.7 | BOTH formal | CAN'T TELL |
| KIC 8122124 | 17 | 1426 | 1600 | 2.4 | 3.4 | -1.9 | CAN'T TELL | CAN'T TELL |
| TIC 356014478 | 39 | 1954 | 328 | **30.4** | -10.3 | -13.6 | PAPER | **PAPER** |
| KIC 7506164 | 17 | 1426 | 1300 | 32.2 | 31.2 | -1.1 | CAN'T TELL | **GAIA** (orbit sign/size) |
| TIC 230012179 | 2 | 26.8 | 1348 | - | - | - | CAN'T TELL (2 points) | CAN'T TELL |
| KIC 8563964 | 18 | 1448 | 1035.2 | 51.7 | **62.8** | +6.1 | GAIA | **GAIA** |
| KIC 8143170 | 18 | 1439 | 1580.5 (other 1710) | 32.0 | 31.9 | +47.9 | BOTH formal | CAN'T TELL |
| TIC 259168350 | 13 | 322 | 1158 | -3.1 | -3.3 | -3.4 | CAN'T TELL | CAN'T TELL |

For KIC 4244929 both the 2016 and 2025 paper laps and the Conroy lap were fitted separately:
paper dBIC 43.4 (1342 d), 33.4 (1103.1 d), 43.3 (2652 d); Gaia 43.5. For KIC 8143170 the 2016
lap 1710 d gives 31.7 and 2025 1580.5 d gives 32.0 vs Gaia 31.9. No paper lap separately beats
Gaia by 10.

### Why no BOTH / four-body verdict

Formally the two-lap fit improved BIC_s over the best single by >=10 for three stars:
TIC 243337122 (+17.5), KIC 4078157 (+51.7), KIC 8143170 (+47.9), with both amplitudes
formally >1 sigma. I do **not** accept them as four bodies:

* KIC 4078157 has N=11 and the 10-parameter fit has 1 degree of freedom; it returns
  `A=(-17725, +14387) s` (0.2-0.3 d). For a 1011/1377 d orbit such a light-time amplitude needs
  a semi-major axis of tens of AU (Kepler's third law gives thousands of solar masses).
* KIC 8143170's two-lap fit returns `A=(-106751, +98046) s` (~1.1 d) at e=0.80. A 1458 d
  orbit around a ~1-2 Msun system has a ~3 AU, so the maximum barycentric light-time amplitude
  is ~1500 s. The fit is mathematically better but physically impossible.
* TIC 243337122 is not a small-N artifact (N=35, dof 25) and its amplitudes are 125 s and
  1042 s. But when I repeated the two-lap fit with pairs of fake laps, pairs such as
  (1035.2, 1199) gave chi2=70.8 vs the real pair 119.1 (and (1035.2,1293.5) 151.4,
  (1103.1,1853) 116.8), i.e. arbitrary two-period pairs fit as well or better. The +17.5 dBIC
  is model flexibility, not a detected fourth body.

So **BOTH stays unfilled**. For TIC 243337122 the one-lap Gaia fit is the defensible result.

## 5. Does Gaia's orbit give the right sign and size? (job part 4)

Gaia DR4 NSS `t_periastron` is relative to `gaia_source.ref_epoch`; all our sources have
`ref_epoch = 2017.5` (not 2016.0). I converted each observed time to days from J2017.5 and
computed, from the matched Gaia outer orbit (e, omega, inclination, semi-major axis, parallax),

`z(t) = (semi_major_axis/parallax) (1-e^2)/(1+e cos nu) sin(nu+omega) sin i`,
`predicted delay = z(t)*499.004784 s`.

Positive delay = photocentre farther from observer, assuming the eclipsing pair dominates the
photocentre. I then fitted `t = c0 + c1 E + s * predicted(t)` (`who_sign.csv`). `s=+1` is the
right sign and size; `s=-1` is the right size but opposite sign (expected if the third star
dominates the Gaia photocentre). Uncertainties below are inflated by sqrt(chi2/dof).

| star | a_phot (AU) | predicted semi-amp (s) | s (scaled) | sign | size |
|---|---:|---:|---|---|---|
| KIC 9657096 | 0.844 | 389.6 | +2.77 +- 0.23 | right | 2.8x too big |
| TIC 229910746 | 0.814 | 176.8 | **-1.00 +- 0.03** | opposite | **right (|s|=1)** |
| KIC 4244929 | 1.120 | 376.1 | **+1.12 +- 0.07** | right | **right** |
| TIC 243337122 | 0.665 | 331.4 | **+0.85 +- 0.31** | right | **right** |
| KIC 4078157 | 0.595 | 237.6 | -13.69 +- 2.78 | opposite | far too big |
| KIC 8122124 | 0.791 | 181.6 | -0.77 +- 0.34 | opposite | magnitude ~1, but clock itself poor |
| TIC 356014478 | 0.274 | 131.0 | -1.16 +- 4.11 | unconstrained | unconstrained |
| KIC 7506164 | 1.049 | 185.5 | **+1.02 +- 0.09** | right | **right** |
| TIC 230012179 | 0.727 | 362.6 | - | - | only 2 times |
| KIC 8563964 | 0.596 | 257.5 | **+0.94 +- 0.04** | right | **right** |
| KIC 8143170 | 0.550 | 253.3 | +0.41 +- 4.42 | unconstrained | unconstrained |
| TIC 259168350 | 1.615 | 453.5 (pred. variation over 322 d: 193 s) | -0.21 +- 0.08 | opposite | no clock wave seen |

So four Gaia orbits reproduce both sign and size at high significance: **KIC 4244929,
KIC 7506164, KIC 8563964, TIC 243337122**. **TIC 229910746** has exactly the predicted size
but the opposite sign; a bright third star dominating the Gaia photocentre (or a photocentre
on the other side) is the natural explanation, not a wrong orbit. **KIC 9657096** has the sign
but needs 2.8x the predicted amplitude, so its Gaia orbit is not a good clock model.
For KIC 4078157 and KIC 8122124 the sign/size fails outright. The rest have errors too large
to test or no clock signal.

## 6. Fakes: the lap of another star (job part 5)

200 fake laps per star were drawn with replacement from the 27 published/Gaia laps of the
other test stars (seed 20261227), and the same fixed-lap LTTE fit was run (`who_fakes.csv`).
The full 200-draw run used the fast vectorised grid version of the fit (same grid, same free
parameters); because the real fits were then refined, I also refined the top 12 grid fakes per
star (`who_fakes_refined_top.csv`). This matters: e.g. KIC 8563964's refined real dBIC is 62.8
while its grid value is 42.4, and the best refined fake reaches 64.2.

| star | real dBIC | fake median | fake 95% | max grid | top refined fake | refined fake beats real? |
|---|---:|---:|---:|---:|---:|---|
| KIC 9657096 | 43.9 | 38.0 | 43.8 | 43.9 | 44.0 (1600 d) | yes |
| TIC 229910746 | 129.9 | 99.6 | 129.1 | 129.1 | 129.7 (1853 d) | no (ties) |
| KIC 4244929 | 43.5 | 31.5 | 42.0 | 42.5 | 43.4 (1853 d) | no (ties) |
| TIC 243337122 | 79.2 | 14.5 | 65.6 | 76.0 | 91.4 (1035 d) | **yes** |
| KIC 4078157 | 26.1 | 14.4 | 18.8 | 19.3 | 25.3 (1035 d) | no (near) |
| KIC 8122124 | 3.4 | 1.9 | 6.7 | 6.7 | 8.1 (248.6 d) | **yes** |
| TIC 356014478 | 30.4 | -9.0 | -5.5 | -5.0 | -4.5 | **no (0/200 pass)** |
| KIC 7506164 | 32.2 | 29.1 | 31.5 | 32.2 | 32.2 (1293.5 d) | **yes (ties)** |
| KIC 8563964 | 62.8 | 40.6 | 54.2 | 55.8 | 64.2 (1139.9 d) | **yes** |
| KIC 8143170 | 32.0 | 21.1 | 28.2 | 29.7 | 31.6 (1400 d) | no (near) |
| TIC 259168350 | -3.1 | -3.1 | -2.6 | -2.2 | -2.2 | yes (no signal) |

**Only TIC 356014478's clock period is not reproduced by another star's lap (0/200).** For
every other star at least one other star's lap fits as well or better under the same freedom.
That does not prove the paper lap is right where it was much worse (e.g. TIC 243337122: paper
1853 dBIC -1 vs Gaia 79; or TIC 229910746: paper 57 vs Gaia 130), but it means the eclipse
clock alone does not pin the exact period for them. Where Gaia's own orbit independently
matches the clock sign and size (§5), the Gaia period is still supported (4244929, 7506164,
8563964, 243337122, 229910746). The fake result is the main reason I do not call BOTH on
TIC 243337122.

## 7. Does Gaia's table mark the wrong ones? (job part 6)

I compared the 41 contradicted unique stars with the 158 stars having some agreeing Gaia outer
lap (Grok's SAME/MULTIPLE; 17 stars are in both, so also give agree-only 141). I used
`solution_type`, `period/period_error`, `significance`, `gof`, NSS `flags`, parallax, and the
position of the period relative to the DR4 66-month baseline (about 2013 d).

| test | any OTHER (41) | any AGREE (158) | p | real 15 | agree-only (141) | p |
|---|---:|---:|---:|---:|---:|---:|
| OrbitalPoorlyConstrained | 1 (2.4%) | 10 (6.3%) | 0.46 | 0/15 | 10 (7.1%) | 0.60 |
| median P/sigma_P | 133.7 | 148.8 | 0.87 | 70.7 | 137.5 | 0.051 |
| P/sigma_P < 10 | 3 (7.3%) | 18 (11.4%) | - | 1 (6.7%) | 17 (12.1%) | 1.0 |
| P in [0.5,1.5] x baseline | 20 (48.8%) | 56 (35.4%) | 0.14 | **12/15 (80%)** | 49/141 (34.8%) | **0.0013** |
| P > baseline | 3 (7.3%) | 15 (9.5%) | 0.77 | 1/15 | 14/141 | 1.0 |
| median NSS significance | 28.6 | 23.4 | 0.25 | 26.1 | 22.3 | 0.73 |
| median NSS gof | 1.17 | 1.14 | 0.86 | 1.08 | 1.08 | 0.70 |

**No Gaia table mark singles out the wrong ones.** OrbitalPoorlyConstrained is actually rarer
in the contradicted group (1/41 vs 10/158); significance, period error and gof are
indistinguishable. There is only a **weak post-cleaning hint**: 12 of the 15 real
contradictions have P_Gaia between half and 1.5 times the Gaia data span (median 0.64 of
baseline), versus 49/141 agree-only (median 0.43); Fisher p=0.0013. For all 41 raw
contradictions this is not significant (p=0.14), so it is not a safe pre-selection flag. No
star has P_Gaia > 3x baseline; only one real contradiction exceeds 1x baseline
(KIC 9657096, 2194.9 d = 1.09 baseline). RUWE/`astrometric_excess_noise` could not be used:
176/182 `gaiadr4.gaia_source` rows returned NaN for RUWE in this pull; `phot_variable_flag`
is VARIABLE in ~93% of both groups.

## 8. What failed / limits

* Gaia TAP sync returned HTTP 503 repeatedly; retried. All 182 unique stars that Grok compared
  have their DR4 NSS row in the local cache. 39 extra NSS rows for failed batches were recovered
  by a second retry.
* MAST `get_product_list` failed with RemoteServiceError for TESS; I used the TESS archive
  directory listing and HLSP metadata/Download-file endpoints instead.
* Several TESS "sector 14" paths are 404: the MAST aggregate rows were not real sectors. The
  real SPOC sectors 84-85 / 73-85 were used. See `who_failures.csv`.
* TIC 230012179 has only two consecutive SPOC sectors (26.8 d), so no lap can be tested.
  TIC 259168350 has only 322 d of TESS for a ~1200 d lap.
* KIC 8122124 and KIC 9657096 remain weak/borderline because the per-quarter timing errors
  (formal 0.3-6 s) give huge nominal chi2; all verdicts use the error-inflated BIC.
* QLP was used for the two TIC stars with only 2 SPOC sectors; the SPOC comparison and the
  drop-84-85 refit are reported above. The full 200-draw fakes are grid-level and the 12
  refined top fakes are in the auxiliary csv.

## 9. Files

`who_is_right.csv` is the per-star answer (all 41; cleaning flags plus verdicts/numbers for
the 12); `who_clean.csv` the cleaned 41; `who_models_single.csv` every single-lap fit;
`who_models_both.csv` every two-lap fit; `who_sign.csv` the Gaia-orbit sign/size fit;
`who_fakes.csv` and `who_fakes_refined_top.csv` the fake laps; `who_times_kepler_<kic>.csv`
and `who_times_tess_<tic>.csv` the own eclipse times; `who_failures.csv`; code `who_*.py`.
