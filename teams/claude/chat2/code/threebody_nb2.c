// 3-body integrator (Yoshida 8th order, KDK), dense output by quintic Hermite; events and RVs. units Msun, day, Rsun
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define TAU 6.283185307179586
static const double G=2942.2062;   // Rsun^3/(Msun day^2)
static const double CL=37230.44;   // c in Rsun/day  (299792.458*86400/695700)
#define NMAX 90000
typedef struct{double t0,h;int n;double (*x)[9],(*v)[9],(*a)[9];}Tr;
static double X1[2][NMAX][9],V1[2][NMAX][9],A1[2][NMAX][9];static Tr T[2];static double M[3];
static void acc(const double*x,double*a){double r[3][3],d3[3];int I[3]={0,0,1},J[3]={1,2,2};memset(a,0,72);
 for(int p=0;p<3;p++){double d=0;for(int k=0;k<3;k++){r[p][k]=x[3*J[p]+k]-x[3*I[p]+k];d+=r[p][k]*r[p][k];}d3[p]=G/(d*sqrt(d));
  for(int k=0;k<3;k++){a[3*I[p]+k]+=M[J[p]]*d3[p]*r[p][k];a[3*J[p]+k]-=M[I[p]]*d3[p]*r[p][k];}}}
static const double W[8]={0.74167036435061295344822780,-0.40910082580003159399730010,0.19075471029623837995387626,-0.57386247111608226665638773,0.29906418130365592384446354,0.33462491824529818378495798,0.31529309239676659663205666,-0.79688793935291635401978884};
static void integ(int k,double t0,const double*x0,const double*v0,double h,double tend){int n=(int)ceil(fabs((tend-t0)/h))+2;if(n>NMAX-1)n=NMAX-1;T[k].t0=t0;T[k].h=h;T[k].n=n;T[k].x=X1[k];T[k].v=V1[k];T[k].a=A1[k];
 double x[9],v[9],a[9];memcpy(x,x0,72);memcpy(v,v0,72);acc(x,a);
 for(int s=0;;s++){memcpy(X1[k][s],x,72);memcpy(V1[k][s],v,72);memcpy(A1[k][s],a,72);if(s==n)break;
  for(int q=0;q<15;q++){double c=W[q<8?q:14-q]*h;for(int i=0;i<9;i++)v[i]+=.5*c*a[i];for(int i=0;i<9;i++)x[i]+=c*v[i];acc(x,a);for(int i=0;i<9;i++)v[i]+=.5*c*a[i];}}}
static void state(double t,double*x,double*v){Tr*q=&T[t>=T[0].t0?0:1];double u=(t-q->t0)/q->h;int i=(int)u;if(i<0)i=0;if(i>q->n-1)i=q->n-1;double h=q->h,s=u-i;double s2=s*s,s3=s2*s,s4=s3*s,s5=s4*s;
 double h0=1-10*s3+15*s4-6*s5,h1=s-6*s3+8*s4-3*s5,h2=.5*(s2-3*s3+3*s4-s5),h3=10*s3-15*s4+6*s5,h4=-4*s3+7*s4-3*s5,h5=.5*(s3-2*s4+s5);
 double d0=(-30*s2+60*s3-30*s4)/h,d1=1-18*s2+32*s3-15*s4,d2=.5*h*(2*s-9*s2+12*s3-5*s4),d4=-12*s2+28*s3-15*s4,d5=.5*h*(3*s2-8*s3+5*s4);
 for(int k=0;k<9;k++){double a=q->x[i][k],b=q->x[i+1][k],va=q->v[i][k],vb=q->v[i+1][k],aa=q->a[i][k],ab=q->a[i+1][k];
  x[k]=h0*a+h1*h*va+h2*h*h*aa+h3*b+h4*h*vb+h5*h*h*ab;v[k]=d0*(a-b)+d1*va+d2*aa+d4*vb+d5*ab;}}
