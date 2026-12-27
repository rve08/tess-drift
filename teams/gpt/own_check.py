from own_run import *
from collections import Counter
def read(name):
    with open(name) as f:return list(csv.DictReader(f))
cov=table('own_coverage.csv')
eligible=[tic for tic in pilot if cov[tic]['eligible']=='1']
assert len(eligible)+len(read('own_failed.csv'))==len(pilot)==100
assert len(read('own_plants.csv'))==6*len(eligible)
print('periods',np.percentile([params(t)[1] for t in eligible],[0,50,100]))
print('coverage all, used, eligible',sum(int(r['input_sectors']) for r in cov.values()),sum(int(r['valid_sectors']) for r in cov.values()),sum(int(cov[t]['valid_sectors']) for t in eligible))
print('missing references',[(t,cov[t]['eligible']) for t in pilot if not diag[t]['period']])
rows=read('own_results.csv')
print('null >= observed',sum(float(r['max_score'])>=float(rows[0]['score']) for r in read('own_sign.csv')))
rng=np.random.default_rng(382026)
rng.uniform(-np.pi,np.pi,(len(pilot),len(trials)))
for tic in eligible:rng.choice([-1,1],(5000,int(cov[tic]['valid_sectors'])))
sectors=read('own_sector.csv')
near=[]
for tic in eligible:
    d=[r for r in sectors if r['tic']==tic]
    t=np.array([float(r['btjd']) for r in d[::len(H)]])
    z=np.array([complex(float(r['cos_ppm']),float(r['sin_ppm'])) for r in d]).reshape(-1,len(H))
    assert np.allclose(assess(z)[1],[float(r['score']) for r in sorted([a for a in rows if a['tic']==tic],key=lambda r:float(r['harmonic']))])
    offset=rng.choice([-1,1],(100,1))*rng.uniform(3,30,(100,1))
    u=np.exp(2j*np.pi*(t-t.mean())/np.ptp(t)*offset)
    passed,score,amp,*_=assess(z*u[:,:,None])
    for j,h in zip(*np.where(passed)):
        print('near',tic,j,H[h],round(offset[j,0],4),round(score[j,h],2),round(amp[j,h]),'f',H[h]/params(tic)[1]+offset[j,0]/np.ptp(t))
        near.append((tic,H[h]))
assert len(set(near))>0
def check(tic,h):
    with np.load('cache/clean/'+tic+'.npz') as raw:
        data=sorted((raw[a] for a in raw.files),key=lambda a:a[0,0])
    t0,P,sec,w1,w2=params(tic)
    print(tic,h,'period',P,'depths',diag[tic]['p_depth'],diag[tic]['s_depth'])
    for mask,grid in [(1,128),(1.2,128),(.85,128),(1,256)]:
        trip=[(ar,measure(tic,ar,mask=mask,grid=grid,ret=True)) for ar in data]
        trip=[(a,b) for a,b in trip if b is not None]
        times=np.array([(a[0,0]+a[0,-1])/2 for a,_ in trip])
        if len(times)<2:continue
        offsets=np.arange(-30,30.01,.05) if mask==1 and grid==128 else np.array([0.])
        offsets[np.abs(offsets)<1e-8]=0
        out=[]
        for ar,(x,v,n) in trip:
            # At offset f, use the actual sample phase. The (-1)^n demodulation stays in place.
            vv=[]
            for j in range(0,len(offsets),100):
                f=h+offsets[j:j+100,None]*P/np.ptp(times)
                c=2*np.pi*(f*x-.5*n)
                X=np.stack([np.cos(c),np.sin(c)],axis=1)
                a=np.linalg.solve(X@X.transpose(0,2,1),(X@v)[:,:,None])[:,:,0]
                vv.extend(a[:,0]+1j*a[:,1])
            out.append(vv)
        z=np.array(out)
        hit,score,A,ph,e,l,d,dr=assess(z)
        idx=np.argmin(abs(offsets));best=score.argmax()
        print('mask/grid',mask,grid,'n',len(times),'exact score amp delta',np.round([score[idx],A[idx],d[idx]],3),'best shift, f, score, amp, delta',np.round([offsets[best],h/P+offsets[best]/np.ptp(times),score[best],A[best],d[best]],6))
        if grid==128 and mask==1:
            target=next(a for a in rows if a['tic']==tic and float(a['harmonic'])==h)
            assert np.isclose(score[idx],float(target['score']))
            # Catalogue mismatch produces a drift of this many oscillation cycles.
            print('catalogue phase drift',h*(1/float(pilot[tic]['period_d'])-1/P)*np.ptp(times))
            save(f'own_scan_{tic}_{h}.csv','offset_cycles freq_per_d score amp_ppm delta_deg',zip(offsets,h/P+offsets/np.ptp(times),score,A,d))
for tic,h in dict.fromkeys([(r['tic'],float(r['harmonic'])) for r in rows[:3]]+near):check(tic,h)
