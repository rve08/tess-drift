import pandas as pd, numpy as np
d=pd.read_csv('teams/deepseek2/cache/kill_two_tippers/tess_sector_fits.csv'); d['tic']=d.tic.astype(str)
def wlin(x,y,e):
    x=np.asarray(x,float); y=np.asarray(y,float); e=np.asarray(e,float); W=1/e**2
    S=W.sum(); Sx=(W*x).sum(); Sy=(W*y).sum(); Sxx=(W*x*x).sum(); Sxy=(W*x*y).sum(); det=S*Sxx-Sx*Sx
    a=(Sxx*Sy-Sx*Sxy)/det; b=(S*Sxy-Sx*Sy)/det
    ea=np.sqrt(Sxx/det); eb=np.sqrt(S/det)
    return a,b,ea,eb
print("=== 453 TESS-SPOC PDCSAP only")
x=d[(d.tic=='453535118')&(d.prov=='TESS-SPOC')&(d.kind=='PDCSAP_FLUX')].sort_values('sector')
Tp=x.T_p.to_numpy(); e=x.e_T_p.to_numpy(); N=np.round((Tp-Tp[0])/3.47619).astype(int); print('N',N)
a,b,ea,eb=wlin(N,Tp,e); print('T0 %.6f+-%.6f P %.8f+-%.8f'%(a,ea,b,eb)); print('OC min', np.round((Tp-(a+b*N))*1440,2))
for other in [('QLP','SAP_FLUX'),('QLP','KSPSAP_FLUX'),('QLP','DET_FLUX'),('TESS-SPOC','SAP_FLUX'),('TGLC','cal_aper_flux')]:
    y=d[(d.tic=='453535118')&(d.prov==other[0])&(d.kind==other[1])].sort_values('sector')
    No=np.round((y.T_p.to_numpy()-a)/b).astype(int); pred=a+b*No
    print('  %-9s %-12s:'%other, ' '.join('S%d: OC %+6.2f min (N=%d, e %.2f)'%(s,(tp-pr)*1440,n,ee*1440) for s,tp,pr,n,ee in zip(y.sector,y.T_p,pred,No,y.e_T_p)))
print("=== 349 TESS QLP SAP primary, drop S7")
x=d[(d.tic=='349202681')&(d.prov=='QLP')&(d.kind=='SAP_FLUX')].sort_values('sector')
Tp=x.T_p.to_numpy(); e=x.e_T_p.to_numpy(); N=np.round((Tp-Tp[0])/9.0408).astype(int); print('N',N)
for idx,name in [(np.arange(4),'all4'),(np.arange(1,4),'S34-88')]:
    a,b,ea,eb=wlin(N[idx],Tp[idx],e[idx]); print(name,'T0 %.6f+-%.6f P %.8f+-%.8f'%(a,ea,b,eb),'OC min all:',np.round((Tp-(a+b*N))*1440,2))
# quadratic fit excluding S7 impossible with 3 pts exactly; report slopes between sectors
for i in range(3):
    print(' P S%d->S%d = %.8f'%(x.sector.iloc[i],x.sector.iloc[i+1],(Tp[i+1]-Tp[i])/(N[i+1]-N[i])))
x2=d[(d.tic=='349202681')&(d.prov=='TGLC')&(d.kind=='cal_psf_flux')]; print('TGLC S7 Tp',x2[['sector','T_p','e_T_p']].to_dict('records'))
