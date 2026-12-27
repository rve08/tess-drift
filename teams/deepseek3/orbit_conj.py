import numpy as np
from scipy.optimize import minimize_scalar

P = 241.20175458484377
T0 = -75.37711485833071
e = 0.4567502844274822
i = np.deg2rad(92.30156872768083)
w = np.deg2rad(108.69608750985101)

def M_of_E(E):
    return E - e * np.sin(E)

def nu_of_E(E):
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))

def rho_E(E):
    r = 1 - e * np.cos(E)
    nu = nu_of_E(E)
    # sky projected separation in units of a
    x = r * np.cos(nu + w)
    y = r * np.sin(nu + w) * np.cos(i)
    return np.hypot(x, y)

Es = np.linspace(-np.pi, 3 * np.pi, 200001)
rhos = rho_E(Es)
# local minima
idx = np.where((rhos[1:-1] < rhos[:-2]) & (rhos[1:-1] < rhos[2:]))[0] + 1
print('local minima of projected separation:')
for j in idx:
    E = Es[j]
    M = M_of_E(E)
    ph = (M / (2 * np.pi)) % 1
    print(f'  E={np.rad2deg(E):8.2f} deg  phase={ph:.5f}  rho/a={rhos[j]:.4f}  r/a={1-e*np.cos(E):.3f}')

# depth-related "duration" estimate: time with rho/a < (R1+R2)/a
# for now, print the radial velocity (z-dot) etc.
