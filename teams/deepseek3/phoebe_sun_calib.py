from pathlib import Path
import json, numpy as np
import phoebe_env, phoebe
from astropy import units as u
ROOT=Path(__file__).resolve().parent
b=phoebe.default_star()
b['teff@starA@star@component'].set_value(5772.0)
b['requiv@starA@star@component'].set_value(1.0)
b['distance@system'].set_value(10.0, unit=u.pc)
out={}
for pb in ['Gaia:G','TESS:T','ZTF:g','ZTF:r']:
    ds='obs_'+pb.replace(':','_')
    b.add_dataset('lc', times=[0.0], passband=pb, dataset=ds)
    b.set_value('pblum_mode', value='absolute', dataset=ds)
    model_label='m_'+ds
    b.run_compute(model=model_label, irrad_method='none')
    flux=np.asarray(b.get_value('fluxes',dataset=ds,model=model_label),float)
    q=b.get_quantity('fluxes',dataset=ds,model=model_label)
    print(pb, flux, q)
    out[pb]=float(flux[0])
# also check from Stefan-Boltzmann: L=3.828e26 W, d=10pc=3.0856775814913673e17 m
print('L/(4pi d2) W/m2',3.828e26/(4*np.pi*(10*3.0856775814913673e16)**2))
(ROOT/'phoebe_sun_calib.json').write_text(json.dumps(out,indent=2))
