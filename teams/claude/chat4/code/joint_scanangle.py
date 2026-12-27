from scan_p import *
def jitfit(r_,e):
    g=np.linspace(0,12,1201); S=e[None]**2+g[:,None]**2; return g[np.argmin((np.log(S)+r_**2/S).sum(1))]
ok=~np.isnan(cs); cs0=np.where(ok,cs,0); sn=np.where(ok,np.sin(np.radians(th-PA)),0)
def rvfit(mv,H,extra,scale,jv0=4.):
    jv=jv0
    for _ in range(6):
        o=refine('both',at,mv,[583.,.5,-.1]+([1.] if scale else []),H=H,extra=extra,scale=1 if scale else None,jit=(JP,JS,jv)); r=o['r'][at.sum():]*np.sqrt(ev[mv]**2+jv**2); jv=max(jitfit(r,ev[mv]),.05)
    return o,jv,r
print('phase of periastron start values from scan'); b=modes('both',at,av,n=1)[0]; print({k:(round(float(b[k]),3)) for k in('P','e','Tp','w','A','chi2')}); ph0=(b['Tp']-TM)/b['P']
def rv2(mv,H,extra,scale):
    jv=4.
    for _ in range(8):
        o=refine('both',at,mv,[b['P'],b['e'],ph0]+([1.] if scale else []),H=H,extra=extra,scale=1 if scale else None,jit=(JP,JS,jv)); r=o['r'][at.sum():]*np.sqrt(ev[mv]**2+jv**2); jv=max(jitfit(r,ev[mv]),.05)
    L=(np.log(ev[mv]**2+jv**2)+r**2/(ev[mv]**2+jv**2)).sum()+(o['r'][:at.sum()]**2).sum(); return o,jv,r,L
for name,mv in (('29 velocities with a known scan angle',ok),):
    for H in (1,2):
        for en,ex in (('none',None),('cos(scan-PA)',cs0[:,None]),('cos, cos*|cos|',np.c_[cs0,cs0*np.abs(cs0)]),('sin control',sn[:,None]),('cos(2x) control',np.where(ok,np.cos(2*np.radians(th-PA)),0)[:,None])):
            for sc in (False,True):
                o,jv,r,L=rv2(mv,H,ex,sc); c=o['c']; k=3+1+2*H
                print('H=%d extra %-16s scale %s: -2lnL %.1f  scatter %.2f km/s  P %.1f e %.3f A %.0f K1 %.1f'%(H,en,'%.2f'%o['scale'] if sc else 'fixed 1',L,jv,o['P'],o['e'],o['A'],o['K1']),'' if ex is None else 'term %s km/s'%np.round(c[k:-2],2))
