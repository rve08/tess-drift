"""Independent DR4 epoch checks. No Gaia quantities used to construct the orbit."""
from r5_orbit import *
from r5_extra import sids,ZipFile
from astropy.time import Time
from scipy.stats import spearmanr
from measure import mad
def archive(tic,rv=True,neighbor=False):
    typ='EPOCH_PARAMETERS_RVS_SINGLE' if rv else 'EPOCH_PHOTOMETRY'
    sid=sids[ids.index(tic)*2+int(neighbor)]
    with ZipFile(root/(typ+'.zip')) as z:
        a=list(csv.DictReader(z.read(typ+'_Gaia_DR4_'+sid+'.csv').decode().splitlines()))
    return a
def tdb(t):return Time(np.array(t)+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
def orbit(tic,m=None,d=None):
    if m is None:m=Fit(tic,combined(tic))
    if d is None:d=read('r5_fits_'+tic+'.csv')[0]
    p,e,tp=[float(d[k]) for k in ('P_d','e','Tperi_btjd')]
    args=[m.span/p,e,(m.epoch-tp)/p]
    v,res,K,w,c=m.solve(args,True)
    def model(t):
        E=kepler(TAU*(t-tp)/p,e)
        delay=c[0]+c[1]*(t-m.epoch)/m.span+c[-2]*np.cos(E)+c[-1]*np.sin(E)
        vel=299792.458/86400*TAU/p*(c[-1]*np.cos(E)-c[-2]*np.sin(E))/(1-e*np.cos(E))
        return delay,vel
    return model
def rvdata(tic):
    rows=[r for r in archive(tic) if r['rv_validity_flag']=='true' and r['radial_velocity'] and r['radial_velocity_error']]
    t,y,err=np.array([[float(r[k]) for r in rows] for k in ('obs_time_rv','radial_velocity','radial_velocity_error')])
    return tdb(t),y,err
def line(X,y,err):
    A=X/err[:,None]
    c=np.linalg.lstsq(A,y/err,rcond=None)[0];res=y-X@c
    return c,np.sqrt(np.diag(np.linalg.inv(A.T@A))),sum((res/err)**2),np.std(res)
def rv(tic):
    t,y,err=rvdata(tic)
    model=orbit(tic)
    oc,vel=model(t)
    ph=((t-float(diag[tic]['p'])-oc/86400)/float(diag[tic]['period']))%1
    save('r5_rv_'+tic+'.csv',[dict(t=t0,rv=v,err=u,phase=th,ab=q) for t0,v,u,th,q in zip(t,y,err,ph,vel)])
    print(tic,len(t),len(archive(tic)),np.round(np.percentile(y,[0,10,50,90,100]),2),'r',spearmanr(y,vel))
    one=np.ones_like(t)
    for X in [one[:,None],np.column_stack([one,vel]),np.column_stack([one,vel,np.sin(TAU*ph)]),np.column_stack([one,vel,np.sin(TAU*ph),np.cos(TAU*ph)])]:
        c,se,q,s=line(X,y,err)
        print('fit',np.round(c,3),np.round(se,3),round(q,2),round(s,3))
    print('fixed +-1, constant',np.round([line(one[:,None],y-z*vel,err)[2] for z in [1,-1,0]],2))
def phot(tic,neighbor=False):
    a=archive(tic,False,neighbor);d=diag[tic]
    model=orbit(tic)
    for band in ['g','bp','rp']:
        pairs=[(float(r[band+'_obs_time']),float(r[band+'_flux'])) for r in a if r[band+'_obs_time'] and r[band+'_flux'] and float(r[band+'_flux'])>0]
        if len(pairs)<3:continue
        t,y=np.array(pairs).T;t=tdb(t);oc,vel=model(t)
        phase=lambda ep:((t-float(ep)-oc/86400)/float(d['period'])+.5)%1-.5
        pred=sum(float(d[k+'_depth'])*np.exp(-.693*abs(phase(d[k])/float(d[k+'_hwhm']))**float(d[k+'_exponent'])) for k in 'ps')
        y=1-y/np.median(y[pred<.001])
        print('phot',tic,neighbor,band,len(t),sum(pred>.01),np.round([mad(y),spearmanr(y,pred).statistic,np.median(y[pred>.01]) if sum(pred>.01) else 0],4))
        if band=='g':
            save(f'r5_phot_{tic}_{int(neighbor)}.csv',[dict(t=b,phase=th,loss=dy,approximate=pr) for b,th,dy,pr in zip(t,phase(d['p']),y,pred)])
if __name__=='__main__':
    for tic in ids:rv(tic);phot(tic);phot(tic,True)
