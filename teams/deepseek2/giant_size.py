"""Radius and normal-eclipse duration for the two 37-ds2-a candidates."""
import numpy as np

G = 6.67430e-11
MSUN = 1.98847e30
RSUN = 6.957e8
AU = 1.495978707e11
DAY = 86400.0


def kepler_a(mtot_msun, P_d):
    """relative semi-major axis in AU"""
    P_yr = P_d / 365.25
    return (mtot_msun * P_yr ** 2) ** (1.0 / 3.0)


def duration(mtot, P_d, e, omega_deg, R_rsun, R2_rsun=0.0):
    a = kepler_a(mtot, P_d)
    w = np.radians(omega_deg)
    # the conjunction that matches the Gaia dip centre is nu = 270 - omega
    nu = 1.5 * np.pi - w
    r = a * (1 - e * e) / (1 + e * np.cos(nu))
    # h = sqrt(G M a (1-e^2)); v_tan = h / r
    vcirc = 2 * np.pi * a * AU / (P_d * DAY)
    vsky = vcirc * (a / r) * np.sqrt(1 - e * e)
    t_cent = 2 * R_rsun * RSUN / vsky / DAY
    t_max = 2 * (R_rsun + R2_rsun) * RSUN / vsky / DAY
    return a, r, vsky / 1e3, t_cent, t_max


def conjunction_offset_days(P_d, e, omega_deg, Tp):
    """time from periastron to the sky-projected conjunction (nu = 90-omega), d."""
    nu = 1.5 * np.pi - np.radians(omega_deg)
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    return M / (2 * np.pi) * P_d


print("=== C: 5593826360487373696 ===")
P, e, w, inc = 299.109647, 0.304230, 35.755378, 88.730206
Rg, Rf = 53.1528, 53.016075
print("ap R_gspphot", Rg, "R_flame", Rf, "L_flame", 7473.06)
print("R from L=7473, Teff=7384.6:", np.sqrt(7473.06) * (5772 / 7384.6) ** 2)
print("R from L=7473, Teff=7072.8:", np.sqrt(7473.06) * (5772 / 7072.8) ** 2)
for mtot in (12.0, 17.2, 20.0):
    for R in (53.15, 66.0):
        a, r, v, tc, tm = duration(mtot, P, e, w, R, R)
        print(f"Mtot {mtot:5.1f} R {R:5.1f}: a {a:.3f} AU r_conj {r:.3f} AU vsky {v:.1f} km/s "
              f"t_cent {tc:.2f} d t_max(R2=R) {tm:.2f} d")
a, r, v, tc, tm = duration(12.0, P, e, w, Rg, 0)
for t in (25.6, 35.53, 60.0, 72.0):
    print(f"R needed for duration {t} d (point companion): {t / tc * Rg:.1f} R_sun")
print("t_cent/t_span 25.6:", 25.6 / tc, " t_cent/35.53:", 35.53 / tc)
off = conjunction_offset_days(P, e, w, 0)
print("conjunction offset after periastron (d):", off, "=> conjunction (REF 936.875):", 936.875 - 94.431 + off,
      "Gaia dip centre 1066.93")

print()
print("=== W: 3051609624280753664 ===")
P2, e2, w2, i2 = 308.421130, 0.189216, 133.219299, 90.666899
R2g = 7.1644
f1 = 0.61782044
# solve M2^3 = f1 (M1+M2)^2
M1 = 1.3343
x = 1.8
for _ in range(100):
    x = (f1 * (M1 + x) ** 2) ** (1 / 3)
print("M2 from mass function:", x, "Mtot", M1 + x)
a, r, v, tc, tm = duration(M1 + x, P2, e2, w2, R2g, 0)
print(f"a {a:.3f} AU r_conj {r:.3f} AU vsky {v:.1f} km/s t_cent {tc:.2f} d t_max(R2=R) {tm:.2f} d")
print("observed box duration 20.24 d; ratio", 20.24 / tc)
print("R needed for 20.24 d:", 20.24 / tc * R2g)
print("conjunction offset after periastron (d):", conjunction_offset_days(P2, e2, w2, 0))
for mtot in (3.16, 2.6):
    a, r, v, tc, tm = duration(mtot, P2, e2, w2, R2g, 0)
    print(f"Mtot {mtot}: a {a:.3f} vsky {v:.1f} t_cent {tc:.2f} d")
