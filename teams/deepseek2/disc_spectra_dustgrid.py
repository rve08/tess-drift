import numpy as np
from astropy.constants import h, c, k_B
# B excess flux at W3 = 0.7043 mJy; observed dereddened minus stellar model
ex3=0.0007043
def Bnu(l,T):
    nu=c.value/(l*1e-6)
    return 2*h.value*nu**3/c.value**2/np.expm1(h.value*nu/(k_B.value*T))
print('B dust normalized at W3=0.704 mJy; predictions for other bands (mJy) and W4 chi2')
for T in [120,150,180,200,220,250,280,300,320,350,400,450,500,600]:
    amp=ex3/Bnu(11.5608,T)
    vals={b: amp*Bnu(l,T)*1000 for b,l in [('W1',3.3526),('W2',4.6028),('W4',22.0883)]}
    chi2=((0.8586-vals['W4'])/0.537*0.4*1.1/1.1)**2  # placeholder
    print('%4d K  W1 %.4f W2 %.4f W4 %.4f  (obs excess W1 -0.57 W2 -0.46 W4 +0.86)'%(T,vals['W1'],vals['W2'],vals['W4']))

