import pickle,json,sys,csv,numpy as np
src=open('/home/claude/rv/le/wide2.py').read().split("if __name__")[0];sys.argv=['x','0','all.json'];exec(src)
def load(pre):
    O={}
    for i in(0,1):
        f=W+f'le/{pre}_{i}.pkl'
        if os.path.exists(f): O.update(pickle.load(open(f,'rb')))
    return O
seen=lambda o:(o['short']['depth']>.3*o['short']['listed'] and o['short']['sig']>5) or o['short']['sig']>25
def offs(o,P,T):   # smallest miss over Gaia's solutions, and the chance that a random date does as well as 4%
    v=[];ph=np.linspace(0,1,2000,endpoint=False);ok=np.zeros(2000,bool)
    for s_,Pl,sP,e,w,tp,inc in o['orb']:
        c=conj(Pl,e,w,tp);k=round((T-c[0])/Pl)
        for x in c:
            v.append(((T-x)/Pl+.5)%1-.5);ok|=abs((ph-(x/Pl)%1+.5)%1-.5)<.04
    return min(v,key=abs),ok.mean()
def judge(O):
    ok=[o for o in O.values() if 'best' in o];r=dict(n=len(O),few=sum('few' in o for o in O.values()),err=sum('err' in o for o in O.values()),short=sum(seen(o) for o in ok));H=[];M=[];p=[]
    for o in ok:
        B=o['best']
        if seen(o) or len(B)<9 or B[0]<12 or B[5]<3 or B[5]<.8*B[4]: continue
        of,pc=offs(o,B[1],B[2]);o['off']=of;o['pc']=pc;(H if abs(of)<=.04 else M).append(o)
    r.update(hits=len(H),wrong_date=len(M),expected_false=sum(o['pc']/(1-o['pc']) for o in M));return r,H,M
if __name__=='__main__':
    for pre in('all','big'):
        O=load(pre)
        if not O: continue
        r,H,M=judge(O);print(pre,r)
        for o in sorted(H,key=lambda o:-o['best'][0]): B=o['best'];print('  %s G %s lap %.2f T %.2f faint %d of %d laps, depth %.1f%%, signal %.1f, miss %.3f, tilt %s e %.2f | Gaia short P %.3f'%(o['g'],G[o['g']]['G'][:5],B[1],B[2],B[5],B[4],100*B[6],B[0],o['off'],[round(x[6],1) for x in o['orb'] if np.isfinite(x[6])],o['orb'][0][3],float(G[o['g']]['pair_period_d'])))
        print('  -- everything right but the date:');[print('  %s G %s lap %.2f, %d of %d, signal %.1f, miss %.3f'%(o['g'],G[o['g']]['G'][:5],o['best'][1],o['best'][5],o['best'][4],o['best'][0],o['off'])) for o in M]
