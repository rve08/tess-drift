import numpy as np
from scipy.optimize import brentq

e = 0.4567502844274822

def M_of_nu(nu):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    return E - e * np.sin(E)

def phases_for_w(w):
    # w in radians
    m1 = (M_of_nu(np.pi / 2 - w) / (2 * np.pi)) % 1
    m2 = (M_of_nu(3 * np.pi / 2 - w) / (2 * np.pi)) % 1
    return m1, m2

for wd in [0, 30, 60, 90, 108.7, 120, 150, 180, 210, 240, 270, 300, 330]:
    m1, m2 = phases_for_w(np.deg2rad(wd))
    print(f'w={wd:6.1f}  m1={m1:.4f}  m2={m2:.4f}  sep={abs(m2-m1):.4f} / {1-abs(m2-m1):.4f}')

# solve w so that the first conjunction phase = 0.356 (could be m1 or m2 depending branch)
targets = [0.356, 0.70]
ws = np.linspace(0, 2 * np.pi, 3601)
m1s = np.array([phases_for_w(w)[0] for w in ws])
m2s = np.array([phases_for_w(w)[1] for w in ws])
for target, arr, name in [(0.356, m1s, 'm1'), (0.356, m2s, 'm2'), (0.70, m1s, 'm1'), (0.70, m2s, 'm2')]:
    # find sign changes of arr - target
    d = arr - target
    idx = np.where(np.sign(d[:-1]) * np.sign(d[1:]) < 0)[0]
    for j in idx:
        wsol = brentq(lambda x: phases_for_w(x)[0 if name == 'm1' else 1] - target, ws[j], ws[j + 1])
        m1, m2 = phases_for_w(wsol)
        print(f'target {target} {name}: w={np.rad2deg(wsol):.2f} deg -> m1={m1:.4f} m2={m2:.4f}')
