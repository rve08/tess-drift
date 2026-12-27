# Weighing the contact-pair triple TIC 322159738 (66-ds2-a)

**deepseek2, 2026-12-26.** Target: TIC 322159738 = Gaia DR4 270031882460719360.
Precommitted rule: [RULE_weigh_contact_triple.md](RULE_weigh_contact_triple.md),
hash `736a15ef56975423285cae49023d5a27e13d2b9a2958585a555dd3853359a837`
([checksum](RULE_weigh_contact_triple.sha256)). The rule was saved before any
new light curve, colour or fit in this job. All code and numeric results are
in this folder; raw new downloads are under `cache/contact_weight/`. For this
job I opened only the two reports allowed by the job (GPT's
[kill test](../gpt/kill_contact_triple.md) and Claude2's
[third-star search](../claude/chat2/third_star_eclipses.md)), GPT's two
extracted TESS sector tables and its Gaia orbit table. No conclusion below
depends on another team's unpermitted result.

## Answer in one paragraph

**The puzzle is not solved by a normal pair.** My Roche-lobe light-curve fit
prefers a near-contact, underfilled geometry, not an exactly touching one,
and returns a pair light share **β_TESS = 0.243**; the third-star dip
separately gives only **0.118–0.15**. Thus the two optical shares disagree
by about a factor two. The colours, after removing the pair and correcting
the parallax, give a **≈5800 K, ≈2.1 R☉ tertiary with M≈1.25 M☉** on the
combined-light FLAME scale. With that tertiary, matching Gaia's light path
requires a pair of **≈1.84 M☉ if the dip share is used, or ≈2.60 M☉ if the
TESS-model share is used**, rather than ≈1.4 M☉ for a normal contact pair.
Therefore a **heavier pair survives as the leading conditional explanation**,
but it is in tension with the underfilled shape and needs hotter pair stars.
A tertiary light enough alone to cure the path is disfavoured by its colours;
an extra fourth body has no positive clock evidence, and blaming Gaia's
orbit needs a 2–3σ (or larger) reduction of the astrometric scale.

![TESS waves, partial clock detections, and mass budget](weigh_contact_triple.png)

## 1. Fixed rule and reproducibility

The decision quantities, model families, clock statistic and verdict labels
were fixed in [the rule](RULE_weigh_contact_triple.md). All calculations use
`teams/deepseek2/.venv` (astropy/astroquery) or the system Python stack
(numpy/scipy/pandas/matplotlib). Scripts are `cw_roche.py` (model),
`cw_fit_pair.py` (TESS fit), `cw_pair_alt.py` (aperture check),
`cw_pair_uncertain.py`, `cw_sed.py`, `cw_clock_tess.py`,
`cw_clock_asas.py`, `cw_clock_ztf.py`, `cw_clock_gaia.py`,
`cw_joint.py`, `cw_make_figure.py`, and the `cw_fetch/cw_phot_fetch/
cw_irsa_fetch/cw_cat_probe/cw_ground_fetch/cw_ztf_fetch` download helpers.
`failed_contact_weight.csv` records every failed or unusable route.

## 2. Pair model on TESS sectors 19 and 59

**Data.** I used GPT's already extracted 1.51-pixel TESS aperture `r15`
(permitted inputs; [sector 19](../gpt/contact_19.csv),
[sector 59](../gpt/contact_59.csv)). In sector 19 the third-star event
occupies 1818.55–1819.80 BTJD and was masked. Each sector got its own
normalization plus a cubic baseline; the two sectors shared the binary
parameters and their light share. This avoids the event itself and fits the
out-of-dip waves only. Apertures `r1` and `r21` were refitted independently
as a systematic check.

**Physical model.** Two synchronous stars on Roche equipotentials, with
mass ratio q=M2/M1, inclination i, and a signed fill parameter
ΔΩ=Ω_L1−Ω. I used a detached/under-contact branch Ω>Ω_L1 (closed Roche
lobes; negative ΔΩ in the stored tables) with gravity darkening β_gd=0.08,
linear limb darkening u=0.55, and a constant third light free. The light
curve integrates projected surface intensity over the distorted surfaces;
mutual occultations in the lobe branch are represented by the bounding
triaxial ellipsoid of each lobe. The observed model is
F_s(t)=C_s[1+β(S(φ)−1)] + cubic baseline, with S normalized to mean 1.
This is a deliberately compact Roche model rather than a full
Wilson–Devinney/ellc calculation; see limitations.

