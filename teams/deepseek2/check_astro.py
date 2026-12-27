import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import epoch_astrometry as ea
V,w0=ea.load()
Pn=420.7989607671729; en=0.15349181084416819; tpn=62.932911192718166-1802.5
for label,(P,e,tp) in [('NSS',(Pn,en,tpn)),('NSS tp+P/2',(Pn,en,tpn+Pn/2)),('refined',(420.542187,0.154249071,-2363.01311))]:
    q,r,chi2,X,w,sig=ea.linear_solution(V,P,e,tp,poly=1)
    a,inc,om,O=ea.ti_to_elements(*q[-4:])
    print(label,'chi2 %.1f rms %.4f a %.3f i %.2f om %.2f O %.2f plx %.3f pm %.3f %.3f'%(chi2,r.std(),a,inc,om,O,q[2],q[3],q[4]))
    print('  first residuals',np.round(r[:8],3))
