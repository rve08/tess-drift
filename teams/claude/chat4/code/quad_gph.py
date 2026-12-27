# Which of the two resolved stars eclipses? Gaia measured each star separately at every visit.
import csv,numpy as np
from astropy.time import Time
def g(id):
    R=[r for r in csv.DictReader(open(f'gp_{id}.csv'))]; o={}
    for b in 'g','bp','rp':
        a=np.array([[float(r[f'{b}_obs_time']),float(r[f'{b}_flux']),float(r[f'{b}_flux_error'])] for r in R if r[f'{b}_flux'] not in('','NaN','null') and r[f'{b}_obs_time'] not in('','NaN','null')]); o[b]=(Time(a[:,0]+2455197.5,format='jd',scale='tcb').tdb.jd-2457000,a[:,1]/np.median(a[:,1]),a[:,2]/np.median(a[:,1])) if len(a) else None
    return o
if __name__=='__main__':
    P1,T1=np.load('p1_350622185.npy'); P2,T2=np.load('p2_350622185.npy')
    for n,i in (('A (G 9.27)','4765834696783378816'),('B (G 10.13)','4765834701078450688')):
        o=g(i); t,f,e=o['g']; h1=((2*(t-T1)/P1+.5)%1-.5)*P1/2*24; h2=((t-T2)/P2+.5)%1-.5; h2*=P2*24; print(n,len(t),'visits, scatter %.4f'%(1.48*np.median(np.abs(f-1))))
        for q in np.argsort(np.abs(h1)): 
            if abs(h1[q])<2.4: print('   %.1f h from an eclipse of pair 1: G %.4f'%(h1[q],f[q]))
        print('   away from pair 1: min %.4f 5%% %.4f'%(f[np.abs(h1)>2.6].min(),np.quantile(f[np.abs(h1)>2.6],.05)))
        for q in np.argsort(np.abs(h2))[:6]: print('   %.2f h from an eclipse of pair 2: G %.4f +- %.4f (pair 1 %.1f h)'%(h2[q],f[q],e[q],h1[q]))
    