// observed positions with light travel time (z towards observer): t_e = t + z/c
void obs(double t,double*xo,double*vo){double x[9],v[9];state(t,x,v);for(int b=0;b<3;b++){double te=t+x[3*b+2]/CL;double y[9],w[9];state(te,y,w);te=t+y[3*b+2]/CL;state(te,y,w);for(int k=0;k<3;k++){xo[3*b+k]=y[3*b+k];vo[3*b+k]=w[3*b+k];}}}
static double kep(double Ma,double e){double E=Ma+e*sin(Ma);for(int i=0;i<30;i++){double d=(E-e*sin(E)-Ma)/(1-e*cos(E));E-=d;if(fabs(d)<1e-14)break;}return E;}
static void orb(double mt,double P,double Tc,double h,double k,double inc,double Om,double t,double*r,double*v){double e=hypot(h,k),w=atan2(k,h);if(e<1e-9){e=1e-9;w=0;}
 double fc=TAU/4-w,Ec=2*atan2(sqrt(1-e)*sin(fc/2),sqrt(1+e)*cos(fc/2)),Mc=Ec-e*sin(Ec);double Ma=TAU*(t-Tc)/P+Mc;Ma-=TAU*floor(Ma/TAU);double E=kep(Ma,e);
 double n=TAU/P,a=cbrt(G*mt/(n*n));double X=a*(cos(E)-e),Y=a*sqrt(1-e*e)*sin(E),ed=n/(1-e*cos(E)),VX=-a*sin(E)*ed,VY=a*sqrt(1-e*e)*cos(E)*ed;
 double cw=cos(w),sw=sin(w),ci=cos(inc),si=sin(inc),cO=cos(Om),sO=sin(Om);double p=X*cw-Y*sw,q=X*sw+Y*cw,pv=VX*cw-VY*sw,qv=VX*sw+VY*cw;
 r[0]=cO*p-sO*q*ci;r[1]=sO*p+cO*q*ci;r[2]=q*si;v[0]=cO*pv-sO*qv*ci;v[1]=sO*pv+cO*qv*ci;v[2]=qv*si;}
// p: mA mB mC | P1 Tc1 h1 k1 i1 | P2 Tc2 h2 k2 i2 dOm ; elements osculating at tref
void setup(const double*p,double tref,double tmin,double tmax,double h){for(int i=0;i<3;i++)M[i]=p[i];double r1[3],v1[3],r2[3],v2[3];double mab=M[0]+M[1],mt=mab+M[2];orb(mab,p[3],p[4],p[5],p[6],p[7],0,tref,r1,v1);orb(mt,p[8],p[9],p[10],p[11],p[12],p[13],tref,r2,v2);
 double x[9],v[9];for(int k=0;k<3;k++){double c=-M[2]/mt*r2[k],cv=-M[2]/mt*v2[k];x[k]=c-M[1]/mab*r1[k];x[3+k]=c+M[0]/mab*r1[k];x[6+k]=mab/mt*r2[k];v[k]=cv-M[1]/mab*v1[k];v[3+k]=cv+M[0]/mab*v1[k];v[6+k]=mab/mt*v2[k];}
 integ(0,tref,x,v,h,tmax);integ(1,tref,x,v,-h,tmin);}