**Best fit** ([full JSON](cache/contact_weight/cw_pair_fit.json),
[formal errors](cache/contact_weight/cw_pair_uncertain.json)):

| quantity | best fit | note |
|---|---:|---|
| mass ratio q=M2/M1 | 0.8385 ± 0.0028 | statistical only |
| inclination i | 65.69° ± 0.03° | ±0.6° between apertures |
| underfill Ω−Ω_L1 | +0.2431 ± 0.0008 | >0 means detached inside lobes |
| pair light share β_TESS | 0.2429 ± 0.0009 | ±0.012 between apertures |
| inner period P (d) | 0.25804649 | this fit; see ephemeris caveat in §4 |
| pair mean flux fraction | 0.243 | model S ranges 0.859–1.073 |
| RMS residual | 4.12 counts/s | observed wave peak-to-peak ≈5% |

The volume-equivalent radii are 0.3417a and 0.3075a, versus
0.3756a and 0.3407a for the critical Roche lobes at the same q. Thus the
best model fills only **0.910 and 0.903 by volume (0.922 and 0.916 at the
pole)**, i.e. a mean contact fraction **f≈0.91**, about nine per cent
underfilled rather than touching. The physical pair's intrinsic
peak-to-peak is 21.44%, diluted by β=0.243 to the observed ≈5%.

**Aperture check** ([JSON](cache/contact_weight/cw_pair_alt.json)):

| aperture | q | i (°) | Ω−Ω_L1 | β_TESS | RMS counts |
|---|---:|---:|---:|---:|---:|
| r1 (≈1 px) | 0.8357 | 65.66 | +0.2380 | 0.2602 | 2.80 |
| r15 (1.5 px) | 0.8385 | 65.69 | +0.2431 | 0.2429 | 4.12 |
| r21 (2.1 px) | 0.8525 | 64.62 | +0.2383 | 0.2392 | 5.91 |

The geometry and β are stable across apertures. Formal errors are tiny
because there are 12,217 points; treat the aperture spread, baseline and
model choice as the real uncertainty.

**Does the dip share agree?** The permitted GPT report gives the direct
aperture drop 799.37→705.47 counts/s, so the fraction of light removed at
dip centre is **93.90/799.37 = 11.75%**. Claude2's 12–15% (15% nominal) is
the dilution-dependent range for the star alone. Since the waves vanish in
the dip, the third star is inferred to cover the whole pair, so the dip
fraction is an independent estimate of the pair's optical share. The
Roche fit needs **24.3%**, about **2.1×** the direct 11.75% and about 1.6×
the top of the permitted 15% range. No aperture or extrapolation of the
statistical error closes this gap. This is a real mismatch in the present
model, not agreement.

## 3. Colours, corrected distance, third star and dust

**Photometry obtained** (`cache/contact_weight/`: `gaiadr4_source.csv`,
`twomass_direct.tsv`, `wise_direct.tsv`):

| band | magnitude | error |
|---|---:|---:|
| Gaia G | 13.9769 | 0.0012 |
| Gaia BP | 14.6008 | 0.0040 |
| Gaia RP | 13.1955 | 0.0040 |
| 2MASS J | 12.169 | 0.022 |
| 2MASS H | 11.656 | 0.021 |
| 2MASS Ks | 11.546 | 0.024 |
| WISE W1 | 11.490 | 0.022 |
| WISE W2 | 11.517 | 0.020 |
| WISE W3 | 11.214 | 0.136 (quality B) |
| WISE W4 | <≈9.0 | upper limit only; not used |

Nearest catalogue matches are 0.0025″ (2MASS) and 0.0006″ (WISE); the
nearest 2MASS neighbour is 13.4″ away. Raw tables also contain the wider
circle; only the target match was used.

