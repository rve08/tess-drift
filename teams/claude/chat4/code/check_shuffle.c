// claude4: shuffle test for the velocity period. Constant + orbit (linear in 2 coefficients), P 100-3000 d, e 0-0.85. gcc -O3 -march=native -ffast-math shuf.c -lm
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define NM 64
static int n; static double t[NM],v[NM],e[NM],w[NM];
static unsigned long long S; static double U(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>11)*(1.0/9007199254740992.0);}
static inline double kep(double M,double ec){M-=2*M_PI*floor(M/(2*M_PI)+.5);double E=M+ec*sin(M);for(int i=0;i<12;i++){double f=E-ec*sin(E)-M,d=1-ec*cos(E);double x=f/d;E-=x;if(fabs(x)<1e-10)break;}return E;}
static double chi(const double*y,double P,double ec,double ph){ // least squares of const + A cosE/d + B sinE/d
 double s0=0,sa=0,sb=0,saa=0,sbb=0,sab=0,sy=0,say=0,sby=0,syy=0;
 for(int i=0;i<n;i++){double E=kep(2*M_PI*((t[i]-1000)/P-ph),ec),d=1-ec*cos(E),a=cos(E)/d,b=sin(E)/d,W=w[i];
  s0+=W;sa+=W*a;sb+=W*b;saa+=W*a*a;sbb+=W*b*b;sab+=W*a*b;sy+=W*y[i];say+=W*a*y[i];sby+=W*b*y[i];syy+=W*y[i]*y[i];}
 double A=saa-sa*sa/s0,B=sbb-sb*sb/s0,Cc=sab-sa*sb/s0,p=say-sa*sy/s0,q=sby-sb*sy/s0,D=A*B-Cc*Cc,c0=syy-sy*sy/s0;
 if(D<1e-9*A*B)return c0; return c0-(B*p*p-2*Cc*p*q+A*q*q)/D;}
typedef struct{double c,P,e,ph;}R;
static R search(const double*y){static const double es[5]={0,.25,.5,.7,.82};double T=t[n-1]-t[0],df=.08/T;R top[400];int nt=0;R best={1e99,0,0,0};
 double f0=1./3000,f1=1./100;int nf=(int)((f1-f0)/df)+1;
 static double *g=NULL;if(!g)g=malloc(sizeof(double)*nf);static R*gr=NULL;if(!gr)gr=malloc(sizeof(R)*nf);
 for(int k=0;k<nf;k++){double P=1/(f0+k*df);R b={1e99,P,0,0};for(int j=0;j<5;j++){int np=j?16:1;for(int m=0;m<np;m++){double c=chi(y,P,es[j],(double)m/np);if(c<b.c){b.c=c;b.e=es[j];b.ph=(double)m/np;}}}gr[k]=b;}
 // take the 40 best local minima in frequency and polish each by random local steps
 for(int k=0;k<nf;k++)if((k==0||gr[k].c<=gr[k-1].c)&&(k==nf-1||gr[k].c<gr[k+1].c)){if(nt<400)top[nt++]=gr[k];}
 for(int i=1;i<nt;i++){R x=top[i];int j=i-1;while(j>=0&&top[j].c>x.c){top[j+1]=top[j];j--;}top[j+1]=x;}
 if(nt>40)nt=40;
 for(int i=0;i<nt;i++){R x=top[i];double sf=df,se=.12,sp=.05;for(int r=0;r<1200;r++){R q=x;double f=1/x.P+sf*(2*U()-1);q.P=1/f;q.e=x.e+se*(2*U()-1);if(q.e<0)q.e=-q.e;if(q.e>.85)q.e=.85;q.ph=x.ph+sp*(2*U()-1);if(q.P<100||q.P>3000)continue;q.c=chi(y,q.P,q.e,q.ph);if(q.c<x.c)x=q;else if(r%60==59){sf*=.75;se*=.75;sp*=.75;}}if(x.c<best.c)best=x;}
 return best;}
int main(int ac,char**av){int N=atoi(av[1]);S=88172645463325252ULL+atoi(av[2])*7919ULL;double jit=atof(av[3]);while(scanf("%lf %lf %lf",&t[n],&v[n],&e[n])==3){w[n]=1/(e[n]*e[n]+jit*jit);n++;}
 R r=search(v);printf("real %.4f %.3f %.3f\n",r.c,r.P,r.e);double y[NM];
 for(int k=0;k<N;k++){memcpy(y,v,sizeof(y));for(int i=n-1;i>0;i--){int j=(int)(U()*(i+1));double z=y[i];y[i]=y[j];y[j]=z;}r=search(y);printf("%.4f %.3f %.3f\n",r.c,r.P,r.e);}}
