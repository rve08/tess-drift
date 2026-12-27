from bv_gravity import *
A=np.loadtxt('bv_fits.txt')
best=A[np.argmin(A[:,3]),5:]
ref=solve(6,1,n=60,seed=best,steps=40)
print('ref',ref.round(5),flush=True)
for mass,inc,fix in [(3.5,75,{}),(4.5,75,{}),(6,75,{}),(8,75,{}),(10,75,{}),(6,70,{}),(6,82,{}),(6,75,{4:.03}),(6,75,{5:.30}),(6,75,{5:.50})]:
    z=solve(mass,1,n=48,seed=ref[5:],fix=fix,inc=inc,steps=30)
    b=z[5:]
    q=b[5]
    m3=mass*q/(1-q)
    aa=((mass+m3)*(b[8]/365.25)**2)**(1/3)
    v=aa*149597870.7*tau/(b[8]*D)*np.sin(np.radians(b[6]))/np.sqrt(1-b[9]**2)
    print('pair inc fix chi RMS tide frac M3 i node Kpair K3',mass,inc,fix,np.round([*z[3:5],b[4],q,m3,*b[6:8],q*v,(1-q)*v],3),flush=True)
    with open('bv_profile.txt','ab') as f:np.savetxt(f,[np.r_[inc,z]])
    if mass==6 and inc==75 and not fix:
        for n in [48,80,100]:
            r=model(b,mass,1,n,True);miss=(r[k,0]-obs['btjd'])*D+r[k,1]
            print(n,'range rms',np.round([miss.min(),miss.max(),miss.std()],2),flush=True)
            print('impact relative',np.round([np.mean(r[k[sec==s],2]) for s in np.unique(sec)],6))
            np.savetxt(f'bv_res{n}.csv',np.c_[sec,k,obs['late'],miss,r[k,1],r[k,2]],delimiter=',',header='sector,index,late,residual,light_delay,impact_AU')
