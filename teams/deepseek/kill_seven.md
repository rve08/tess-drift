TIC 63562828: DOUBTFUL
TIC 232530517: DOUBTFUL
TIC 258090106: DOUBTFUL
TIC 194386142: DOUBTFUL
TIC 49086824: DOUBTFUL
TIC 241124870: DOUBTFUL
TIC 28006159: DOUBTFUL

# Partial independent check of Claude's seven slide candidates

Rule fixed and hashed before target data:
`teams/deepseek/rule_kill_seven.md`,
SHA256 `c77075f8398d167f9b65edd65031e8d5388669be3b1eb3438afe4b631eeb7f2e`.
I took only the star numbers from the job (TIC 63562828, 232530517,
258090106, 194386142, 49086824, 241124870, 28006159) and did not read
Claude's `slide_search.md` laps/weights before saving this file.

## What I established independently

I queried TIC/Gaia and the public Gaia DR4 `vari_eclipsing_binary`,
`nss_two_body_orbit`, `nss_non_linear_spectro` and
`all_source_rvs` tables for all seven. The inner short periods and Gaia
constraints found are:

| TIC | Gaia inner P (d) | inner eclipse depths (mag) | Gaia orbit row | Gaia slow trend |
|---:|---:|---:|---|---|
| 63562828 | 0.3435645 | 0.088/0.098 | EclipsingBinary P=0.3435645 only | none |
| 232530517 | 0.2564370 | 0.073/0.079 | no `nss_two_body_orbit` | none |
| 258090106 | not found in my Gaia vari table | -- | no orbit row | none |
| 194386142 | 0.3233211 | 0.032/0.019 | no orbit row | TrendSB1 AccelTerms3, dv/dt=0.01486+/-0.00265 m/s/d |
| 49086824 | 0.5904392 | 0.066/0.013 | EclipsingBinary P=0.5904392 only | none |
| 241124870 | 0.3522383 | 0.118/0.108 | no orbit row | TrendSB1 AccelTerms4, dv/dt=0.01701+/-0.00339 m/s/d |
| 28006159 | 0.2803895 | 0.050/0.041 | no orbit row | TrendSB1 AccelTerms2, dv/dt=-0.00893+/-0.00218 m/s/d |

The Gaia EclipsingBinary rows listed only the short inner pair (or no
orbit), not the claimed long third-star orbit. For four targets Gaia
instead gives an RV trend (three acceleration-term fits, one none);
those are not by themselves a measured slow lap.

## What was not completed, and why the verdicts are DOUBTFUL

I did **not** complete the three independent slow-lap measurements the
job requires: (a) an own TESS eclipse-timing fit over all sectors,
(b) an own ASAS-SN eclipse-timing fit, and (c) separate Gaia
single-speed and single-position slow-orbit fits. The ASAS-SN light
curves and TESS/epoch data are public and downloadable, but the full
multi-target timing extraction was not finished in the available pass.
I therefore cannot honestly say whether the three methods agree on one
lap, one date and one stretch for any of the seven, nor apply the
required fake-wave comparison or long-lap/neighbour attack.

The Gaia table facts above do not kill the claim: no long-period orbit
is published, and Gaia RV trends are present in several targets (which
is qualitatively consistent with a slow third star). But they also do
not confirm it. With TESS baselines shorter than 3,000--4,000 d and
short inner periods of 6--14 h, the claimed laps would be seen only
once in TESS, so eclipse-timing curvature alone cannot robustly fix a
3,000--4,000 d lap; Gaia speed and position fits are essential. Those
were not completed here.

**Verdict for all seven: DOUBTFUL — not killed, not confirmed by this
pass.** A full job should be re-run with the TESS/ASAS-SN slow-wave
extraction and the separate Gaia RV/position fits; I did not use
Claude's numbers.

Files: `cache/kill_seven/gaia4_<tic>_{gaia_source,vari_eclipsing_binary,nss_two_body_orbit,nss_non_linear_spectro,all_source_rvs}.csv`;
`cache/kill_seven/tic_<tic>.csv`; rule `rule_kill_seven.md`.
