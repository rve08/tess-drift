import numpy as np
import pandas as pd

from giant_light import load_gaia, profile_gen, wrap_phase, TEAM

g = load_gaia()
two = pd.read_csv(TEAM / "giant_two_eclipse_fits.csv")
f = two[two.dataset == "ASASSN_gV"].iloc[0]
P, T0, dphi = float(f.P), float(f.T0), float(f.delta_phase)
t, mag = g.t.to_numpy(), g.mag.to_numpy()
lfit = pd.read_csv(TEAM / "giant_light_fits.csv")
j = float(lfit[lfit.dataset == "Gaia_G"].jitter_mag.iloc[0])
sig = np.sqrt(g.mag_err.to_numpy() ** 2 + j * j)
s1 = profile_gen(wrap_phase(t, P, T0), float(f.w1), float(f.p1))
s2 = profile_gen(wrap_phase(t, P, T0 + dphi * P), float(f.w2), float(f.p2))
X = np.column_stack([np.ones(len(t)), s1, s2])
A = X / sig[:, None]
q = np.linalg.lstsq(A, mag / sig, rcond=None)[0]
r = mag - X @ q
cov = np.linalg.inv(A.T @ A)
print("q", q, "se", np.sqrt(np.diag(cov)), "chi2", np.sum((r / sig) ** 2), "dof", len(t) - 3)
m = s2 > 0.1
X1 = np.column_stack([np.ones(len(t)), s1])
q1 = np.linalg.lstsq(X1 / sig[:, None], mag / sig, rcond=None)[0]
r1 = mag - X1 @ q1
print("single model q", q1, "sec n", m.sum(), "mean residual", np.mean(r1[m]),
      "se", np.std(r1[m]) / np.sqrt(m.sum()))
