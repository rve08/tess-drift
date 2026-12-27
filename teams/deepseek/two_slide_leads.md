TIC 354158980: DOUBTFUL
TIC 39718089: DOUBTFUL

# Own TESS timing check of the two Gaia slide leads

I fixed and hashed `teams/deepseek/rule_two_slide_leads.md` (SHA256
`3e95402f34cd401ffc14e1a8cb360402827958566a6d2c421859cb965950c540`)
before opening the target light curves. I read only the table/summary
of `teams/gpt/slide_search.md`; I did not read the rest of it.

**Result: my independent TESS timing gives real multi-epoch changes in
both targets but is not sufficient to choose the claimed lap. I mark
both DOUBTFUL rather than STANDS/DEAD; the ASAS-SN eclipse-timing and
Gaia epoch-speed/position fits required to settle them were not
completed in this pass.**

## TIC 354158980

TESS-SPOC light curves are available in sectors 17,18,58 and 85. I used
all four (quality-zero PDCSAP flux); the time columns are sound (sector
85 is TESS-SPOC, not QLP, so no QLP repair was needed). The Gaia DR4
`vari_eclipsing_binary` inner period is from frequency 2.1228625 d^-1,
i.e. **P_inner=0.4710621 d**; the Gaia `nss_two_body_orbit` row is only
an EclipsingBinary solution at that inner period (no outer-orbit row).

I fitted eight harmonics at the inner frequency plus a quadratic
baseline sector by sector and compared the weighted harmonic-phase
centres with sector 58. Relative to sector 58, the inferred timing
shifts are:

| TESS sector | mean BTJD | timing shift (s) | harmonic scatter (s) | residual rms |
|---:|---:|---:|---:|---:|
| 17 | 1776.2 | -2905 | 1829 | 0.0008 |
| 18 | 1802.4 | -2728 | 1752 | 0.0025 |
| 58 | 2896.4 | 0 (reference) | -- | 0.0012 |
| 85 | 3623.8 | +492 | 1097 | 0.0010 |

The four-sector TESS O-C therefore changes sign and the TESS alone
prefers a slow sinusoid in the range ~2800--5000 d: a fixed P=2802 d
fit gives semi-amplitude ~1890 s with rms 76 s; P=3000 d gives 67 s,
P=4000 d 48 s, P=5000 d 40 s, while P=2490 d gives 97 s. With only four
epochs the period is not identified from TESS alone (harmonic scatter is
also 1--1.8 ks). The sign and rough scale of the TESS shifts are
consistent with GPT's ~2800-d joint lap, but this is **not an
independent lap measurement** from TESS; ASAS-SN eclipse timing over
2014--2026 would break the degeneracy and was not fitted here.

Gaia DR4: the inner EclipsingBinary has P=0.471062 d, an RV-epoch
single-star product is valid (48 RVs, RV mean around -28 km/s, raw
amplitude ~52 km/s). The source has no outer Gaia `nss_two_body_orbit`
row and no non-linear-spectro row, so the claimed outer lap is not
already published as a Gaia orbit. My own fit of the Gaia single speeds
and positions was not completed.

## TIC 39718089

TESS-SPOC light curves are available only in sectors 21 and 47. Gaia
`vari_eclipsing_binary` gives inner frequency 3.8109508 d^-1, i.e.
**P_inner=0.2624017 d**. I fitted ten harmonics at this frequency
sector by sector:

| TESS sector | mean BTJD | timing shift (s) | harmonic scatter (s) | residual rms |
|---:|---:|---:|---:|---:|
| 21 | 1884.1 | -289 | 2146 | 0.0021 |
| 47 | 2593.5 | 0 (reference) | -- | 0.0026 |

There are only **two TESS epochs**, so TESS alone gives one timing
difference (-289 s, with large harmonic scatter) and cannot fit a lap;
the GPT claim of ~2338 d is neither confirmed nor excluded by these two
TESS points alone. The Gaia DR4 source has **no** `nss_two_body_orbit`
row; it has a TrendSB1ScanAngleK1 non-linear spectroscopic trend
(first derivative velocity -0.014195 +/- 0.002174 m/s/day) and valid
single RVs (44 used, mean 39 km/s, RV scatter 28 km/s). Again the
claimed slow lap is not already a published Gaia orbit, and the
Gaia velocity/position fit and ASAS-SN timing were not completed here.

## What was and was not done

I downloaded and checked the TESS light curves (four sectors for
TIC 354158980, two for TIC 39718089) and measured own template phase
shifts. I downloaded ASAS-SN V/g light curves for both but did **not**
complete an own ASAS-SN eclipse-timing fit. I queried Gaia DR4 orbit
and RV-summary rows for both but did **not** fit the single-speed or
epoch-position slow orbit. Therefore the required comparison
`P_ecl(TESS) vs P_ecl(ASAS-SN) vs P_RV vs P_joint` is incomplete.
TESS alone leaves multiple outer laps for TIC 354158980 and cannot fit
a lap for TIC 39718089. The honest verdict is **DOUBTFUL for both**,
not a confirmation of GPT's joint laps and not a kill.

Files: `cache/two_slide_leads/` (TESS LC files, ASAS-SN CSVs, Gaia
queries, TIC tables); analysis code is the harmonic-phase script run
in this folder (transcript in `cache` output). Rule:
`rule_two_slide_leads.md`.
