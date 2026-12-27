#include <math.h>
#include <stdlib.h>
#include <string.h>
/* best sine-over-line statistic on a frequency grid; C,S are nf x n tables of cos and sin at fixed times */
static double best(int n,int nf,const double*x,const double*C,const double*S,const double*y,const double*w,int np,int*arg,double*all){
  double r[128],q[3][128],a[128],b[128],yr[128];
  for(int i=0;i<n;i++){r[i]=sqrt(w[i]);yr[i]=y[i]*r[i];q[0][i]=r[i];q[1][i]=r[i]*x[i];q[2][i]=r[i]*x[i]*x[i];}
  for(int k=0;k<np;k++){for(int m=0;m<k;m++){double d=0;for(int i=0;i<n;i++)d+=q[k][i]*q[m][i];for(int i=0;i<n;i++)q[k][i]-=d*q[m][i];}
    double s=0;for(int i=0;i<n;i++)s+=q[k][i]*q[k][i];s=1/sqrt(s);for(int i=0;i<n;i++)q[k][i]*=s;
    double d=0;for(int i=0;i<n;i++)d+=q[k][i]*yr[i];for(int i=0;i<n;i++)yr[i]-=d*q[k][i];}
  double c0=0;for(int i=0;i<n;i++)c0+=yr[i]*yr[i];
  double bs=-1;*arg=0;
  for(int f=0;f<nf;f++){const double*c=C+(size_t)f*n,*s=S+(size_t)f*n;
    for(int i=0;i<n;i++){a[i]=r[i]*c[i];b[i]=r[i]*s[i];}
    for(int k=0;k<np;k++){double d=0,e=0;for(int i=0;i<n;i++){d+=a[i]*q[k][i];e+=b[i]*q[k][i];}for(int i=0;i<n;i++){a[i]-=d*q[k][i];b[i]-=e*q[k][i];}}
    double aa=0,ab=0,bb=0,ay=0,by=0;for(int i=0;i<n;i++){aa+=a[i]*a[i];ab+=a[i]*b[i];bb+=b[i]*b[i];ay+=a[i]*yr[i];by+=b[i]*yr[i];}
    double D=aa*bb-ab*ab,g=D>1e-9*aa*bb?(bb*ay*ay-2*ab*ay*by+aa*by*by)/D:0;double z=g/((c0-g)/(n-np-3));
    if(all)all[f]=z;if(z>bs){bs=z;*arg=f;}}
  return bs;}
static unsigned long long st;static double rnd(){st^=st<<13;st^=st>>7;st^=st<<17;return (st>>11)*(1.0/9007199254740992.0);}
void run(int n,int nf,const double*x,const double*C,const double*S,const double*y,const double*w,int np,int nperm,unsigned long long seed,double*z0,int*arg,double*zp,double*all){
  *z0=best(n,nf,x,C,S,y,w,np,arg,all);st=seed*2654435761ULL+88172645463325252ULL;double yy[128],ww[128];int a;
  for(int p=0;p<nperm;p++){memcpy(yy,y,n*8);memcpy(ww,w,n*8);for(int i=n-1;i>0;i--){int j=(int)(rnd()*(i+1));double t=yy[i];yy[i]=yy[j];yy[j]=t;t=ww[i];ww[i]=ww[j];ww[j]=t;}zp[p]=best(n,nf,x,C,S,yy,ww,np,&a,0);}
}
