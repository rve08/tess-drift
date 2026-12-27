from contact_pix import *
t,sky,f1,f,f2=np.loadtxt('contact_19.csv',skiprows=1,delimiter=',').T
x=t-1819.1611;sel=(abs(x)<2.7)&(abs(x)>.8)
A=np.c_[np.ones(len(t)),x,basis(t)]
z=solve(A[sel],f[sel]);w=A[:,2:]@z[2:]
for n in [13,17,20]:
 k=np.argsort(abs(x))[:n];k.sort()
 for deg in [1,2]:
    B=np.c_[np.vander(x[k],deg+1),w[k]]
    b=solve(B,f[k]);s=f[k]-B@b
    u=np.linalg.pinv(B)[-1]*s
    print(n,deg,'coef',b[-1],'3 point cluster se',max(np.linalg.norm(np.bincount((np.arange(n)+h)//3,weights=u)) for h in range(3))*np.sqrt(n/(n-B.shape[1])))
print('gap bottom',np.diff(t[abs(x)<.57]).max())
for s in [19,59]:
 t,sky,f1,f,f2=np.loadtxt(f'contact_{s}.csv',skiprows=1,delimiter=',').T
 keep=(abs(t-T)>.8)
 c=np.median(np.diff(t))
 high=f-median_filter(f,size=int(.6/c)//2*2+1)
 B=basis(t);keep&=abs(high)<6*mad(high[keep])
 z=solve(B[keep],high[keep]);print(s,'harmonics',np.hypot(z[:4],z[4:]))
 sm=median_filter(f,size=int(.28/c)//2*2+1)
 print('slow variation',np.percentile(sm[keep],[0,1,50,99,100]))
import xml.etree.ElementTree as ET
for r in ET.parse('../grok/cache/triple_eclipses_known/arxiv/triply_eclipsing.xml').findall('{*}entry'):
 print(r.findtext('{*}published')[:10],r.findtext('{*}title')[:80])
