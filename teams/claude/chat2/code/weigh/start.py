# from the speeds alone, with the eclipse date given: orbit, which star is in front, where the other eclipse must be; then fetch TESS sectors for it
exec(open('/home/claude/rv/we/orb.py').read())
import concurrent.futures as cf,re
src=open('/home/claude/rv/et/getlc.py').read().split('for t in sys.argv')[0];TT=sys.argv[1:];exec(src)
V=json.load(open('/home/claude/rv/le/tess.json'));OUT=json.load(open('/home/claude/rv/we/start.json')) if os.path.exists('/home/claude/rv/we/start.json') else {}
J=[]
for tic in TT:
    r=RR[tic];g=r['gaia_dr4']
    try: D=data(tic)
    except Exception as x: print(tic,'not ready',repr(x)[:80]);continue
    t,v,s=D['rv'];P,T=float(r['lap_d']),float(r['eclipse_btjd']);res=[]
    for side in(1,-1):
        def f(p):
            e=np.hypot(p[0],p[1]);
            if e>.95: return np.full(len(t),1e3)
            w=np.arctan2(p[1],p[0]);tp=T-tc(P,e,w,0.,side);return (v-p[3]-p[2]*rvm(t,P,e,w,tp))/np.hypot(s,.5)
        b=min((least_squares(f,[e0*np.cos(w0),e0*np.sin(w0),25,np.median(v)],loss='soft_l1',f_scale=3) for e0 in(.1,.5) for w0 in np.arange(0,6.28,.8)),key=lambda z:z.cost);p=b.x;K=p[2];e=np.hypot(p[0],p[1]);w=np.arctan2(p[1],p[0])
        tp=T-tc(P,e,w,0.,side);res.append((2*b.cost,side if K>0 else side,e,np.degrees(w)%360,K,p[3],((tc(P,e,w,tp,-side)-T)/P)%1))
    res=[x for x in res if x[4]>0] or res;res.sort();res=res+[(np.nan,)*7];b=res[0];print(tic,'n %d'%len(t),'best: chi2 %.0f side %+d e %.3f w %.0f K %.2f gamma %.1f other eclipse at phase %.4f'%b,'| other side chi2 %.0f'%res[1][0],flush=True);OUT[tic]=dict(chi=b[0],side=b[1],e=b[2],w=b[3],K=b[4],ph=b[6],other=res[1][0])
    os.makedirs(f'/home/claude/rv/we/lc/{g}',exist_ok=True)
    for q,x in V.get(g,{}).get('S',{}).items():
        a_,b_=x[4]+2400000.5-2457000,x[5]+2400000.5-2457000;T2=T+b[6]*P
        if np.isfinite(a_) and any(a_-1<T2+n*P<b_+1 for n in range(int((a_-T2)/P)-2,int((b_-T2)/P)+3)):
            fn=f"s{int(q):04d}_{x[2]}_{x[3]}.fits"
            if not os.path.exists(f'/home/claude/rv/le/lc/{g}/{fn}'): J.append((x[1],f'/home/claude/rv/we/lc/{g}/{fn}'))
            print('     sector with the other eclipse',q,x[2],flush=True)
json.dump(OUT,open('/home/claude/rv/we/start.json','w'));print(len(J),'to get')
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(lambda a:get(*a),J))
