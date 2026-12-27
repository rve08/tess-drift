from k280_tests import *
ep=1801.417993133578
def phase(t,q=q0,m=m):
    sh,sol=m.compute(q)
    a=sol[0][0]
    c=m.T.b@((m.T.y-a*sh[0])/m.T.s)
    delay=c[0]+c[2]*(t-2700)/1000+a*geo(t,q)[0]
    return ((t-ep-delay/D)/pin+.5)%1-.5
if __name__=='__main__':
    sh,sol=m.compute(q0)
    a,r=sol[2]
    p=phase(m.A.t)
    r=r*m.A.s
    for i,t in enumerate(m.A.t):
        if abs(p[i])<.045:
            rr=min(read('EPOCH_PHOTOMETRY'),key=lambda row:abs(float(row['g_obs_time'] or -10000)-1802.5-t))
            print(round(t,2),round(p[i],5),*[rr[k] for k in ['g_mag','bp_mag','rp_mag']],round(r[i],3),round(a*sh[2][i],3))
    print('phot')
    for row in read('EPOCH_PHOTOMETRY'):
        if row['g_obs_time']:
            t=bt(float(row['g_obs_time']))
            if abs(phase(t))<.045 or float(row['g_mag'] or 0)>11.25:print(round(t,3),round(phase(t),4),*[row[k] for k in ['g_mag','bp_mag','rp_mag']])
