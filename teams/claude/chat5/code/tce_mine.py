# Steps 1 to 3 of RULE_tce_mining.md
import pandas as pd,numpy as np,glob,re,sys,io,pickle,os
def tsv(f):
    L=[l for l in open(f,errors='ignore') if not l.startswith('#') and l.strip()];return L
def stars():
    S={}
    # Prsa+ 2022
    L=tsv('lists/prsa.tsv');h=L[0].rstrip('\n').split('\t')
    for l in L[3:]:
        r=dict(zip(h,l.rstrip('\n').split('\t')))
        try:
            f=lambda k,d:float(r[k]) if r.get(k,'').strip() else d
            P=float(r['Per']);wp=f('Wp-pf',f('Wp-2g',.1));S[int(r['TIC'])]=(P,float(r['RAJ2000']),float(r['DEJ2000']),float(r['Tmag'] or 99),'Prsa',float(r['BJD0']),0.,(f('Phis-pf',f('Phis-2g',.5))-f('Phip-pf',f('Phip-2g',0.)))%1,max(wp,.01),max(f('Ws-pf',f('Ws-2g',wp)),.01))
        except (ValueError,KeyError):pass
    n1=len(S);h=None
    for l in tsv('lists/ttt.tsv'):
        c=l.rstrip('\n').split('\t')
        if c[0].strip()=='recno':h=[x.strip() for x in c];continue
        if h is None or 'Per' not in h or len(c)<len(h)-2:continue
        r=dict(zip(h,c))
        try:t=int(r['TIC']);p=float(r['Per'])
        except (ValueError,KeyError):continue
        g=lambda k,d:float(r[k]) if r.get(k,'').strip() else d
        if t not in S and p>0:S[t]=(p,g('RAJ2000',np.nan),g('DEJ2000',np.nan),g('Tmag',np.nan),'TTT',g('T0-pri',np.nan),0.,g('Phase',.5),max(g('Dur-pri',4.)/24/p,.01),max(g('Dur-sec',g('Dur-pri',4.))/24/p,.01))
    print(n1,'Prsa,',len(S)-n1,'added from TESS Ten Thousand');return S
def tces():
    if os.path.exists('lists/tce_all.pkl'):return pickle.load(open('lists/tce_all.pkl','rb'))
    D=[]
    for f in sorted(glob.glob('lists/tce/*.csv')):
        m=re.search(r'-s(\d{4})-s(\d{4})_',f);d=pd.read_csv(f,comment='#',low_memory=False,usecols=lambda c:c in('ticid','tce_plnt_num','tce_period','tce_period_err','tce_time0bt','tce_duration','tce_depth','tce_max_mult_ev','tce_num_transits','tce_model_snr','tce_max_sngle_ev','boot_fap'));d['s0'],d['s1']=int(m[1]),int(m[2]);D.append(d)
    D=pd.concat(D,ignore_index=True);pickle.dump(D,open('lists/tce_all.pkl','wb'));return D
FR=sorted({(n/m) for n in range(1,16) for m in range(1,16)});FRa=np.array(FR)
def echo(p,P,dur,s0,s1):
    span=(s1-s0+1)*27.4;c=np.maximum(span/p,1);tol=np.maximum(.5*dur/24/c,p*3e-4)      # drift over the run below half a dip length
    return np.abs(p[:,None]-FRa[None,:]*P[:,None]).min(1)<tol
def on_eclipse(d,S,f):
    """share of a row's dips that fall on the pair's own eclipses"""
    out=np.zeros(len(d))
    for k,r in enumerate(d.itertuples()):
        P,_,_,_,_,T0,pp,ps,wp,ws=S[r.ticid];P=P*f;n=min(int((r.s1-r.s0+1)*27.4/r.tce_period)+1,400);t=r.tce_time0bt+np.arange(n)*r.tce_period;h=(r.tce_duration if r.tce_duration==r.tce_duration else 3.)/48/P;x=((t-T0)/P)%1;a=np.abs((x-pp+.5)%1-.5)<wp/2+h+.012;b=np.abs((x-ps+.5)%1-.5)<ws/2+h+.012;out[k]=(a|b).mean()
    return out
def mine(S,D,f=1.):
    d=D[D.ticid.isin(S)].copy();d['P']=d.ticid.map(lambda t:S[t][0]*f);n0=len(d);d=d[(d.tce_period>.2)&~((d.s0==d.s1)&(d.tce_period>20))];d['echo']=echo(d.tce_period.values,d.P.values,d.tce_duration.fillna(3).values,d.s0.values,d.s1.values);d=d[d.tce_num_transits.fillna(0)>=3];x=d[~d.echo].copy();x['on']=on_eclipse(x,S,f);nearly=len(x);x=x[x.on<.6];print('   on the eclipses:',nearly-len(x),'of',nearly);C=[]
    for t,q in x.groupby('ticid'):
        q=q.sort_values('tce_max_mult_ev',ascending=False);best=None
        for r in q.itertuples():
            rel=q.tce_period.values/r.tce_period;ok=np.zeros(len(q),bool)
            for k in(1,2,.5):ok|=np.abs(rel/k-1)<.005
            g=q[ok];single=sorted(set(g.s0[g.s0==g.s1]));multi=[(a,b) for a,b in zip(g.s0,g.s1) if a!=b]
            ret=len(single)>=2 or any(any(s<a or s>b for s in single) for a,b in multi) or any(a2>b1 or b2<a1 for a1,b1 in multi for a2,b2 in multi)
            if not ret:continue
            nr=len(single)+len(multi);sc=g.tce_max_mult_ev.median()*np.sqrt(nr)
            if best is None or sc>best['score']:
                lead=g[g.tce_period.between(r.tce_period*.995,r.tce_period*1.005)];long_=lead.iloc[np.argmax((lead.s1-lead.s0).values)]
                best=dict(tic=t,P_pair=S[t][0],src=S[t][4],ra=S[t][1],dec=S[t][2],tmag=S[t][3],P_extra=long_.tce_period,T0=long_.tce_time0bt,dur_h=long_.tce_duration,depth_ppm=lead.tce_depth.median(),mes=g.tce_max_mult_ev.median(),n_single=len(single),n_multi=len(multi),score=sc,on=g.on.median(),ratio=long_.tce_period/S[t][0])
        if best:C.append(best)
    return n0,len(d),len(x),pd.DataFrame(C).sort_values('score',ascending=False) if C else pd.DataFrame()
if __name__=='__main__':
    S=stars();D=tces();print(len(D),'rows for',D.ticid.nunique(),'stars; pairs with rows:',D[D.ticid.isin(S)].ticid.nunique())
    n0,n1,nx,C=mine(S,D);print('rows of pairs',n0,'usable',n1,'not an echo',nx,'| stars with a returning extra period',len(C));C.to_csv('out/tce_candidates.csv',index=False)
    n0,n1,nx,K=mine(S,D,1.0137);print('control, wrong period: not an echo',nx,'| stars with a returning extra period',len(K))
    C['twin']=[min(abs(r/k-1) for k in(.5,1,2))<.03 for r in C.ratio];C.to_csv('out/tce_candidates.csv',index=False);print('near twins',C.twin.sum(),'others',(~C.twin).sum(),'| control:',len(K),'others',sum(min(abs(r/k-1) for k in(.5,1,2))>=.03 for r in K.ratio));C=C[~C.twin]
    pd.set_option('display.width',220);print(C.head(75)[['tic','src','tmag','P_pair','P_extra','ratio','dur_h','depth_ppm','mes','n_single','n_multi','on','score']].round(4).to_string())
