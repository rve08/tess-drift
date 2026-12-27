import io,contextlib,csv
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/c557.py').read().split("if __name__=='__main__':")[0])
import glob
# response of the measured light centre to a true shift (aperture cuts off part of the star)
g1=[];g2=[]
for f in sorted(glob.glob('/home/claude/rv/et/lc/55746262/s*_SPOC.fits')):
    if 'TESS-SPOC' in f: continue
    d=fits.open(f)[1].data;k=np.isfinite(d['MOM_CENTR1']+d['POS_CORR1']+d['MOM_CENTR2']+d['POS_CORR2'])&(d['QUALITY']==0);t=d['TIME'][k];hp=lambda v:v-np.interp(t,t[::1],np.convolve(np.pad(v,360,'edge'),np.ones(721)/721,'valid'))
    for c,p,g in((d['MOM_CENTR1'][k],d['POS_CORR1'][k],g1),(d['MOM_CENTR2'][k],d['POS_CORR2'][k],g2)): a,b=hp(c.astype(float)),hp(p.astype(float));q=abs(b)<5*b.std();g.append((a[q]@b[q])/(b[q]@b[q]))
print('response factor: columns %.2f (%.2f..%.2f), rows %.2f (%.2f..%.2f)'%(np.median(g1),*np.percentile(g1,[16,84]),np.median(g2),*np.percentile(g2,[16,84])));gg=.5*(np.median(g1)+np.median(g2))
sh=.063  # share of the neighbour in TESS light, about halfway between G and RP
def shiftvec(T): O=pos(0,T);R=sky(np.c_[O[:,:2],O[:,4:6]]);return R[:,:2].mean(0)*1e3,O[:,1].mean(),R
v,dm,R=shiftvec(T0+.0077);print('mean light-centre shift in main dips (mas): %.1f E %.1f N, depth %.0f ppm'%(*v,dm*1e6))
rng=np.random.default_rng(0);C=[]
while len(C)<200:
    s=rng.uniform(.4,P-.4)
    if abs(s-P/2)<.4: continue
    C.append(shiftvec(T0+s)[0])
C=np.array(C);print('200 fake dip times: scatter %.2f E %.2f N, largest %.2f mas'%(*C.std(0),np.hypot(*C.T).max()))
for half,n,tt in((0,'main',T0+.0077),(.5,'second',T0-.0230)):
    O=pos(half,tt);S=sky(O);w=S[:,2]**2;m=np.average(S[:,:2],0,weights=w);bs=np.array([np.average(S[j,:2],0,weights=w[j]) for j in rng.integers(0,len(S),(1000,len(S)))]);e=bs.std(0);cen=nb*sh   # light centre lies this far from the bright star
    for g in(gg,1.): 
        p=m/g+cen;ee=e/g;print(n,'response %.2f: dipping star at %.2f+-%.2f E, %.2f+-%.2f N of the bright star | from neighbour %.2f" (%.1f sigma) | from bright star %.2f" (%.1f sigma)'%(g,p[0],ee[0],p[1],ee[1],np.hypot(*(p-nb)),np.sqrt((((p-nb)/ee)**2).sum()),np.hypot(*p),np.sqrt(((p/ee)**2).sum())))
# Gaia brightness of both stars
def gph(sid):
    R=[];f=open(f'astro/{sid}_EPOCH_PHOTOMETRY.csv');rd=csv.DictReader(f);cols=rd.fieldnames
    for q in rd:
        v=[]
        for b in('g','bp','rp'):
            for n in('_obs_time','_flux','_flux_error'):
                try:v.append(float(q[b+n]))
                except (ValueError,KeyError):v.append(np.nan)
        R.append(v)
    return np.array(R),cols
for lab,sid in(('neighbour','4761540214820969216'),('bright star','4761540210523636608')):
    A,cols=gph(sid)
    if lab=='neighbour': print(cols)
    print('\n',lab,'transits',len(A))
    for b,j in(('G',0),('BP',3),('RP',6)):
        t=A[:,j]-1802.5;f=A[:,j+1];k=np.isfinite(t+f)&(f>0);t,f,e=t[k],f[k],A[k,j+2]
        if len(t)<5: print(b,'only',len(t));continue
        x=(((t-T0-.0077)/P+.5)%1-.5)*P*24;y=(((t-T0+.0230)/P)%1-.5)*P*24;im=abs(x)<1.46;is_=abs(y)<1.44;o=~(im|is_);f=f/np.median(f[o]);sd=1.48*np.median(abs(f[o]-1))
        print(' ',b,'n',len(t),'scatter outside %.4f'%sd,'| main:',[(round(a,2),round(1-c,4)) for a,c in zip(x[im],f[im])],'| second:',[(round(a,2),round(1-c,4)) for a,c in zip(y[is_],f[is_])])
