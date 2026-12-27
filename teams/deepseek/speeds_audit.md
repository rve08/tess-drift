# Audit of quoted weights for the Gaia single-line dilution bias

Rule fixed/hashed first: `rule_speeds_audit.md`, SHA256
`64f3780bb4acc2471ffe71ef424f1041268887067d03854770e60e5982a522d3`.
I read claude2's `weigh_long_eclipses.md` finding: Gaia's one-line speed
from two blended stars can be too small by up to60% when the other star
is bright; a weight from that K scales strongly (K^3 in a mass function,
so1.6x in K can be4x in mass).

| Star | Label | One line |
|---|---|---|
| TIC155168028 | **SHIFTS** | Claimed third star1.14±.09 Suns; third gives38% light, partner pair37% of weight. Main claim used blended Gaia single-line K3; Gemini's high-Fourier RVS K3=24.8 vs22.8 raises the third-star weight to~1.17--1.48 Suns. |
| TIC30745962 | **SHIFTS** | Claimed1.18 Suns (1.05–1.33), third gives35±2% light; single-line K3=23.9 vs high-Fourier25.5 (+7%), dynamical range becomes~0.81–1.00 Suns in Gemini's joint solutions; weight moves materially. |
| BV CMi (TIC321147653) | **SHIFTS** | Claimed third4.1–5.5 Suns and gives about half the light; the model's speed leak is blended/single-line, so the speed side of the mass can be low; with half-light companion the quoted4–5.5 is not protected (could move upward substantially). Pair masses are assumed, so range is wide. |
| TIC258090106 | **SHIFTS/CAN'T TELL** | Claude2 table weight.62 Suns; third gives only50% of light (pair light comparable). If its weight uses Gaia single-line speed, dilution can be large; no independent line-splitting correction given. |
| TIC241124870 | **SHIFTS/CAN'T TELL** | Weight1.07 Suns; third gives56% light (44% other light), so single-line speed could be diluted; weight not safely protected. |
| TIC249892331 | **CAN'T TELL** | Our/DS2 analysis used Gaia single-line RVs of the blended pair (mean/outer K); no absolute Sun weight with a light ratio was quoted. If true pair-centre K is larger, the inferred third mass rises as K^3 (up to~4x for60%); light share of the other star not measured. |
| TIC63562828 | **SAFE (bias limited)** | Weight1.03 Suns; third gives81% of light, pair19%. Single-line speed is dominated by the third star; dilution from19% other light is modest (<~20% in mass). |
| TIC232530517 | **SAFE** | Weight1.34 Suns; third gives92% light; other light only8%, negligible speed dilution. |
| TIC194386142 | **SAFE** | Weight1.01 Suns; third gives96–99% light; other star contributes1–4%, negligible. |
| TIC49086824 | **SAFE** | Weight1.9 Suns; third gives86% light; other light14%, limited effect. |
| TIC28006159 | **SAFE** | Weight1.16 Suns; third gives89% light; other light11%, limited effect. |
| V548 Cygni (TIC165310952) | **SAFE** | Third2.26±.08, pair4.62±.19 Suns; weight uses pulse/eclipse shift ratio and Gaia VIMA/slide positions, not Gaia single-line K. |
| TIC158631654 | **SAFE** | Dark companion~1.2 Suns from Gaia position orbit plus eclipse times; the pair's light path and timing are the yardstick, not single-line speeds. |
| DV Gru (TIC265613590) | **SAFE** | Dark body~0.95–1.02 Suns from eclipse timing/Gaia positions; single-line velocities are only a lower-precision check (GPT notes lower amplitude, a few% third light allowed). |
| TIC55253556 | **SAFE** | Dark companion~1.2 Suns from eclipse timing/Gaia positions; velocity amplitude is lower and less precise, not the primary weight. |
| TIC445629492 | **SAFE** | Third~0.72–0.83 Suns from Gaia double-lined speeds of both pair components plus gravity/eclipse fit; this is not a single-line blend bias. (Line roles swap and gravity modelling is complicated, but the dilution mechanism does not apply in the same way.) |

## Notes

- The two named controls TIC155168028 and TIC30745962 are already the
  stars Gemini used to find the dilution effect; their quoted weights
  should not be left at the uncorrected single-line values. My entries
  give the direction/range from Gemini's high-Fourier and dynamical
  re-analysis; a proper line-split fit is still needed.
- BV CMi is the most exposed named claim: its third star supplies about
  half the light, so the same blended-speed bias that claude2 found in
  long eclipsing pairs can apply. Its weight is partly based on assumed
  pair masses, so the table range is not a precise correction.
- The seven claude2 slide stars: their table gives third-star light
  shares0.50--0.99. Five have the third star supplying>=81% of the
  light and are effectively safe from dilution; TIC258090106 (50%) and
  TIC241124870 (56%) are the two exposed ones. claude2's report does
  not state a separate correction for those two.
- Stars whose weights come from eclipse timing and Gaia positional
  paths (V548, TIC158631654, DV Gru, TIC55253556) are **SAFE** from this
  particular speed bias, although they have their own other systematic
  uncertainties (assumed pair masses, third light, orbit fit).
