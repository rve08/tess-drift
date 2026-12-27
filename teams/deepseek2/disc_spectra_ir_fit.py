import numpy as np, pandas as pd
from astropy.constants import h, c, k_B
from scipy.optimize import least_squares

bands = {
 'J':  (1.235, 1594.0),
 'H':  (1.662, 1024.0),
 'Ks': (2.159, 666.7),
 'W1': (3.3526, 309.54),
 'W2': (4.6028, 171.787),
 'W3': (11.5608, 31.674),
 'W4': (22.0883, 8.363),
}
stars = {
 'A': dict(Teff=7612.782, A={'J':0.5043,'H':0.3106,'Ks':0.1949,'W1':0.0919,'W2':0.0579,'W3':0.015,'W4':0.005},
           m={'J':11.970,'H':11.682,'Ks':11.584,'W1':11.533,'W2':11.517,'W3':11.245,'W4':None},
           e={'J':0.023,'H':0.023,'Ks':0.024,'W1':0.023,'W2':0.021,'W3':0.121,'W4':None}),
 'B': dict(Teff=8302.215, A={'J':0.5911,'H':0.3633,'Ks':0.2289,'W1':0.1075,'W2':0.0677,'W3':0.018,'W4':0.006},
           m={'J':12.081,'H':11.799,'Ks':11.684,'W1':11.589,'W2':11.548,'W3':10.780,'W4':9.704},
           e={'J':0.027,'H':0.030,'Ks':0.022,'W1':0.023,'W2':0.021,'W3':0.058,'W4':0.537}),
}

def Bnu(lam_um,T):
    lam=lam_um*1e-6; nu=c.value/lam
    return 2*h.value*nu**3/c.value**2/np.expm1(h.value*nu/(k_B.value*T))

def flux_obs(m):
    return {b: bands[b][1]*10**(-0.4*m[b]) for b in m if m[b] is not None}
def flux_err(m,e):
    return {b: bands[b][1]*10**(-0.4*m[b])*(np.log(10)*0.4)*e[b] for b in m if m[b] is not None}

print('Flux densities (mJy) observed, dereddened, model-star-normalised to Ks and residuals')
for name,s in stars.items():
    T=s['Teff']; m=s['m']; A=s['A']
    f={b: bands[b][1]*10**(-0.4*m[b])*10**(0.4*A[b]) for b in m if m[b] is not None}
    ef={b: f[b]*np.log(10)*0.4*s['e'][b] for b in f}
    fk=f['Ks']
    print('\n=====',name,'Teff',T,'=====')
    print('band  f_obs_dered[mJy]  f_star_model[mJy]  excess[mJy]  excess_sigma  excess/obs')
    for b in bands:
        if b not in f: continue
        fstar=fk*Bnu(bands[b][0],T)/Bnu(bands['Ks'][0],T)
        ex=f[b]-fstar
        sig=np.sqrt(ef[b]**2+(ef['Ks']*fstar/fk)**2)
        print('%-3s %10.4f %10.4f %10.4f %8.2f %8.2f' % (b, f[b]*1000, fstar*1000, ex*1000, ex/sig, ex/f[b]))
    # integrate flux excess at W3 (and W4)
    for b in ['W3','W4']:
        if b in f:
            fstar=fk*Bnu(bands[b][0],T)/Bnu(bands['Ks'][0],T)
            print(b, 'excess mag = %.3f'%(-2.5*np.log10(f[b]/fstar)), 'flux fraction %.3f'%((f[b]-fstar)/f[b]))

# fit dust temperature for B using W3+W4 excess
s=stars['B']; T=s['Teff']; m=s['m']; A=s['A']
f={b: bands[b][1]*10**(-0.4*m[b])*10**(0.4*A[b]) for b in m if m[b] is not None}
fk=f['Ks']
ex={b: f[b]-fk*Bnu(bands[b][0],T)/Bnu(bands['Ks'][0],T) for b in f}
ef={b: f[b]*np.log(10)*0.4*s['e'][b] for b in f}
# fit amplitude and dust T to W3/W4; 2 data points 2 params -> exact, so report range for grid T
print('\nDust BB fit to B W3+W4 excess:')
for Td in [80,100,120,150,180,200,250,300,400,500,700,1000]:
    # amplitude from W3, prediction W4
    amp=ex['W3']/Bnu(bands['W3'][0],Td)
    predW4=amp*Bnu(bands['W4'][0],Td)
    chi2=((ex['W3']-amp*Bnu(bands['W3'][0],Td))/ef['W3'])**2+((ex['W4']-predW4)/ef['W4'])**2
    print('Td %5d K  pred excess W4 %.4f mJy  obs %.4f mJy  chi2 %.2f'%(Td,predW4*1000,ex['W4']*1000,chi2))
# least squares for Td, amplitude over W3,W4
def resid(p):
    Td,amp=p
    return np.array([(ex['W3']-amp*Bnu(bands['W3'][0],Td))/ef['W3'], (ex['W4']-amp*Bnu(bands['W4'][0],Td))/ef['W4']])
from scipy.optimize import least_squares
out=least_squares(resid,[200,1e-20],bounds=([30,0],[5000,np.inf]))
print('best', out.x, 'chi2', (out.fun**2).sum())
