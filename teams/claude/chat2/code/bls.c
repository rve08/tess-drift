#include <math.h>
#include <stdlib.h>
#include <string.h>
// box search: for each frequency fold in nb bins, best box of width w bins
void bls(int n,const double*t,const double*y,int nf,double f0,double df,int nb,int w1,int w2,double*o,double*ph){double*s=malloc(8*nb*2),*c=malloc(8*nb*2);for(int k=0;k<nf;k++){double f=f0+k*df;memset(s,0,16*nb);memset(c,0,16*nb);for(int i=0;i<n;i++){double p=t[i]*f;p-=floor(p);int b=(int)(p*nb);s[b]+=y[i];c[b]+=1;}for(int b=0;b<nb;b++){s[nb+b]=s[b];c[nb+b]=c[b];}double best=0,bp=0;for(int w=w1;w<=w2;w++){double S=0,C=0;for(int b=0;b<w;b++){S+=s[b];C+=c[b];}for(int b=0;b<nb;b++){if(C>5&&S<0){double v=-S/sqrt(C);if(v>best){best=v;bp=(b+w*.5)/nb;}}S+=s[b+w]-s[b];C+=c[b+w]-c[b];}}o[k]=best;ph[k]=bp-floor(bp);}free(s);free(c);}
