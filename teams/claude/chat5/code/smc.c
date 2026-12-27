// Sequential Monte Carlo for eclipse delays: TESS sector times -> Gaia light after 2018.56 -> Gaia light before TESS.
// theta = [lnP, e, phi, lnj, ap, as, b, c, A, B]; delays in s, x=(t-tref)/1000 d. model: 0 line, 1 parabola, 2 wave (light-travel-time orbit)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define ND 10
#ifndef FR
#define FR .6
#endif
#define NE 181
#define NM 2048
#define TP 6.283185307179586
static double *CT=0,*ST=0;static const double DE=0.005;
static void tab(){ if(CT)return; CT=malloc(sizeof(double)*NE*(NM+1));ST=malloc(sizeof(double)*NE*(NM+1));
  for(int i=0;i<NE;i++){double e=i*DE;for(int k=0;k<=NM;k++){double M=TP*k/NM,E=M+e*sin(M)/(1-sin(M+e)+sin(M));
    for(int q=0;q<60;q++){double d=(E-e*sin(E)-M)/(1-e*cos(E));if(d>.5)d=.5;if(d<-.5)d=-.5;E-=d;if(fabs(d)<1e-13)break;}CT[i*(NM+1)+k]=cos(E);ST[i*(NM+1)+k]=sin(E);}}}
static inline void cs(double e,double M,double*c,double*s){ M=M/TP;M-=floor(M);double u=M*NM;int k=(int)u;if(k>=NM)k=NM-1;u-=k;double v=e/DE;int i=(int)v;if(i>NE-2)i=NE-2;v-=i;
  const double*a=CT+i*(NM+1)+k,*b=a+NM+1,*p=ST+i*(NM+1)+k,*q=p+NM+1;*c=(1-v)*((1-u)*a[0]+u*a[1])+v*((1-u)*b[0]+u*b[1]);*s=(1-v)*((1-u)*p[0]+u*p[1])+v*((1-u)*q[0]+u*q[1]);}
typedef struct{int n;const double*t,*y,*v;const int*s; double tref;        // TESS
  int g;const double*gt,*gx,*gy,*gv;const int*gty,*gc,*gpre;               // Gaia: time, time from mid-eclipse for p and s (2 per point), dip, variance, use bits, cluster, pre-TESS
  int nt;const double*Dp,*Ds;double wp,ws,s0p,s0s,sprior; int model,quietpre;}D;
static uint64_t R[4];static inline uint64_t rl(uint64_t x,int k){return(x<<k)|(x>>(64-k));}
static inline uint64_t nx(){uint64_t r=rl(R[1]*5,7)*9,t=R[1]<<17;R[2]^=R[0];R[3]^=R[1];R[1]^=R[2];R[0]^=R[3];R[2]^=t;R[3]=rl(R[3],45);return r;}
static inline double un(){return((nx()>>11)+.5)*(1.0/9007199254740992.0);}
static double nr(){double u=un(),v=un();return sqrt(-2*log(u))*cos(TP*v);}
static void seed(uint64_t s){for(int i=0;i<4;i++){s+=0x9e3779b97f4a7c15ULL;uint64_t z=s;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;R[i]=z^(z>>31);}}
static const double LP0=3.912023005428146,LP1=9.903487552536127,EM=0.85,LJ0=0,LJ1=8.006367567650246; // P 50..20000 d, scatter 1..3000 s
static const double SA=3e4,SB=3e4,SC=3e3;
static inline double sk(double lnP){return 500*exp((lnP-5.900582)*2/3);}
static inline int nlok(const double*h,int m){if(h[3]<LJ0||h[3]>LJ1)return 0;if(m==2&&(h[0]<LP0||h[0]>LP1||h[1]<0||h[1]>EM))return 0;return 1;}
// marginal TESS likelihood; optionally draws linear parameters into h[4..9]
static double marg(const D*d,double*h,int draw){
  int m=d->model,id[6],k=0,has_s=0;for(int i=0;i<d->n;i++)has_s|=d->s[i];id[k++]=4;if(has_s)id[k++]=5;id[k++]=6;if(m==1)id[k++]=7;if(m==2){id[k++]=8;id[k++]=9;}
  double H[36]={0},b[6]={0},yy=0,ld=0,j2=exp(2*h[3]),w=m==2?TP/exp(h[0]):0,sq=m==2?sqrt(1-h[1]*h[1]):0,sK=m==2?sk(h[0]):1;
  double pr[10]={0};pr[4]=pr[5]=1/(SA*SA);pr[6]=1/(SB*SB);pr[7]=1/(SC*SC);pr[8]=pr[9]=1/(sK*sK);
  for(int i=0;i<d->n;i++){double x=(d->t[i]-d->tref)/1000,f[10],W=1/(d->v[i]+j2);f[4]=!d->s[i];f[5]=d->s[i];f[6]=x;f[7]=x*x;if(m==2){double c,s;cs(h[1],h[2]+w*(d->t[i]-d->tref),&c,&s);f[8]=sq*s;f[9]=c-h[1];}
    yy+=W*d->y[i]*d->y[i];ld-=log(W);for(int p=0;p<k;p++){double a=W*f[id[p]];b[p]+=a*d->y[i];for(int q=0;q<=p;q++)H[p*6+q]+=a*f[id[q]];}}
  double lp=0;for(int p=0;p<k;p++){H[p*6+p]+=pr[id[p]];lp+=log(pr[id[p]]);}
  double z[6];for(int p=0;p<k;p++){for(int q=0;q<=p;q++){double s=H[p*6+q];for(int r=0;r<q;r++)s-=H[p*6+r]*H[q*6+r];if(p==q){if(s<=0)return-1e300;H[p*6+p]=sqrt(s);}else H[p*6+q]=s/H[q*6+q];}
    double s=b[p];for(int r=0;r<p;r++)s-=H[p*6+r]*z[r];z[p]=s/H[p*6+p];}
  double zz=0,lh=0;for(int p=0;p<k;p++){zz+=z[p]*z[p];lh+=2*log(H[p*6+p]);}
  if(draw){double u[6];for(int p=0;p<k;p++)u[p]=z[p]+nr();for(int p=k-1;p>=0;p--){double s=u[p];for(int r=p+1;r<k;r++)s-=H[r*6+p]*u[r];u[p]=s/H[p*6+p];}for(int p=4;p<10;p++)h[p]=0;for(int p=0;p<k;p++)h[id[p]]=u[p];}
  return -.5*(yy-zz+ld+lh-lp);}
