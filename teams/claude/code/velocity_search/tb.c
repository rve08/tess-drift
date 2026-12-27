/* three stars, Newtonian, 6th-order symmetric composition of leapfrog (Yoshida). Units: Suns, AU, days. z = away from us, x,y = sky.
   gives times when stars 1,2 are closest on the sky (kind 0: star 1 behind, 1: star 2 behind), with light travel, and the pair-centre speed at given times */
#include <math.h>
#define GM 2.959122082855911e-4
#define CL 173.1446326846693
static double M[3];
static void acc(double x[3][3], double a[3][3]){int i,j,k;for(i=0;i<3;i++)for(k=0;k<3;k++)a[i][k]=0;for(i=0;i<3;i++)for(j=i+1;j<3;j++){double d[3],r2=0;for(k=0;k<3;k++){d[k]=x[j][k]-x[i][k];r2+=d[k]*d[k];}double f=GM/(r2*sqrt(r2));for(k=0;k<3;k++){a[i][k]+=f*M[j]*d[k];a[j][k]-=f*M[i]*d[k];}}}
static const double w[4]={-0.117767998417887e1,0.235573213359357e0,0.784513610477560e0,0.0};
static void step(double x[3][3],double v[3][3],double h){double c[7];double w0=1-2*(w[0]+w[1]+w[2]);c[0]=c[6]=w[2];c[1]=c[5]=w[1];c[2]=c[4]=w[0];c[3]=w0;double a[3][3];for(int s=0;s<7;s++){double q=c[s]*h;for(int i=0;i<3;i++)for(int k=0;k<3;k++)x[i][k]+=.5*q*v[i][k];acc(x,a);for(int i=0;i<3;i++)for(int k=0;k<3;k++){v[i][k]+=q*a[i][k];x[i][k]+=.5*q*v[i][k];}}}
static double gf(double x[3][3],double v[3][3]){return (x[1][0]-x[0][0])*(v[1][0]-v[0][0])+(x[1][1]-x[0][1])*(v[1][1]-v[0][1]);}
/* xv: start state 18 numbers at t0; run to t1 with step h (sign = direction). ecl: rows t_obs, kind, sep(AU), t, sep13, sep23 ; rv: speeds AU/day of pair centre at trv (sorted in run direction) */
int run(const double *m,const double *xv,double t0,double t1,double h,double *ecl,int nmax,const double *trv,double *orv,int nrv,double *ter,int *nter){
 double x[3][3],v[3][3];int i,k,n=0,ir=0,nt=0;for(i=0;i<3;i++)M[i]=m[i];for(i=0;i<3;i++)for(k=0;k<3;k++){x[i][k]=xv[3*i+k];v[i][k]=xv[9+3*i+k];}
 double t=t0,g0=gf(x,v);double b0=0;int sgn=h>0?1:-1;double pX=0;
 while((t1-t)*sgn>0){double x0[3][3],v0[3][3];for(i=0;i<3;i++)for(k=0;k<3;k++){x0[i][k]=x[i][k];v0[i][k]=v[i][k];}
  while(ir<nrv&&(trv[ir]-t)*sgn<=h*sgn&&(trv[ir]-t)*sgn>=0){double xx[3][3],vv[3][3];for(i=0;i<3;i++)for(k=0;k<3;k++){xx[i][k]=x0[i][k];vv[i][k]=v0[i][k];}step(xx,vv,trv[ir]-t);orv[ir]=(M[0]*vv[0][2]+M[1]*vv[1][2])/(M[0]+M[1]);ir++;}
  step(x,v,h);double g1=gf(x,v);
  if((g1-g0)*sgn>0&&g0*sgn<0&&g1*sgn>=0){double s=h*(-g0)/(g1-g0);double xx[3][3],vv[3][3];for(int it=0;it<6;it++){for(i=0;i<3;i++)for(k=0;k<3;k++){xx[i][k]=x0[i][k];vv[i][k]=v0[i][k];}step(xx,vv,s);double g=gf(xx,vv);double e=1e-5,x2[3][3],v2[3][3];for(i=0;i<3;i++)for(k=0;k<3;k++){x2[i][k]=xx[i][k];v2[i][k]=vv[i][k];}step(x2,v2,e);double d=(gf(x2,v2)-g)/e;s-=g/d;if(fabs(g/d)<1e-9)break;}
   for(i=0;i<3;i++)for(k=0;k<3;k++){xx[i][k]=x0[i][k];vv[i][k]=v0[i][k];}step(xx,vv,s);
   if(n<nmax){double zb=(M[0]*xx[0][2]+M[1]*xx[1][2])/(M[0]+M[1]);double dx=xx[1][0]-xx[0][0],dy=xx[1][1]-xx[0][1];ecl[6*n]=t+s+zb/CL;ecl[6*n+1]=xx[0][2]>xx[1][2]?0:1;ecl[6*n+2]=sqrt(dx*dx+dy*dy);ecl[6*n+3]=t+s;ecl[6*n+4]=hypot(xx[2][0]-xx[0][0],xx[2][1]-xx[0][1]);ecl[6*n+5]=hypot(xx[2][0]-xx[1][0],xx[2][1]-xx[1][1]);n++;}}
  /* third star near the pair on the sky: x of star 3 against the pair centre changes sign */
  {double cx=(M[0]*x[0][0]+M[1]*x[1][0])/(M[0]+M[1]),X=x[2][0]-cx;if(pX*X<0&&nt<200){ter[2*nt]=t;ter[2*nt+1]=x[2][2]>(M[0]*x[0][2]+M[1]*x[1][2])/(M[0]+M[1])?1:0;nt++;}pX=X;}
  g0=g1;t+=h;}
 *nter=nt;return n;}
