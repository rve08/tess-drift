
#include <math.h>
#include <stdlib.h>
/* box search: t (days), y (dip positive), w (weight); periods P[np]; bin = 0.5 h; lengths L[nl] in bins, noise factor beta[nl]; out: snr, depth, phase start, length */
void bls(const double*t,const double*y,const double*w,long n,const double*P,long np,double bin,const int*L,const double*beta,int nl,double*snr,double*dep,double*ph,int*len){
  double Wt=0,St=0; for(long i=0;i<n;i++){Wt+=w[i];St+=w[i]*y[i];}
  int mx=4000; double*a=malloc(2*mx*8),*b=malloc(2*mx*8);
  for(long k=0;k<np;k++){ int nb=(int)ceil(P[k]/bin); double f=1/P[k],bn=nb; for(int j=0;j<nb;j++)a[j]=b[j]=0;
    for(long i=0;i<n;i++){double x=t[i]*f; x-=floor(x); int j=(int)(x*bn); if(j>=nb)j=nb-1; a[j]+=w[i]*y[i]; b[j]+=w[i];}
    double best=0,bd=0,bp=0; int bl=0;
    for(int l=0;l<nl;l++){int m=(int)floor(L[l]*bin/P[k]*nb+.5); if(m<1)m=1; if(m>nb/3)continue; double s=0,q=0; for(int j=0;j<m;j++){s+=a[j];q+=b[j];}
      for(int j=0;j<nb;j++){ if(q>0&&q<Wt){double d=s/q-(St-s)/(Wt-q); double z=d*sqrt(q*(1-q/Wt))/beta[l]; if(z>best){best=z;bd=d;bp=(double)j/nb;bl=L[l];}} int e=(j+m)%nb; s+=a[e]-a[j]; q+=b[e]-b[j]; } }
    snr[k]=best;dep[k]=bd;ph[k]=bp;len[k]=bl; }
  free(a);free(b);}
