from d3_fit import *
from scipy.optimize import minimize_scalar
# Mamajek dwarf sequence, selected MS mass and absolute G, in report.
ms=[.57,.70,.73,.78,.82,.86,.88,.94,.98,1.06,1.13,1.18,1.21,1.25,1.33,1.38]
mg=[8.16,6.83,6.53,6.20,5.83,5.65,5.553,5.098,4.801,4.325,4.105,3.90,3.66,3.56,3.26,3.10]
for t,K,ratio in zip(sid,[35.4,46.45,63.08],[.975,1.04,1.03]):
    o=orbit(t)
    h=next(v for v in d.read(R/'gaia_source.csv') if v['source_id']==sid[t])
    Mag=float(h['phot_g_mean_mag'])+5*np.log10(float(nss[t]['parallax']))-10-max(0,float(h['ag']))
    fn=1.03615e-7*init(t)[0]*K**3
    print(t,'MG',round(Mag,3),'a',round(o[-1],4),'f_app',round(o[-1]**3/(o[0]/365.25)**2,4))
    for primary in ([1.1,1.3,1.5] if t=='265613590' else [1.2,1.4,1.6] if t=='55253556' else [1.3,1.5,1.7]):
        companion=brentq(lambda m:m**3/(primary+m)**2-fn,.01,2)
        pair=primary+companion
        def fracg(m):return 10**(.4*(Mag-np.interp(m,ms,mg)))
        def semi(m,factor):return (m/(m+pair)-factor*fracg(m))*((m+pair)*(o[0]/365.25)**2)**(1/3)
        mass3=mass(o,pair,ratio)
        g=np.linspace(.57,1.38,8101)
        proj=semi(g,1)
        # 0.75 mag fainter than dwarf sequence as stress
        alt=semi(g,10**(-.3))
        print('M1 M2 M3 fdwarf | maximum predicted photocentre / observed | half-light',np.round([primary,companion,mass3,fracg(mass3) if mass3<=1.38 else np.nan,proj.max()/o[-1],alt.max()/o[-1]],4))
