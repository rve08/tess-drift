import sys,glob;pre=sys.argv[1];sys.argv=['x','0','all.json'];exec(open('/home/claude/rv/le/hits.py').read().split("if __name__=='__main__'")[0])
from astropy.io import fits
r,H,M=judge(load(pre));V=json.load(open(W+'le/tess.json'));print(pre,r);tab={}
for o in sorted(H,key=lambda o:-o['best'][0]):
    g=o['g'];B=o['best'];P,T,D=B[1],B[2],B[6];ev=[];ctl=[]
    for f in sorted(glob.glob(W+f'le/lc/{g}/*.fits')):
        d=fits.open(f)[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);qf=np.array(d['QUALITY']);qf=qf&~4096 if 'QLP' in f else qf
        k=np.isfinite(t+y)&(qf==0)
        if k.sum()<100: continue
        t,y=t[k],y[k]/np.median(y[k]);b=np.floor(t*12).astype(int);u,i=np.unique(b,return_inverse=True);tb=(u+.5)/12;m=np.array([np.median(y[i==j]) for j in range(len(u))])
        def dip(c,w):   # deepest 2-h bin within +-w days, against the light 1 to 3 days away
            a=abs(tb-c)<w;s=(abs(tb-c)>w+.4)&(abs(tb-c)<w+2.6)
            if a.sum()<4 or s.sum()<6: return None
            j=np.where(a)[0][m[a].argmin()];return 1-m[j]/np.median(m[s]),tb[j]
        w=.5+.0004*P*0+.35
        for n in range(int((t[0]-T)/P)-2,int((t[-1]-T)/P)+3):
            c=T+n*P;z=dip(c,w)
            if z: ev.append((f[-24:-5],round(c,2),round(100*z[0],1),round(z[1]-c,2)))
        for c in np.arange(t[0]+1,t[-1]-1,1.):
            x=((c-T)/P+.5)%1-.5
            if abs(x*P)>2:
                z=dip(c,w)
                if z: ctl.append(z[0])
    good=[e for e in ev if e[2]>40*D];tab[g]=dict(ev=ev,ctl=len(ctl),ctlhit=int(sum(c>.4*D for c in ctl)))
    print(g,'TIC',V[g]['tic'],V[g]['alias'].get('tyc',V[g]['alias'].get('hd','')),'lap %.2f depth %.1f%%'%(P,100*D),'| TESS on date: %d, dip seen %d | other days with such a dip %d of %d'%(len(ev),len(good),sum(c>.4*D for c in ctl),len(ctl)),ev[:4])
json.dump(tab,open(W+f'le/vtest_{pre}.json','w'))
