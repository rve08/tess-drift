"""two discs crossing: which single thing changed between the sectors? crossing height (tipping), other light, or size"""
from dep2 import *
import ctypes,subprocess
C=r'''
#include <math.h>
// light of star 1 (radius r1, linear limb darkening u) hidden by a disc r2 at distance d; share of star 1's light
static double hid(double r1,double r2,double u,double d){ if(d>=r1+r2) return 0; int n=60; double s=0,tot=M_PI*r1*r1*(1-u/3);
 for(int i=0;i<n;i++){ double a=(i+.5)/n, r=r1*sin(a*M_PI/2), dr=r1*cos(a*M_PI/2)*M_PI/2/n, mu=sqrt(1-(r/r1)*(r/r1)),I=1-u*(1-mu),f; if(d+r<=r2) f=1; else if(d>=r+r2||r>=d+r2) f=0; else {double c=(d*d+r*r-r2*r2)/(2*d*r); if(c>1)c=1; if(c<-1)c=-1; f=acos(c)/M_PI;} s+=2*M_PI*r*dr*I*f;} return s/tot; }
void curve(int n,const double*x,double r1,double r2,double u,double b,double*o){ for(int i=0;i<n;i++) o[i]=hid(r1,r2,u,sqrt(b*b+x[i]*x[i])); }
'''
so=D+'libdisc_.so'
if not os.path.exists(so): open(D+'disc.c','w').write(C);subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',so,D+'disc.c','-lm'],check=True)
lib=ctypes.CDLL(so);A=np.ctypeslib.ndpointer(np.float64,flags='C');lib.curve.argtypes=[ctypes.c_int,A]+[ctypes.c_double]*4+[A]
def cur(x,r1,r2,u,b):
    o=np.empty(len(x));lib.curve(len(x),np.ascontiguousarray(x,float),r1,r2,u,b,o);return o
class Fit:
    """folded, binned eclipses of every sector; round orbit unless the second eclipse says otherwise (own middle and own height)"""
    def __init__(s,key,srcs='S',nb=60,only=None):
        T_=Two(key);T_.master();s.T=T_;s.P=P=T_.P;s.sec=[];s.key=key
        st=json.load(open(D+'study.json')).get(key) or json.load(open(D+'st1.json')).get(key) or json.load(open(D+'st2.json')).get(key);R={(r['sector'],r['src']):r for r in st['rows']}
        for k,(t,m,c,te) in T_.d.items():
            if k[1] not in srcs or k not in R or (only and k[0] not in only): continue
            r=R[k];e=[]
            for i in(0,1):
                q=r.get(f'e{i+1}')
                if not q or not(.3<q['s']<3): e.append(None);continue
                ph=((t/P-T_.cen[i]-q['sh']*T_.half[i]+.5)%1-.5);j=abs(ph)<1.75*T_.half[i]
                # per crossing: line through the light next to it, in flux
                f=10**(-.4*m);y=np.full(len(t),np.nan);cyc=np.floor(t/P-T_.cen[i]-q['sh']*T_.half[i]+.5)
                for v in np.unique(cyc[j]):
                    z=j&(cyc==v);o=z&(abs(ph)>1.12*T_.half[i])
                    if o.sum()<4 or (ph[o]<0).sum()<1 or (ph[o]>0).sum()<1: continue
                    y[z]=f[z]/np.polyval(np.polyfit(ph[o],f[o],1),ph[z])
                j=np.isfinite(y)&(abs(ph)<1.5*T_.half[i]);h=T_.half[i];b=np.floor((ph[j]/h+1.5)/3*nb).astype(int).clip(0,nb-1);x=[];v=[];er=[]
                for u in range(nb):
                    w=b==u
                    if w.sum()>=2: x.append(ph[j][w].mean());v.append(np.median(y[j][w]));er.append(max(1.25*1.4826*np.median(abs(y[j][w]-np.median(y[j][w])))/np.sqrt(w.sum()),2e-5))
                e.append((np.array(x),np.array(v),np.array(er)))
            s.sec.append((k,r['yr'],te,e))
        s.sec.sort(key=lambda v:v[1])
    def model(s,i,x,te,p):
        """p: r1,r2 (in units of the orbit), u, b1, b2, L1, L2 (shares of the light), stretch of the second eclipse's speed, dx"""
        r1,r2,u,b1,b2,L1,L2,v2,dx1,dx2=p;n=max(1,int(np.ceil(te/300)));o=0
        for k in range(n):
            d=((k+.5)/n-.5)*te/86400/s.P;X=np.sin(2*np.pi*(x+d-(dx1 if i==0 else dx2)*1e-3))*(1 if i==0 else v2);o=o+(1-L1*cur(X,r1,r2,u,b1) if i==0 else 1-L2*cur(X,r2,r1,u,b2))
        return o/n
