"""LP 107-25, projected overlap of the outer orbit with the moving inner pair."""
from r3_fit import *
from astropy.time import Time
from scipy.optimize import minimize_scalar
tic='427240420'
M1,M2,M3=.430,.1518,.177
R1,R2,R3=.4256,.1836,.21
P=322.70551559417635;e=.27948600545074953
tp=Time(2457936.875-142.81770482876004,format='jd',scale='tcb').tdb.jd-2457000
P=P*(1-1.550519768e-8)
inc=89.17409966;omega=np.deg2rad(194.35709571)
Pin=float(inner[tic]['period']);epoch=float(inner[tic]['p'])
abin=((Pin/365.25)**2*(M1+M2))**(1/3)*215.032
a1,a2=abin*M2/(M1+M2),abin*M1/(M1+M2)
aout=((P/365.25)**2*(M1+M2+M3))**(1/3)*215.032
def xy(t,i=inc):
    E=kepler(TAU*(t-tp)/P,e)
    u=aout*(np.cos(E)-e);v=aout*np.sqrt(1-e*e)*np.sin(E)
    return u*np.cos(omega)-v*np.sin(omega),(u*np.sin(omega)+v*np.cos(omega))*np.cos(np.deg2rad(i))
def impact(t,i=inc):
    return np.hypot(*xy(t,i))
def phase(t):
    return TAU*(t-epoch)/Pin
def inner_sep(t):
    return np.hypot(np.sin(phase(t)),.0202*np.cos(phase(t)))
def windows():
    for nu,side in [(np.pi/2-omega,'C in front'),(1.5*np.pi-omega,'C behind')]:
        E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2))
        t=tp+P*(E-e*np.sin(E))/TAU
        tc=t+minimize_scalar(lambda dt:impact(t+dt),bounds=(-1,1),method='bounded').x
        for n in range(-1,15):
            mid=tc+n*P
            if 1300<mid<4200: yield mid,side
def summary():
    print('a1 a2 aout T0',a1,a2,aout,tp)
    for tc,side in sorted(windows())[:2]:
        print(side,'dmin',impact(tc),'at -/+sigma',impact(tc,inc-.5034),impact(tc,inc+.5034))
        for a,r in [(a1,R1),(a2,R2)]:
            print('i_min',np.rad2deg(np.arccos((a+r+R3)/impact(tc,0))),
                  'aligned max',r+R3+.0202*a,'min dOmega',np.rad2deg(np.arcsin(np.sqrt(max(0,((impact(tc)-r-R3)/a)**2-.0202**2)))) if impact(tc)<a+r+R3 else 'impossible')
    # Instantaneous minimum over all inner node orientations. Not a probability.
    from measure import data
    z=data(tic);res=[]
    for tc,side in sorted(windows()):
        t=np.arange(tc-2,tc+2,1/1440)
        sep=impact(t)
        dt,j=min((min(abs(v[0]-tc)),j) for j,v in z.items())
        all_t=np.concatenate([v[0] for v in z.values()])
        near=all_t[abs(all_t-tc)<2]
        row=dict(mid_btjd=tc,side=side,dmin=impact(tc),nearest_sector=j,nearest_days=dt,good_2d=len(near))
        for name,a,r in [('A',a1,R1),('B',a2,R2)]:
            miss=abs(sep-a*inner_sep(t))
            row['best_'+name]=min(miss)
            row['minutes_'+name]=int(sum(miss<=r+R3))
            row['observed_eligible_'+name]=int(sum(abs(impact(near)-a*inner_sep(near))<=r+R3))
        res.append(row)
        if dt<30:print(row)
    save('r3_lp_conjunctions.csv',res)
if __name__=='__main__':summary()
