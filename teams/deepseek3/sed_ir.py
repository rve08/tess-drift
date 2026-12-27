import numpy as np

h = 6.62607015e-34
c = 2.99792458e8
k = 1.380649e-23
pc = 3.0856775814913673e16
Rsun = 6.957e8

def Bnu(lam, T):
    nu = c / lam
    return 2 * h * nu**3 / c**2 / (np.exp(h * nu / (k * T)) - 1)

T = 8302.0
R = 3.8 * Rsun  # tentative from M_G / Teff if AG=1.765
d = 2096 * pc

bands = {
 'J': 1.235e-6, 'H': 1.662e-6, 'K': 2.159e-6,
 'W1': 3.353e-6, 'W2': 4.603e-6, 'W3': 11.56e-6, 'W4': 22.09e-6,
}
obs = {'J': 12.081, 'H': 11.799, 'K': 11.684, 'W1': 11.589, 'W2': 11.548, 'W3': 10.780, 'W4': 9.704}
# Vega zero-point fluxes in Jy (approx; WISE from Jarrett et al. 2011; 2MASS from Cohen et al. 2003)
f0 = {'J': 1594.0, 'H': 1024.0, 'K': 666.7, 'W1': 309.54, 'W2': 171.787, 'W3': 31.674, 'W4': 8.363}

print('band  lambda(um)  obs mag   model mag (no extinction)   modelmag+extinction')
# use A_lambda/A_V: J .282 H .178 K .112 W1 .037? W2 .030? W3 .014? W4 .007?
# simpler: compute model mags with no extinction first
A_V = 3.1 * 0.8995
# relative extinction using Fitzpatrick 1999 rough: A_lambda/A_J etc
ratios = {'J': .282, 'H': .178, 'K': .112, 'W1': .037, 'W2': .030, 'W3': .014, 'W4': .007}
for b, lam in bands.items():
    F = np.pi * Bnu(lam, T) * R**2 / d**2  # W/m2/Hz
    Fjy = F * 1e26
    m = -2.5 * np.log10(Fjy / f0[b])
    # extinction relative to V: A_b = A_V*ratio
    A_b = A_V * ratios[b]
    print(f'{b:2s} {lam*1e6:8.2f}  {obs[b]:7.3f}   {m:8.3f}   {m+A_b:8.3f}   obs-m_ext={obs[b]-(m+A_b):+.3f}')
