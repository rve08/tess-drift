from pathlib import Path
import time
import numpy as np
import phoebe_env
import phoebe

P = 0.25804628
b = phoebe.default_binary(contact_binary=True)
b['period@binary@orbit@component'].set_value(P)
b['q@binary@orbit@component'].set_value(0.84)
b['incl@binary@orbit@component'].set_value(65.0)
b['teff@primary@star@component'].set_value(4500.0)
b['teff@secondary@star@component'].set_value(4300.0)
from phoebe.constraints.builtin import requiv_contact_L1
sma = b.get_value('sma@binary@component')
rL1 = requiv_contact_L1(0.84, sma, 1)
print('sma', sma, 'rL1', rL1)
b['requiv@primary@star@component'].set_value(rL1*1.01)
b['ntriangles@contact_envelope@phoebe01@phoebe@compute'].set_value(2000)
times = np.linspace(0, P, 201)
b.add_dataset('lc', times=times, passband='TESS:T', dataset='smoke')
t0=time.time()
b.run_compute(model='m1', irrad_method='none')
print('compute seconds', time.time()-t0)
flux = b.get_value('fluxes', dataset='smoke', model='m1')
print('flux shape', np.shape(flux), 'min/max', np.nanmin(flux), np.nanmax(flux))
print('fillout', b.get_value('fillout_factor@contact_envelope@envelope@component'), 'pot', b.get_value('pot@contact_envelope@envelope@component'))
print('sma', b.get_value('sma@binary@component'), 'mass1', b.get_value('mass@primary@star@component'))
