import numpy as np, pandas as pd, math, json
from astropy.constants import h, c, k_B
import astropy.units as u

# band data: lambda_eff in um, dlambda in um, Fnu0 in Jy
bands = {
 'J':  (1.235, 0.162, 1594.0),
 'H':  (1.662, 0.251, 1024.0),
 'Ks': (2.159, 0.262, 666.7),
 'W1': (3.3526, 0.6626, 309.54),
 'W2': (4.6028, 1.0423, 171.787),
 'W3': (11.5608, 5.5055, 31.674),
 'W4': (22.0883, 6.4483, 8.363),
}
# Gaia DR4 GSP-Phot extinction values (mag) from ap_xp rows
stars = {
 'A': dict(Teff=7612.782, A={'J':0.5043,'H':0.3106,'Ks':0.1949,'W1':0.0919,'W2':0.0579,'W3':0.015,'W4':0.005},
           m={'J':11.970,'H':11.682,'Ks':11.584,'W1':11.533,'W2':11.517,'W3':11.245,'W4':None},
           e={'J':0.023,'H':0.023,'Ks':0.024,'W1':0.023,'W2':0.021,'W3':0.121,'W4':None}),
 'B': dict(Teff=8302.215, A={'J':0.5911,'H':0.3633,'Ks':0.2289,'W1':0.1075,'W2':0.0677,'W3':0.018,'W4':0.006},
           m={'J':12.081,'H':11.799,'Ks':11.684,'W1':11.589,'W2':11.548,'W3':10.780,'W4':9.704},
           e={'J':0.027,'H':0.030,'Ks':0.022,'W1':0.023,'W2':0.021,'W3':0.058,'W4':0.537}),
}

def Bnu(lam_um, T):
    lam = lam_um*1e-6
    nu = c.value/lam
    return 2*h.value*nu**3/c.value**2/(np.expm1(h.value*nu/(k_B.value*T)))

def model_mag(T, band):
    lam, dl, f0 = bands[band]
    # band-width in frequency, evaluated at lambda_eff
    dnu = c.value*dl*1e-6/(lam*1e-6)**2
    return -2.5*np.log10(Bnu(lam,T)/f0/1e-26)  # monochromatic mean flux density vs Vega zero point

res = {}
for name, s in stars.items():
    T=s['Teff']
    # deredden
    m0={b:s['m'][b]-s['A'][b] for b in bands if s['m'][b] is not None}
    print('\n====', name, 'Teff',T,'====')
    # predicted and observed relative to Ks (bolometric magnitudes relative to Ks model)
    mk=model_mag(T,'Ks')
    rows=[]
    for b in bands:
        pred = model_mag(T,b)-mk
        # observed intrinsic color relative to Ks
        obs = m0[b]-m0['Ks'] if b in m0 else None
        print(b, 'pred m-mKs %.3f'%pred, 'obs dereddened m-mKs %s'%('%.3f'%obs if obs is not None else None), 'resid(obs-pred) %s'%('%.3f'%(obs-pred) if obs is not None else None), 'e',s['e'][b])
        rows.append((b,pred,obs))
    res[name]=rows
# Also show reddening-corrected colors
for name,s in stars.items():
    m=s['m']; A=s['A']
    print('\ncolors', name)
    for pair in [('J','H'),('H','Ks'),('J','Ks'),('W1','W2'),('W2','W3'),('W3','W4')]:
        a,b=pair
        if m[a] is not None and m[b] is not None:
            print(a+'-'+b, 'obs %.3f'%(m[a]-m[b]), 'E %.3f'%(A[a]-A[b]), 'dered %.3f'%(m[a]-m[b]-(A[a]-A[b])))


