#include <math.h>
#define PI 3.14159265358979
static double gx[24],gw[24];static int gi=0;
static void gl(void){int n=24;for(int i=0;i<n;i++){double z=cos(PI*(i+.75)/(n+.5)),pp;for(int it=0;it<50;it++){double p1=1,p2=0;for(int j=0;j<n;j++){double p3=p2;p2=p1;p1=((2*j+1)*z*p2-j*p3)/(j+1);}pp=n*(z*p1-p2)/(z*z-1);double dz=p1/pp;z-=dz;if(fabs(dz)<1e-14)break;}gx[i]=.5*(1-z);gw[i]=1/((1-z*z)*pp*pp);}gi=1;}
static double block(double rs,double ro,double d,double u1,double u2){if(d>=rs+ro)return 0;if(!gi)gl();double lo=fmax(0,d-ro),hi=fmin(rs,d+ro),s=0,full=0;
 if(ro>d){double c=fmin(rs,ro-d);for(int i=0;i<24;i++){double r=c*gx[i],mu=sqrt(fmax(0,1-r*r/(rs*rs)));full+=gw[i]*c*(1-u1*(1-mu)-u2*(1-mu)*(1-mu))*2*PI*r;}lo=c;}
 if(hi>lo)for(int i=0;i<24;i++){double th=.5*PI*gx[i],r=lo+(hi-lo)*(1-cos(2*th))/2,w=(hi-lo)*sin(2*th)*.5*PI*gw[i],mu=sqrt(fmax(0,1-r*r/(rs*rs))),c=(d*d+r*r-ro*ro)/(2*d*r);c=c>1?1:c<-1?-1:c;s+=w*(1-u1*(1-mu)-u2*(1-mu)*(1-mu))*2*r*acos(c);}
 return (full+s)/(PI*rs*rs*(1-u1/3-u2/6));}
// light lost (share of each star's own light) at orbital phase x (days from main eclipse /P); star 1 is behind at phase 0
void lost(int n,const double*x,double ci,double r1,double r2,double u1,double u2,int ns,double ex,double*o1,double*o2){for(int k=0;k<n;k++){double a=0,b=0;for(int j=0;j<ns;j++){double th=2*PI*(x[k]+ex*((j+.5)/ns-.5)),s=sin(th),c=cos(th),d=sqrt(s*s+c*c*ci*ci);if(c>0)a+=block(r1,r2,d,u1,u2);else b+=block(r2,r1,d,u1,u2);}o1[k]=a/ns;o2[k]=b/ns;}}
