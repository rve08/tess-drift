// Four bodies in two pairs (0,1) and (2,3) under Newtonian gravity: observed mid-eclipse times of both pairs with light-travel delay.
// AU, days, solar masses; z points away from us. Yoshida 8th order, fixed step.
#include <math.h>
#include <string.h>
#define GG 2.9591220828559110e-4
#define CC 173.14463267424
static const double W[8]={0.74167036435061295345,-0.40910082580003159400,0.19075471029623837995,-0.57386247111608226666,0.29906418130365592384,0.33462491824529818378,0.31529309239676659663,-0.79688793935291635402};
static void acc(const double*m,const double*r,double*a){for(int i=0;i<12;i++)a[i]=0;
  for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){double dx=r[3*j]-r[3*i],dy=r[3*j+1]-r[3*i+1],dz=r[3*j+2]-r[3*i+2],q=dx*dx+dy*dy+dz*dz,d=sqrt(q),f=GG/(q*d);if(j==i+1&&i%2==0)f*=1+6*GG*(m[i]+m[j])/(CC*CC*d);
    double A=f*m[j],B=f*m[i];a[3*i]+=A*dx;a[3*i+1]+=A*dy;a[3*i+2]+=A*dz;a[3*j]-=B*dx;a[3*j+1]-=B*dy;a[3*j+2]-=B*dz;}}
static void step(const double*m,double*r,double*v,double h){double a[12];for(int k=0;k<15;k++){double hh=W[k<8?k:14-k]*h;if(k==0)for(int i=0;i<12;i++)r[i]+=.5*hh*v[i];
  acc(m,r,a);for(int i=0;i<12;i++)v[i]+=hh*a[i];double w2=k<14?W[k+1<8?k+1:13-k]:0;for(int i=0;i<12;i++)r[i]+=.5*(hh+w2*h)*v[i];}}
static void el(double mu,double P,double e,double w,double M,double inc,double Om,double*r,double*v){double n=2*M_PI/P,a=cbrt(mu/(n*n)),E;M=fmod(M,2*M_PI);E=M+e*sin(M);for(int i=0;i<50;i++){double d=(E-e*sin(E)-M)/(1-e*cos(E));E-=d;if(fabs(d)<1e-14)break;}
  double c=cos(E),s=sin(E),b=sqrt(1-e*e),X=a*(c-e),Y=a*b*s,rd=1-e*c,VX=-a*n*s/rd,VY=a*n*b*c/rd,cw=cos(w),sw=sin(w),ci=cos(inc),si=sin(inc),cO=cos(Om),sO=sin(Om);
  double A[3][2]={{cO*cw-sO*sw*ci,-cO*sw-sO*cw*ci},{sO*cw+cO*sw*ci,-sO*sw+cO*cw*ci},{sw*si,cw*si}};for(int i=0;i<3;i++){r[i]=A[i][0]*X+A[i][1]*Y;v[i]=A[i][0]*VX+A[i][1]*VY;}}
// p: m0..m3, then P,e,w,M,inc,Om for pair A (body1-body0), pair B (body3-body2), outer (pair B - pair A), at t0.
// out: pr (0/1), ty (0: first body behind=eclipsed), to observed time, dm projected distance (AU)
int run(const double*p,double t0,double ta,double tb,double h0,int nmax,int*pr,int*ty,double*to,double*dm){
  const double*m=p;double MA=m[0]+m[1],MB=m[2]+m[3],MT=MA+MB,r[3][3],v[3][3],R[12],V[12];const double*q=p+4;double mu[3]={GG*MA,GG*MB,GG*MT};for(int k=0;k<3;k++)el(mu[k],q[6*k],q[6*k+1],q[6*k+2],q[6*k+3],q[6*k+4],q[6*k+5],r[k],v[k]);
  for(int i=0;i<3;i++){double a=-MB/MT*r[2][i],b=MA/MT*r[2][i],va=-MB/MT*v[2][i],vb=MA/MT*v[2][i];R[i]=a-m[1]/MA*r[0][i];R[3+i]=a+m[0]/MA*r[0][i];R[6+i]=b-m[3]/MB*r[1][i];R[9+i]=b+m[2]/MB*r[1][i];V[i]=va-m[1]/MA*v[0][i];V[3+i]=va+m[0]/MA*v[0][i];V[6+i]=vb-m[3]/MB*v[1][i];V[9+i]=vb+m[2]/MB*v[1][i];}
  int n=0;for(int dir=-1;dir<=1;dir+=2){double x[12],u[12];memcpy(x,R,sizeof x);memcpy(u,V,sizeof u);double t=t0,h=dir*h0,end=dir<0?ta:tb,f0[2]={1e99,1e99};
    while((end-t)*dir>-fabs(h)){for(int k=0;k<2;k++){int a=6*k,b=a+3;double f=(x[b]-x[a])*(u[b]-u[a])+(x[b+1]-x[a+1])*(u[b+1]-u[a+1]);
        if(f0[k]<1e98&&((dir>0&&f0[k]<0&&f>=0)||(dir<0&&f0[k]>0&&f<=0))){double y[12],w[12],T=t;memcpy(y,x,sizeof y);memcpy(w,u,sizeof w);for(int j=0;j<8;j++){double X=y[b]-y[a],Y=y[b+1]-y[a+1],VX=w[b]-w[a],VY=w[b+1]-w[a+1],c[12];acc(m,y,c);double D=VX*VX+VY*VY+X*(c[b]-c[a])+Y*(c[b+1]-c[a+1]),dt=-(X*VX+Y*VY)/D;if(dt>fabs(h))dt=fabs(h);if(dt<-fabs(h))dt=-fabs(h);step(m,y,w,dt);T+=dt;if(fabs(dt)<1e-8)break;}
          double X=y[b]-y[a],Y=y[b+1]-y[a+1],Z=y[b+2]-y[a+2],d=sqrt(X*X+Y*Y);if(n<nmax&&T>=ta&&T<=tb&&d<.5*fabs(Z)){pr[n]=k;ty[n]=Z<0?0:1;to[n]=T+(Z<0?y[a+2]:y[b+2])/CC;dm[n]=d;n++;}}
        f0[k]=f;}
      step(m,x,u,h);t+=h;}}
  return n;}
