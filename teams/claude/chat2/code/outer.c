// Outer-orbit search in Gaia velocities (second chat's own code).
// stdin per star: n nh jit Pmin Pmax nshuf seed w0 w1 | then n lines: t rv err innerphase cluster
// prints: c0 c1 P e tp stat  p(shuffles)  and best within [w0,w1] with its own p
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define TAU 6.283185307179586
#define NM 256
static double t[NM],y[NM],e[NM],ph[NM],w[NM],Q[12][NM];static int cl[NM];static int n,m;
static double ddot(const double*a,const double*b){double s=0;for(int i=0;i<n;i++)s+=a[i]*b[i];return s;}
static void proj(double*v){for(int r=0;r<2;r++)for(int k=0;k<m;k++){double d=ddot(Q[k],v);for(int i=0;i<n;i++)v[i]-=d*Q[k][i];}}
static unsigned long long S=88172645463325252ULL;static double U(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>11)*(1.0/9007199254740992.0);}
static const double Es[5]={0,.25,.45,.6,.75};static const int Np[5]={1,14,16,22,30};
int main(){int nh,ns;double jit,P0,P1,w0,w1;long seed;
 while(scanf("%d %d %lf %lf %lf %d %ld %lf %lf",&n,&nh,&jit,&P0,&P1,&ns,&seed,&w0,&w1)==9){S=88172645463325252ULL+seed*7919ULL;for(int i=0;i<40;i++)U();
  double tmin=1e99,tmax=-1e99;for(int i=0;i<n;i++){if(scanf("%lf %lf %lf %lf %d",t+i,y+i,e+i,ph+i,cl+i)!=5)return 1;w[i]=1/hypot(e[i],jit);if(t[i]<tmin)tmin=t[i];if(t[i]>tmax)tmax=t[i];}
  int nc=0;for(int i=0;i<n;i++)if(cl[i]+1>nc)nc=cl[i]+1;
  m=0;for(int k=0;k<1+2*nh;k++){double q[NM];for(int i=0;i<n;i++)q[i]=w[i]*(k==0?1:(k&1?sin(TAU*((k+1)/2)*ph[i]):cos(TAU*(k/2)*ph[i])));proj(q);double z=sqrt(ddot(q,q));if(z>1e-5){for(int i=0;i<n;i++)Q[m][i]=q[i]/z;m++;}}
  double sp=tmax-tmin,df=.07/sp;long nf=(long)((1/P0-1/P1)/df)+1;long cap=nf*(1+14+16+22+30);int st=(n+15)/16*16;
  float*B=aligned_alloc(64,sizeof(float)*st*2*cap);float*g=malloc(sizeof(float)*cap);float*meta=malloc(sizeof(float)*3*cap);memset(B,0,sizeof(float)*st*2*cap);long nb=0;
  for(long k=0;k<nf;k++){double fr=1/P1+k*df;for(int ie=0;ie<5;ie++)for(int ip=0;ip<Np[ie];ip++){double tp=(double)ip/Np[ie],A[NM],C[NM];
    for(int i=0;i<n;i++){double M=TAU*((t[i]-tmin)*fr-tp);M-=TAU*floor(M/TAU);double E=M+Es[ie]*sin(M);if(ie)for(int q=0;q<6;q++)E-=(E-Es[ie]*sin(E)-M)/(1-Es[ie]*cos(E));double d=1-Es[ie]*cos(E);A[i]=w[i]*cos(E)/d;C[i]=w[i]*sin(E)/d;}
    double a0=sqrt(ddot(A,A)),b0=sqrt(ddot(C,C));proj(A);proj(C);double a=sqrt(ddot(A,A));if(a<.08*a0||a0==0)continue;for(int i=0;i<n;i++)A[i]/=a;double x=ddot(A,C);for(int i=0;i<n;i++)C[i]-=x*A[i];double b=sqrt(ddot(C,C));if(b<.08*b0)continue;
    for(int i=0;i<n;i++){B[(2*nb)*st+i]=A[i];B[(2*nb+1)*st+i]=C[i]/b;}
    meta[3*nb]=1/fr;meta[3*nb+1]=Es[ie];meta[3*nb+2]=tmin+tp/fr;nb++;}}
  double z[NM];for(int i=0;i<n;i++)z[i]=w[i]*y[i];proj(z);double c0=ddot(z,z);
  float zf[NM]__attribute__((aligned(64)));memset(zf,0,sizeof zf);for(int i=0;i<n;i++)zf[i]=z[i];
  long bi=0,wi=-1;for(long k=0;k<nb;k++){float a=0,b=0;const float*p=B+2*k*st,*q=p+st;for(int i=0;i<st;i++){a+=p[i]*zf[i];b+=q[i]*zf[i];}g[k]=a*a+b*b;if(g[k]>g[bi])bi=k;if(meta[3*k]>=w0&&meta[3*k]<=w1&&(wi<0||g[k]>g[wi]))wi=k;}
  double s0=g[bi]/(c0-g[bi]+1e-9),sw=wi>=0?g[wi]/(c0-g[wi]+1e-9):0;
  // rival: best further than 15% away
  long ri=-1;for(long k=0;k<nb;k++)if(fabs(meta[3*k]/meta[3*bi]-1)>.15&&(ri<0||g[k]>g[ri]))ri=k;
  // cluster-wise shuffle of residuals
  double cm[NM]={0},cn[NM]={0};for(int i=0;i<n;i++){cm[cl[i]]+=z[i];cn[cl[i]]++;}for(int c=0;c<nc;c++)cm[c]/=cn[c]>0?cn[c]:1;double dv[NM];for(int i=0;i<n;i++)dv[i]=z[i]-cm[cl[i]];
  int cnt=0,cw=0;for(int s=0;s<ns;s++){double pm[NM];memcpy(pm,cm,sizeof pm);for(int i=nc-1;i>0;i--){int j=U()*(i+1);double q=pm[i];pm[i]=pm[j];pm[j]=q;}double u[NM];for(int i=0;i<n;i++)u[i]=pm[cl[i]]+dv[i];proj(u);double cc=ddot(u,u);float uf[NM]__attribute__((aligned(64)));memset(uf,0,sizeof uf);for(int i=0;i<n;i++)uf[i]=u[i];
    float mx=0,mw=0;for(long k=0;k<nb;k++){float a=0,b=0;const float*p=B+2*k*st,*q=p+st;for(int i=0;i<st;i++){a+=p[i]*uf[i];b+=q[i]*uf[i];}float v=a*a+b*b;if(v>mx)mx=v;if(v>mw&&meta[3*k]>=w0&&meta[3*k]<=w1)mw=v;}
    if(mx/(cc-mx+1e-9)>=s0)cnt++;if(wi>=0&&mw/(cc-mw+1e-9)>=sw)cw++;}
  printf("%.3f %.3f %.2f %.2f %.1f %.3f %d %d %.2f %.2f %.3f %.2f %.2f %.1f %.3f %d %d\n",c0,c0-g[bi],meta[3*bi],meta[3*bi+1],meta[3*bi+2],s0,cnt,ns,ri>=0?meta[3*ri]:0,ri>=0?meta[3*ri+1]:0,ri>=0?c0-g[ri]:0,wi>=0?meta[3*wi]:0,wi>=0?meta[3*wi+1]:0,wi>=0?meta[3*wi+2]:0,sw,cw,nc);fflush(stdout);
  free(B);free(g);free(meta);}
}
