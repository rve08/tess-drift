from asassn import *
d=load();F=Fit(d);print('points',len(F.T),'visits',F.visit.max()+1,'in gap',F.gap.sum(),'linear columns',F.base.shape[1])
C=np.hstack([F.B,(F.w*~F.gap)[:,None],(F.w*F.gap)[:,None]])      # c per filter, k_out, k_gap
F.setnoise(C);print('scatter per camera',{c:round(float(F.sig[F.cam==c][0]),4) for c in sorted(set(F.cam))})
x=F.solve(C);b=F.boot(C,400,x0=x)
n=[f'c_{u}' for u in sorted(set(F.band))]+['k_out','k_gap']
for i,k in enumerate(n):print(k,'%.3f'%x[i],'+- %.3f'%(.5*np.diff(np.percentile(b[:,i],[16,84]))[0]),'boot median %.3f'%np.median(b[:,i]))
print('eclipse depth relative to TESS (primary, secondary) per filter',np.round(F.depth,2).tolist())
np.save('boot1.npy',b);json.dump(dict(zip(n,x.tolist())),open('run1.json','w'))
