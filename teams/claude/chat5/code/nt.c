// light travel + pull of the other pair: search at every lap on TESS times and on tabulated misfit of single light points
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define NT 384
typedef struct{int n,m;const double*t,*y,*w,*N;const int*k; // TESS: times, whitened inverse etc
 double*Q; int nl;const double*tl;const int*kl;const float*tab;int ng;double h[2],st[2];double P2[2];const double*NL;double lim,scale;double*S;} D;
static double kep(double M,double e){double E=M+e*sin(M);for(int i=0;i<30;i++){double d=(E-e*sin(E)-M)/(1-e*cos(E));E-=d;if(fabs(d)<1e-9)break;}return E;}
static void tb(double e,double*T){double se=sqrt(1-e*e),f=pow(1-e*e,-1.5);double E=0;for(int i=0;i<=NT;i++){double M=2*M_PI*i/NT;if(i){E+=2*M_PI/NT/(1-e*cos(E));for(int j=0;j<20;j++){double dd=(E-e*sin(E)-M)/(1-e*cos(E));E-=dd;if(fabs(dd)<1e-7)break;}}double c=cos(E)-e,s=se*sin(E),nu=atan2(s,c);if(nu<0)nu+=2*M_PI;if(i==0)nu=0;if(i==NT)nu=2*M_PI;T[3*i]=c;T[3*i+1]=s;T[3*i+2]=f*(nu-M+e*sin(nu));}}
static inline void lk(const double*T,double ph,double*o){ph-=floor(ph);double x=ph*NT;int i=(int)x;double f=x-i;const double*a=T+3*i;for(int q=0;q<3;q++)o[q]=a[q]*(1-f)+a[q+3]*f;}
// misfit of one orbit. p: P,tau,om,K,qa with table T. nuisances from TESS least squares (S = pinv of whitened N, m x n). K<0: best K from TESS
static double LB;
static double chi(const D*d,const double*T,double P,double tau,double om,double*K,double qa,double*c0,double*ct,double cut){int n=d->n,m=d->m;double A[256],B[256],s=sin(om),c=cos(om),G=86400./(2*M_PI*P),o[3],q[2]={qa,1-qa},sg[2]={1,-1};
 for(int i=0;i<n;i++){int k=d->k[i];lk(T,d->t[i]/P-tau,o);A[i]=q[k]*sg[k]*(o[0]*s+o[1]*c)*d->w[i];B[i]=(d->y[i]-q[k]*o[2]*G*d->P2[k])*d->w[i];}
 double a[256],b[256];memcpy(a,A,n*8);memcpy(b,B,n*8);for(int j=0;j<m;j++){double x=0,y=0;const double*Q=d->Q+j*n;for(int i=0;i<n;i++){x+=Q[i]*A[i];y+=Q[i]*B[i];}for(int i=0;i<n;i++){a[i]-=x*Q[i];b[i]-=y*Q[i];}}
 double aa=0,ab=0,bb=0;for(int i=0;i<n;i++){aa+=a[i]*a[i];ab+=a[i]*b[i];bb+=b[i]*b[i];}double Km=499.005*cbrt(d->lim*(P/365.25)*(P/365.25)),k_=*K;if(k_<0){k_=aa>0?ab/aa:0;if(k_<0)k_=0;}if(k_>Km)k_=Km;*K=k_;double x2=bb-2*k_*ab+k_*k_*aa;*ct=x2;if(x2+LB*1.15-20>cut){*c0=0;return 1e29;}
 double cf[8]={0};for(int j=0;j<m;j++){double x=0;for(int i=0;i<n;i++)x+=d->S[j*n+i]*(B[i]-k_*A[i]);cf[j]=x;}
 double L=0;for(int i=0;i<d->nl;i++){int k=d->kl[i];lk(T,d->tl[i]/P-tau,o);double z=q[k]*(sg[k]*k_*(o[0]*s+o[1]*c)+o[2]*G*d->P2[k]);const double*r=d->NL+i*m;for(int j=0;j<m;j++)z+=cf[j]*r[j];double x=(z+d->h[k])/d->st[k];if(x>=0&&x<d->ng-1){int g=(int)x;double f=x-g;const float*u=d->tab+(size_t)i*d->ng;L+=u[g]*(1-f)+u[g+1]*f;}}
 *c0=L*d->scale;if(*c0<LB)LB=*c0;return x2+*c0;}
