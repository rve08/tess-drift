import sys;sys.argv=['x','ours','/tmp/none.json'];exec(open('/home/claude/rv/tools2/ratio.py').read().split("\nif __name__=='__main__'")[0])
# timing orbits: best timing-only fits (claude times) for wave stars and slow stars
rows=[r for r in json.load(open('ratio_ours.json')) if r[1]=='claude'];slow=[r for r in json.load(open('slow_ours.json')) if r[1]=='claude']
orb={}
for r in rows: orb[r[0]]=(r[2],r[3])
for r in slow:
    if r[0] not in orb: orb[r[0]]=(r[2],r[3])
F={}
for tic,(P,e) in orb.items():
    T=times(tic,'claude')
    if len(T)<9: continue
    best=None
    for k in range(6):
        try:s=least_squares(tonly,[P,e,2000+k*P/6],args=(T,8.),bounds=([P*.7,0,-1e5],[P*1.4,.93,1e5]),x_scale=[P*.02,.1,P*.1],max_nfev=60)
        except Exception:continue
        if best is None or s.cost<best.cost:best=s
    r,al,be=tonly(best.x,T,8.,True);F[tic]=(*best.x,al,be)
good=[t for t in V if len(V[t])>=12 and t in EP];rng=np.random.default_rng(11);n=0;pas=[]
def Rof(t):
    a=np.array(sorted(V[t]));z=res.get(t,{});mu=z.get('mult',1);nh=z.get('nh',1);t0,P0=EP[t];return np.c_[a,((a[:,0]-t0)/(P0*mu))%1],nh
real=[]
for tic,(P,e,tp,al,be) in F.items():
    R,nh=Rof(tic);x=rvtest(P,e,tp,al,be,R,nh,ns=2000);real.append((tic,round(P),*x))
    for o in rng.choice([g for g in good if g!=tic],60,replace=False):
        R,nh=Rof(o);x=rvtest(P,e,tp,al,be,R,nh,ns=999);n+=1
        if x[5]<=.002: pas.append((tic,o,round(x[0],2),round(x[1],2),x[5]))
ok=lambda s,es:(abs(s-1)<2*es and es<.45) or (s<-.25 and s+2*es<0)
print('timing orbits',len(F),'wrong-star trials',n,'| p<=0.002:',len(pas),'(%.2f%%)'%(100*len(pas)/n),'| and ratio believable (+1 within 2 sigma, or clearly negative):',sum(ok(p[2],p[3]) for p in pas),'(%.2f%%)'%(100*sum(ok(p[2],p[3]) for p in pas)/n))
print('ratio +1 only:',sum(abs(p[2]-1)<2*p[3] and p[3]<.45 for p in pas));print(pas[:12])
print('real stars passing the same test:');[print('  ',r[0],r[1],'ratio %.2f +- %.2f p %.4f'%(r[2],r[3],r[7])) for r in real if r[7]<=.002 and ok(r[2],r[3])]
json.dump(dict(n=n,pas=pas,real=real),open('control.json','w'))
