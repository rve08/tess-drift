
#include <math.h>
#include <string.h>
#define G 2.959122082855911e-4
#define CL 173.1446326846693
static double kE(double M,double e){M=fmod(M,2*M_PI);if(M<0)M+=2*M_PI;double E=M+.85*e*(sin(M)>=0?1:-1);for(int i=0;i<30;i++){double d=(E-e*sin(E)-M)/(1-e*cos(E));E-=d;if(fabs(d)<1e-13)break;}return E;}
// relative orbit planar: x sky, z away from us (+). angle u=v+w ; z=r sin u, x=r cos u
static void rel(double M,double P,double e,double w,double T,double t0,double*r,double*v){double n=2*M_PI/P,a=cbrt(G*M/(n*n)),E=kE(n*(t0-T),e),c=cos(E),s=sin(E),b=sqrt(1-e*e);double X=a*(c-e),Y=a*b*s,rr=1-e*c,VX=-a*n*s/rr,VY=a*n*b*c/rr;double cw=cos(w),sw=sin(w);r[0]=X*cw-Y*sw;r[1]=X*sw+Y*cw;v[0]=VX*cw-VY*sw;v[1]=VX*sw+VY*cw;}
static void acc(const double*m,double p[4][2],double a[4][2]){memset(a,0,8*sizeof(double));for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){double dx=p[j][0]-p[i][0],dz=p[j][1]-p[i][1],r2=dx*dx+dz*dz,k=G/(r2*sqrt(r2));a[i][0]+=k*m[j]*dx;a[i][1]+=k*m[j]*dz;a[j][0]-=k*m[i]*dx;a[j][1]-=k*m[i]*dz;}}
// p: m1 m2 m3 m4 | PA eA wA TA | PB eB wB TB | Po eo wo To ; pair B minus pair A outer relative vector
// out arrays: up to nmax times per type: 0 = star1 behind (A main), 1 = star2 behind(A second), 2 = star3 behind (B), 3= star4 behind
static int run(const double*p,double t0,double tend,double h,int nmax,double*out,int*cnt){
 double m[4]={p[0],p[1],p[2],p[3]},MA=m[0]+m[1],MB=m[2]+m[3],MT=MA+MB,r[4][2],v[4][2],a[4][2],R[2],V[2],q[2],w[2];
 rel(MT,p[12],p[13],p[14],p[15],t0,R,V);rel(MA,p[4],p[5],p[6],p[7],t0,q,w);
 for(int k=0;k<2;k++){r[0][k]=-R[k]*MB/MT-q[k]*m[1]/MA;r[1][k]=-R[k]*MB/MT+q[k]*m[0]/MA;v[0][k]=-V[k]*MB/MT-w[k]*m[1]/MA;v[1][k]=-V[k]*MB/MT+w[k]*m[0]/MA;}
 rel(MB,p[8],p[9],p[10],p[11],t0,q,w);
 for(int k=0;k<2;k++){r[2][k]=R[k]*MA/MT-q[k]*m[3]/MB;r[3][k]=R[k]*MA/MT+q[k]*m[2]/MB;v[2][k]=V[k]*MA/MT-w[k]*m[3]/MB;v[3][k]=V[k]*MA/MT+w[k]*m[2]/MB;}
 double t=t0;int N=(int)ceil(fabs(tend-t0)/h);h=(tend-t0)/N;
 static const double c1=0.6756035959798289,c2=-0.17560359597982886,d1=1.3512071919596578,d2=-1.7024143839193153;
 const double C[4]={c1,c2,c2,c1},Dd[3]={d1,d2,d1};
 for(int s=0;s<N;s++){double o[4][2],ov[4][2];memcpy(o,r,sizeof r);memcpy(ov,v,sizeof v);
  for(int k=0;k<4;k++){for(int i=0;i<4;i++)for(int j=0;j<2;j++)r[i][j]+=C[k]*h*v[i][j];if(k<3){acc(m,r,a);for(int i=0;i<4;i++)for(int j=0;j<2;j++)v[i][j]+=Dd[k]*h*a[i][j];}}
  for(int b=0;b<2;b++){int i=2*b,j=i+1;double x0=o[j][0]-o[i][0],x1=r[j][0]-r[i][0];if(x0*x1<0){double v0=(ov[j][0]-ov[i][0])*h,v1=(v[j][0]-v[i][0])*h; // cubic hermite root
    double f=x0/(x0-x1);for(int it=0;it<8;it++){double f2=f*f,f3=f2*f,g=(2*f3-3*f2+1)*x0+(f3-2*f2+f)*v0+(-2*f3+3*f2)*x1+(f3-f2)*v1,dg=(6*f2-6*f)*x0+(3*f2-4*f+1)*v0+(-6*f2+6*f)*x1+(3*f2-2*f)*v1;f-=g/dg;}
    double zi=o[i][1]+f*(r[i][1]-o[i][1]),zj=o[j][1]+f*(r[j][1]-o[j][1]);int back=zi>zj?i:j;double zz=(zi+zj)*.5;int ty=back;if(cnt[ty]<nmax){out[ty*nmax+cnt[ty]]=t+f*h+zz/CL;cnt[ty]++;}}}
  t+=h;}
 return 0;}
void model(const double*p,double t0,double ta,double tb,double h,int nmax,double*out,int*cnt){memset(cnt,0,4*sizeof(int));run(p,t0,tb,h,nmax,out,cnt);run(p,t0,ta,h,nmax,out,cnt);}
