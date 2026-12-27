# Which k fits all pulsations of a star at once? delay(pulses) = k x delay(eclipses). Score = sum over modes of -(N-2)/2 ln(1-coherence): every mode sets its own noise.
# Control: the same score with 400 invented smooth orbits (random period 300-6000 d, stretch, phase, same size) instead of the real eclipse delays.
import sys,json,csv,os,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import clock2 as c2,clock3 as c3
from multiprocessing import Pool
KK=np.arange(-5,5.01,.05)
def prep(D,snmin=7,dfmax=.006):
    A=np.abs(D['Z']);sn=A/D['E'][:,None];n=len(D['T']);K=[k for k in range(len(D['F'])) if np.median(sn[:,k])>=snmin and (sn[:,k]>4).sum()>=max(6,.7*n)]
    T=D['T']-D['t0'];st=.06/np.ptp(T);df=np.arange(-dfmax,dfmax,st);EE=np.exp(-2j*np.pi*np.outer(df,T));M=[]
    for k in K:
        z=np.exp(1j*(np.angle(D['Z'][:,k])-2*np.pi*((D['F'][k]*T)%1)));w=1/(1/sn[:,k]**2+.05**2);M.append((D['F'][k],z,w/w.sum(),float(np.median(sn[:,k])),float(np.median(A[:,k]))))
    return M,EE
def score(M,EE,o,ks=KK,each=False):
    n=len(o);S=np.zeros((len(M),len(ks)));Cc=np.zeros_like(S)
    for j,(f,z,w,_,_a) in enumerate(M):
        X=(z*w)[None]*np.exp(2j*np.pi*f*np.outer(ks,o)/86400);c=np.abs(X@EE.T).max(1);Cc[j]=c;S[j]=-(n-2)/2*np.log(1-c+5e-4)
    return (S,Cc) if each else S.sum(0)
def ltt(t,P,e,w,M0,A):
    M=2*np.pi*t/P+M0;E=M+e*np.sin(M)
    for _ in range(25):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    y=np.sqrt(1-e*e)*np.sin(E)*np.cos(w)+(np.cos(E)-e)*np.sin(w);return y
def one(tic):
    try:
        D=c3.load(tic);oc=c2.ecl(tic);g=np.array([q in oc for q in D['S']])
        for x in('Z','E','T','S'):D[x]=D[x][g]
        o=np.array([oc[q][0] for q in D['S']]);T=D['T']
        if len(T)<7:return tic,dict(note='only %d sectors'%len(T))
        o=o-np.polyval(np.polyfit(T-T.mean(),o,1),T-T.mean());M,EE=prep(D)
        if not M:return tic,dict(note='no steady pulsation',n=len(T))
        S,Cc=score(M,EE,o,each=True);L=S.sum(0);i=int(np.argmax(L));i0=int(np.argmin(abs(KK)));inn=np.where(L>L[i]-.5*max(1,1))[0];rng=np.random.default_rng(3);G=[]
        for _ in range(400):
            y=ltt(T-T.mean(),np.exp(rng.uniform(np.log(300),np.log(6000))),rng.uniform(0,.7),rng.uniform(0,6.28),rng.uniform(0,6.28),1.);y=y-np.polyval(np.polyfit(T-T.mean(),y,1),T-T.mean());y*=np.std(o)/max(np.std(y),1e-9);G.append(score(M,EE,y,ks=KK[::4]).max())
        G=np.array(G);per=[(round(m[0],4),round(m[3]),round(1e3*m[4],2),round(float(KK[np.argmax(S[j])]),2),round(float(Cc[j,i0]),3),round(float(Cc[j,i]),3)) for j,m in enumerate(M)]
        return tic,dict(n=len(T),nm=len(M),pp=float(np.ptp(o)),k=float(KK[i]),lo=float(KK[inn[0]]),hi=float(KK[inn[-1]]),gain=float(L[i]-L[i0]),rand=int((G>=L[i]).sum()),rand_med=float(np.median(G)-L[i0]),rand_max=float(G.max()-L[i0]),modes=per,L=L.tolist())
    except Exception as e:return tic,dict(note='error '+repr(e)[:80])
if __name__=='__main__':
    F={r['tic']:r for r in csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/shared/flagged.csv'))};T=sys.argv[1:] or list(F)
    with Pool(2) as p:R=dict(p.imap_unordered(one,T))
    old=json.load(open('data/clock4.json')) if os.path.exists('data/clock4.json') else {};old.update(R);json.dump(old,open('data/clock4.json','w'))
    ok=[t for t in R if 'k' in R[t]];print(len(R),'stars;',len(ok),'with usable pulsations; notes:',__import__('collections').Counter(R[t].get('note','ok')[:22] for t in R).most_common(8))
    for t in sorted(ok,key=lambda t:-R[t]['gain']):
        r=R[t];print('%10s sectors %2d modes %2d eclipse range %5.0f s | best k %5.2f (%.2f to %.2f) gain over k=0 %6.1f | invented orbits: median %.1f max %.1f, as good %d of 400'%(t,r['n'],r['nm'],r['pp'],r['k'],r['lo'],r['hi'],r['gain'],r['rand_med'],r['rand_max'],r['rand']))
