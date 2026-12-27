from other_models import *
def matched(tic):
    fn='other_'+tic
    a=np.loadtxt(fn+'_-1.csv',delimiter=',')
    raw=tess(tic)
    obs=json.load(open('../claude/chat2/data/one_body_times.json'))[tic]
    v=[]
    for t,y,e,j,tag in obs:
        if tag[0]!='T':continue
        sec=int(re.search(r'\d+',tag)[0])
        b=raw[(raw[:,0]==100+sec)&(raw[:,1]==j)]
        if len(b)==1:v.append([t,b[0,3]-y/60,j])
    v=np.array(v)
    X=np.c_[np.ones(len(v)),v[:,0]/3000,v[:,2]]
    c=np.linalg.lstsq(X,v[:,1],rcond=None)[0]
    print('external alignment RMS',np.std(X@c-v[:,1]),flush=True)
    for t,y,e,j,tag in obs:
        if tag[0]=='S':a=np.vstack([a,[23,0,t,y/60+c[0]+c[1]*t/3000+c[2]*.5,np.hypot(e/60,1.),0]])
    orb=np.loadtxt(fn+'_orbit.csv')[:3]
    p,q,amp,g,u=wave(a,orb)
    print('external points',tic,p,amp,solve(a,'bend',orb)[0]-q-2*np.log(len(a)),flush=True)
def exact(tic,s,ap=-1):
    fn='other_'+tic;orb=np.loadtxt(fn+'_orbit.csv')[:3];a=np.loadtxt(fn+'_'+str(ap)+'.csv',delimiter=',')
    P,ep,w=props(s)
    data=phot(tic,s,ap);raw=tess(tic)
    rr=[];parts=[]
    for j in ([0,1] if tic=='182835633' else [0]):
        prof=template(tic,s,j)
        for cam in np.unique(data[:,0]):
            k,t,y,e=data[data[:,0]==cam].T
            x=((t-ep[j]+P/2)%P-P/2)/P
            ii=abs(x)<.203
            if sum(ii)<10:continue
            entries=np.c_[k[ii],np.full(sum(ii),j),t[ii],y[ii],e[ii],x[ii]]
            parts.append((len(rr),len(rr)+len(entries),prof))
            rr.extend(entries)
    na=len(rr);b=np.r_[np.array(rr),raw]
    outs=[]
    for mode in ['bend','wave','fixed23','single']:
        if mode=='single':
            f=free(a);orb1=f[1:];m='free'
        else:orb1=orb;m='wave' if mode=='fixed23' else mode
        per=wave(a,orb)[0] if mode=='wave' else 23
        c=solve(a,m,orb1,per)[1]
        M=design(b,m,orb1,per)
        n=len(c);g=len(parts)
        def res(q,jac=False):
            D=M.copy()
            if mode=='wave':
                ang=(b[:,2]-1600)*2*np.pi/(365.25*q[n])
                D[:,-2:]=np.c_[np.cos(ang),np.sin(ang)]
            v=D@q[:n];y=b[:,3];e=b[:,4]
            J=np.zeros((len(b)+2*g,len(q)))
            J[:len(b),:n]=D
            if mode=='wave':J[:len(b),n]=ang/q[n]*(np.sin(ang)*q[n-2]-np.cos(ang)*q[n-1])
            r=np.zeros(len(b)+2*g)
            r[na:len(b)]=v[na:]-y[na:]
            for i,(l,h,prof) in enumerate(parts):
                x=b[l:h,5];idx=n+1+i*4
                base,d,m0,width=q[idx:idx+4]
                t=x-v[l:h]/(1440*P)
                xx=np.minimum(.22,abs(t)/width)
                z=prof(xx)
                r[l:h]=base+m0*x*x-d*z-y[l:h]
                grad=d*prof(xx,1)*np.sign(t)/width
                grad[xx>=.22]=0
                J[l:h,:n+1]*=grad[:,None]/(1440*P)
                J[l:h,idx:idx+4]=np.c_[np.ones(len(x)),-z,x*x,grad*t/width]
                r[len(b)+2*i:len(b)+2*i+2]=[(width-1)/.045,m0/2]
                J[len(b)+2*i,idx+3]=1/.045;J[len(b)+2*i+1,idx+2]=.5
            r[:len(b)]/=e;J[:len(b)]/=e[:,None]
            return J if jac else r
        q=np.r_[c,per,np.tile([1,.56,0,1],g)]
        lo=np.r_[np.full(n,-1e5),10,np.tile([.65,.1,-5,.8],g)]
        hi=np.r_[np.full(n,1e5),60,np.tile([1.55,1.3,5,1.2],g)]
        f=least_squares(res,q,bounds=(lo,hi),jac=lambda z:res(z,True),x_scale='jac',loss='soft_l1',f_scale=2,max_nfev=150,ftol=1e-8)
        out=[2*f.cost,f.x[n] if mode=='wave' else (23 if mode=='fixed23' else None),np.linalg.norm(f.x[n-2:n]) if mode in ('wave','fixed23') else None]
        if not f.success:err(tic,'other exact',mode+' failed')
        print(tic,ap,mode,f.success,[None if r is None else round(float(r),3) for r in out],flush=True)
        outs.append([mode,*out])
    with open(fn+'_exact'+str(ap)+'.csv','w',newline='') as h:
        w=csv.writer(h);w.writerow('mode cost wave_yr amplitude_min'.split());w.writerows(outs)
if __name__=='__main__':
    matched('182835633')
    for tic,s in stars.items():exact(tic,s)
