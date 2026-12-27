from pathlib import Path
import json, numpy as np
from phoebe_contact_lib import contact_curve
ROOT=Path(__file__).resolve().parent
sun=json.loads((ROOT/'phoebe_sun_calib.json').read_text())
# Solar Gaia G absolute magnitude adopted as 4.67 (standard solar value).
F_sun_G=sun['Gaia:G']; M_G_sun=4.67
Q=.84; I=72.0; FILL=.05; T1=4500.0; T2=4600.0; P=0.25804628
out=[]
for M in [1.0,1.4,1.8,2.2,2.6]:
    flux,meta=contact_curve(period=P,q=Q,incl=I,fillout=FILL,teff1=T1,teff2=T2,mtotal=M,nphase=64,ntriangles=3000,passband='Gaia:G',distance_pc=10.0)
    mean=float(np.mean(flux))
    MG=float(M_G_sun - 2.5*np.log10(mean/F_sun_G))
    # pair fraction needed to equal the target's total absolute G magnitude 2.8769
    beta_needed=float(10**(-0.4*(MG-2.8769)))
    rec=dict(mtotal=M,M_G_pair=MG,beta_G_needed=beta_needed,mean_flux=mean,min=float(flux.min()),max=float(flux.max()),meta=meta)
    out.append(rec); print('M',M,'M_G_pair',round(MG,3),'beta_G_needed',round(beta_needed,4),'flux',mean,flush=True)
(ROOT/'contact_absolute_test.json').write_text(json.dumps(out,indent=2))
