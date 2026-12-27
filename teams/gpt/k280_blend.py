from k280_spectra import *
rng=np.random.default_rng(413)
u0=-orbit*(1+d['aEB']/d['a3'])
lines=np.array([[np.interp(grid+orbit[i]-np.median(orbit),x,f[i]) for x in ((w[:,None]/centres-1)*299792.458).T] for i in range(len(t))])
def test(lines,ctrl=True):
    # project out nuisance line-strength, wavelength, curvature and continuum changes
    avg=lines.mean(axis=1)
    template=np.nanmedian(avg,axis=0)
    der=np.gradient(gaussian_filter1d(template,.8))
    X=np.column_stack([np.ones(len(grid)),grid,template,der,np.gradient(der)])
    P=np.eye(len(grid))-X@np.linalg.pinv(X)
    b=np.nan_to_num(avg-template)@P
    b-=b.mean(axis=0)
    H=np.array([filt(k)@P for k in K])
    H/=np.sqrt(np.sum(H**2,axis=(1,2)))[:,None,None]
    power=(H.reshape(len(K),-1)@b.ravel())
    j=power.argmax()
    print('K, peak, depth',K[j],power[j],power[j]/np.linalg.norm(filt(K[j])@P))
    if ctrl:
        noise=np.array([b[rng.permutation(len(t))].ravel() for _ in range(2500)])
        trial=noise@H.reshape(len(K),-1).T
        print('permutation max tail',np.mean(trial.max(axis=1)>=power[j]),'local z',power[j]/trial[:,j].std())
        for ks in [-135,-85,85,135]:
            print(ks,'depth, noise',np.sum((filt(ks)@P)*b)/np.linalg.norm(filt(ks)@P)**2,trial[:,K==ks].std()/np.linalg.norm(filt(ks)@P))
        for ks in [-90,90]:
            inj=b+.02*(filt(ks)@P)
            j1=(H.reshape(len(K),-1)@inj.ravel()).argmax()
            print('injected',ks,'recovered',K[j1],np.sum((filt(ks)@P)*inj)/np.linalg.norm(filt(ks)@P)**2)
test(lines)
for j in range(3):test(lines[:,j:j+1],False)
