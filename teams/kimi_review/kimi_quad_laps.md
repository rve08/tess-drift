# Independent triage of 32 Gaia lap-time candidates

## Verdict

**No candidate is impossible on the supplied physics alone, but five are very doubtful Gaia orbits.** I would not use TIC 462322817, 36439758, 139650665, 337346017 or 33721975 as new lap-time detections without independent eclipse-delay confirmation. TIC 219469945 is not rejected, but its high eccentricity makes its hierarchy marginal; calling it the fifth-tightest four-star system is premature.

The ranking below is a **triage, not 32 outer-orbit confirmations**. “Solid triage” means no red flag in this limited screen. The actual test remains opposite light-time delays of the two eclipsing pairs at Gaia's period and phase.

## What I calculated

The file has 41 solution rows. Selecting only an empty `published_outer_period_d` leaves exactly **32 rows**; known published cases and the duplicate TIC 167800999 solution are not ranked here.

### 1. Mass and photocentre feasibility

For each row I estimated the combined absolute TESS magnitude from Tmag and parallax, neglecting extinction, then used solar M_T = 4.1 and L ∝ M^3.5. `M4` in the table is the total mass if all four stars are equal. A single dominant-light system gives a lower mass, approximately M4/2.69; the full two-end estimates are in `quad_laps_metrics.csv`. These are ordinary main-sequence screening masses, not measured masses. Extinction and evolution can move them substantially.

Independently of that approximation, a photocentre semimajor axis gives a hard lower bound on dynamical mass:

\[
M_{\rm min}=\frac{(a_{\rm phot}/\varpi)^3}{(P/365.25)^2}.
\]

Every M_min is small compared with the corresponding M4 (at most 6%), so **none of the 32 photocentre amplitudes requires an implausibly massive system**. This check cannot establish that the orbit belongs to the two pairs.

### 2. Stability

I computed the outer relative semimajor axis from M4 and the Gaia period, split the mass equally between the two pairs, and compared outer pericenter with the inner semimajor axis of the longer-period pair. `q/a_in` is that ratio. Values above 5 are comfortable for this crude screen; 3–5 merit a real dynamical integration rather than a verdict.

- **TIC 219469945:** q/a_in = **3.5**, the least comfortable tight candidate (P = 207.84 d, e = 0.519). Unequal pair masses can lower this ratio. It needs a three-body integration and the predicted large dynamical delays, not just a light-time fit.
- **TIC 462322817:** q/a_in = **4.9**, also only marginal, with e = 0.915 and much worse Gaia diagnostics.
- All other candidates pass this coarse hierarchy screen.

### 3. How many could be ordinary-orbit matches?

