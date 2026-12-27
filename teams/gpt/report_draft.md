# Eclipse times and Gaia velocities support a 750-day orbit for TIC 32000625

[Transit Trials search TTS-0002](https://github.com/derek/transit-trials/blob/82065dddd2d56d52135520f177e784a9e4204a9b/searches/TTS-0002/etv_ranked.csv#L11) first listed a 758.26-day wave in the primary eclipse times of TIC 32000625. We tested whether the timing variation and an independent set of stellar velocities could come from the same orbit.

## What we measured

The inner binary has a 0.702-day orbital period. We measured primary and secondary eclipse times separately in 34 TESS sectors. We used 25 sectors of two-minute photometry and nine additional sectors of full-frame photometry. A prediction made from the two-minute data alone missed the nine additional primary timings by 21 seconds RMS, compared with 215 seconds for a constant-period clock.

As the eclipsing pair moves farther away, its light takes longer to arrive. The rate of change of that delay predicts the pair’s radial velocity. The 29 [Gaia DR4 velocities](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_single.html) move in the opposite direction, as expected if Gaia mainly measures the orbiting third star.

## Results of fitting one orbit

| Quantity | Estimate | Central 68% interval |
|---|---:|---:|
| Outer period | 749.7 days | 747.2–752.4 |
| Eccentricity | 0.504 | 0.474–0.536 |
| Light-time semiamplitude | 378 s | 371–385 |
| Binary’s projected semimajor axis, a sin i | 437 light-seconds | 420–455 |
| Binary velocity semiamplitude | 14.7 km/s | 13.9–15.7 |
| Third-star velocity semiamplitude | 19.1 km/s | 17.7–20.8 |

The timing and velocity fits separately gave 751.2 and 752.2 days. Their eccentricities differed more, 0.44 versus 0.59. In 764 of 2,400 simulations of a common orbit, forcing the two datasets to agree worsened the fit at least as much as observed. The data are compatible once we allow for excess scatter.

## What remains uncertain

The orbit measures **M₃ sin³ i = 0.84 solar masses** (68% interval 0.74–0.97). The unknown outer inclination leaves the true mass without an orbital upper bound. Ordinary dwarf models consistent with the system’s light suggest roughly **1.0–1.2 solar masses** for the third star. That range depends on stellar models and distance.

TESS missed the steepest timing change. Allowing a separate offset for full-frame data shifts the period by four days. Dropping the most negative Gaia velocity lowers the projected mass to 0.71 solar masses. A wider visual companion can contaminate the spectrum. Spectroscopy separating the stars’ lines would test which star supplies the measured velocities.

[Joint fit and tests](round6.md) · [Orbit comparison](r6_orbit.svg)
