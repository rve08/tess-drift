from pix2 import *
P1,T1,Pc=np.load('b_par.npy'); xx=None
r=locate('298264838',{'pair 3.2 d':((P1,T1,.09,.03),[(Pc,T1,60)])},247.69814,54.90098,7.7,-38.5)
# contact pair: amplitude image from the second harmonic per pixel
import glob,re
for f in sorted(glob.glob('tp/298264838_*.fits'),key=lambda x:int(re.search(r'_(\d+)\.fits',x)[1])):
    s=int(re.search(r'_(\d+)\.fits',f)[1]); t,F,w=cube(f); yr=(np.median(t)+2457000-2457389)/365.25; ra,dec=247.69814+7.7/3.6e6*yr/np.cos(np.radians(54.9)),54.90098-38.5/3.6e6*yr; tx,ty=map(float,w.all_world2pix(ra,dec,0)); yy,xx=np.indices(F.shape[1:]); k=np.abs(((t-T1)/P1+.5)%1-.5)>.05; k&=np.isfinite(F[:,int(round(ty)),int(round(tx))]); t,F=t[k],F[k]; c=np.exp(4j*np.pi*(t-T1)/Pc)
    def amp(sel):
        A=np.zeros(F.shape[1:]); Z=np.zeros(F.shape[1:],complex); d=np.floor((t[sel]-t[0])/1.0).astype(int)
        for i in range(max(0,int(ty)-3),min(F.shape[1],int(ty)+5)):
            for j in range(max(0,int(tx)-3),min(F.shape[2],int(tx)+5)):
                y=np.nan_to_num(F[sel,i,j]); n=np.bincount(d); y=y-(np.bincount(d,y)/np.maximum(n,1))[d]; Z[i,j]=2*np.mean(y*c[sel])
        p0=np.angle(Z[int(round(ty)),int(round(tx))]); return np.real(Z*np.exp(-1j*p0))
    D=amp(np.ones(len(t),bool)); p=prf(D,tx,ty,xx,yy); b=np.floor((t-t[0])/3.).astype(int); rng=np.random.default_rng(3); u=np.unique(b); BB=[]
    for _ in range(12): idx=np.concatenate([np.flatnonzero(b==z) for z in rng.choice(u,len(u))]); BB.append(prf(amp(idx),tx,ty,xx,yy)[:2])
    e=np.std(BB,0); cc=w.all_pix2world([[p[0],p[1]]],0)[0]; r.setdefault('contact',{})[s]=((cc[0]-ra)*np.cos(np.radians(dec))*3600,(cc[1]-dec)*3600,*(21*e)); print('S%d contact E %+.2f N %+.2f +- %.2f %.2f, width %.2f'%(s,*r['contact'][s],p[2]),flush=True)
diff(r,'pair 3.2 d','contact')
