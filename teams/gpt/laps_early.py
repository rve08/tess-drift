from laps_num import *
def phot(tic):
    q=read(root/(tic+'.csv'))
    a=np.array([[float(r[k] or np.nan) for k in ['g_obs_time','g_mag','bp_mag','rp_mag','g_flux_over_error']] for r in q])
    t,g,b,r,s=a.T
    t=Time(t+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    return t,g-np.nanmedian(g),b-np.nanmedian(b),r-np.nanmedian(r),s
if __name__=='__main__':
    for tic in ids:
        t,g,b,r,s=phot(tic)
        print(tic,len(t))
        phases=[]
        for pair in 'AB':
            a=get(tic,pair)
            p=a.period+a.coef[-1]/D
            phases.append(((t-a.t.mean()-a.coef[0]/D)/p+.2)%1-.2)
        for i in np.argsort(t):
            if (g[i]>.014 or (b[i]>.012 and r[i]>.012)):
                print(np.round([t[i],g[i],b[i],r[i],s[i],phases[0][i],phases[1][i]],4))
