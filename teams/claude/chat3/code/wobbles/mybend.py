from bend import *
import mytime as M,warnings;warnings.filterwarnings('ignore')
ck={s:np.mean([clock[(k,s)] for k in('claude','gpt') if (k,s) in clock]) for s in range(1,110) if any((k,s) in clock for k in('claude','gpt'))}
PT={'381948745':3.19150}
def resid(o,useclock=True):
    q=[(o[n][:,0],o[n][:,1],o[n][:,2],np.hypot(o[n][:,3],1.),np.full(len(o[n]),i)) for i,n in enumerate('ps') if n in o];s,t,y,e,ty=[np.concatenate(a) for a in zip(*q)]
    if useclock:y=y-np.array([ck.get(int(a),0.) for a in s])
    r=line(t,y,e,ty);return s,t,r,e,ty
def merged(o,useclock=True):
    s,t,r,e,ty=resid(o,useclock);return {i:(s[ty==i].astype(int),t[ty==i],r[ty==i],e[ty==i]) for i in(0,1) if (ty==i).any()}
def summary(m):
    S,D=channels(m);j=jitter(S[:,0],S[:,1],S[:,2],3);a,ea,_,_=par(S[:,0],S[:,1],np.hypot(S[:,2],j));w=[]
    for i in(0,1):
        if i in m and len(m[i][0])>4:_,t,y,e=m[i];jj=jitter(t,y,e,3);w.append('%.1f+-%.1f'%par(t,y,np.hypot(e,jj))[:2])
    return a,ea,j,w
if __name__=='__main__':
    X=['260504147','141268467','307488184','150443185','391902612','236973844','356240274','381948745','184008771','220420534','142618244','279202406'];out={}
    old={r['tic']:r for f in('bend.pkl','bend2.pkl') for r in pickle.load(open(f,'rb'))}
    for tic in X:
        P=PT.get(tic);base=M.run(tic,P=P);out[tic]=base
        v={'pdc':summary(merged(base)),'no clock':summary(merged(base,False)),'sap':summary(merged(M.run(tic,'SAP_FLUX',P=P))),'curved bg':summary(merged(M.run(tic,deg=2,P=P)))}
        print(tic,'| four teams %.1f+-%.1f |'%(old[tic]['a'],old[tic]['ea']),' '.join('%s %.1f+-%.1f'%(k,a[0],a[1]) for k,a in v.items()),'| extra scatter %.1f'%v['pdc'][2],'| p,s',v['pdc'][3],'| data releases',sorted(set(str(x[0]) for x in base['rel'].values()))[:4],flush=True)
    pickle.dump(out,open('mytimes.pkl','wb'))
