import numpy as np

# Gaia DR4 values
P_d = 241.20175458484377
e = 0.4567502844274822
i = np.deg2rad(92.30156872768083)
w = np.deg2rad(108.69608750985101)
aplx = 0.4770091370942093  # mas
a_phot_mas = 0.1506103270163298
a_phot_au = a_phot_mas / aplx
print('a_phot (AU) =', a_phot_au)

G = 4 * np.pi**2  # AU^3 / (Msun yr^2)
P_yr = P_d / 365.25
fM = a_phot_au**3 / P_yr**2
print('mass function f(M) (Msun) =', fM)

from scipy.optimize import brentq
for M1 in [1.5, 1.8, 2.0, 2.1, 2.3, 2.5, 3.0]:
    f = lambda M2: M2**3 / (M1 + M2)**2 - fM
    M2 = brentq(f, 0.05, 20)
    M = M1 + M2
    a_rel = (G * M * P_yr**2 / (4 * np.pi**2))**(1/3) if False else (M * P_yr**2)**(1/3)
    # conjunction at the observed eclipse: use true anomaly nu from omega, r/a = (1-e^2)/(1+e cos(nu)), nu = pi/2 - omega (or 3pi/2 - omega)
    for tag, nu in [('conjA', np.pi/2 - w), ('conjB', 3*np.pi/2 - w)]:
        r = a_rel * (1 - e**2) / (1 + e * np.cos(nu))
        v2 = G * M * (2 / r - 1 / a_rel)  # AU^2/yr^2
        vkms = np.sqrt(v2) * 1.495978707e8 / (365.25*86400)
        # r/a for this
        print(f'M1={M1:.1f} M2={M2:.2f} a_rel={a_rel:.3f} {tag} r/a={r/a_rel:.3f} v={vkms:.1f} km/s')
    # choose the conjunction with the largest r/a as "observed" (should be 1.395 -> apastron)
print()
# For each M1, compute the maximum duration of a normal-star eclipse at the conjunctions
for M1 in [1.5, 2.0, 2.5]:
    f = lambda M2: M2**3 / (M1 + M2)**2 - fM
    M2 = brentq(f, 0.05, 20); M = M1 + M2
    a_rel = (M * P_yr**2)**(1/3)
    for R1 in [2.5, 3.0, 3.5, 4.0, 5.0]:
        R2 = 0.9 * (M2/0.95)**0.8
        RS = 6.957e5
        for tag, nu in [('nu=90-w (r/a=1.395, slow)', np.pi/2 - w), ('nu=270-w (r/a=.552, fast)', 3*np.pi/2 - w)]:
            r = a_rel * (1 - e**2) / (1 + e * np.cos(nu))
            v = np.sqrt(G * M * (2/r - 1/a_rel)) * 1.495978707e8 / (365.25*86400)
            D = 2 * (R1+R2) * RS / (v*86400)
            print(f'M1={M1:.1f} M2={M2:.2f} R1={R1:.1f} R2~{R2:.1f} {tag} Dmax={D:.2f} d')