static double prior(const D*d,const double*h){int m=d->model;if(!nlok(h,m))return-1e300;double q=(h[4]*h[4]+h[5]*h[5])/(SA*SA)+h[6]*h[6]/(SB*SB);if(m==1)q+=h[7]*h[7]/(SC*SC);
  if(m==2){double s=sk(h[0]);q+=(h[8]*h[8]+h[9]*h[9])/(s*s)+4*log(s);}return-.5*q;}
static double tess(const D*d,const double*h){int m=d->model;double j2=exp(2*h[3]),L=0,w=m==2?TP/exp(h[0]):0,sq=m==2?sqrt(1-h[1]*h[1]):0;
  for(int i=0;i<d->n;i++){double x=(d->t[i]-d->tref)/1000,o=(d->s[i]?h[5]:h[4])+h[6]*x;if(m==1)o+=h[7]*x*x;if(m==2){double c,s;cs(h[1],h[2]+w*(d->t[i]-d->tref),&c,&s);o+=h[8]*sq*s+h[9]*(c-h[1]);}
    double v=d->v[i]+j2,r=d->y[i]-o;L-=.5*(r*r/v+log(v));}return L;}
static inline double tp(const double*T,int n,double w,double x,double*g){double u=(x+w)/(2*w)*(n-1);if(!(u>=0&&u<n-1)){*g=0;return 0;}int k=(int)u;u-=k;*g=(T[k+1]-T[k])*(n-1)/(2*w);return T[k]*(1-u)+T[k+1]*u;}
// Gaia flux likelihood, depth scales marginalised, one shared random delay per visit cluster. which: 1 only after TESS launch, 2 all. best: returns chi2 and depth scales
static double gaia(const D*d,const double*h,int which,double*out){
  int m=d->model;double j2=exp(2*h[3]),w=m==2?TP/exp(h[0]):0,sq=m==2?sqrt(1-h[1]*h[1]):0;
  double H00=1/(d->sprior*d->sprior),H11=H00,H01=0,b0=H00*d->s0p,b1=H11*d->s0s,yy=H00*d->s0p*d->s0p+H11*d->s0s*d->s0s,ld=0;
  int i=0;while(i<d->g){int c=d->gc[i];double S[10]={0};double J=(d->gpre[i]&&d->quietpre)?0:j2;int any=0;
    for(;i<d->g&&d->gc[i]==c;i++){ if(which==1&&d->gpre[i])continue;any=1;double t=d->gt[i],x=(t-d->tref)/1000,o=h[6]*x;if(m==1)o+=h[7]*x*x;if(m==2){double cc,s;cs(h[1],h[2]+w*(t-d->tref),&cc,&s);o+=h[8]*sq*s+h[9]*(cc-h[1]);}
      double g0=0,g1=0,D0=0,D1=0;if(d->gty[i]&1)D0=tp(d->Dp,d->nt,d->wp,d->gx[2*i]-(o+h[4])/86400,&g0);if(d->gty[i]&2)D1=tp(d->Ds,d->nt,d->ws,d->gx[2*i+1]-(o+h[5])/86400,&g1);
      double W=1/d->gv[i],y=d->gy[i],G=-(d->s0p*g0+d->s0s*g1)/86400;ld-=log(W);
      S[0]+=W*y*y;S[1]+=W*y*D0;S[2]+=W*y*D1;S[3]+=W*D0*D0;S[4]+=W*D0*D1;S[5]+=W*D1*D1;S[6]+=W*G*G;S[7]+=W*G*y;S[8]+=W*G*D0;S[9]+=W*G*D1;}
    if(!any)continue;double f=J/(1+J*S[6]);ld+=log(1+J*S[6]);
    yy+=S[0]-f*S[7]*S[7];b0+=S[1]-f*S[7]*S[8];b1+=S[2]-f*S[7]*S[9];H00+=S[3]-f*S[8]*S[8];H01+=S[4]-f*S[8]*S[9];H11+=S[5]-f*S[9]*S[9];}
  double det=H00*H11-H01*H01,q=(H11*b0*b0-2*H01*b0*b1+H00*b1*b1)/det;if(out){out[0]=yy-q;out[1]=(H11*b0-H01*b1)/det;out[2]=(H00*b1-H01*b0)/det;}
  return-.5*(yy-q+ld+log(det));}
