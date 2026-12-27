from laps_early import *
from laps_joint import *
from collections import Counter
import csv
def dataaudit():
    counts=Counter()
    fail=[]
    for mode in ('main','alt','wide'):
        for r in read('laps_'+mode+'.csv'):
            if r['status']!='ok':
                counts[(r['tic'],r['kind'],r['sector'],mode,r['status'])]+=1
    for (tic,k,s,mode,reason),count in sorted(counts.items()):
        fail.append(dict(tic=tic,type=k,sector=s,stage='quad_laps '+mode,reason=f'{count} local eclipse windows excluded ({reason}). See laps_{mode}.csv.'))
    save('laps_failed.csv',fail)
    rows=[]
    for tic in ids:
        for j in 'AB':
            a=get(tic,j)
            print(tic,j,'residual span',np.ptp(a.res),'median uncertainty',np.median(a.e),'p/s counts',(a.s==0).sum(),(a.s==1).sum())
            for s in np.unique(a.sector):
                for v in [0,1]:
                    mask=(a.s==v)&(a.sector==s)
                    if mask.any():
                        w=a.e[mask]**-2
                        rows.append(dict(tic=tic,pair=j,sector=int(s),kind='ps'[v],n=mask.sum(),btjd=np.average(a.t[mask],weights=w),resid_s=np.average(a.res[mask],weights=w),formal_s=1/np.sqrt(w.sum())))
    save('laps_sector.csv',rows)
def check():
    a=integrate([100,5,.02,.1,1.57,0,350,.2,0,.4,1.57,4,0],500,96)
    print('isolated inner period error s',np.max(abs((a[2:,0]-a[:-2,0]-5)*D)))
    for r in read('laps_converged.csv'):
        nodes=float(r['node'])
        J=Joint(ids[2],0,nodes,nodes,steps=108)
        x=extract(r)
        for k,u in enumerate(J.us):
            z=J.separate(x,k)
            dt=u.pred(z,k,108)
            arr=u.pred(z,k,108,True)
            T=arr[:,0]+arr[:,1]/D
            X=np.c_[np.ones(len(T)),np.arange(len(T))%2,np.arange(len(T))//2]
            grav=arr[:,0]*D
            grav-=X@np.linalg.lstsq(X,grav,rcond=None)[0]
            print('459',nodes,k,'chi',np.sum((dt/u.a.e)**2),'LTT peak-peak',np.ptp(arr[:,1]),'dynamical peak-peak',np.ptp(grav))
    for r in read('laps_tilt.csv'):
        flip=int(r['flip'])
        if (r['pair']=='A')!= (flip==0):continue
        u=Triple(get(ids[1],r['pair']))
        x=extract(r)
        z=integrate(u.config(x,flip),500,104)
        t=z[:,0]+z[:,1]/D
        print('tilt',r['pair'],'step',np.max(abs(u.pred(x,flip,52)-u.pred(x,flip,104))))
        for time in (1667.1893,1840.2988):
            i=np.argmin(abs(t-time))
            print(time,i,t[i],time-t[i])
    u=Triple(get(ids[0],'B'))
    for z in [min(read('laps_explore.csv'),key=lambda r:float(r['score'])),min((r for r in read('laps_big.csv') if float(r['eout'])==.51854),key=lambda r:float(r['chi']))]:
        x=extract(z);f=int(z['flip'])
        for step in (96,192):
            c,b=u.fit(x,f,(0,1),step,20)
            print('B',step,c,np.round(u.pred(b,f,step)))
    for tic in ids:
        print('half/double',tic)
        for pair in 'AB':
            a=get(tic,pair)
            for k in (0,1):
                d=[r for r in read('laps_main.csv') if r['tic']==tic and r['status']=='ok' and r['pair']==pair and r['kind']=='ps'[k]]
                print(pair,'ps'[k],[(len(v),np.round(np.median(v),5)) if len(v) else '-' for v in [[float(r['depth']) for r in d if int(r['cycle'])%2==i] for i in [0,1]]])
if __name__=='__main__':dataaudit();check()