static unsigned long long R_;static double U(){R_^=R_<<13;R_^=R_>>7;R_^=R_<<17;return (R_>>11)*(1./9007199254740992.);}static double Gs(){return sqrt(-2*log(U()+1e-300))*cos(2*M_PI*U());}
// out: nP x 8: chi, P,e,tau,om,K,qa, tess part
void search(int n,int m,const double*t,const double*y,const double*w,const int*k,const double*Q,const double*S,int nl,const double*tl,const int*kl,const float*tab,int ng,const double*h,const double*st,const double*P2,const double*NL,double lim,double scale,int nP,const double*PP,int nt,int nw,int npol,int nstart,const double*init,unsigned long long seed,double*out){
 D d={n,m,t,y,w,NULL,k,(double*)Q,nl,tl,kl,tab,ng,{h[0],h[1]},{st[0],st[1]},{P2[0],P2[1]},NL,lim,scale,(double*)S};LB=0;R_=seed*2654435761ULL+88172645463325252ULL;
 static const double EE[6]={0.02,.2,.38,.55,.7,.82};double*T=malloc(6*3*(NT+1)*8),*Tq=malloc(3*(NT+1)*8);for(int e=0;e<6;e++)tb(EE[e],T+e*3*(NT+1));
 for(int ip=0;ip<nP;ip++){double P=PP[ip];double bs[8][7];int nb=0;for(int i=0;i<8;i++)bs[i][0]=1e30;
  for(int ie=0;ie<6;ie++){double loc[7]={1e30};int na=ie==0?1:nt;for(int it=0;it<na;it++)for(int iw=0;iw<nw;iw++){double K=-1,c0,ct,om=2*M_PI*iw/nw,x=chi(&d,T+ie*3*(NT+1),P,(double)it/nt,om,&K,.5,&c0,&ct,loc[0]);if(x<loc[0]){loc[0]=x;loc[1]=EE[ie];loc[2]=(double)it/nt;loc[3]=om;loc[4]=K;loc[5]=.5;}}
   memcpy(bs[nb++],loc,sizeof loc);}
  if(init){double c0,ct,K=init[7*ip+5];tb(init[7*ip+2],Tq);bs[6][0]=chi(&d,Tq,P,init[7*ip+3],init[7*ip+4],&K,init[7*ip+6],&c0,&ct,1e30);bs[6][1]=init[7*ip+2];bs[6][2]=init[7*ip+3];bs[6][3]=init[7*ip+4];bs[6][4]=K;bs[6][5]=init[7*ip+6];nb=7;}
  double best[7]={1e30};for(int s=0;s<nstart;s++){int j=0;for(int i=1;i<nb;i++)if(bs[i][0]<bs[j][0])j=i;double v[6];memcpy(v,bs[j],sizeof v);bs[j][0]=1e31;double sz=1;int fail=0;
   for(int it=0;it<npol;it++){double u[6];memcpy(u,v,sizeof u);u[1]=v[1]+sz*.06*Gs();u[2]=v[2]+sz*.03*Gs();u[3]=v[3]+sz*.2*Gs()-0*2*M_PI*(u[2]-v[2]);if(U()<.5)u[3]-=2*M_PI*(u[2]-v[2]);u[5]=v[5]+sz*.04*Gs();if(u[1]<0)u[1]=-u[1];if(u[1]>.85)u[1]=.85;if(u[5]<.15)u[5]=.15;if(u[5]>.85)u[5]=.85;double K=U()<.4?-1:v[4]*(1+.1*sz*Gs()),c0,ct;if(K==-1){}else if(K<0)K=0;tb(u[1],Tq);u[0]=chi(&d,Tq,P,u[2],u[3],&K,u[5],&c0,&ct,v[0]);u[4]=K;if(u[0]<v[0]){memcpy(v,u,sizeof u);fail=0;sz=fmin(sz*1.3,2);}else if(++fail>12){sz=fmax(sz*.6,.02);fail=0;}}
   if(v[0]<best[0])memcpy(best,v,sizeof v);}
  double c0,ct,K=best[4];tb(best[1],Tq);double x=chi(&d,Tq,P,best[2],best[3],&K,best[5],&c0,&ct,1e30);double*o=out+8*ip;o[0]=x;o[1]=P;o[2]=best[1];o[3]=best[2];o[4]=best[3];o[5]=K;o[6]=best[5];o[7]=ct;}
 free(T);free(Tq);}
