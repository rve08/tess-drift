import sys,csv;sys.path.insert(0,'/home/claude/rv/et');from k280 import *
from ecl import load as lcload
Pin=2.173344936809444;T0=1792.732946
m=M(T,S,jt=20.,js=.8,jp=.075);x=np.load('k280_x.npy');c,x=go(m,x,'linear',P0=3800,n=200);np.save('k280_x.npy',x);r=m.parts(x);print('chi2',round(c,1),[(round(float((a**2).sum()),1),len(a)) for a in r[:3]],{k:round(float(v),3) for k,v in m.derived(x).items()})
# eclipse clock at any date from the shared orbit: zero, rate and wave from the TESS times
def clock(t,x,qt):
    P,e,tp,w,O=x;a,b,_,_=geom(t,P,e,tp);return (qt[2]*(t-2500)/1000+np.cos(w+np.pi)*a*qt[3]+np.sin(w+np.pi)*b*qt[3])/86400
def phase(t,x=x,qt=r[3]): return ((t-clock(t,x,qt)-qt[0]/86400-T0)/Pin+.5)%1-.5   # 0 = main eclipse
# eclipse shape from TESS, folded with the same clock
B=[];
for s,t,y,ex,n in lcload(T):
    if 'QLP' in n: continue
    ph=phase(t);k=(abs(ph)>.05)&(abs(abs(ph)-.5)>.05)
    for d in np.unique(np.floor(t*2)):
        j=np.floor(t*2)==d
        if (j&k).sum()>20: B.append(np.c_[ph[j],y[j]/np.median(y[j&k])])
B=np.concatenate(B);g=np.linspace(-.5,.5,501);gm=(g[1:]+g[:-1])/2;pr=np.array([np.median(B[(B[:,0]>=a)&(B[:,0]<b),1]) for a,b in zip(g[:-1],g[1:])]);np.savez('k280_prof.npz',g=gm,p=pr)
i=pr.argmin();print('TESS: main eclipse depth %.4f at phase %.3f, width (phase where > 0.4%%) %.3f; second %.4f at %.3f'%(1-pr[abs(gm)<.05].min(),gm[i],(pr[abs(gm)<.08]<.996).sum()*.002,1-pr[abs(abs(gm)-.5)<.05].min(),gm[abs(abs(gm)-.5)<.05][pr[abs(abs(gm)-.5)<.05].argmin()]))
def gphot(sid):
    R=[]
    for q in csv.DictReader(open(f'astro/{sid}_EPOCH_PHOTOMETRY.csv')):
        try:R.append((float(q['g_obs_time'])-1802.5,float(q['g_flux']),float(q['g_flux_error'])))
        except ValueError: pass
    return np.array(sorted(R)).T
if __name__=='__main__':
  for lab,sid in(('target',S),('14.4 mag neighbour','542118610418686208')):
    t,f,e=gphot(sid);ph=phase(t);mod=1-np.interp(ph,gm,pr,period=1);o=mod<.001;f=f/np.median(f[o]);sd=1.48*np.median(abs(f[o]-1));print('\n',lab,'visits',len(t),'scatter outside eclipse %.4f'%sd)
    for i in np.where(mod>.004)[0]: print('   BTJD %.3f phase %.4f TESS depth there %.4f  Gaia %.4f'%(t[i],ph[i],mod[i],1-f[i]))
    k=abs(f-1)<.2;a=(mod[k]*(1-f[k])).sum()/(mod[k]**2).sum();print('   dip = %.2f +- %.2f x the TESS dip'%(a,sd/np.sqrt((mod[k]**2).sum())))
    # any phase: does the best scale sit at zero shift?
    if lab=='target':
        sh=np.arange(-.5,.5,.005);A=[]
        for q in sh: md=1-np.interp((phase(t)-q+.5)%1-.5,gm,pr,period=1);A.append(((1-f[k])*md[k]).sum()/np.sqrt((md[k]**2).sum())/sd)
        A=np.array(A);print('   significance by phase shift: best %.1f sigma at shift %.3f; at 0: %.1f; next best away from 0: %.1f'%(A.max(),sh[A.argmax()],A[abs(sh).argmin()],A[abs(sh)>.05].max()))
