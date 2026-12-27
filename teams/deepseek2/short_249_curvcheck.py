import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import short_data as sd, leads_timing as lt
import short_ps as sps
tic='249892331'; P=sps.STARS[tic]; secs=sd.load(tic,'QLP',repair=True); template,shifts=sps.get_template(tic,P,secs)
z=[q for q in secs if q['sector']==18][0]
# replicate fit_window_shift internals and scan
import leads_ps_timing as lpt
# monkey copy from function not return chi2; compute using its inner code? write quick:
g,v=template
center=0.01375; half=0.075; guess=shifts[18]; broad=.02
t,y=z['t'],z['y']; ph=(t/P)%1; u=((ph-center+.5)%1)-.5; m=np.abs(u)<half; uu=u[m]; yy=y[m]
print('nwin',m.sum())
def chi(delta):
 T=np.interp((center+uu-delta)%1,g,v,period=1.0); A=np.c_[np.ones_like(uu),uu,T]; q,*_=np.linalg.lstsq(A,yy,rcond=None); r=yy-A@q; return np.sum(r*r)
d0=guess
for dd in [1e-4,3e-4,1e-3,3e-3,1e-2]:
 c0=chi(d0); cp=chi(d0+dd); cm=chi(d0-dd); curv=(cp+cm-2*c0)/dd**2; print(dd,'chi2',c0,'cp',cp,'cm',cm,'curv',curv,'err',np.sqrt(2/max(curv,1e-30)))
# scan min around
ds=np.linspace(guess-.01,guess+.01,201); cs=[chi(d) for d in ds]; i=np.argmin(cs); print('min',ds[i],cs[i], 'dguess',guess)
