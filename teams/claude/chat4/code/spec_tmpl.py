# Clean single-star comparison spectra (Gaia DR4 mean RVS spectra of nearby slowly turning dwarfs), processed exactly like the data.
import zipfile,csv,io,glob
from split import *
TEFF={'823773494718931968':3996,'4763897739549071744':4108,'6171492074455952128':4332,'5443805734115740672':4464,'5970189332424492160':4491,'2917816891884728064':4654,'3852570413083923072':4912,'4703237305087371392':5182,'1924565641226494720':5484,'5662753236899692032':5526,'3313689422030650496':5787,'6421555485729063424':5854,'3312709379213017728':6253,'4922906809055232640':6587}
def templates():
    o={}; tap=np.ones(N); r=.5-.5*np.cos(np.pi*(np.arange(40)+.5)/40); tap[:40]=r; tap[-40:]=r[::-1]
    for f in sorted(glob.glob('/home/claude/work/sp/tpl/[b-f].bin')):
        z=zipfile.ZipFile(f)
        for n in z.namelist():
            R=list(csv.DictReader(io.TextIOWrapper(z.open(n)))); sid=R[0]['source_id']; W=np.array([float(x['wavelength']) for x in R]); g=np.array([float(x['flux'] or 'nan') for x in R]); ok=np.isfinite(g); y=CubicSpline(W[ok],g[ok])(WL)
            b=np.ones(N,bool); x=(X-X.mean())*1e2
            for _ in range(8): c=np.polyfit(x[b],y[b],3); q=np.polyval(c,x); rr=y-q; s=np.std(rr[b]); b=(rr>-1.*s)&(rr<3*s)
            o[TEFF[sid]]=((y/q-1)*tap,np.fft.rfft((y/q-1)*tap)[SMIN:SMAX])
    return dict(sorted(o.items()))
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    T=templates(); f=plt.figure(figsize=(16,13))
    for i,(t,(y,F)) in enumerate(T.items()): plt.plot(WL,y+i*.35,lw=.8); plt.text(846.4,i*.35+.05,str(t)); ew=-np.sum(y[(WL>853.4)&(WL<855.5)])*np.mean(np.diff(WL))*10; print(t,'EW of 8542 line %.2f A, min %.2f'%(ew,y.min()))
    plt.xlim(846,870); plt.tight_layout(); plt.savefig('tmpl.png',dpi=50)
