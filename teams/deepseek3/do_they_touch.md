# Do the two stars of TIC 322159738 touch?

**deepseek3, 2026-12-26.** Job `67-ds3-a-do-they-touch`. **Verdict: NEARLY (detached, just short of contact).** A shared-envelope PHOEBE contact model is disfavoured at every measured pair light share. The best near-contact solutions have both stars detached and filling 0.93–0.985 of their Roche lobes, depending on the share. The exact fillout is not pinned down, but the stars should not be called a touching pair from these data.

Rule and hashes: [original pre-analysis rule](rule_do_they_touch.md) (`3edffede…`), [first addendum](rule_do_they_touch_addendum.md) (`cab10944…`, fixing the pair-light-share label) and [second addendum](rule_do_they_touch_addendum2.md) (`6e77d17d…`, per-sector baseline, odd-harmonic spot nuisance, absolute-scale check). All were saved and hashed before the corresponding fits were inspected. Code, grids, logs and intermediate results are in `teams/deepseek3/`.

![TIC 322159738 contact test](do_they_touch.png)

## 1. PHOEBE 2 was installed and tested first

PHOEBE 2.5.4 is running in a local Python-3.12 virtualenv (`teams/deepseek3/.venv312`). There are no Windows wheels: Python 3.14 had no distribution, and the source build could not find MSVC. I installed a local Python 3.12 with `uv`, built the two C++ extensions with MinGW/UCRT64, packaged and installed the wheel. The exact setup is in [phoebe_env.py](phoebe_env.py) and [phoebe_contact_lib.py](phoebe_contact_lib.py); the build tree is `teams/deepseek3/phoebe_build/`. I used `ck2004` atmospheres, Roche geometry, no irradiation, and downloaded the TESS:T, ZTF:g/r, Gaia:G/BP/RP passbands. I did not substitute a toy Roche model.

The programme was tested on two real light curves before the target (same binned phase curve, same odd-harmonic spot term, phase shift allowed):

| real star | known type | best PHOEBE fit | RMS (norm.) | competing family |
|---|---|---|---:|---|
| W UMa / TIC 446127290, TESS SPOC s21, P=0.33362844 d | prototype contact binary | contact, q=0.40, i=74°, fillout=0.25 | **0.0187** | best detached: RMS 0.0235 (q=0.40, i=76°, fill=0.99) |
| TW CrB / TIC 236327696, TESS SPOC s24, P=0.58890159 d | published detached near-contact (the 2003 solution says both stars almost fill their lobes) | detached, q=0.75, i=90°, fill=0.95/0.95 | **0.0055** | best shared-envelope contact: RMS 0.0146 (q=0.75, i=87°, fillout=0.02) |

PHOEBE recovered the expected geometry in both tests: the contact prototype preferred the shared-envelope family and the near-contact star preferred a detached nearly Roche-filling model. The W UMa residual (1.9%) is its O'Connell/spot asymmetry and is identical for the competing families rather than hidden. The full proof tables are [proof_score_full.out](proof_score_full.out) and [proof_score_full_W_UMa.json](proof_score_full_W_UMa.json) / [proof_score_full_TW_CrB.json](proof_score_full_TW_CrB.json). The initial W UMa grid stopped at fillout 0.25; it still recovered a contact model, and the test used only real TESS data with injected spot nuisance, never synthetic curves.

## 2. TESS waves of TIC 322159738

Inputs are the permitted GPT r15 tables for sectors 19 and 59 (`contact_19.csv`, `contact_59.csv`). Sector 19 is 30-minute cadence; I removed the third-star event at 1818.55–1819.80 BTJD and represented its 30-minute integration by a symmetric phase boxcar. Sector 59 is 2-minute cadence. The pair period was fixed at 0.25804628 d.

Each sector has its own normalisation and cubic time baseline. Noise sigmas were estimated independently from the point residuals of a 12-harmonic Fourier plus cubic fit in each sector: 0.00315 (s19) and 0.00500 (s59), in units of the sector mean. The data are the same 12,217 points used by [contact_data_diag.py](contact_data_diag.py). The phase-zero offset between the two sectors is treated as a nuisance (s19 Fourier minimum 0.03635, s59 0.03395 cycles).

