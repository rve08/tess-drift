"""Approximate flux and eclipse budgets. Grid values are hypotheses, never observations."""
from r5_data import *
from scipy.interpolate import interp1d
def mainseq():
    grid=[]
    for line in (root/'dwarf.txt').read_text(encoding='latin1').splitlines():
        try:
            a=line.split()
            mass,radius,g,br,gr,ks=[float(a[j]) for j in (30,6,13,11,12,22)]
            if .18<mass<2.1:grid.append([mass,radius,g,g-gr+br,g-gr,ks])
        except (ValueError,IndexError):continue
    return np.array(sorted(grid))
lib=mainseq()
def seq(m,j):return np.interp(m,lib[:,0],lib[:,j])
def mag(f):return -2.5*np.log10(f)
def flux(g):return 10**(-.4*g)
def model(tic):
    q=read('r5_fits_'+tic+'.csv')[0]
    f=float(q['mass_function_solar']);P=float(q['P_d']);K=float(q['K_s'])
    tag='464205' if tic==ids[0] else '572053'
    a,b=sorted([r for r in read(root/'parents.csv') if r['source_id'].startswith(tag)],key=lambda r:float(r['phot_g_mean_mag']))
    pi=float(a['parallax']);g0,g1=[float(r['phot_g_mean_mag']) for r in (a,b)]
    dm=10-5*np.log10(pi)
    br=float(next(r for r in read(root/'dr4.csv') if r['source_id']==a['parent_source_id'])['bp_rp'])
    tt=json.loads((root/('tic'+tic+'.json')).read_bytes())['data'][0]
    ks=float(tt['Kmag'])
    print(tic,'observed',g0-dm,g1-dm,br,ks-dm,'wide AU',float(b['distance_to_parent_source'])/pi,'photocenter max',K/499*pi)
    for m in [1.,1.5,2.,2.5,3.]:
        m3=brentq(lambda z:z**3/(z+m)**2-f,0,10)
        aout=((m+m3)*(P/365.25)**2)**(1/3)
        print(m,np.round([m3,seq(m3,2),aout,aout*pi,flux(seq(m3,2)-g0+dm)],3))
    # Vary M1,M2 and inclination of outer orbit. Fluxes for a wide, single main-sequence source are estimated separately.
    u,v,s=np.meshgrid(np.arange(.48,1.81,.02),np.arange(.26,1.61,.02),np.arange(.55,1.001,.025),indexing='ij')
    aok=u>=v
    u,v,s=[q[aok] for q in (u,v,s)]
    z=np.ones_like(u)
    for _ in range(35):z=(f*(u+v+z)**2)**(1/3)/s
    ok=(z<lib[-1,0])&(z>=lib[0,0])
    u,v,z,s=[q[ok] for q in (u,v,z,s)]
    res=[]
    for host in ['bright','faint']:
        for ag in [0,.15,.3]:
            target,wide=(g0,g1) if host=='bright' else (g1,g0)
            mw=np.interp(wide-dm-ag,lib[::-1,2],lib[::-1,0])
            total=lambda j:sum(flux(seq(m,j)) for m in (u,v,z))
            g=mag(total(2))+ag
            colour=mag((total(3)+flux(seq(mw,3)))/(total(4)+flux(seq(mw,4))))+.5*ag
            k=mag(total(5)+flux(seq(mw,5)))+.12*ag
            # Maximum uniform-disc eclipses at central crossing. RP is an approximation to TESS.
            rp=total(4)+flux(seq(mw,4))
            d1=flux(seq(u,4))/rp*(seq(v,1)/seq(u,1))**2
            d2=flux(seq(v,4))/rp
            ratio=d2/d1
            r0=float(diag[tic]['s_depth'])/float(diag[tic]['p_depth'])
            cost=((g+dm-target)/.2)**2+((colour-br)/.08)**2+((k+dm-ks)/.22)**2+(np.log(ratio/r0)/.32)**2
            cost+=np.maximum(0,(float(diag[tic]['p_depth'])-d1)/.008)**2+np.maximum(0,(float(diag[tic]['s_depth'])-d2)/.005)**2
            i=np.argmin(cost)
            res.append(dict(tic=tic,host=host,Ag=ag,m1=u[i],m2=v[i],m3=z[i],sin_i=s[i],mwide=mw,G_model=g[i],G_observed=target-dm,BP_RP=colour[i],MK=k[i],maxp=d1[i],maxs=d2[i],ratio=ratio[i],C_RP_frac=flux(seq(z[i],4))/rp[i],score=cost[i]))
    return res
if __name__=='__main__':
    out=[r for tic in ids for r in model(tic)]
    save('r5_colours.csv',out)
    for r in out:print(r['tic'],r['host'],np.round(list(r.values())[2:],3))
