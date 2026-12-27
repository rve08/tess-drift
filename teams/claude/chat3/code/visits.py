from neowise import *
F=N();F.setnoise(F.w[:,None]);vis=sorted(set(F.bl))
z_=np.load('neo_visits.npz')
# likelihood of the delay per visit on a grid, keeping shape, depth and zero points from the global fit: more honest than a bootstrap with 5-10 groups
x=F.solve(F.w[:,None]);dep=F.depth.copy();base=F.m-F.res-(F.B@dep[:,0])*ecl(F.ph0-F.w*x[0]/86400/PIN)[0]-(F.B@dep[:,1])*ecl(F.ph0-F.w*x[0]/86400/PIN)[2]
g=np.arange(-1500,1501,5.);out=[]
print(' BTJD phase   n  in-eclipse  bootstrap       grid fit      predicted')
for i,v in enumerate(vis):
    k=F.bl==v;L_=[];Z=onehot(F.cam[k])
    for d_ in g:
        f1,_,f2,_=ecl(F.ph0[k]-d_/86400/PIN);r=F.m[k]-base[k]-(F.B[k]@dep[:,0])*f1-(F.B[k]@dep[:,1])*f2
        r=r-Z@np.array([np.median(r[Z[:,j]>0]) for j in range(Z.shape[1])]);u_=np.abs(r)/F.sig[k];L_.append(np.sum(np.where(u_<2.5,u_*u_,5*u_-6.25)))
    L_=np.array(L_);b=g[L_.argmin()];ok=g[L_<L_.min()+1];e=max(.5*(ok.max()-ok.min()),5);f1,_,f2,_=ecl(F.ph0[k]-F.w[k]/86400/PIN)
    out.append((F.T[k].mean(),F.oph[k].mean(),b,e,F.w[k].mean(),L_.min()/k.sum()));print('%6.0f %5.2f %4d %4d   %6.0f+-%4.0f   %6.0f+-%4.0f   %6.0f'%(out[-1][0],out[-1][1],k.sum(),int(((f1+f2)>.01).sum()),z_['x'][i],z_['e'][i],b,e,out[-1][4]))
o=np.array(out);r=(o[:,2]-o[:,4])/o[:,3];print('chi2 with grid errors %.1f for %d; median |r| %.2f'%(np.sum(r**2),len(r),np.median(np.abs(r))))
j=np.linspace(0,300,301);nll=[np.sum(np.log(o[:,3]**2+a*a)+(o[:,2]-o[:,4])**2/(o[:,3]**2+a*a)) for a in j];s_=j[np.argmin(nll)];w=1/(o[:,3]**2+s_**2)
print('extra scatter per visit %.0f s; size from visit values: %.2f +- %.2f'%(s_,np.sum(w*o[:,2]*o[:,4])/np.sum(w*o[:,4]**2),1/np.sqrt(np.sum(w*o[:,4]**2))))
gp=(o[:,1]>-.243)&(o[:,1]<.127)
for n,q in(('gap',gp),('outside',~gp)):print(n,'%.2f +- %.2f'%(np.sum((w*o[:,2]*o[:,4])[q])/np.sum((w*o[:,4]**2)[q]),1/np.sqrt(np.sum((w*o[:,4]**2)[q]))))
np.savez('neo_grid.npz',o=o,extra=s_)
