// gcc -O3 -march=native -ffast-math -shared -fPIC gclk.c -o gclk.so -lm
#include <math.h>
#include <string.h>
#define MP 21
// t days (centred), m mags, w=1/s^2, V orbit wave; returns min chi2 over f grid for each A
static double fit(int n,const double*t,const double*m,const double*w,const double*V,double f,double A,int H,double mm){
  int p=2*H+1;double N[MP][MP]={{0}},b[MP]={0};double x[MP];
  for(int i=0;i<n;i++){double ph=6.283185307179586*f*(t[i]-A*V[i]);double c1=cos(ph),s1=sin(ph),c=1,s=0;x[0]=1;
    for(int h=1;h<=H;h++){double c2=c*c1-s*s1;s=s*c1+c*s1;c=c2;x[2*h-1]=c;x[2*h]=s;}
    for(int a=0;a<p;a++){double v=x[a]*w[i];b[a]+=v*m[i];for(int k=0;k<=a;k++)N[a][k]+=v*x[k];}}
  double g=0;for(int a=0;a<p;a++)N[a][a]*=1+1e-7;
  for(int a=0;a<p;a++){for(int k=0;k<=a;k++){double s=N[a][k];for(int j=0;j<k;j++)s-=N[a][j]*N[k][j];if(a==k){if(s<=0)return 1e30;N[a][a]=sqrt(s);}else N[a][k]=s/N[k][k];}
    double s=b[a];for(int j=0;j<a;j++)s-=N[a][j]*b[j];b[a]=s/N[a][a];g+=b[a]*b[a];}
  return mm-g;}
void scan(int n,const double*t,const double*m,const double*w,const double*V,int nf,const double*f,int na,const double*A,int H,double*out,double*fb){
  double mm=0;for(int i=0;i<n;i++)mm+=w[i]*m[i]*m[i];
  for(int a=0;a<na;a++){double b=1e30,q;for(int k=0;k<nf;k++){q=fit(n,t,m,w,V,f[k],A[a],H,mm);if(q<b){b=q;fb[a]=f[k];}}out[a]=b;}}
