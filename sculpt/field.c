// Signed-distance field made of smooth-blended primitives.
#include <math.h>
#include <stdlib.h>
typedef struct { int type, group, op, pad; double c[3], M[9], b[3], r0, r1, rad[3], ds, k; } Prim;
typedef struct { int op; double k; } Group;
static inline double smin(double a,double b,double k){ if(k<=1e-9) return a<b?a:b; double h=k-fabs(a-b); if(h<=0) return a<b?a:b; h/=k; return (a<b?a:b)-h*h*k*0.25; }
static inline double prim(const Prim*p,const double*x){
  double d[3]={x[0]-p->c[0],x[1]-p->c[1],x[2]-p->c[2]};
  double q[3]={p->M[0]*d[0]+p->M[1]*d[1]+p->M[2]*d[2],p->M[3]*d[0]+p->M[4]*d[1]+p->M[5]*d[2],p->M[6]*d[0]+p->M[7]*d[1]+p->M[8]*d[2]};
  if(p->type==0){
    double a=q[0]/p->rad[0],b=q[1]/p->rad[1],c=q[2]/p->rad[2];
    double k0=sqrt(a*a+b*b+c*c)+1e-9; a/=p->rad[0];b/=p->rad[1];c/=p->rad[2];
    double k1=sqrt(a*a+b*b+c*c)+1e-9; return k0*(k0-1.0)/k1;
  }
  const double*ba=p->b; double l2=ba[0]*ba[0]+ba[1]*ba[1]+ba[2]*ba[2]+1e-12, rr=p->r0-p->r1, a2=l2-rr*rr, il2=1.0/l2;
  if(a2<0)a2=1e-9;
  double y=q[0]*ba[0]+q[1]*ba[1]+q[2]*ba[2], z=y-l2;
  double vx=q[0]*l2-ba[0]*y, vy=q[1]*l2-ba[1]*y, vz=q[2]*l2-ba[2]*y, x2=vx*vx+vy*vy+vz*vz, y2=y*y*l2, z2=z*z*l2;
  double k=(rr>0?1:(rr<0?-1:0))*rr*rr*x2, r;
  if((z>0?1:(z<0?-1:0))*a2*z2>k) r=sqrt(x2+z2)*il2-p->r1;
  else if((y>0?1:(y<0?-1:0))*a2*y2<k) r=sqrt(x2+y2)*il2-p->r0;
  else r=(sqrt(x2*a2*il2)+y*rr)*il2-p->r0;
  return r*p->ds;
}
static double evalp(const Prim*P,int n,const Group*G,int ng,const double*x){
  double g[256]; for(int i=0;i<ng;i++) g[i]=1e3;
  for(int i=0;i<n;i++){ double d=prim(P+i,x); int j=P[i].group; if(P[i].op==0) g[j]=smin(g[j],d,P[i].k); else g[j]=-smin(-g[j],d,P[i].k); }
  double f=1e3;
  for(int j=0;j<ng;j++){ if(G[j].op==0) f=smin(f,g[j],G[j].k); else f=-smin(-f,g[j],G[j].k); }
  return f;
}
void field(const Prim*P,int n,const Group*G,int ng,const double*X,long m,double*out){
  #pragma omp parallel for schedule(static,1024)
  for(long i=0;i<m;i++) out[i]=evalp(P,n,G,ng,X+3*i);
}
void grid(const Prim*P,int n,const Group*G,int ng,const double*o,double h,int nx,int ny,int nz,float*out){
  // coarse skip: blocks of 4 far from the surface get the centre value
  #pragma omp parallel for schedule(dynamic,1)
  for(int bi=0;bi<nx;bi+=4) for(int bj=0;bj<ny;bj+=4) for(int bk=0;bk<nz;bk+=4){
    double c[3]={o[0]+(bi+1.5)*h,o[1]+(bj+1.5)*h,o[2]+(bk+1.5)*h}; double f=evalp(P,n,G,ng,c);
    int far=fabs(f)>h*9.0;
    for(int i=bi;i<bi+4&&i<nx;i++)for(int j=bj;j<bj+4&&j<ny;j++)for(int k=bk;k<bk+4&&k<nz;k++){
      double x[3]={o[0]+i*h,o[1]+j*h,o[2]+k*h}; out[((long)i*ny+j)*nz+k]=(float)(far?f:evalp(P,n,G,ng,x)); }
  }
}
void dists(const Prim*P,int n,const double*X,long m,double*out){
  #pragma omp parallel for
  for(long i=0;i<m;i++) for(int j=0;j<n;j++) out[i*n+j]=prim(P+j,X+3*i);
}