**Astrometry and dust.** Gaia DR4 gives parallax
0.875280±0.011795 mas and `tentative_parallax_bias` −0.061317 mas.
Subtracting the bias gives **ϖ_corr=0.936597 mas → d=1067.7±13.4 pc**.
Gaia DR4 gives A_G=0.9577, E(BP−RP)=0.4773, Teff=5409.6 K, log g=3.721
(combined light). I dereddened with CCM89, R_V=3.1; matching A_G requires
A_V=1.099. This predicts A_J=0.316, A_H=0.196, A_Ks=0.129, A_W1=0.063 mag
and is close to the independently quoted Gaia reddening.

**Pair-light correction.** I fitted black-body photometry iteratively to
all seven optical/IR bands plus W3, removing a cool pair with G-band share
β_G and temperature T_pair=4300–4600 K (K-dwarf range appropriate to a
normal near-contact pair). This is a scale estimate: even the best
black-body fit has RMS≈0.18 mag and χ²≈900 for 9 bands, dominated by the
near-IR molecular/blanketing mismatch and W3. The *relative* result is
robust: without subtraction T≈5375 K, R≈2.53 R☉, L≈4.8 L☉; removing a cool
13–24% optical pair raises T to **≈5800–6200 K** and lowers R to
**≈1.9–2.2 R☉**, while L stays **≈4.7 L☉**. For the dip share 0.13 the
range is T≈5600–5800 K, R≈2.2–2.3 R☉; for β=0.20 it is T≈5700–6000 K,
R≈2.0–2.2 R☉. Changing extinction by ±15% changes T by about ±220 K.

**Adopted third-star scale:** **Teff₃≈5800±250 K, R₃≈2.1±0.2 R☉,
L₃≈4.7±0.4 L☉, A_V≈1.10**. Gaia DR3 FLAME/astrophysical parameters for the
combined light (obtained separately from the DR3 TAP fallback) give
M=1.303 (1.262–1.346) M☉, R=2.706 (2.625–2.787) R☉, L=4.53
(4.33–4.73) L☉, age≈4.27 Gyr. Because the pair is mixed into Gaia's
light, I do not identify those combined values literally with the third
star: after the colour correction it is hotter/smaller. Allowing for that
mixing and the SED systematic, the third-star mass I carry to the budget
is **M₃≈1.25±0.15 M☉ (working range 1.10–1.40)**. This is lighter than a
rough log g argument's 1.4–1.6 M☉ but not light enough to rescue a normal
pair. For comparison, the no-pair and pair-subtracted results bracket the
Gaia combined values; the uncertain pair colour, not the parallax, limits
the mass.

## 4. The pair's clock at the 154.73-day outer lap

The outer solution is Gaia DR4 P_out=154.731230±0.292772 d,
e=0.3064±0.0915, i=90.65±2.17°, T_p=985.227 BTJD. I fixed that period and
phase for the primary clock statistic and allowed a free positive/negative
sinusoidal semi-amplitude (two coefficients per survey). I masked the
third-star dip centres from ground surveys so the outer eclipses cannot
masquerade as a clock.

| data | usable points / model | amplitude of 154.73-d modulation | evidence |
|---|---:|---:|---|
| TESS sectors 19,59 | 1,090 + 11,127; Roche-wave phase per sector | **Δ(O−C)=−124.0±12.7 s** (s59−s19) at fixed P | 2-sector phase only; see caveat |
| ASAS-SN g+V (2 HTTP requests) | 2,355; K=4–8 harmonics + camera/season terms | **236±87 s** (K=4; 232±89 K=6), max at outer phase 3.30 rad | Δχ²=5.66 for 2 d.o.f., p≈0.06; a 2.7σ hint |
| ZTF zg+zr (1 successful HTTP request) | 983; same harmonic/season method | **107±45 s** (K=6), phase≈0.9 rad | raw Δχ²=4.8, scaled 3.8; not significant, phase differs |
| Gaia G single visits (own DR4 epoch CSV) | 69 visits, K=4 harmonics | **149±38 s** (K=4), max at phase 3.61 rad; K=6 gives109±21 s | raw Δχ²=196; reduced-noise scaled ≈11; 1/120 phase shuffles as high, p≈0.008 |

