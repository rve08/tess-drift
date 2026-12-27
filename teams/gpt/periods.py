"""Period diagnostic for systems without a reliable eclipse at the pilot epoch."""
import numpy as np
from astropy.timeseries import BoxLeastSquares
from inventory import stars
from measure import data
def peaks(star):
    t,y,e=np.hstack(list(data(star['tic']).values()))
    p=float(star['period_d'])
    epoch=float(star['t0_btjd'])
    n=len(t)//12*12
    t,y=[np.median(a[:n].reshape(-1,12),axis=1) for a in [t,y]]
    bls=BoxLeastSquares(t,y)
    for low,high in [(.96,1.04),(1.8,2.1)]:
        periods=1/np.arange(1/(high*p),1/(low*p),.0015/np.ptp(t))
        r=bls.power(periods,[.012*p,.027*p,.055*p],oversample=5)
        i=r.power.argmax()
        print(star['tic'], 'period',r.period[i],'phase',((r.transit_time[i]-epoch)/r.period[i]+.5)%1-.5,
              'depth',r.depth[i],'duration',r.duration[i],'power',r.power[i],flush=True)

if __name__=='__main__':
    for s in stars:
        if s['tic'] in ['305466425','319558164','280095254','179440289','300932479']:
            peaks(s)
