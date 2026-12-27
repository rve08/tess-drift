// Three bodies under Newtonian gravity (plus the general-relativity turning of the inner orbit): predicted eclipse times, light-travel delay and tilt.
// Units: AU, days, solar masses. z points away from us. Integrator: Yoshida 8th order, fixed step.
#include <math.h>
#include <string.h>
#define GG 2.9591220828559110e-4
#define CC 173.14463267424
static const double W[8]={0.74167036435061295345,-0.40910082580003159400,0.19075471029623837995,-0.57386247111608226666,0.29906418130365592384,0.33462491824529818378,0.31529309239676659663,-0.79688793935291635402};
static void acc(const double*m,const double*r,double*a){
  for(int i=0;i<9;i++)a[i]=0;
  for(int i=0;i<3;i++)for(int j=i+1;j<3;j++){double dx=r[3*j]-r[3*i],dy=r[3*j+1]-r[3*i+1],dz=r[3*j+2]-r[3*i+2],q=dx*dx+dy*dy+dz*dz,d=sqrt(q),f=GG/(q*d);
    if(i==0&&j==1){double M=GG*(m[0]+m[1]);f*=1+6*M/(CC*CC*d);}      // potential that gives the relativistic apsidal rate
    a[3*i]+=f*m[j]*dx;a[3*i+1]+=f*m[j]*dy;a[3*i+2]+=f*m[j]*dz;a[3*j]-=f*m[i]*dx;a[3*j+1]-=f*m[i]*dy;a[3*j+2]-=f*m[i]*dz;}}
static void step(const double*m,double*r,double*v,double h){double a[9];
  for(int k=0;k<15;k++){double w=W[k<8?k:14-k];
    double hh=w*h;if(k==0){for(int i=0;i<9;i++)r[i]+=.5*hh*v[i];}
    acc(m,r,a);for(int i=0;i<9;i++)v[i]+=hh*a[i];double w2=k<14?W[k+1<8?k+1:13-k]:0;for(int i=0;i<9;i++)r[i]+=.5*(hh+w2*h)*v[i];}}
static void kep(double M,double e,double*c,double*s){M=fmod(M,2*M_PI);double E=M+e*sin(M);for(int i=0;i<50;i++){double d=(E-e*sin(E)-M)/(1-e*cos(E));E-=d;if(fabs(d)<1e-14)break;}*c=cos(E);*s=sin(E);}
// elements: P,e,w,M0,inc,Om -> relative position and velocity (body 2 minus body 1); w is the argument of periastron of the vector from 1 to 2
static void el(double mu,double P,double e,double w,double M0,double inc,double Om,double*r,double*v){double n=2*M_PI/P,a=cbrt(mu/(n*n)),c,s;kep(M0,e,&c,&s);double b=sqrt(1-e*e),X=a*(c-e),Y=a*b*s,rd=1-e*c,VX=-a*n*s/rd,VY=a*n*b*c/rd;
  double cw=cos(w),sw=sin(w),ci=cos(inc),si=sin(inc),cO=cos(Om),sO=sin(Om);double A[3][2]={{cO*cw-sO*sw*ci,-cO*sw-sO*cw*ci},{sO*cw+cO*sw*ci,-sO*sw+cO*cw*ci},{sw*si,cw*si}};for(int i=0;i<3;i++){r[i]=A[i][0]*X+A[i][1]*Y;v[i]=A[i][0]*VX+A[i][1]*VY;}}
