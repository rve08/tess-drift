from run import *
R=json.load(open(D+'r8.json'));T=json.load(open(D+'tic.json'));P2=np.geomspace(1500,30000,26)
def one(k):
    r=R[k];W2[k]=r['w2'];t,y,e,ec=arr(r['L']);ec=ec.astype(int);rng=np.random.default_rng(2);Q=[np.zeros(7)]+[rng.normal(0,1,7) for _ in range(3)];o=[]
    for L in P2:
        z=min((solve(t,y,e,ec,k,'3',q0=q,lapw=L) for q in Q),key=lambda z:z['chi']);o.append((L,z['chi'],float(np.hypot(*z['c'][-3:-1])),float(z['c'][-1])))
    return k,o
if __name__=='__main__':
    W=['294206429','313490382','155891372','136272989','182835633','411135282','412318976','423508877'];K=[k for w in W for k in R if T.get(k) and T[k]['tic']==w];J={}
    with ProcessPoolExecutor(2) as ex:
        for k,o in ex.map(one,K):
            s2=R[k]['sc']**2;c0=min(x[1] for x in o);J[k]=o;ok=[x for x in o if (x[1]-c0)/s2<4];print(T[k]['tic'],'best lap %.0f'%min(o,key=lambda x:x[1])[0],'allowed (2 sigma) %.0f to %.0f d'%(ok[0][0],ok[-1][0]),'amp %.0f to %.0f'%(ok[0][2],ok[-1][2]),'dchi at 1.5k,3k,6k,12k,24k',[round((min(o,key=lambda x:abs(np.log(x[0]/L)))[1]-c0)/s2,1) for L in(1500,3000,6000,12000,24000)],flush=True)
    json.dump(J,open(D+'prof.json','w'))
