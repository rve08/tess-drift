from pathlib import Path
import json, numpy as np
from phoebe_contact_lib import detached_curve
ROOT=Path(__file__).resolve().parent
F_sun_G=json.loads((ROOT/'phoebe_sun_calib.json').read_text())['Gaia:G']; M_G_sun=4.67; M_G_total=2.8769
P=0.25804628
cases=[('M1.4_T4500',1.4,4500,4500),('M1.8_T4500',1.8,4500,4500),('M1.8_T5200',1.8,5200,5200),('M1.8_T5350',1.8,5350,5350),('M4.4_T4500',4.4,4500,4500)]
out=[]
for name,M,T1,T2 in cases:
    flux,meta=detached_curve(period=P,q=.84,incl=76,fill1=.985,fill2=.985,teff1=T1,teff2=T2,mtotal=M,nphase=64,ntriangles=1500,passband='Gaia:G',distance_pc=10.0)
    mean=float(np.mean(flux)); MG=float(M_G_sun-2.5*np.log10(mean/F_sun_G)); beta=float(10**(-0.4*(MG-M_G_total)))
    rec=dict(name=name,M=M,T1=T1,T2=T2,MG_pair=MG,beta_G_needed=beta,mean_flux=mean); out.append(rec); print(rec,flush=True)
(ROOT/'mass_loss_check.json').write_text(json.dumps(out,indent=2))
