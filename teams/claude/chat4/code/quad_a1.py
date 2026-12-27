import subprocess; from two import *
def run(R,Pmin,Pmax,sign=1,name=''):
    T,Y,W,f=bls(R,Pmin,Pmax,sign=sign); inp=f'{len(T)}\n'+'\n'.join('%.6f %.8g %.6g'%z for z in zip(T,Y,W)); o=subprocess.run(['./bls',str(1/Pmax),str(1/Pmin),str(.025/np.ptp(T)),'0.05','0.08','0.13'],input=inp,capture_output=True,text=True).stdout
    A=np.array([[float(x) for x in l.split()] for l in o.split('\n') if l]); i=np.argsort(-A[:,1]); keep=[]
    for k in i:
        if all(abs(np.log(A[k,0]/q[0]))>.002 for q in keep): keep.append(A[k])
        if len(keep)==6: break
    print(name,'points',len(T),'periods',len(A),'| best:',' ; '.join('P %.5f snr %.1f depth %.3f%% dur %.1fh'%(1/k[0],k[1],100*k[4],24*k[3]) for k in keep)); return keep
if __name__=='__main__':
    for tic,P1,T1 in (('350622185',1.1685709,None),('298264838',3.2262,None)):
        D=load(tic); print(tic,'sectors',list(D),flush=True)
        # own epoch and period for pair 1: deepest point of the folded curve, refined by maximising the depth contrast
        t=np.concatenate([D[s][0] for s in D]); y=np.concatenate([D[s][1] for s in D]); best=None; base=np.ptp(t)
        for dP in np.linspace(-1,1,401)*(2e-4 if tic[0]=='2' else 2e-5):
            m=binmed(((t/(P1+dP))%1),y,200); s=np.nanstd(m)
            if best is None or s>best[0]: best=(s,P1+dP,m.argmin())
        P1=best[1]; T1=(best[2]+.5)/200*P1; T1+=np.ceil((t.min()-T1)/P1)*P1; print('pair 1: P %.6f T0 %.4f'%(P1,T1)); np.save(f'p1_{tic}.npy',[P1,T1])
        R=clean(D,P1,T1); print('noise per point (ppm)',[int(1e6*R[s][2]) for s in R]); run(R,.25,15,1,'dips'); run(R,.25,15,-1,'flipped')
        S=list(R); h=len(S)//2; run({s:R[s] for s in S[:h]},.25,15,1,'first half'); run({s:R[s] for s in S[h:]},.25,15,1,'second half')
