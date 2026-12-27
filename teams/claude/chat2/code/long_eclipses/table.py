# final numbers for every hit: date and lap from ASAS-SN + Gaia + TESS, depth, length, second eclipse
import sys,glob;pre=sys.argv[1:] or ['all','big'];sys.argv=['x','0','all.json'];exec(open('/home/claude/rv/le/hits.py').read().split("if __name__=='__main__'")[0])
from astropy.io import fits
V=json.load(open(W+'le/tess.json'));Tb=[]
def tessdip(g,P,T,w,D):
    out=[]
    for f in sorted(glob.glob(W+f'le/lc/{g}/*.fits')):
        d=fits.open(f)[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY']);q=q&~4096 if 'QLP' in f else q;k=np.isfinite(t+y)&(q==0)
        if k.sum()<100: continue
        t,y=t[k],y[k]/np.median(y[k])
        for n in range(int((t[0]-T)/P)-2,int((t[-1]-T)/P)+3):
            c=T+n*P;a=abs(t-c)<w+2.5
            if a.sum()<60: continue
            x,z=t[a],y[a];b=np.floor(x*24).astype(int);u,i=np.unique(b,return_inverse=True);tb=np.array([x[i==j].mean() for j in range(len(u))]);m=np.array([np.median(z[i==j]) for j in range(len(u))])
            o=abs(tb-c)>w;
            if (o&(tb<c)).sum()<5 or (o&(tb>c)).sum()<5: base=np.median(m[o]) if o.sum()>5 else np.nan
            else: base=np.polyval(np.polyfit(tb[o]-c,m[o],1),tb-c)
            e=1-m/base;i=abs(tb-c)<w
            if i.sum()<4 or not np.isfinite(e[i]).any(): continue
            dep=np.sort(e[i])[-2]
            if dep<.35*D: continue
            h=np.where(i&(e>dep/2))[0];s=(h[0]>0 and h[-1]<len(tb)-1 and tb[h[0]]-tb[h[0]-1]<.2 and tb[h[-1]+1]-tb[h[-1]]<.2)
            if not s: continue
            def cr(p,q_): return tb[p]+(dep/2-e[p])/(e[q_]-e[p])*(tb[q_]-tb[p])
            a1,a2=cr(h[0]-1,h[0]),cr(h[-1]+1,h[-1]);out.append((n,(a1+a2)/2,a2-a1,dep,f.split('/')[-1][:5]))
    return out
for p_ in pre:
    r,H,M=judge(load(p_))
    for o in H:
        g=o['g'];B=o['best'];P,T,h,D=B[1],B[2],B[3],B[6];A=asas(g);X=gaia(g);O=np.r_[A,X];O=O[np.argsort(O[:,0])]
        w=min(max(.8,h+.5),.12*P);td=tessdip(g,P,T,w,D);sp=np.ptp(O[:,0])
        # dates: TESS middles where there are; else the middle of the plateau of the ASAS-SN score
        if len(td)>=2 and td[-1][0]!=td[0][0]: c=np.polyfit([q[0] for q in td],[q[1] for q in td],1);P2,T2=c;src='TESS';eP=.02/(td[-1][0]-td[0][0]);eT=.02
        else:
            if td: T=td[0][1]-td[0][0]*P
            H_=max(.12,h*.6);ps=np.arange(P-1.2*h*P/sp*2,P+1.2*h*P/sp*2,.1*h*P/sp);ts=[T] if td else T+np.arange(-h,h+.01,h/8);S=np.array([[lapscore(O,a+round((O[:,0].mean()-T)/P)*0,q,H_)[0] for q in ps] for a in ts]);k=np.argwhere(S>=S.max()-.7);P2=ps[k[:,1]].mean();T2=np.array(ts)[k[:,0]].mean();eP=max(np.ptp(ps[k[:,1]])/2,.1*h*P/sp);eT=.02 if td else max(np.ptp(np.array(ts)[k[:,0]])/2,h/4);src='TESS+ASAS-SN' if td else 'ASAS-SN+Gaia'
        # second eclipse: at the other line-up date of the same solution (+-5% of a lap), lap fixed
        best=(0,)
        for s_,Pl,sP,e,ww,tp,inc in o['orb']:
            c=conj(Pl,e,ww,tp);m=[((T2-x)/Pl+.5)%1-.5 for x in c];z=int(np.argmin(np.abs(m)))
            if abs(m[z])>.06: continue
            dph=((c[1-z]-c[z])/Pl)%1
            for q in np.arange(dph-.05,dph+.05,.25*h/P2):
                v=lapscore(O,T2+q*P2,P2,h)
                if v[2]>=3 and v[2]>=.7*v[1] and v[0]>best[0]: best=(v[0],q%1,v[3],v[1],v[2])
        tic=V.get(g,{}).get('tic','');al=V.get(g,{}).get('alias',{})
        Tb.append(dict(list='1' if p_=='all' else '2',gaia_dr4=g,tic=tic,name=al.get('hd') or al.get('tyc') or '',G=round(float(G[g]['G']),2),lap_d=round(P2,5 if src=='TESS' else 3),lap_err=round(eP,5),eclipse_btjd=round(T2+round((4400-T2)/P2)*P2,3),date_err=round(np.hypot(eT,eP*(4400-T2)/P2),2),clock_from=src,depth_pct=round(100*(np.median([q[3] for q in td]) if td else D),1),length_d=round(np.median([q[2] for q in td]),2) if td else '',faint_laps=int(B[5]),covered_laps=int(B[4]),signal=round(float(B[0]),1),miss_of_lap=round(o['off'],3),tess_eclipses=len(td),second_phase=round(best[1],3) if best[0]>8 else '',second_depth_pct=round(100*best[2],1) if best[0]>8 else '',tilt=round(o['orb'][0][6],1) if np.isfinite(o['orb'][0][6]) else next((round(q[6],1) for q in o['orb'] if np.isfinite(q[6])),''),stretch=round(o['orb'][0][3],2),gaia_wrong_period_d=round(float(G[g]['pair_period_d']),4)))
f=W+'le/long_eclipses.csv';K=list(Tb[0]);wr=csv.DictWriter(open(f,'w'),K);wr.writeheader();wr.writerows(sorted(Tb,key=lambda r:-r['signal']))
for r in sorted(Tb,key=lambda r:-r['signal']): print(*[r[k] for k in K if k not in('list',)],sep=' | ')
