from sp import *
def one(a):
    s,tic,r,dt=a
    b=[[g(x[k]) for k in('obs_time_rv','radial_velocity','radial_velocity_error')] for x in rd(s,KR) if x['rv_validity_flag']=='true'];b=np.array(sorted(x for x in b if np.all(np.isfinite(x)) and x[2]>0)).T
    if b.size==0 or b.shape[1]<14: return None
    q=(r['p'][0]*1000,*r['p'][1:4]);b[1]+=r['K']*shape(b[0]+dt,*q)[2];z=joint(np.zeros(len(LIB)),b,M[s]['P_in'],n=400);return s,tic,q[0],r['K'],z['p'],z['swing'],z['rms'],z['inner']
