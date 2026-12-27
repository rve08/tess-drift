# would the eclipse test have noticed? plant pulses that belong to star A or star B, same data, same code
import sys;sys.path.insert(0,'/home/claude/rv/et');src=open('/home/claude/rv/et/v548c.py').read().split("C2=0;Rw=[]")[0];sys.argv=['x','SAP_FLUX'];exec(src)
out=M.max();rest=(1+0*M);lossA=(out-M)/out*1.0
def visible(t,s,who):
    ph=((t-T0-D[s])/P0+.25)%1-.25;m=np.interp((t-D[s])%P0,g,M,period=P0);loss=np.clip(out-m,0,None);v=np.ones(len(t))
    if who=='A': k=abs(ph)<.09;v[k]=1-np.clip(loss[k]/.55,0,1)      # star A gives about 55% of all light
    else: k=abs(ph-.5)<.09;v[k]=1-np.clip((loss[k]-.02)/.13,0,1)       # star B about 13%
    return v
import types
for who in('A','B'):
    N=[]
    for s,t,y in L:
        o=O[s];yy=y-o['pu']+o['pu']*visible(t,s,who);N.append((s,t,yy))
    O2={s:solve(t,y,Fb) for s,t,y in N}
    for lab,lo,hi in(('main middle',-.03,.03),('second',.46,.54),('outside',.12,.38)):
        num=den=0
        for s,t,y in N:
            o=O2[s];ph=((t-T0-D[s])/P0+.25)%1-.25;m=o['k']&(ph>=lo)&(ph<hi);cyc=np.floor((t-T0-D[s])/P0+.25)
            for c in np.unique(cyc[m]):
                k=m&(cyc==c)
                if k.sum()>40:
                    Q=np.linalg.qr(np.c_[np.ones(k.sum()),t[k]-t[k].mean()])[0];a=o['pu'][k];a=a-Q@(Q.T@a);b=(o['r']+o['pu'])[k];b=b-Q@(Q.T@b);num+=a@b;den+=a@a
        print('planted in star',who,lab,'recovered strength %.3f'%(num/den))
