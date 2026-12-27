/* Jacobi relative vectors: r = inner separation, R = outer companion
   minus inner centre. Units AU, day, solar mass. Equal inner masses.
   Axes x,y in sky plane, z away from observer. */
#include <math.h>
#define PI 3.141592653589793
#define K (4*PI*PI/(365.25*365.25))
static inline double inv3(double x){return 1/(x*sqrt(x));}
static inline void rhs(const double *x,double *y,double mu,double frac){
    double p=0,m=0,r=0;
    for(int i=0;i<3;i++){
        double u=x[i]*.5,b=x[i+3];
        p+=(b+u)*(b+u); m+=(b-u)*(b-u); r+=4*u*u;
    }
    p=inv3(p);m=inv3(m);r=inv3(r);
    for(int i=0;i<3;i++){
        double a=x[i],b=x[i+3],l=(b+a*.5)*p,h=(b-a*.5)*m;
        y[i]=x[i+6]; y[i+3]=x[i+9];
        y[i+6]=mu*(-(1-frac)*r*a+frac*(h-l));
        y[i+9]=-mu*.5*(h+l);
    }
}
static void state(double *x,double P,double e,double E,double w,double inc,double node,double mu){
    double n=2*PI/P,a=cbrt(mu/(n*n)),c=cos(E),s=sin(E);
    for(int j=0;j<2;j++){
        double u=j?-a*n*s/(1-e*c):a*(c-e);
        double v=a*sqrt(1-e*e)*(j?n*c/(1-e*c):s);
        double X=cos(w)*u-sin(w)*v,Z=sin(w)*u+cos(w)*v;
        x[6*j]=X*cos(node)-Z*cos(inc)*sin(node);
        x[6*j+1]=X*sin(node)+Z*cos(inc)*cos(node);
        x[6*j+2]=Z*sin(inc);
    }
}
static inline double impact(const double *x){return x[0]*x[6]+x[1]*x[7];}
static inline void step(double *x,double h,double mu,double f){
    double k1[12],k2[12],k3[12],k4[12],y[12];
    rhs(x,k1,mu,f);
    for(int i=0;i<12;i++)y[i]=x[i]+h*.5*k1[i];
    rhs(y,k2,mu,f);
    for(int i=0;i<12;i++)y[i]=x[i]+h*.5*k2[i];
    rhs(y,k3,mu,f);
    for(int i=0;i<12;i++)y[i]=x[i]+h*k3[i];
    rhs(y,k4,mu,f);
    for(int i=0;i<12;i++)x[i]+=h/6*(k1[i]+2*k2[i]+2*k3[i]+k4[i]);
}
/* Sixth-order symmetric composition of drift-kick-drift steps. */
static inline void advance(double *x,double h,double mu,double f){
    static const double co[7]={.7845136104775573,.23557321335935813,-1.177679984178871,
        1.3151863206839112,-1.177679984178871,.23557321335935813,.7845136104775573};
    double der[12];
    for(int j=0;j<7;j++){
        double d=co[j]*h;
        for(int i=0;i<6;i++)x[i]+=.5*d*x[i+6];
        rhs(x,der,mu,f);
        for(int i=6;i<12;i++)x[i]+=d*der[i];
        for(int i=0;i<6;i++)x[i]+=.5*d*x[i+6];
    }
}
/* Orbit-averaged tidal+relativistic apsidal advance in radians/day.
   Rotate the inner Kepler ellipse within its instantaneous orbital plane. */
static void precess(double *x,double a){
    double s=sin(a),c=cos(a),n[3],u=0;
    for(int j=0;j<3;j++){
        int b=(j+1)%3,k=(j+2)%3;
        n[j]=x[b]*x[6+k]-x[k]*x[6+b];u+=n[j]*n[j];
    }
    for(int j=0;j<3;j++)n[j]/=sqrt(u);
    for(int k=0;k<=6;k+=6){
        double v[3];
        for(int j=0;j<3;j++)v[j]=c*x[k+j]+s*(n[(j+1)%3]*x[k+(j+2)%3]-n[(j+2)%3]*x[k+(j+1)%3]);
        for(int j=0;j<3;j++)x[k+j]=v[j];
    }
}
__declspec(dllexport) int events(double *q,int N,int steps,double *out){
    /* t0 is inner conjunction at true longitude pi/2. start 0.1P earlier. */
    double T=q[0],P=q[1],e=q[2],w=q[3],mu=K*q[11],f=q[12],h=P/steps;
    double v=PI*.5-w,E=atan2(sqrt(1-e*e)*sin(v),e+cos(v)),M=E-e*sin(E)-.2*PI;
    double x[12],y[12];
    for(int i=0;i<9;i++)E-=(E-e*sin(E)-M)/(1-e*cos(E));
    state(x,P,e,E,w,q[4],q[5],mu*(1-f));
    double start=T-P*.1;
    M=2*PI*(start-q[8])/q[6]; E=M; e=q[7];
    for(int i=0;i<12;i++)E-=(E-e*sin(E)-M)/(1-e*cos(E));
    state(x+3,q[6],e,E,q[9],q[10],0,mu);
    int j=0;
    for(int it=0;it<steps*(N/2+5)&&j<N;it++){
        double d=impact(x);
        for(int i=0;i<12;i++)y[i]=x[i];
        precess(x,.5*q[13]*h);advance(x,h,mu,f);precess(x,.5*q[13]*h);
        if(d<=0 && impact(x)>0){
            if((x[2]>0)!=(j%2==0))return -1;
            double dt=-d*h/(impact(x)-d),z[12],dz[12];
            for(int i=0;i<4;i++){
                for(int l=0;l<12;l++)z[l]=y[l];
                step(z,dt,mu,f);precess(z,dt*q[13]);
                rhs(z,dz,mu,f);
                dt-=impact(z)/(z[6]*z[6]+z[7]*z[7]+z[0]*dz[6]+z[1]*dz[7]);
            }
            out[4*j]=start+it*h+dt;
            out[4*j+1]=-f*z[5]*499.004784;
            out[4*j+2]=hypot(z[0],z[1]);
            out[4*j+3]=hypot(z[6],z[7]);
            j++;
        }
    }
    return j;
}

