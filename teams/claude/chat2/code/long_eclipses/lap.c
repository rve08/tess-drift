// repeated faint nights: best start (anchor) and lap; each lap's signal clipped to +-8
#include <math.h>
#include <string.h>
void scan(int n,const double*t,const double*d,const double*w,int na,const double*anc,double lo,double hi,double step,double H,double*best){
 static double sw[4096],sd[4096];int nq=(int)((hi-lo)/step)+1;
 for(int a=0;a<na;a++)for(int k=0;k<nq;k++){double q=lo+k*step,T0=anc[a];int n0=(int)floor((t[0]-T0)/q)-1,nn=(int)ceil((t[n-1]-T0)/q)+2-n0;if(nn>4095)continue;
  for(int j=0;j<nn;j++)sw[j]=sd[j]=0;
  int i=0;for(int j=0;j<nn;j++){double c=T0+(j+n0)*q;int l=i,r=n;while(l<r){int m=(l+r)/2;if(t[m]<c-H)l=m+1;else r=m;}i=l;for(;i<n&&t[i]<c+H;i++){sw[j]+=w[i];sd[j]+=w[i]*d[i];}}
  int N=0,g=0;double S=0,A=0,B=0;for(int j=0;j<nn;j++)if(sw[j]>0){double z=sd[j]/sqrt(sw[j]);if(z>3)g++;A+=sd[j];B+=sw[j];if(z>8)z=8;if(z<-8)z=-8;S+=z;N++;}
  if(N>1&&g>=3){S/=sqrt(N);if(S>best[0]){best[0]=S;best[1]=q;best[2]=T0;best[3]=H;best[4]=N;best[5]=g;best[6]=A/B;}}}
}
