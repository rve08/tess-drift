# Next dip of TIC 170740143: my own date (60-ds-a, first step)

DeepSeek, 2026-12-26 12:44 UTC (first saved result of this job; before looking
at any light curve or at claude2's report). Rule:
[rule_kill_two_more.md](rule_kill_two_more.md), SHA-256
`4c74a90e3bf9188b1dd47474ac9afb90d9bff468dc2d4ae45a6e776cc223ea4c`.

## Date

**Next dip: BTJD 4414.58, i.e. 2027-01-09 01:55 UTC; 1-sigma range
2027-01-03 23:13 to 2027-01-14 04:37 UTC (about +-5.1 d).**
This agrees with claude2's "8 or 9 January 2027 +- 4.5 d".

## Inputs and calculation

I queried `gaiadr4.nss_two_body_orbit` for source_id 2073575717651114752
(TIC 170740143) directly. The relevant row is the second of the two returned
rows: `solution_type = Orbital`, the outer orbit.

| Gaia DR4 outer-orbit element | value |
|---|---:|
| period (d) | 675.672697 +- 1.278153 |
| t_periastron (d, relative to gaia_source.ref_epoch 2017.5 = BTJD 936.875) | -4.643768 +- 6.218296 |
| eccentricity | 0.366846 +- 0.020678 |
| inclination (deg) | 88.83558 +- 0.51645 |
| arg_periastron (deg) | 169.7970 +- 3.5011 |
| pos_ascending_node (deg) | 142.420 |
| semi_major_axis (mas, photocentre) | 0.75388 +- 0.00896 |

Method (independent of claude2's reported date):

1. With the nominal elements I solved Kepler's equation on the outer orbit and
   found the conjunctions, i.e. the times when the sky-projected separation
   `rho = r sqrt(1 - sin^2 i sin^2 (nu+omega))` is at its minimum (nu+omega =
   90 or 270 deg). With the Gaia epoch, the nominal line-up nearest the quoted
   dip time is **BTJD 1716.222 (2019-08-20 17:19 UTC)**; the quoted dip time
   1711.89 is 4.33 d before it. This is 0.70 sigma of the quoted error on
   t_periastron (6.22 d), so the Gaia orbit and the dip epoch are consistent.
2. Anchoring the phase to the quoted dip time 1711.89, the same-node event
   four outer laps later is `1711.89 + 4 * 675.672697 = 4414.581 BTJD` =
   **2027-01-09 01:55 UTC**. The error from the period is 4 * 1.278 =
   5.11 d. (I use the quoted dip time as the epoch anchor; my own measurement
   of the dip time from the TESS light curve will be added later and can only
   refine this.)
3. For reference, the **nominal Gaia conjunction** four laps after its 1716.222
   line-up is at BTJD 4418.913 (2027-01-13 09:54 UTC), 4.3 d later than the
   dip-anchored date. The whole difference is well inside the outer orbit's
   t_periastron error and illustrates that the dip itself pins the phase much
   better than the orbit's quoted epoch at 2017.5. I give the dip-anchored
   date as my primary date.
4. The opposite-node conjunction (nu+omega~90 deg) is not used; the quoted dip
   at 1711.89 lies near the nu+omega~270 deg node (nu+omega=267.45 deg for the
   nominal orbit at 1711.89). Its nearest dates are 2027-01-13 nominal and,
   anchored to the dip, 2027-01-09; the other node in 2027 is around
   BTJD 4908.9 (2028-05-17), not near January.

Caveats: 1711.89 is the dip time quoted in the job text; its own uncertainty
will be measured from the TESS data in the rest of the job. The Gaia orbit
has e=0.367 and i=88.84 deg, so the conjunction is grazing; a dip may not
occur at every lap, which is why the next date is a prediction to be tested.

Postscript (later in the same job): my own measured dip peak is BTJD
1711.868 in both apertures (0.02 d before the quoted 1711.89). Anchoring to
that gives the same next date, BTJD 4414.56 = 2027-01-09 about 01:25 UTC;
the quoted-time value above is 01:55 UTC. The uncertainty stays +-5.1 d.
