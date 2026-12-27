#include <math.h>
#include <string.h>
// grid over (P,e,tp): chi2 of separate linear fits. data already projected & weighted. Q: n x k orthonormal (row major)
static double kepE(double M,double e){M=fmod(M,2*M_PI);if(M<0)M+=2*M_PI;double E=M+0.85*e*(sin(M)>=0?1:-1);for(int i=0;i<12;i++){double s=sin(E),c=cos(E),f=E-e*s-M,d=f/(1-e*c);E-=d;if(fabs(d)<1e-9)break;}return E;}
void kepv(int n,const double*M,double e,double*E){for(int i=0;i<n;i++)E[i]=kepE(M[i],e);}
static double solve(int n,int m,double*C,const double*z,int k,const double*Q){ // project cols then gram-schmidt gain
  double g=0;static double zz[4000];memcpy(zz,z,n*sizeof(double));
  for(int j=0;j<m;j++){double*c=C+j*n;double n0=0;for(int i=0;i<n;i++)n0+=c[i]*c[i];
    for(int q=0;q<k;q++){double d=0;for(int i=0;i<n;i++)d+=Q[i*k+q]*c[i];for(int i=0;i<n;i++)c[i]-=d*Q[i*k+q];}
    for(int l=0;l<j;l++){double*b=C+l*n;double d=0;for(int i=0;i<n;i++)d+=b[i]*c[i];for(int i=0;i<n;i++)c[i]-=d*b[i];}
    double s=0;for(int i=0;i<n;i++)s+=c[i]*c[i];if(s<1e-9*n0){memset(c,0,n*sizeof(double));continue;}s=1/sqrt(s);double d=0;for(int i=0;i<n;i++){c[i]*=s;d+=c[i]*zz[i];}g+=d*d;}
  double t=0;for(int i=0;i<n;i++)t+=z[i]*z[i];return t-g;}
void grid(int nt,const double*t,const double*wt,const double*zt,int kt,const double*Qt,int nv,const double*v,const double*wv,const double*zv,int kv,const double*Qv,
 int np,const double*p,const double*wp,const double*zp,int kp,const double*Qp,const double*sn,const double*cs,int ng,const double*G,double*out){
  static double C[16000];
  for(int g=0;g<ng;g++){double P=G[3*g],e=G[3*g+1],T=G[3*g+2],k=2*M_PI/P,b=sqrt(1-e*e);
    for(int i=0;i<nt;i++){double E=kepE(k*(t[i]-T),e);C[i]=(cos(E)-e)*wt[i];C[nt+i]=b*sin(E)*wt[i];}out[3*g]=solve(nt,2,C,zt,kt,Qt);
    if(nv){for(int i=0;i<nv;i++){double E=kepE(k*(v[i]-T),e),d=1-e*cos(E);C[i]=-sin(E)/d*wv[i];C[nv+i]=b*cos(E)/d*wv[i];}out[3*g+1]=solve(nv,2,C,zv,kv,Qv);}else out[3*g+1]=0;
    for(int i=0;i<np;i++){double E=kepE(k*(p[i]-T),e),x=(cos(E)-e)*wp[i],y=b*sin(E)*wp[i];C[i]=x*sn[i];C[np+i]=x*cs[i];C[2*np+i]=y*sn[i];C[3*np+i]=y*cs[i];}out[3*g+2]=solve(np,4,C,zp,kp,Qp);}}