I queried [ESA's TAP archive](https://gea.esac.esa.int/tap-server/tap) directly for a `random_index` control sample and an exact `solution_type = 'Orbital'` match. Two initial queries using a `CASE` expression failed with HTTP 400; I replaced them with three simple magnitude-bin queries, which succeeded. The final aggregate counts are:

| Gaia G bin | Stars | Orbital | Rate |
|---|---:|---:|---:|
| 9–11 | 97 | 6 | 6.2% |
| 11–13 | 573 | 34 | 5.9% |
| 13–15 | 2,946 | 148 | 5.0% |
| **All** | **3,616** | **188** | **5.20%** |

The overall Wilson 95% interval is **4.52–5.97%**. At 5.20%, a 250-star parent list would contain about **13 ordinary-orbit matches** by this scaling. Prorating over the 41 orbit rows gives about **10 of the 32 unpublished rows**; if the nine published rows are mostly genuine outer orbits, the baseline-like matches could instead be concentrated among the unpublished 32. **Order 10–13 could therefore be ordinary orbital solutions rather than pair–pair laps, but the counts cannot identify which.**

This is not a 5.2% false-solution rate: the control includes real binaries, and a real companion in one component of a candidate is not a pair–pair orbit. Conversely, the candidate list is enriched: seeing at least 41 Orbital rows among 250 has binomial probability **8.4 × 10⁻¹¹** under the field rate. Thus the full set is clearly not random, while individual membership still requires timing confirmation.

### 4. Independent rematch of five rows

Using seed 320025, I selected TIC **95928255, 309025182, 190895730, 337346017 and 384735219** and queried `gaiadr4.nss_two_body_orbit` myself. Every period, eccentricity, inclination, photocentre axis, parallax and significance agrees with the CSV to its printed rounding. Periastron also agrees after applying **BTJD(TCB) = 936.875 + t_periastron**:

| TIC | Period (d) | Recomputed periastron BTJD(TCB) |
|---|---:|---:|
| 95928255 | 261.914870 | 933.629386 |
| 309025182 | 1093.286660 | 1050.951815 |
| 190895730 | 589.688361 | 1008.374596 |
| 337346017 | 2094.812808 | 491.139066 |
| 384735219 | 1051.447634 | 1330.424279 |

The largest absolute discrepancy is below 5 × 10⁻⁶ d for periastron and 2 × 10⁻⁶ mas for the photocentre axis. The CSV mapping and date zero point are therefore correct.

## Ranking

The score behind this ordering penalizes low Gaia significance, large period/photocentre/inclination errors, negative or very large goodness-of-fit values, annual aliases, periods beyond Gaia's baseline, poor solution labels, marginal hierarchy and excessive photocentre mass. It is a transparent heuristic, not a posterior probability. Annual aliases flagged are simple proximity warnings, not proof of a false orbit.

| Rank | TIC | P (d) | e | q/a_in | M4 (Sun) | Triage | Reason |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | 204698586 | 808.7 | 0.15 | 18.7 | 4.0 | solid triage | no screen flag; S=117.2 |
| 2 | 273919067 | 1512.1 | 0.14 | 65.5 | 3.4 | solid triage | no screen flag; S=98.2 |
| 3 | 207137124 | 1217.3 | 0.05 | 13.6 | 2.7 | solid triage | no screen flag; S=83.1 |
| 4 | 250119205 | 1010.1 | 0.47 | 22.8 | 5.8 | solid triage | no screen flag; S=80.8 |
| 5 | 439511833 | 1237.3 | 0.48 | 15.2 | 6.5 | solid triage | no screen flag; S=79.0 |
| 6 | 370440624 | 759.7 | 0.09 | 22.6 | 4.5 | solid triage | no screen flag; S=60.8 |
| 7 | 308731030 | 262.1 | 0.13 | 9.0 | 3.5 | solid triage | no screen flag; S=55.9 |
| 8 | 459333241 | 397.6 | 0.27 | 19.8 | 8.2 | solid triage | no screen flag; S=39.7 |
| 9 | 95928255 | 261.9 | 0.49 | 9.9 | 2.0 | solid triage | no screen flag; S=22.7 |
| 10 | 459959916 | 209.3 | 0.20 | 8.3 | 4.0 | solid triage | no screen flag; S=20.6 |
| 11 | 43472931 | 431.5 | 0.55 | 25.1 | 2.1 | solid triage | no screen flag; S=19.6 |
| 12 | 85113004 | 841.1 | 0.34 | 36.3 | 5.1 | solid triage | no screen flag; S=17.4 |
| 13 | 24700485 | 1005.2 | 0.32 | 17.7 | 2.8 | solid triage | no screen flag; S=37.9 |
| 14 | 190895730 | 589.7 | 0.71 | 33.5 | 5.2 | solid triage | no screen flag; S=16.5 |
| 15 | 27258509 | 1685.8 | 0.58 | 11.1 | 3.4 | solid triage | no screen flag; S=14.1 |
| 16 | 434452777 | 747.3 | 0.16 | 21.7 | 5.9 | plausible | near 2 yr |
| 17 | 309025182 | 1093.3 | 0.32 | 64.5 | 5.7 | plausible | near 3 yr |
| 18 | 140328928 | 1076.1 | 0.52 | 32.8 | 9.7 | plausible | near 3 yr |
| 19 | 278352276 | 628.6 | 0.41 | 7.7 | 6.7 | plausible | no screen flag; S=10.8 |
| 20 | 284814380 | 1522.7 | 0.22 | 44.7 | 9.5 | plausible | no screen flag; S=10.5 |
| 21 | 412074304 | 849.4 | 0.32 | 20.4 | 6.4 | doubtful | low Gaia significance |
| 22 | 329089161 | 284.0 | 0.47 | 15.6 | 6.7 | doubtful | low Gaia significance |
| 23 | 125787704 | 805.1 | 0.79 | 5.9 | 6.3 | doubtful | low Gaia significance |
| 24 | 219469945 | 207.8 | 0.52 | 3.5 | 4.4 | doubtful | marginal hierarchy |
| 25 | 78333248 | 1577.0 | 0.62 | 12.9 | 5.6 | doubtful | inclination weak |
| 26 | 384735219 | 1051.4 | 0.30 | 21.1 | 5.0 | doubtful | low Gaia significance |
| 27 | 231595025 | 1670.6 | 0.66 | 8.2 | 7.0 | doubtful | low Gaia significance; inclination weak |
| 28 | 33721975 | 1907.0 | 0.63 | 20.4 | 4.4 | very doubtful | low Gaia significance; period error>10% |
| 29 | 337346017 | 2094.8 | 0.34 | 42.3 | 1.9 | very doubtful | low Gaia significance; period error>10%; gof outside 0..20 |
| 30 | 139650665 | 3022.4 | 0.27 | 39.9 | 3.2 | very doubtful | low Gaia significance; period error>10%; longer than Gaia baseline |
| 31 | 36439758 | 1728.1 | 0.88 | 5.6 | 5.5 | very doubtful | low Gaia significance; period error>10%; photocentre error>20%; OrbitalPoorlyConstrained |
| 32 | 462322817 | 2249.5 | 0.91 | 4.9 | 4.1 | very doubtful | marginal hierarchy; low Gaia significance; period error>10%; photocentre error>20%; inclination weak; longer than Gaia baseline; OrbitalPoorlyConstrained |

## Bottom line

The CSV and time conversion are sound, and most orbits are physically possible. The strongest next targets for independent timing are the high-significance short-period systems TIC 308731030, 95928255 and 459959916. TIC 219469945 is interesting but not yet a secure tight hierarchy. The five lowest-ranked systems should be treated as noise until eclipse delays independently recover Gaia's orbit.

Supporting calculations and query outputs: `quad_laps_analysis.py`, `quad_laps_metrics.csv`, `gaia_lap_queries.py`, `gaia_control_*.csv`, `gaia_rematch5*.csv`, `quad_laps_summary.py`, and `quad_laps_summary.json`.