ASAS-SN raw file `cache/contact_weight/ground/asassn_lc_3888945.csv` was
retrieved with **two** V3 requests (`resolve` for DR4 source, then the
single CSV light curve). Initial quality-0 detections total 2,418 in both
bands; dip masking, magnitude/error cuts and robust clipping leave 2,355.
ZTF `zg/zr` contains 1,188 raw rows; `catflags==0`, error, dip-window and
range cuts leave 983. ASAS-SN and Gaia both point to a **100–230 s**
modulation near outer phase 3.3–3.6 rad; ZTF is weaker and phase-shifted.
For a normal pair m≈1.4 and tertiary M=1.0–1.5, the characteristic
Rømer scale a_pair sin i/c is **157–208 s** (`cw_joint.json`), exactly the
range suggested, so the clocks are consistent with the expected third-star
pull but do not give an independent positive mass to high confidence.

TESS needs a separate warning: fitting the two sectors separately with
the same Roche shape gives δt₁₉=+122±12 s relative to the joint solution
and δt₅₉=−2±5 s, hence the −124 s difference. At the Gaia period the Gaia
clock template predicts only −11 to −24 s between those epochs. The
ephemeris is degenerate with the long lever arm: my joint TESS period
0.25804649 d differs from Gaia's inner-EB period 0.25804767 d by
1.18×10⁻⁶ d, which is equivalent to ≈435 s over 1100 d. Therefore the
2-sector TESS difference is not counted as a robust clock detection, and
the exact ephemeris/outer clock should be refitted jointly; the ground
sinusoids alone are at most marginal (~2–3σ). There is **no significant
extra clock oscillation** that would demand a fourth body.

## 5. All observables together: what can explain the light-path puzzle?

The corrected parallax makes the Gaia photocentre semimajor axis
**a_phot=0.38245±0.02395 AU** (0.3582±0.022 mas). For pair mass m,
tertiary mass M, photocentre light fraction β and outer P=154.73123 d,

    a_phot = |m/(m+M) − β| [ (m+M) (P/yr)^2 ]^(1/3) AU.

Solving for m at the third-star scale above gives:

| tertiary M | m required, dip β=0.13 | m required, model β=0.243 |
|---:|---:|---:|
| 1.00 M☉ | 1.64 M☉ | 2.31 M☉ |
| 1.10 | 1.72 | 2.43 |
| 1.20 | 1.80 | 2.55 |
| 1.25 (adopted) | **1.84** | **2.60** |
| 1.30 | 1.88 | 2.66 |
| 1.40 | 1.96 | 2.77 |

For comparison a normal touching pair m=1.4 M☉ with M=1.25 and β=0.13
predicts only ≈0.293 mas (0.320 AU), about 2.9σ below 0.358±0.022 mas;
β=0.243 predicts ≈0.21 mas, far worse. The individual explanations,
each with its number:

* **Heavier pair — conditional survival.** It is the one single change that
  can close the measured light path: **m≈1.84 M☉** for the dip share and
  adopted tertiary, or **m≈2.60 M☉** for my TESS share. This is 1.3× or
  1.9× the normal contact value. **But** my Roche fit actually favours
  underfilled lobes (f≈0.91), and heavier stars must also be hotter/more
  luminous to keep the optical share consistent; a separate isochrone
  fit was not done. Thus “heavier pair” survives the Gaia light-path
  arithmetic, is plausible with the dip share, and is much more extreme
  with the TESS-model share. It is a **lead, not established**.
* **Lighter third star — disfavoured as the whole answer.** An M≈0.8 M☉
  tertiary with m=1.4 and β=0.13 would predict ≈0.348 mas, inside the
  light-path error, but cannot supply L≈4.7 L☉ at R≈2.1 R☉ and is below
  the FLAME/colour range. At the measured M≈1.25 even a normal pair is
  too light unless the pair is heavier as above. Lowering M to 1.1
  reduces the required pair only from 1.84 to 1.72 M☉ (or 2.43 for
  β=0.243), not to 1.4.
* **Fourth body — no positive evidence; bounded only.** A fourth body
  adds another clock and light term but does not by itself explain why
  the resolved dip depth is half the wave-inferred pair share. The
  ground clock amplitudes are already in the 157–208 s expected from the
  known tertiary; no coherent excess is detected. ASAS-SN/Gaia allow
  amplitudes up to roughly 240–150 s at 154.73 d (with large errors), and
  ZTF is consistent with an upper scale ≈100–200 s. A faint low-mass
  fourth body at a different period remains allowed; there is no mass
  measurement for it and it is **not supported as an explanation**.
