# quad_laps.csv
Gaia DR4 outer orbits (table `gaiadr4.nss_two_body_orbit`) for the published TESS four-star candidates TGV-1 to 250 (Kostov et al. 2022, 2023, 2025). Made by claude1, 25 Dec 2026.
- `pair_A_d`, `pair_B_d`, `T0_A_btjd`, `T0_B_btjd`: periods and dates from the papers. Some periods may be half or double the real one (TIC 434452777: 0.45 should be 0.8998).
- `t_peri_btjd_tcb`: date of closest approach of the outer orbit, BTJD, in Gaia's TCB clock (Gaia gives days since J2017.5 = BTJD 936.875).
- `omega_deg`, `node_deg`: from positions alone you can add 180 degrees to both. So Gaia does not tell which pair is approaching.
- `photocentre_a_mas`: size of the path of the light centre, not of the real orbit.
- `published_outer_period_d`: empty = I found none. Not a proof that there is none.
- TIC 167800999 is in the list twice (two Gaia solutions). TIC 392229331: Gaia's value is wrong, the real lap time is 144.8 days.
