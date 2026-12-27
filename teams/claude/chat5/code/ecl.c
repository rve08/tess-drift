// fraction of a linearly+quadratically limb-darkened star's light blocked by an opaque disc of radius k (units of the star's radius) at centre distance z
#include <math.h>
#define N 160
void blocked(int n,const double*z,double k,double u1,double u2,double*out){
  double r[N],w[N];double norm=1-u1/3-u2/6;                      // integral of I(r) 2 r dr
  for(int i=0;i<N;i++){double s=(i+.5)/N;r[i]=sin(s*M_PI/2);double mu=sqrt(1-r[i]*r[i]);w[i]=(1-u1*(1-mu)-u2*(1-mu)*(1-mu))*2*r[i]*(M_PI/2/N)*mu;}
  for(int j=0;j<n;j++){double Z=fabs(z[j]),s=0;if(Z<1+k)for(int i=0;i<N;i++){double f;if(r[i]+Z<=k)f=1;else if(fabs(r[i]-Z)>=k)f=0;else{double c=(r[i]*r[i]+Z*Z-k*k)/(2*r[i]*Z);if(c>1)c=1;if(c<-1)c=-1;f=acos(c)/M_PI;}s+=w[i]*f;}out[j]=s/norm;}}