static double lme(const double*a,int n){double m=-1e300;for(int i=0;i<n;i++)if(a[i]>m)m=a[i];double s=0;for(int i=0;i<n;i++)s+=exp(a[i]-m);return m+log(s/n);}
static double nextb(const double*L,int n,double b,double*wt,double frac){double lo=0,hi=1-b;for(int q=0;q<50;q++){double db=q?(lo+hi)/2:hi;double m=-1e300;for(int i=0;i<n;i++)if(L[i]>m)m=L[i];double s=0,s2=0;for(int i=0;i<n;i++){double w=exp(db*(L[i]-m));s+=w;s2+=w*w;}
    if(s*s/s2>=frac*n){if(!q){lo=hi;break;}lo=db;}else hi=db;if(hi-lo<1e-7*(1+lo))break;}for(int i=0;i<n;i++)wt[i]=lo*L[i];return b+lo;}
static void resamp(double*X,int n,double*wt,double*tmp){double m=-1e300,s=0;for(int i=0;i<n;i++)if(wt[i]>m)m=wt[i];for(int i=0;i<n;i++){wt[i]=exp(wt[i]-m);s+=wt[i];}double u=un()/n,c=0;int k=0;for(int i=0;i<n;i++){double v=(i+u*n)/n;while(k<n-1&&c+wt[k]/s<v){c+=wt[k]/s;k++;}memcpy(tmp+i*ND,X+k*ND,ND*sizeof(double));}memcpy(X,tmp,n*ND*sizeof(double));}
static void perm(double*X,int n){for(int i=n-1;i>0;i--){int j=(int)(un()*(i+1));double t[ND];memcpy(t,X+i*ND,sizeof t);memcpy(X+i*ND,X+j*ND,sizeof t);memcpy(X+j*ND,t,sizeof t);}}
static double wrapd(double a){a=fmod(a,TP);if(a>TP/2)a-=TP;if(a<-TP/2)a+=TP;return a;}
static void prop(const double*X,int n,int i,const int*ac,int na,double*q){int a,b;do a=(int)(un()*n);while(a==i);do b=(int)(un()*n);while(b==i||b==a);double u=un(),g=u<.1?1:u<.75?2.38/sqrt(2*na)*(.5+un()):.25*un();
  memcpy(q,X+i*ND,ND*sizeof(double));for(int k=0;k<na;k++){int p=ac[k];double d=X[a*ND+p]-X[b*ND+p];if(p==2)d=wrapd(d);q[p]+=g*d*(1+1e-3*nr());}if(q[2]<0||q[2]>=TP){q[2]=fmod(q[2],TP);if(q[2]<0)q[2]+=TP;}}