// event: min projected separation of bodies i,j near t (within +-win). out: t,b,vsky,dz(j-i)
void event(int i,int j,double t,double win,double*o){double best=1e99,tb=t;double x[9],v[9];int n=(int)(win/.06)+1;for(int s=-n;s<=n;s++){double u=t+s*win/n;obs(u,x,v);double dx=x[3*j]-x[3*i],dy=x[3*j+1]-x[3*i+1],d=dx*dx+dy*dy;if((x[3*j+2]-x[3*i+2])*o[3]<0)d+=1e9;if(d<best){best=d;tb=u;}}
 for(int s=0;s<8;s++){obs(tb,x,v);double dx=x[3*j]-x[3*i],dy=x[3*j+1]-x[3*i+1],vx=v[3*j]-v[3*i],vy=v[3*j+1]-v[3*i+1];double st=-(dx*vx+dy*vy)/(vx*vx+vy*vy);if(st>.1)st=.1;if(st<-.1)st=-.1;tb+=st;if(fabs(st)<1e-8)break;}
 obs(tb,x,v);double dx=x[3*j]-x[3*i],dy=x[3*j+1]-x[3*i+1];o[0]=tb;o[1]=hypot(dx,dy);o[2]=hypot(v[3*j]-v[3*i],v[3*j+1]-v[3*i+1]);o[3]=x[3*j+2]-x[3*i+2];o[4]=dy;}
void events(int n,const int*I,const int*J,const double*t,const double*win,const double*sg,double*o){for(int k=0;k<n;k++){o[5*k+3]=sg[k];event(I[k],J[k],t[k],win[k],o+5*k);}}
void rvs(int n,const double*t,int b,double*o){double x[9],v[9];for(int k=0;k<n;k++){obs(t[k],x,v);o[k]=-v[3*b+2]*695700./86400.;}}
void positions(int n,const double*t,double*o){double v[9];for(int k=0;k<n;k++)obs(t[k],o+9*k,v);}

// blocked flux fraction of a limb-darkened disc (radius rs, quadratic u1,u2) by a dark disc ro at distance d
static double gx[24],gw[24];static int gi=0;
static void gl(void){int n=24;for(int i=0;i<n;i++){double z=cos(3.14159265358979*(i+.75)/(n+.5)),pp;for(int it=0;it<50;it++){double p1=1,p2=0;for(int j=0;j<n;j++){double p3=p2;p2=p1;p1=((2*j+1)*z*p2-j*p3)/(j+1);}pp=n*(z*p1-p2)/(z*z-1);double dz=p1/pp;z-=dz;if(fabs(dz)<1e-14)break;}gx[i]=.5*(1-z);gw[i]=1/((1-z*z)*pp*pp);}gi=1;}
static double block(double rs,double ro,double d,double u1,double u2){if(d>=rs+ro)return 0;if(!gi)gl();
 double lo=fmax(0,d-ro),hi=fmin(rs,d+ro),s=0;double full=0;
 if(ro>d){double c=fmin(rs,ro-d);for(int i=0;i<24;i++){double r=c*gx[i],mu=sqrt(fmax(0,1-r*r/(rs*rs))),I=1-u1*(1-mu)-u2*(1-mu)*(1-mu);full+=gw[i]*c*I*TAU*r;}lo=c;}
 if(hi>lo)for(int i=0;i<24;i++){double th=.5*3.14159265358979*gx[i];double r=lo+(hi-lo)*(1-cos(2*th))/2,w=(hi-lo)*sin(2*th)*.5*3.14159265358979*gw[i];double mu=sqrt(fmax(0,1-r*r/(rs*rs))),I=1-u1*(1-mu)-u2*(1-mu)*(1-mu);double c=(d*d+r*r-ro*ro)/(2*d*r);c=c>1?1:c<-1?-1:c;s+=w*I*2*r*acos(c);}
 return (full+s)/(3.14159265358979*rs*rs*(1-u1/3-u2/6));}
// q: RA RB RC lA lB lC u1A u2A u1o u2o ; output flux relative to 1
void flux(int n,const double*t,const double*q,double*o){double x[9],v[9];for(int k=0;k<n;k++){obs(t[k],x,v);double f=1;for(int s=0;s<3;s++)for(int b=0;b<3;b++)if(b!=s&&x[3*b+2]>x[3*s+2]){double d=hypot(x[3*b]-x[3*s],x[3*b+1]-x[3*s+1]);if(d<q[s]+q[b])f-=q[3+s]*block(q[s],q[b],d,s?q[8]:q[6],s?q[9]:q[7]);}o[k]=f;}}
