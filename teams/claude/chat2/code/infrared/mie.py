
import numpy as np
def qext(x,m):
    """extinction efficiency of a sphere (Bohren & Huffman)"""
    n=int(x+4*x**(1/3)+2);mx=m*x;N=int(max(n,abs(mx))+16);D=np.zeros(N+1,complex)
    for k in range(N,0,-1): D[k-1]=k/mx-1/(D[k]+k/mx)
    p0,p1=np.cos(x),np.sin(x);c0,c1=-np.sin(x),np.cos(x);x0=complex(p1,-c1);s=0
    for k in range(1,n+1):
        p=(2*k-1)*p1/x-p0;c=(2*k-1)*c1/x-c0;xi=complex(p,-c);a=((D[k]/m+k/x)*p-p1)/((D[k]/m+k/x)*xi-complex(p1,-c1));b=((D[k]*m+k/x)*p-p1)/((D[k]*m+k/x)*xi-complex(p1,-c1));s+=(2*k+1)*(a+b).real;p0,p1,c0,c1=p1,p,c1,c
    return 2*s/x/x
# refractive index at 0.55, 3.35, 4.6 micron. Rounded values of the kind used for "astronomical silicate" and amorphous carbon.
M=dict(silicate=(1.70+.03j,1.64+.012j,1.60+.02j),carbon=(1.95+.65j,2.9+1.1j,3.2+1.3j));L=(.55,3.35,4.6)
def Q(kind,a): return [qext(2*np.pi*a/l,m) for l,m in zip(L,M[kind])]
