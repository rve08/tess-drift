// light of a limb-darkened star behind soft-edged structures. All lengths in solar radii.
#include <math.h>
#include <stdlib.h>
static double L(double x){return x>35?1.:x<-35?0.:1./(1.+exp(-x));}
static int NP=0;static double PX[400],PY[400],PW[400];
void setup(double u){NP=0;double s=0;int nr=6;for(int i=0;i<nr;i++){double r=(i+.5)/nr;int m=6*i+4;double mu=sqrt(1-r*r),w=(1-u*(1-mu))*r/nr/m;for(int j=0;j<m;j++){double a=2*M_PI*(j+.5*(i%2)+.13)/m;PX[NP]=r*cos(a);PY[NP]=r*sin(a);PW[NP++]=w;s+=w;}}for(int i=0;i<NP;i++)PW[i]/=s;}
int npts(){return NP;}
// flat disc or ring at the origin; star centre at X,Y. par: R,q,theta,tau0,s,Rin(<0 = none)
void ring(int n,const double*X,const double*Y,double R1,const double*p,double*F){double R=p[0],q=p[1],c=cos(p[2]),s=sin(p[2]),t0=p[3],w=p[4],Ri=p[5],m=R+R1+12*w;
 for(int i=0;i<n;i++){if(fabs(X[i])>m||fabs(Y[i])>m){F[i]=1;continue;}double f=0;for(int k=0;k<NP;k++){double x=X[i]+R1*PX[k],y=Y[i]+R1*PY[k],a=x*c+y*s,b=(-x*s+y*c)/q,r=sqrt(a*a+b*b),t=t0*L((R-r)/w);if(Ri>0)t*=L((r-Ri)/w);f+=PW[k]*exp(-t);}F[i]=f;}}
// band: tau = t0*L((h-h1)/s1)*L((h2-h)/s2), h = star position along direction (cx,cy)
void band(int n,const double*X,const double*Y,double R1,double cx,double cy,const double*p,const double*dh,double*F){
 for(int i=0;i<n;i++){double f=0,h0=X[i]*cx+Y[i]*cy-dh[i];for(int k=0;k<NP;k++){double h=h0+R1*PX[k];double t=p[2]*L((h-p[0])/p[1]);if(p[4]>0)t*=L((p[3]-h)/p[4]);f+=PW[k]*exp(-t);}F[i]=f;}}
// Kepler: cos E - e, sqrt(1-e2) sin E
void kep(int n,const double*t,double P,double e,double Tp,double*X,double*Y){double b=sqrt(1-e*e);for(int i=0;i<n;i++){double M=fmod((t[i]-Tp)/P,1.);if(M<0)M+=1;M*=2*M_PI;double E=M+e*sin(M);for(int k=0;k<30;k++){double d=(E-e*sin(E)-M)/(1-e*cos(E));E-=d;if(fabs(d)<1e-10)break;}X[i]=cos(E)-e;Y[i]=b*sin(E);}}
// tail behind the companion: D = days since the companion passed, v in solar radii per day
// p: t0,sf,Lt,f ; nc clumps of (t,c,a,b). cover fraction f (0..1) shifted per point by df (logit)
void tail(int n,const double*D,double R1,double v,const double*p,int nc,const double*df,double*F){double lo=log(p[3]/(1-p[3]));
 for(int i=0;i<n;i++){double f=0;for(int k=0;k<NP;k++){double d=D[i]+R1*PX[k]/v;double t=p[0]*L(d/p[1]);if(d>0)t*=exp(-d/p[2]);for(int j=0;j<nc;j++){const double*c=p+4+4*j;double u=d-c[1];t+=c[0]*exp(u<0?u/c[2]:-u/c[3]);}if(p[3]>.995)t*=exp(df[i]);f+=PW[k]*(1-exp(-t));}F[i]=p[3]>.995?1-f:1-f/(1+exp(-lo-df[i]));}}