// main: X (np*ND) out; Z[0]=ln p(TESS), Z[1]=ln p(Gaia late|TESS), Z[2]=ln p(Gaia early|TESS,late). mid: particles after TESS only (np*ND)
int run(int n,const double*t,const double*y,const double*v,const int*s,double tref,int g,const double*gt,const double*gx,const double*gy,const double*gv,const int*gty,const int*gc,const int*gpre,
  int nt,const double*Dp,const double*Ds,double wp,double ws,double s0p,double s0s,double sprior,int model,int quietpre,int np,int sweeps,uint64_t sd,double*X,double*Z,double*mid,double*acc){
  tab();seed(sd);D d={n,t,y,v,s,tref,g,gt,gx,gy,gv,gty,gc,gpre,nt,Dp,Ds,wp,ws,s0p,s0s,sprior,model,quietpre};
  double*L=malloc(np*8),*wt=malloc(np*8),*T=malloc(np*ND*8),*P0=malloc(np*8),*L2=malloc(np*8);int has_s=0;for(int i=0;i<n;i++)has_s|=s[i];int steps=0;Z[0]=Z[1]=Z[2]=0;acc[0]=acc[1]=acc[2]=0;
  int nl[4]={3},nnl=1;if(model==2){nl[0]=0;nl[1]=1;nl[2]=2;nl[3]=3;nnl=4;}
  for(int i=0;i<np;i++){double*h=X+i*ND;memset(h,0,ND*8);h[3]=LJ0+(LJ1-LJ0)*un();if(model==2){h[0]=LP0+(LP1-LP0)*un();h[1]=EM*un();h[2]=TP*un();}L[i]=marg(&d,h,0);}
  double b=0;long na=0,nt_=0;while(b<1&&steps<400){double nb=nextb(L,np,b,wt,FR);Z[0]+=lme(wt,np);resamp(X,np,wt,T);b=nb;perm(X,np);for(int i=0;i<np;i++)L[i]=marg(&d,X+i*ND,0);
    int S=b>=1?3*sweeps:sweeps;for(int q=0;q<S;q++)for(int i=0;i<np;i++){double h[ND];prop(X,np,i,nl,nnl,h);nt_++;if(!nlok(h,model))continue;double l=marg(&d,h,0);if(log(un())<b*(l-L[i])){memcpy(X+i*ND,h,ND*8);L[i]=l;na++;}}steps++;}
  acc[0]=na/(double)(nt_+1);for(int i=0;i<np;i++)marg(&d,X+i*ND,1);if(mid)memcpy(mid,X,np*ND*8);
  int ac[ND],nac=0;if(model==2){ac[nac++]=0;ac[nac++]=1;ac[nac++]=2;}ac[nac++]=3;ac[nac++]=4;if(has_s)ac[nac++]=5;ac[nac++]=6;if(model==1)ac[nac++]=7;if(model==2){ac[nac++]=8;ac[nac++]=9;}
  if(g>0)for(int leg=1;leg<=2;leg++){b=0;na=nt_=0;                                   // leg 1: late Gaia; leg 2: early Gaia given late
    for(int i=0;i<np;i++){double*h=X+i*ND;P0[i]=prior(&d,h)+tess(&d,h)+(leg==2?gaia(&d,h,1,0):0);L[i]=leg==1?gaia(&d,h,1,0):gaia(&d,h,2,0)-gaia(&d,h,1,0);}
    while(b<1&&steps<1200){double nb=nextb(L,np,b,wt,FR);Z[leg]+=lme(wt,np);
      resamp(X,np,wt,T);b=nb;perm(X,np);
      for(int i=0;i<np;i++){double*h=X+i*ND;double a=gaia(&d,h,1,0);P0[i]=prior(&d,h)+tess(&d,h)+(leg==2?a:0);L[i]=leg==1?a:gaia(&d,h,2,0)-a;}
      int S=b>=1?3*sweeps:sweeps;for(int q=0;q<S;q++)for(int i=0;i<np;i++){double h[ND];prop(X,np,i,ac,nac,h);nt_++;double p=prior(&d,h);if(p<-1e299)continue;p+=tess(&d,h);double a=gaia(&d,h,1,0),l;if(leg==2){p+=a;l=gaia(&d,h,2,0)-a;}else l=a;
        if(log(un())<p-P0[i]+b*(l-L[i])){memcpy(X+i*ND,h,ND*8);P0[i]=p;L[i]=l;na++;}}steps++;}
    acc[leg]=na/(double)(nt_+1);}
  free(L);free(wt);free(T);free(P0);free(L2);return steps;}
void eval_gaia(int g,const double*gt,const double*gx,const double*gy,const double*gv,const int*gty,const int*gc,const int*gpre,int nt,const double*Dp,const double*Ds,double wp,double ws,double s0p,double s0s,double sprior,int model,int quietpre,double tref,int np,const double*X,double*O){
  tab();D d={0,0,0,0,0,tref,g,gt,gx,gy,gv,gty,gc,gpre,nt,Dp,Ds,wp,ws,s0p,s0s,sprior,model,quietpre};for(int i=0;i<np;i++)O[4*i+3]=gaia(&d,X+i*ND,2,O+4*i);}
void curve(int model,double tref,int np,const double*X,int nt,const double*t,double*O){tab();for(int i=0;i<np;i++){const double*h=X+i*ND;double w=TP/exp(h[0]),sq=sqrt(1-h[1]*h[1]);for(int k=0;k<nt;k++){double x=(t[k]-tref)/1000,o=h[4]+h[6]*x;if(model==1)o+=h[7]*x*x;if(model==2){double c,s;cs(h[1],h[2]+w*(t[k]-tref),&c,&s);o+=h[8]*sq*s+h[9]*(c-h[1]);}O[i*nt+k]=o;}}}
