// one outer body on one orbit: weight fixed by the measured turning; chi2 against Gaia's single positions and the mean eclipse clock
#include <math.h>
#include <string.h>
#define PI 3.14159265358979323846
typedef struct{double p[3],q[3];} fr;
static double kep(double M,double e){M=fmod(M,2*PI);if(M>PI)M-=2*PI;if(M<-PI)M+=2*PI;double E=e<.8?M:(M>0?PI:-PI)*.9+M*.1;for(int i=0;i<40;i++){double f=E-e*sin(E)-M,g=1-e*cos(E),d=f/g;if(d>1)d=1;if(d<-1)d=-1;E-=d;if(fabs(d)<1e-9)break;}return E;}
// par per draw: lnP3(d) e3 cosi3 w3 Om3 M0 Omin q(M2/M1) turning(rad per lap) dark ; out per draw: chi2 pos, chi2 clock (with own model noise), mu, M3, a3(AU), g, light share, smax
int run(long n,const double*par,double Pin,double ein,double win,double M1,double plx,
 int ng,const double*tg,const double*sn,const double*cs,const double*yg,const double*wg,int kg,const double*Qg,
 int nc,const double*tc,const double*yc,const double*wc,int kc,const double*Qc,double tref,int nk,const double*tk,double mmax,double mdark,double*out){
 #pragma omp parallel for schedule(dynamic,256)
 for(long i=0;i<n;i++){const double*p=par+10*i;double*o=out+9*i;double P=exp(p[0]),e=p[1],ci=p[2],w=p[3],Om=p[4],M0=p[5],Oi=p[6],q=p[7],tw=p[8];int dark=p[9]>.5;
  for(int k=0;k<9;k++)o[k]=NAN;
  double M12=M1*(1+q),si=sqrt(fmax(0,1-ci*ci)),cw=cos(w),sw=sin(w),cO=cos(Om),sO=sin(Om);
  double A[3]={cw*cO-sw*sO*ci,cw*sO+sw*cO*ci,sw*si},B[3]={-sw*cO-cw*sO*ci,-sw*sO+cw*cO*ci,cw*si}; // N E Z of the PAIR about the common centre, in units of its own axis
  double u=2*PI/P,b=sqrt(1-e*e);
  // turning per lap for mu=1, tidal field of the body averaged over the time that TESS saw
  double N[3]={cos(Oi),sin(Oi),0},E1[3],Q1[3];for(int k=0;k<3;k++){double z=k==2;E1[k]=cos(win)*N[k]+sin(win)*z;Q1[k]=-sin(win)*N[k]+cos(win)*z;}
  double S=0;for(int k=0;k<nk;k++){double E=kep(M0+u*(tk[k]-tref),e),x=cos(E)-e,y=b*sin(E),r=1-e*cos(E),ue=0,uq=0;for(int j=0;j<3;j++){double v=(A[j]*x+B[j]*y)/r;ue+=v*E1[j];uq+=v*Q1[j];}S+=(4*ue*ue-uq*uq-1)/(r*r*r);}
  S/=nk;double f=1.5*sqrt(1-ein*ein)*S*(Pin/P)*(Pin/P)*2*PI;   // per lap, times mu
  double mu=tw<0?-tw:tw/fabs(f);if(!(mu<.75))continue;
  double M3=M12*mu/(1-mu);if(M3>(dark?mdark:mmax)*(dark?1:M1))continue;
  double a3=cbrt((M12+M3)*pow(P/365.25,2)),ain=cbrt(M12*pow(Pin/365.25,2));if(a3*(1-e)<4*ain)continue;
  #define L(m) ((m)>.45?pow(m,4.5):.0275*pow((m)/.45,3.4+3*(.45-(m))))
  double l12=L(M1)+L(M1*q),l3=dark?0:L(M3);l3=l3/(l12+l3);double am=a3*mu,pc=1-l3/mu;
  double c2=0,pr[32];memset(pr,0,sizeof pr);
  if(ng){double s=am*pc*plx;for(int k=0;k<ng;k++){double E=kep(M0+u*(tg[k]-tref),e),x=cos(E)-e,y=b*sin(E);double v=(yg[k]-s*((A[1]*x+B[1]*y)*sn[k]+(A[0]*x+B[0]*y)*cs[k]))*wg[k];c2+=v*v;for(int j=0;j<kg;j++)pr[j]+=v*Qg[k*kg+j];}for(int j=0;j<kg;j++)c2-=pr[j]*pr[j];}
  o[0]=c2;c2=0;memset(pr,0,sizeof pr);
  // three-body timing effect of the size Pin^2/P3: the part from the stretch of the outer orbit is computed, the rest is counted as extra noise
  double dy=mu*Pin*Pin/P/(2*PI)*pow(1-e*e,-1.5);
  if(nc){double s=am*499.004784;for(int k=0;k<nc;k++){double E=kep(M0+u*(tc[k]-tref),e),x=cos(E)-e,y=b*sin(E);double v=(yc[k]-s*(A[2]*x+B[2]*y))*wc[k];c2+=v*v;for(int j=0;j<kc;j++)pr[j]+=v*Qc[k*kc+j];}for(int j=0;j<kc;j++)c2-=pr[j]*pr[j];}
  o[1]=c2;o[2]=mu;o[3]=M3;o[4]=a3;o[5]=tw<0?f*mu:S*pow(1-e*e,1.5)*2;o[6]=l3;o[7]=am*fabs(pc)*plx;o[8]=dy*86400*(.5*e+ein);
 }
 return 0;}
