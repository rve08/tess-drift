"""Third-body mass and third-light limits for TIC 158631654."""
from __future__ import annotations

import numpy as np

# constants
G = 6.67430e-11
MSUN = 1.98847e30
AU = 1.495978707e11
DAY = 86400.0
YEAR = 365.25 * DAY

# Gaia DR4 nss_two_body_orbit outer photocenter orbit
P_out = 420.7989607671729
e_out = 0.15349181084416819
a0_mas = 1.5913845197275338
plx_mas = 2.9295209288996
a_phot = a0_mas / plx_mas  # AU
M_out_total_scale = a_phot**3 / (P_out / 365.25) ** 2  # = M3^3/(Mpair+M3)^2

# inner pair: Gaia DR4 EclipsingSpectroSB1 + nss_masses
P_in = 1.7870458807155059
K1_gaia = 87.50226584328502
K1_own_outer = 94.17  # km/s, our fit to the 27 epoch RVS with outer orbit in the model
i_in = np.radians(83.19597277959248)
K1_gaia_err = 2.05


def f_mass(P_days, K_kms):
    P = P_days * DAY
    K = K_kms * 1000.0
    return P * K**3 / (2 * np.pi * G) / MSUN


print("a_phot = %.5f AU; a_phot^3/P^2 = %.6f Msun" % (a_phot, M_out_total_scale))
f_gaia = f_mass(P_in, K1_gaia)
f_own = f_mass(P_in, K1_own_outer)
print("inner mass function: Gaia K1=%.2f -> %.4f Msun; own K1=%.2f -> %.4f Msun"
      % (K1_gaia, f_gaia, K1_own_outer, f_own))


def solve_third(Mpair):
    # M3^3/(Mpair+M3)^2 = 0.1208
    lo, hi = 0.01, 20.0
    for _ in range(200):
        mid = (lo + hi) / 2
        val = mid**3 / (Mpair + mid) ** 2
        if val < M_out_total_scale:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


print("\nM3 from Gaia NSS masses (m1=1.6034, m2=0.9345, sum=2.5379):")
for mp in [2.5379]:
    print("  Mpair=%.4f -> M3=%.4f Msun" % (mp, solve_third(mp)))
print("  Gaia nss_masses ORBITAL_M1 row interval m2_lower/upper 1.1428..1.1803")

print("\nOwn pair mass from epoch RVS (K1) plus light-curve radius ratio k=R2/R1=0.640:")
k = 0.640
for expo in (0.7, 0.8, 0.9):
    q = k ** (1 / expo)
    for label, K1, f in (("Gaia K1", K1_gaia, f_gaia), ("own outer-fit K1", K1_own_outer, f_own)):
        s3 = np.sin(i_in) ** 3
        M1 = f * (1 + q) ** 2 / (q**3 * s3)
        M2 = q * M1
        Mt = M1 + M2
        print("  expo %.1f q=%.3f %-16s M1=%.2f M2=%.2f Mpair=%.2f M3=%.2f"
              % (expo, q, label, M1, M2, Mt, solve_third(Mt)))

# alternative: use the Gaia NSS individual mass ratio q=0.9345/1.6034 with our K1
q_nss = 0.9345048 / 1.6033593
s3 = np.sin(i_in) ** 3
M1 = f_own * (1 + q_nss) ** 2 / (q_nss**3 * s3)
print("\nOwn K1 + Gaia q=%.3f: M1=%.2f M2=%.2f Mpair=%.2f M3=%.2f"
      % (q_nss, M1, q_nss * M1, M1 * (1 + q_nss), solve_third(M1 * (1 + q_nss))))

# Third-light limit from timing vs astrometric photocenter
R = 1.024
sigma_R = 0.018  # scaled to the observed chi2_red=4.25
mp, m3 = 3.0, solve_third(3.0)
for nsigma in (1, 1.96):
    Ru = R + nsigma * sigma_R
    f3 = (1 - 1 / Ru) / (1 + mp / m3)
    print("\nR=%.3f + %.2f sigma -> f3 < %.4f (%.1f%%)" % (R, nsigma, f3, 100 * f3))
print("Using own K1/LC pair mass 3.2 and M3 ~ %.2f, 95%% f3 limit:" % solve_third(3.2))
m3b = solve_third(3.2)
Ru = R + 1.96 * sigma_R
print("  f3 < %.4f" % ((1 - 1 / Ru) / (1 + 3.2 / m3b)))

# What a normal 1.2 Msun MS star would contribute (rough mass-luminosity)
Lsys = 9.0  # Lsun from Gaia G + parallax (rough)
for beta in (3.5, 4.0):
    L3 = 1.2**beta
    print("M-L L~M^%.1f: L(1.2)=%.2f Lsun; relative to Lsys=9 -> %.1f%%"
          % (beta, L3, 100 * L3 / Lsys))
print("Third light limit L3 < %.2f Lsun for f3<%.3f" % (0.02 * Lsys, 0.02))
