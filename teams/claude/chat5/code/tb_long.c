#include "tb.c"
// long-term: every nsk steps write t, inner e, inner tilt to the sky (deg), inner w (deg), angle between the orbits (deg), outer e, inner a, node (deg)
int evolve(const double*p,double t0,double span,double hfrac,int nout,double*out){
  double m[3]={p[0],p[1],p[2]},M12=m[0]+m[1],Mt=M12+m[2],r1[3],v1[3],r2[3],v2[3],r[9],v[9];el(GG*M12,p[3],p[4],p[5],p[6],p[7],p[8],r1,v1);el(GG*Mt,p[9],p[10],p[11],p[12],p[13],p[14],r2,v2);
  for(int i=0;i<3;i++){double b=-m[2]/Mt*r2[i],vb=-m[2]/Mt*v2[i];r[i]=b-m[1]/M12*r1[i];r[3+i]=b+m[0]/M12*r1[i];r[6+i]=b+r2[i];v[i]=vb-m[1]/M12*v1[i];v[3+i]=vb+m[0]/M12*v1[i];v[6+i]=vb+v2[i];}
  double h=p[3]*hfrac*(span<0?-1:1);long ns=(long)(fabs(span/h)/nout);if(ns<1)ns=1;double t=t0;
  for(int k=0;k<nout;k++){for(long j=0;j<ns;j++){step(m,r,v,h);t+=h;}
    double x[3],u[3],X[3],U[3];for(int i=0;i<3;i++){x[i]=r[3+i]-r[i];u[i]=v[3+i]-v[i];double c=(m[0]*r[i]+m[1]*r[3+i])/M12,cv=(m[0]*v[i]+m[1]*v[3+i])/M12;X[i]=r[6+i]-c;U[i]=v[6+i]-cv;}
    double L[3]={x[1]*u[2]-x[2]*u[1],x[2]*u[0]-x[0]*u[2],x[0]*u[1]-x[1]*u[0]},K[3]={X[1]*U[2]-X[2]*U[1],X[2]*U[0]-X[0]*U[2],X[0]*U[1]-X[1]*U[0]},l=sqrt(L[0]*L[0]+L[1]*L[1]+L[2]*L[2]),q=sqrt(K[0]*K[0]+K[1]*K[1]+K[2]*K[2]),mu=GG*M12,Mu=GG*Mt,rr=sqrt(x[0]*x[0]+x[1]*x[1]+x[2]*x[2]),RR=sqrt(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]);
    double e[3]={(u[1]*L[2]-u[2]*L[1])/mu-x[0]/rr,(u[2]*L[0]-u[0]*L[2])/mu-x[1]/rr,(u[0]*L[1]-u[1]*L[0])/mu-x[2]/rr},E[3]={(U[1]*K[2]-U[2]*K[1])/Mu-X[0]/RR,(U[2]*K[0]-U[0]*K[2])/Mu-X[1]/RR,(U[0]*K[1]-U[1]*K[0])/Mu-X[2]/RR};
    double ei=sqrt(e[0]*e[0]+e[1]*e[1]+e[2]*e[2]),eo=sqrt(E[0]*E[0]+E[1]*E[1]+E[2]*E[2]),inc=acos(L[2]/l),nx=-L[1],ny=L[0],nn=sqrt(nx*nx+ny*ny),cw=(e[0]*nx+e[1]*ny)/(ei*nn+1e-30),w=acos(cw>1?1:cw<-1?-1:cw);if(e[2]<0)w=2*M_PI-w;
    double cm=(L[0]*K[0]+L[1]*K[1]+L[2]*K[2])/(l*q);double*o=out+8*k;o[0]=t;o[1]=ei;o[2]=inc*180/M_PI;o[3]=w*180/M_PI;o[4]=acos(cm>1?1:cm<-1?-1:cm)*180/M_PI;o[5]=eo;double en=(u[0]*u[0]+u[1]*u[1]+u[2]*u[2])/2-mu/rr;o[6]=-mu/2/en;o[7]=atan2(ny,nx)*180/M_PI;}
  return nout;}