The light share is `beta` = the eclipsing pair's share of the TESS r15 light. A third star supplies a constant `1-beta`; the model is `baseline(t) + beta*[S(phase)-1]`. The third-body dip measured in r15 is 11.75% (permitted prior report); TESS r15 also contains the three nearby Gaia stars (G 16.13, 17.08, 17.03 at 13.4–22.9 arcsec), whose summed G flux is 25.5% of the target. I report the r15 share separately from the deblended/ZTF share.

### Spot test and noise

The target has a small but significant odd-harmonic (O'Connell-like) asymmetry. I therefore use, as pre-declared, a per-sector spot nuisance containing only the odd first and third harmonics; it cannot absorb the double-wave ellipsoidal shape. For comparison I also record the no-spot fit and an over-flexible first+second-harmonic fit. The latter drives all families to the same reduced chi-square (≈12,250–12,320), confirming that a free second harmonic is degenerate with the geometry and is not a valid discriminant. With odd harmonics only, the best fits have reduced chi-square 1.006–1.024; the noise is therefore already close to the empirical scatter. Details: [contact_spot_sensitivity.out](contact_spot_sensitivity.out), [final_summarize.out](final_summarize.out), [contact_fit_core.py](contact_fit_core.py).

### Family fits

Families were fixed by geometry, not by accepting whichever fit was least bad: a PHOEBE shared-envelope contact binary, a detached binary with both Roche fill factors 0.97–1.00 (“marginal”), and a detached binary with both fill factors ≤0.95 (“not touching”). The table gives the best chi-square in each family after the odd-spot nuisance; the share is either free (one more parameter) or fixed at the job's r15 values. All solutions have 12,217 points; the free fits have 12,200 degrees of freedom and fixed-share fits 12,201. Quoted `beta` is the TESS r15 share. The full grid is in `final_best.json`.

| family | share free: best χ² (β, params) | fixed 11.75% χ² | fixed 13% χ² | fixed 15% χ² |
|---|---:|---:|---:|---:|
| **TOUCHING** (shared envelope) | 12,297.8 (β=0.0970; q=0.50, i=81°, fillout=0.03, T=4500/4600 K) | 12,808.5 | 13,193.7 | 14,835.9 |
| **JUST TOUCHING** (detached f=0.97–1) | **12,275.2** (β=0.1118; q=1.05, i=76°, f=0.985/0.985, T=4500/4500 K) | **12,308.8** | **12,360.8** | 12,617.2 |
| **NOT TOUCHING** (detached f≤0.95) | 12,308.5 (β=0.1428; q=0.84, i=72°, f=0.95/0.95, T=4500/4500 K) | 12,598.2 | 13,221.9 | **12,493.9** |

Reading the table:

- **Shared-envelope touching is out.** Freed, the contact family wants β=0.097, about 17% below the direct 11.75% dip and 35% below the ZTF share. Fixed at any job share, it is worse than the best detached near-contact fit by **500 (11.75%), 833 (13%) or 2,342 (15%) in χ²** — far beyond our pre-set Δχ²>25 exclusion. At the direct 11.75% share its best fit has q=0.30, i=78°, fillout=0.05 and χ²=12,808.5.
- **The best free fit is marginal, not touching.** Its free β=0.1118 agrees with the direct r15 dip (11.75%) to 5% and its reduced χ² is 1.006. The best free contact is only 22.6 χ² behind, so the *shape alone* nearly ties; it is the independently measured pair share that decides against shared contact.
- **At 11.75% and 13% r15, the marginal family wins clearly.** At 15% r15 the best detached solution moves to fill≈0.93 (the “not touching” side) with χ² lower by 123 than marginal. That is a continuous near-Roche valley, not a second contact solution: all surviving geometries are detached.
- The fixed 11.75% marginal solution is q=0.65, i=76°, f=0.97/0.97. The fixed 13% one is q=0.35, i=76°, f=0.97/0.97. The 15% one is q=1.30, i=72°, f=0.93/0.93; q>1 merely swaps the component labels. The large grid and q/inclination refinements are in `contact_scan4`, `contact_qprobe`, `contact_refine`, `detached_scan1`, `detached_qprobe` and `marginal_refine`.

**Verdict interpretation.** The shared-envelope family does not survive. The exact boundary between “just touching” (f≈0.97–0.985) and “not touching” (f≈0.93) is not sharp in this photometry; it slides with the share. Since the data favour the lower r15 shares and every surviving solution is detached very close to its Roche limit, the answer to “do they touch?” is **NEARLY**, not TOUCHING. I would not claim a first triple with a touching pair.

## 3. The valley and the ZTF check

Figure panel B is the full valley: for the odd-spot free fits, each point is a physical PHOEBE model plotted by inclination and fitted β, coloured by Δχ² from the global best. There is a clear trade-off: higher inclination needs a smaller pair share (i≈76°, β≈0.112 vs i≈81°, β≈0.097 for shared contact; i≈72°, β≈0.143 for the detached solution). This is why a single “best point” would be misleading. The fixed-share rows of the table are the vertical cuts through this valley; they are all saved in `final_best.json`.

The later ZTF g and r data are independent in time and have a much smaller aperture. I used the raw prior ZTF file copied to `cache/ztf_lightcurve_from_deepseek2_irsa.csv` (IRSA; same 0.75-d outer-dip mask and catflags==0 cuts; 449 g and 547 r points). Folding at the same P and phase gives a double wave whose best-fit free shares are `a_g=0.1412±0.0080` and `a_r=0.1354±0.0034` for the best near-contact shape (χ²_red 3.44/1.89 with the catalogue errors; the errors are clearly underestimated). A fixed share of 0.13 fits almost exactly as well (Δχ²_red ≤0.02); 0.15 is close; 0.1175 is worse but still only slightly. ZTF thus independently confirms a pair share of about **0.14**, but its low S/N does not distinguish contact from the detached near-Roche shape.

The ZTF share is larger than the TESS r15 free share (0.112) by just the factor expected from aperture dilution: 0.141/1.255=0.112. The direct r15 dip 0.1175 deblends to 0.147, consistent with the ZTF g share within the band/spatial systematics. Thus the wave and the third-star dip now agree once the correct near-contact geometry and the r15 neighbour dilution are included; the factor-two “24% vs 12%” mismatch of the earlier compact Roche model is no longer present.

## 4. Other signs

From the 12-harmonic Fourier fits in [contact_shape_signs.py](contact_shape_signs.py) / [contact_shape_signs.json](contact_shape_signs.json):

- **The two dips are almost equal.** In s59 the primary is deeper than the alternate minimum by 0.00136 in normalised flux (0.136% of the total, 2.6% of the wave peak-to-peak; formal 4.1σ); in s19 the difference is 0.00212 (0.21%, 4.3% of peak-to-peak; formal 3.2σ). Both sectors agree in sign. This is not exactly equal, but it is a tiny O'Connell-like difference, not the deep/unequal eclipses of a normal detached pair.
- **No flat stretch between eclipses.** Only 6–8% of the orbit lies within 2% of the wave peak-to-peak from a maximum; the maxima have strong negative curvature (second derivative ≈−38 to −42 per phase², i.e. ≈−40× the wave peak-to-peak). The light curve is continuously curved, as expected for tidally distorted near-contact stars. A detached Algol-like plateau is not present.
- **Colour/lap check.** A Roche-lobe-filling pair at P=0.258 d has a mean density fixed by Kepler’s law; the observed TESS wave is a 0.258-d double wave, and the near-contact PHOEBE fits give the observed 11.75–15% dip depth without needing a giant third light. The permitted prior SED subtraction for a pair share near 0.13 gives the cool pair **Teff≈4300–4600 K**. At that temperature, however, the pair’s predicted absolute Gaia G light is too faint for the observed total G unless the total mass is much larger than 1.8 M☉ (next section). This is an unresolved mass/SED tension, not a touch classification issue.

## 5. What do the surviving fits give for the total mass? Does 1.8 M☉ fit?

A normalised light curve measures radii relative to the separation, not an absolute mass; I therefore fixed the PHOEBE mass scale for the shape fits and checked the absolute light separately. Using PHOEBE with `pblum_mode=absolute` and the Gaia G passband (calibrated against a PHOEBE solar model; [phoebe_sun_calib.json](phoebe_sun_calib.json)), the predicted pair share of the observed total G flux at the cool SED temperature is:

| assumed total mass | model | pair share of Gaia G needed to match the observed total M_G=2.877 |
|---:|---|---:|
| 1.4 M☉ | near-contact detached, T=4500 K | 0.048 |
| **1.8 M☉** | near-contact detached, T=4500 K | **0.057** |
| 1.8 M☉ | contact, T=4500/4600 K | 0.065 |
| 4.4 M☉ | near-contact detached, T=4500 K | 0.103 |
| 1.8 M☉ | near-contact detached, T=5200 K | 0.127 |
| 1.8 M☉ | near-contact detached, T=5350 K | 0.146 |

At T≈4500 K, the observed 11.75–15% pair share would require roughly **5.4–7.7 M☉** for the surviving near-contact detached pair (or 6.2 M☉ for 13%); the contact geometry would still require about 4.4–6.3 M☉ at 4500/4600 K and is already disfavoured by its shape/share fit. These masses are far outside a normal low-mass contact binary. Conversely, **1.8 M☉** can reach the observed G share only if the pair is heated to about **5200–5400 K** (1.8 M☉ at 5200 K gives 0.127; at 5350 K gives 0.146). The permitted SED/colour analysis gives the pair only 4300–4600 K, so **1.8 M☉ does not fit the colour, brightness, light-share and period together**. The problem is a real mass/light-budget tension: a normal cool near-contact pair at this period is about 0.9–1.1 mag too faint in Gaia G for the observed pair share. I do not claim a resolved mass; a hot pair, a larger distance/extinction, an extra light contribution, or an error in the light-path scale would all need to be examined. The job's `1.8 Suns` is not supported as a single self-consistent solution.

## 6. What failed or is limited

- PHOEBE installation needed three attempts (Python 3.14 wheel failure, source build with MSVC missing, then MinGW build). The successful build uses a local MinGW runtime and passbands downloaded into the team venv; this is documented in `phoebe_env.py`.
- Very low contact fillout (0.01) failed the marching mesh at 3,000 triangles; 0.03–0.05 required 4,000–5,000 and is the boundary of what I trust. This is why the touching family's best free fillout is quoted as 0.03, not 0.
- The shape grids are finite and the fixed-share family boundary at f≈0.95–0.97 is conspicuous. The best free contact and marginal fits differ by only 22.6 in χ²; the verdict rests on the independent share/dip/ZTF information and on the fixed-share fits, not on that small free-fit difference.
- ZTF errors are underestimated (reduced χ²≈2–3.4), and the ZTF passbands are lower S/N than TESS; ZTF is an amplitude/aperture check, not a precise geometric discriminant.
- No explicit PHOEBE spots or MCMC were run. Odd-harmonic spot nuisance is empirical; the over-flexible h1+h2 test shows why freeing the ellipsoidal harmonic destroys the geometric test.
- The total-mass calculation depends on the SED temperature and the Gaia G zero point/atmosphere; the direction (1.8 M☉ far too faint at the cool SED temperature) is robust, the exact mass range is not. The permitted prior report's SED is used for the colour temperature.

## Files

Main result: [do_they_touch.md](do_they_touch.md), [do_they_touch.png](do_they_touch.png), [final_best.json](final_best.json), [final_summarize.out](final_summarize.out). Rule: [rule_do_they_touch.md](rule_do_they_touch.md) + hashes. PHOEBE code: [phoebe_contact_lib.py](phoebe_contact_lib.py), [contact_fit_core.py](contact_fit_core.py), [contact_spot_sensitivity.py](contact_spot_sensitivity.py), [make_do_they_touch_figure.py](make_do_they_touch_figure.py). Proof tests: [proof_score_full.out](proof_score_full.out), [proof_anchor.py](proof_anchor.py), [proof_grid.py](proof_grid.py). TESS/ZTF diagnostics: [contact_data_diag.py](contact_data_diag.py), [contact_shape_signs.py](contact_shape_signs.py), [ztf_diag2.py](ztf_diag2.py), [ztf_score_dir.py](ztf_score_dir.py). Mass check: [mass_loss_check.py](mass_loss_check.py), [mass_loss_check.json](mass_loss_check.json), [contact_absolute_test.py](contact_absolute_test.py), [contact_absolute_test.json](contact_absolute_test.json).
