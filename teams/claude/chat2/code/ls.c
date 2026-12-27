// floating-mean periodogram with 1 or 2 harmonics over a huge frequency range; prints best peaks + shuffles. stdin: n jit fmax nsh then t y e
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define TAU 6.283185307179586
static double t[300],y[300],w[300],yy[300];static int n;
static unsigned long long S=88172645463325252ULL;static double U(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>11)*(1.0/9007199254740992.0);}
static double chi(double f,const double*z,int nh){double Q[5][300];int m=1;double sw=0;for(int i=0;i<n;i++)sw+=w[i]*w[i];sw=sqrt(sw);for(int i=0;i<n;i++)Q[0][i]=w[i]/sw;double g=0;
 for(int k=1;k<=nh;k++)for(int c=0;c<2;c++){double v[300];for(int i=0;i<n;i++){double a=TAU*f*k*t[i];v[i]=w[i]*(c?cos(a):sin(a));}for(int r=0;r<2;r++)for(int j=0;j<m;j++){double d=0;for(int i=0;i<n;i++)d+=v[i]*Q[j][i];for(int i=0;i<n;i++)v[i]-=d*Q[j][i];}double q=0;for(int i=0;i<n;i++)q+=v[i]*v[i];if(q<1e-6*n)continue;q=sqrt(q);double d=0;for(int i=0;i<n;i++){v[i]/=q;d+=v[i]*z[i];}g+=d*d;if(m<5){memcpy(Q[m],v,sizeof(double)*n);m++;}}
 return g;}
int main(){double jit,fmax;int ns;scanf("%d %lf %lf %d",&n,&jit,&fmax,&ns);double sw=0,s1=0;for(int i=0;i<n;i++){double e;scanf("%lf %lf %lf",t+i,y+i,&e);w[i]=1/hypot(e,jit);sw+=w[i]*w[i];s1+=w[i]*w[i]*y[i];}double mu=s1/sw,c0=0;double tm=t[0],tx=t[0];for(int i=0;i<n;i++){yy[i]=w[i]*(y[i]-mu);c0+=yy[i]*yy[i];if(t[i]<tm)tm=t[i];if(t[i]>tx)tx=t[i];}
 double df=.12/(tx-tm);long nf=fmax/df;for(int nh=1;nh<=2;nh++){double best[8]={0},bf[8]={0};for(long k=1;k<nf;k++){double g=chi(k*df,yy,nh);int j;for(j=0;j<8;j++)if(fabs(k*df-bf[j])<1.5/(tx-tm)&&bf[j]>0)break;if(j<8){if(g>best[j]){best[j]=g;bf[j]=k*df;}}else{int lo=0;for(j=1;j<8;j++)if(best[j]<best[lo])lo=j;if(g>best[lo]){best[lo]=g;bf[lo]=k*df;}}}
  int top=0;for(int j=1;j<8;j++)if(best[j]>best[top])top=j;printf("harm %d c0 %.1f |",nh,c0);for(int r=0;r<5;r++){int b=0;for(int j=1;j<8;j++)if(best[j]>best[b])b=j;printf(" P %.5f chi %.1f;",1/bf[b],c0-best[b]);if(r==0){}best[b]=-1;}
  double bg=0;/*shuffle*/int cnt=0;double top0=0;{double g=0;for(int j=0;j<8;j++);g=chi(bf[top],yy,nh);top0=g;}for(int s=0;s<ns;s++){double z[300],q[300];memcpy(q,yy,sizeof(double)*n);for(int i=n-1;i>0;i--){int j=U()*(i+1);double a=q[i];q[i]=q[j];q[j]=a;}double mx=0;for(long k=1;k<nf;k+=1){double g=chi(k*df,q,nh);if(g>mx)mx=g;}if(mx>=top0)cnt++;(void)z;}
  printf(" | shuffles as good %d/%d\n",cnt,ns);}
}
