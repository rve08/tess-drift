from v548_modes import *
from itertools import product
seasons=np.repeat(np.arange(4),[2,3,3,3])
def slope(a,i=0,key='p',sec=False):
    f=F[i]
    p=a[key+str(i)] if key!='plantphase' else a[key]
    p=np.hstack([np.unwrap(p[seasons==j]*2*np.pi)/(2*np.pi) for j in range(4)])
    t=a['t']-2700
    e=a['ecl']
    ee=a['ee']
    if sec:
        r=[r for r in csv.DictReader(open('times_extended.csv')) if r['tic']=='165310952' and r['type']=='s']
        e,ee=np.array([[float(z[k]) for k in ['oc_seconds','err_seconds']] for z in r]).T
    # Fixed conservative error scale for comparing all wraps, including eclipse floors
    sig=np.sqrt(a['err'+str(min(i,3))]**2+4*(ee**2+25)+20**2)
    if i==15:sig[:]=45
    X=np.column_stack([np.ones(len(t)),t,e])
    wraps=np.array([(0,*q) for q in product(range(-7,8),repeat=3)])
    Y=(p+wraps[:,seasons])*D/f
    def regress(ok,cols=3,ys=Y):
        x=X[ok,:cols]/sig[ok,None]
        y=ys[:,ok]/sig[ok]
        beta=y@np.linalg.pinv(x).T
        chi=np.sum((y-beta@x.T)**2,axis=1)
        return beta,chi,np.linalg.inv(x.T@x)
    ok=t==t
    b,c,V=regress(ok)
    ix=c.argsort()
    j=ix[0]
    freq=f*(1-b[j,1]/D)
    k=b[j,2]
    err=np.sqrt(V[2,2]*max(1,c[j]/8))
    omit=[regress(seasons!=l)[0][j,2] for l in range(4)]
    print(i,key,sec,'freq %.8f k %.4f +- %.4f chi %.1f'%(freq,k,err,c[j]),'wrap',wraps[j],'next',np.round([c[ix[1]],b[ix[1],2]],2),'null,+1',*[round(regress(ok,2,Y-m*e)[1].min(),1) for m in (0,1)],'drop',np.round(omit,3))
    if i==0 and key=='p' and not sec:
        print('raw delay, residual, adopted error',np.round(np.array([Y[j]-X[:,:2]@b[j,:2],Y[j]-X@b[j],sig]).T,1))
        print('positive alternative',c[b[:,2]>0].min())
        np.savetxt('v548_clock_'+tag+'.csv',np.column_stack([a['sector'],a['t'],e,ee,p,wraps[j,seasons],Y[j]-X[:,:2]@b[j,:2],sig,Y[j]-X@b[j]]),fmt='%.7f',delimiter=',',header='sector,btjd,primary_s,primary_err_s,phase_cycles,add_cycles,pulse_s,combined_sigma_s,residual_s',comments='')
for tag in ['sap','pdc']:
    print(tag)
    a=np.genfromtxt('v548_'+tag+'.csv',delimiter=',',names=True)
    for i in range(4): slope(a,i)
    slope(a,0,'outside')
    slope(a,0,sec=True)
    slope(a,15,'plantphase')
    for key in ['a0','re0','im0','re1','re2','re3','light','recover1','recover2','rawratio','rawdim','plantamp','harmonic']:
        v=a[key]
        print(key,'%.6g %.4g'%(v.mean(),v.std(ddof=1)/np.sqrt(len(v))))