// p: m1,m2,m3, inner P,e,w,M0,inc,Om, outer P,e,w,M0,inc,Om  at time t0. Output per eclipse: type (0: body 1 behind, 1: body 2 behind), observed time, inclination (deg), projected distance
int run(const double*p,double t0,double ta,double tb,double hfrac,int nmax,int*ty,double*to,double*inc,double*dmin){
  double m[3]={p[0],p[1],p[2]},M12=m[0]+m[1],Mt=M12+m[2],r1[3],v1[3],r2[3],v2[3],R[9],V[9];el(GG*M12*(1+0*0),p[3],p[4],p[5],p[6],p[7],p[8],r1,v1);el(GG*Mt,p[9],p[10],p[11],p[12],p[13],p[14],r2,v2);
  for(int i=0;i<3;i++){double b=-m[2]/Mt*r2[i],vb=-m[2]/Mt*v2[i];R[i]=b-m[1]/M12*r1[i];R[3+i]=b+m[0]/M12*r1[i];R[6+i]=b+r2[i];V[i]=vb-m[1]/M12*v1[i];V[3+i]=vb+m[0]/M12*v1[i];V[6+i]=vb+v2[i];}
  int n=0;
  for(int dir=-1;dir<=1;dir+=2){double r[9],v[9];memcpy(r,R,sizeof r);memcpy(v,V,sizeof v);double t=t0,h=dir*p[3]*hfrac,end=dir<0?ta:tb;if((end-t0)*dir<=0)continue;double f0=1e99;
    while((end-t)*dir>-fabs(h)){double x=r[3]-r[0],y=r[4]-r[1],vx=v[3]-v[0],vy=v[4]-v[1],f=x*vx+y*vy,ro[9],vo[9];
      if(f0<1e98&&f0*f<=0&&((dir>0&&f0<0)||(dir<0&&f0>0))){   // passed a minimum of the projected distance in the last step: refine from here
        memcpy(ro,r,sizeof r);memcpy(vo,v,sizeof v);double tt=t,dt=0;for(int k=0;k<8;k++){double X=ro[3]-ro[0],Y=ro[4]-ro[1],VX=vo[3]-vo[0],VY=vo[4]-vo[1],a[9];acc(m,ro,a);double F=X*VX+Y*VY,D=VX*VX+VY*VY+X*(a[3]-a[0])+Y*(a[4]-a[1]);dt=-F/D;if(dt>fabs(h))dt=fabs(h);if(dt<-fabs(h))dt=-fabs(h);step(m,ro,vo,dt);tt+=dt;if(fabs(dt)<1e-9)break;}
        double X=ro[3]-ro[0],Y=ro[4]-ro[1],Z=ro[5]-ro[2],d=sqrt(X*X+Y*Y);
        if(n<nmax&&tt>=ta&&tt<=tb&&d<.35*fabs(Z)){double vxr=vo[3]-vo[0],vyr=vo[4]-vo[1],vzr=vo[5]-vo[2],Lx=Y*vzr-Z*vyr,Ly=Z*vxr-X*vzr,Lz=X*vyr-Y*vxr;ty[n]=Z<0?0:1;double zz=Z<0?ro[2]:ro[5];to[n]=tt+zz/CC;inc[n]=acos(Lz/sqrt(Lx*Lx+Ly*Ly+Lz*Lz))*180/M_PI;dmin[n]=d;n++;}}
      f0=f;step(m,r,v,h);t+=h;}}
  return n;}

/* place of the third body relative to the centre of the pair at given times (sorted, all before or all after t0 in one call per direction) */
int where3(const double*p,double t0,double hfrac,int n,const double*tq,double*out){
  double m[3]={p[0],p[1],p[2]},M12=m[0]+m[1],Mt=M12+m[2],r1[3],v1[3],r2[3],v2[3],R[9],V[9];el(GG*M12,p[3],p[4],p[5],p[6],p[7],p[8],r1,v1);el(GG*Mt,p[9],p[10],p[11],p[12],p[13],p[14],r2,v2);
  for(int i=0;i<3;i++){double b=-m[2]/Mt*r2[i],vb=-m[2]/Mt*v2[i];R[i]=b-m[1]/M12*r1[i];R[3+i]=b+m[0]/M12*r1[i];R[6+i]=b+r2[i];V[i]=vb-m[1]/M12*v1[i];V[3+i]=vb+m[0]/M12*v1[i];V[6+i]=vb+v2[i];}
  for(int dir=-1;dir<=1;dir+=2){double r[9],v[9],t=t0;memcpy(r,R,sizeof r);memcpy(v,V,sizeof v);double H=p[3]*hfrac;
    for(int k=0;k<n;k++){int j=dir>0?k:n-1-k;if((tq[j]-t0)*dir<=0)continue;double d=(tq[j]-t);int s=(int)ceil(fabs(d)/H);if(s<1)s=1;for(int q=0;q<s;q++)step(m,r,v,d/s);t=tq[j];for(int i=0;i<3;i++)out[3*j+i]=r[6+i]-(m[0]*r[i]+m[1]*r[3+i])/M12;}}
  return 0;}

int bodies(const double*p,double t0,double hfrac,int n,const double*tq,double*out){
  double m[3]={p[0],p[1],p[2]},M12=m[0]+m[1],Mt=M12+m[2],r1[3],v1[3],r2[3],v2[3],R[9],V[9];el(GG*M12,p[3],p[4],p[5],p[6],p[7],p[8],r1,v1);el(GG*Mt,p[9],p[10],p[11],p[12],p[13],p[14],r2,v2);
  for(int i=0;i<3;i++){double b=-m[2]/Mt*r2[i],vb=-m[2]/Mt*v2[i];R[i]=b-m[1]/M12*r1[i];R[3+i]=b+m[0]/M12*r1[i];R[6+i]=b+r2[i];V[i]=vb-m[1]/M12*v1[i];V[3+i]=vb+m[0]/M12*v1[i];V[6+i]=vb+v2[i];}
  for(int dir=-1;dir<=1;dir+=2){double r[9],v[9],t=t0;memcpy(r,R,sizeof r);memcpy(v,V,sizeof v);double H=p[3]*hfrac;
    for(int k=0;k<n;k++){int j=dir>0?k:n-1-k;if((tq[j]-t0)*dir<=0)continue;double d=(tq[j]-t);int s=(int)ceil(fabs(d)/H);if(s<1)s=1;for(int q=0;q<s;q++)step(m,r,v,d/s);t=tq[j];for(int i=0;i<9;i++)out[9*j+i]=v[i];}}
  return 0;}