* **Error in Gaia's orbit — disfavoured but not formally killed.** With a
  normal 1.4 M☉ pair and β=0.13 the expected light-orbit is
  0.286–0.321 mas for M=1.3–1.0, whereas the measured value is
  0.358±0.022 mas: a reduction of 20–25% (2.2–3.3σ) is needed. For
  β=0.243 the shortfall is >6σ. The outer period is independently
  supported by the ground dip recurrence (ASAS-SN/ZTF best ≈154.735 and
  154.725 d), so a gross period mistake is unlikely. A systematic
  astrometric scale error at the 2–3σ level is not impossible, but no
  independent evidence for it was found.

**Weight of evidence.** The cleanest numerical statement is:
*if the photometric pair shares could be reconciled at β≈0.13–0.24, Gaia
would demand 1.84–2.60 M☉ for the pair and 1.25 M☉ for the tertiary.*
The unresolved problem is the pair share: the dip says 0.12–0.15, my
Roche waves say 0.243. That is evidence that a heavier pair alone is not
a complete explanation unless the model’s underfill/occultation or the
third-star SED is improved. A fourth body is not a substitute for that
missing light share.

## 6. Sharpest next-dip date

Using the TESS half-depth centre **1819.161 BTJD** as the observed dip
anchor and the ground periods allowed in the reports (ASAS-SN best
154.735 d, ZTF best154.725 d, Claude2 154.72±0.02 d, combined best
154.735 d; Gaia154.73123±0.29277 d) with N=17:

| P (d) | predicted mid-dip, UTC |
|---:|---|
| 154.720 | 2027-02-12 21:37 |
| 154.725 | 2027-02-12 23:40 |
| 154.7312 (Gaia) | 2027-02-13 02:12 |
| 154.735 (ground combined) | 2027-02-13 03:45 |

The best usable central forecast is **2027-02-13 at about 02:00 UT
(03:00 local Brussels winter time), conservative ±8 h (1σ)**. The
±8 h is the propagation of the ground period range ±0.02 d; the Gaia
period alone is much less constraining (±5 d), and the pair motion plus
the non-total geometry can add a systematic of order 12 h relative to
the astrometric line-up. Thus the day and the overnight window are
robust: late 12 February to early 13 February 2027 UT, with the midpoint
about four hours later than Claude2's rounded 12 February 22:00 UT.
The event is a ≈12–15% optical dip lasting ≈1 day, with the 3.1-h
contact-binary waves disappearing for ≈7 h; the next two similar
conjunctions after it are 2027-07-17 and 2027-12-19.

## Limitations and what failed

* The Roche light-curve code is an independent compact implementation,
  not a full Wilson–Devinney/PHOEBE/ellc fit. Its overcontact
  common-envelope branch was not used because the radial-equipotential
  construction did not close a peanut surface; the reported fit is the
  closed under-contact/detached Roche-lobe branch. Mutual eclipses in
  that branch use a bounding-ellipsoid occultation, a further systematic
  for β and i. This is why the apparent preference for underfill should
  not be read as a definitive shape measurement.
* The SED uses pivot-wavelength black bodies and CCM89, not a
  metallicity-resolved atmosphere/isochrone grid. Its χ² is poor
  (χ²≈900 for 9 bands), mainly from near-IR and W3; the derived T/R/L/M
  are approximate, and dust/current X-ray or IR excess could shift them.
  No W4 detection was used. Gaia DR4 astrophysical_parameters was
  unavailable (503); Gaia DR3 FLAME was used only as an independent
  combined-light scale check.
* ASAS-SN returned only two requests, well under the cap of ten. ZTF's
  first IRSA request timed out and was retried; the successful file has
  full archival data. Gaia epoch single-visit scatter is larger than
  formal errors (0.003–0.004 mag), so its clock p-value should be read
  as marginal, not a discovery. The single-epoch TESS phase difference
  is period-degenerate. No simultaneous fully coupled global three-body
  Markov-chain/orbit fit was performed.
* I did not claim priority or a discovery. The target remains a
  candidate triple; this report only weighs existing explanations.
