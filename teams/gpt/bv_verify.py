from bv_gravity import *
a=np.loadtxt('bv_profile.txt')
r=a[2]
assert r[1]==6
b=r[6:].copy()
for n in [48,80,100,150]:
    dt=model(b,n=n)-obs['late']
    co=np.polyfit(k/2,dt,1)
    print(n,'linear',co,'RMS',dt.std(),(dt-np.polyval(co,k/2)).std())
    if n==150:
        b[:2]-=co[::-1]
        print('updated',b)
        x=model(b,n=n,all=True)
        for tag in ['raw','main','short','ffi']:
            r=np.genfromtxt('bv_'+tag+'.csv',names=True,delimiter=',')
            assert np.array_equal(r['halfcycle'],obs['halfcycle'])
            z=(x[k,0]-r['btjd'])*D+x[k,1]
            print(tag,'high res rms',z.std(),'median abs',np.median(abs(z)), 'mean by sector',np.round([z[sec==s].mean() for s in np.unique(sec)],2))
        np.savetxt('bv_highres.txt',b)
for j in [0,1,2,3,4]:
    inc,mb,sg,n,chi,rms,*q=a[j]
    q=np.array(q)
    m3=mb*q[5]/(1-q[5]);a2=((mb+m3)*(q[8]/365.25)**2)**(1/3)
    print('M3',round(m3,3),'beta',round(q[5]+.415/(1.58*a2),3),'a12',round(a2*q[5],3),'LTT',round(499*a2*q[5],1))
for ra in [.15,.18,.21,.24]:
    e=.013
    f=15*(1+1.5*e**2+e**4/8)/(1-e**2)**5
    k2=.005
    rate=360*365.25/P*2*k2*ra**5*(f+2/(1-e**2)**2)
    print(ra,rate)
