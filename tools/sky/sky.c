/* Renders the sky domes: real scattering in the air, volumetric clouds, high cirrus.
     gcc -O3 -march=native -ffast-math -fopenmp sky.c -o sky -lm
     ./sky MOOD out.f32 W H spp            the dome, in the layout js/world.js reads (azimuth across, height^.588 up)
     ./sky MOOD out.f32 W H spp yaw pitch fov      a camera view, for looking at clouds
   Writes W*H*3 floats, top row first. bake.py turns them into tex/sky_*.webp. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float x, y, z; } V; static inline V v(float x, float y, float z) { return (V){x, y, z}; } static inline V add(V a, V b) { return v(a.x+b.x,a.y+b.y,a.z+b.z); } static inline V mul(V a, float k) { return v(a.x*k,a.y*k,a.z*k); } static inline V had(V a, V b) { return v(a.x*b.x,a.y*b.y,a.z*b.z); } static inline float dot(V a, V b) { return a.x*b.x+a.y*b.y+a.z*b.z; } static inline V nrm(V a) { return mul(a, 1/sqrtf(dot(a,a))); } static inline V vexp(V a) { return v(expf(a.x),expf(a.y),expf(a.z)); }
static inline float cl(float x, float a, float b) { return x<a?a:x>b?b:x; } static inline float ss(float a, float b, float x) { x=cl((x-a)/(b-a),0,1); return x*x*(3-2*x); } static inline float mixf(float a, float b, float t) { return a+(b-a)*t; } static inline float remap(float x, float a, float b, float c, float d) { return c+(x-a)/(b-a)*(d-c); }
static inline unsigned hsh(unsigned x) { x^=x>>16; x*=0x7feb352dU; x^=x>>15; x*=0x846ca68bU; x^=x>>16; return x; } static inline float rnd(unsigned *s) { *s=*s*747796405U+2891336453U; return hsh(*s)*(1.f/4294967296.f); }
#define PI 3.14159265f
/* ---------- tiled noise volumes ---------- */
#define NB 160
#define ND 96
static float *Tb, *Td;
static inline float h3(int x,int y,int z,int s) { return hsh((unsigned)x*73856093u^(unsigned)y*19349663u^(unsigned)z*83492791u^(unsigned)s*2654435761u)*(1.f/4294967296.f); }
static float grad(int x,int y,int z,int s,float fx,float fy,float fz) { unsigned h=hsh((unsigned)x*73856093u^(unsigned)y*19349663u^(unsigned)z*83492791u^(unsigned)s*2654435761u)&15; float a=h<8?fx:fy,b=h<4?fy:(h==12||h==14)?fx:fz; return ((h&1)?-a:a)+((h&2)?-b:b); }
static float perlin(float x,float y,float z,int P,int s) { int i=floorf(x),j=floorf(y),k=floorf(z); float f=x-i,g=y-j,h=z-k,u=f*f*f*(f*(f*6-15)+10),w=g*g*g*(g*(g*6-15)+10),t=h*h*h*(h*(h*6-15)+10); float r[2][2][2]; for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)r[a][b][c]=grad(((i+a)%P+P)%P,((j+b)%P+P)%P,((k+c)%P+P)%P,s,f-a,g-b,h-c); float q=0; for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)q+=r[a][b][c]*(a?u:1-u)*(b?w:1-w)*(c?t:1-t); return q; }
static float worley(float x,float y,float z,int P,int s) { int i=floorf(x),j=floorf(y),k=floorf(z); float m=9; for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){ int X=((i+a)%P+P)%P,Y=((j+b)%P+P)%P,Z=((k+c)%P+P)%P; float dx=i+a+h3(X,Y,Z,s)-x,dy=j+b+h3(X,Y,Z,s+1)-y,dz=k+c+h3(X,Y,Z,s+2)-z,d=dx*dx+dy*dy+dz*dz; if(d<m)m=d; } return 1-fminf(sqrtf(m),1); }
static void noises(void) { Tb=malloc(NB*NB*NB*4); Td=malloc(ND*ND*ND*4);
  #pragma omp parallel for
  for(int k=0;k<NB;k++)for(int j=0;j<NB;j++)for(int i=0;i<NB;i++){ float x=(float)i/NB,y=(float)j/NB,z=(float)k/NB,p=0,a=1,n=0; for(int o=0,f=5;o<5;o++,f*=2,a*=.5){p+=a*perlin(x*f,y*f,z*f,f,o);n+=a;} p=p/n*1.1f+.5f; float w=worley(x*5,y*5,z*5,5,20)*.55f+worley(x*10,y*10,z*10,10,30)*.28f+worley(x*20,y*20,z*20,20,40)*.17f; Tb[(k*NB+j)*NB+i]=cl(remap(p,w-1,1,0,1)*.6f+w*.55f-.12f,0,1); }
  #pragma omp parallel for
  for(int k=0;k<ND;k++)for(int j=0;j<ND;j++)for(int i=0;i<ND;i++){ float x=(float)i/ND,y=(float)j/ND,z=(float)k/ND; Td[(k*ND+j)*ND+i]=worley(x*4,y*4,z*4,4,50)*.54f+worley(x*8,y*8,z*8,8,60)*.29f+worley(x*16,y*16,z*16,16,70)*.17f; } }
static inline float tex(const float*T,int N,float x,float y,float z) { x*=N;y*=N;z*=N; int i=floorf(x),j=floorf(y),k=floorf(z); float f=x-i,g=y-j,h=z-k; i=((i%N)+N)%N;j=((j%N)+N)%N;k=((k%N)+N)%N; int i1=i+1==N?0:i+1,j1=j+1==N?0:j+1,k1=k+1==N?0:k+1; const float*a=T+(k*N+j)*N,*b=T+(k*N+j1)*N,*c=T+(k1*N+j)*N,*d=T+(k1*N+j1)*N; return ((a[i]*(1-f)+a[i1]*f)*(1-g)+(b[i]*(1-f)+b[i1]*f)*g)*(1-h)+((c[i]*(1-f)+c[i1]*f)*(1-g)+(d[i]*(1-f)+d[i1]*f)*g)*h; }
static float fbm2(float x,float y,int s,int o) { float p=0,a=.5; for(int i=0;i<o;i++){ p+=a*perlin(x,y,i*3.7f+.5f,4096,s+i); x=x*2.03f+17.1f;y=y*2.03f+9.2f;a*=.5; } return p; }
/* ---------- the mood ---------- */
typedef struct { const char*n; V sun; float turb, E; float base, top, cov, sig, seed; float cir; V hz; float rag; float day; } Mood;
static const Mood MM[] = {
  {"dusk",   {-.30f,.125f,-1}, 2.6f, 1, .95f, 2.7f, .40f, 46, 3.7f, .55f, {1,1,1}, .62f, 1},
  {"haze",   {.55f,.62f,-.75f}, 3.4f, 1, .80f, 3.6f, .45f, 50, 11.3f, .30f, {1,1,1}, .58f, 1},
  {"monsoon",{.4f,.7f,-.6f}, 4, 1, .5f, 2, 1, 40, 5, 0, {1,1,1}, .3f, 0},
  {"night",  {.35f,.42f,-.9f}, 2.2f, 1, .9f, 2.6f, .34f, 46, 21.9f, .45f, {1,1,1}, .62f, 1},
  {"dawn",   {.42f,.062f,-1}, 3.0f, 1, 1.1f, 2.6f, .42f, 44, 31.1f, .75f, {1,1,1}, .64f, 1} };
static Mood M; static V Sun;
/* ---------- air ---------- */
#define RG 6360.f
#define RT 6460.f
static const V BR={5.802e-3f,13.558e-3f,33.1e-3f}, OZ={.650e-3f,1.881e-3f,.085e-3f}; static float MS, MA;
static inline void med(float h, V*sr, float*sm, V*ext) { float r=expf(-h/8),m=expf(-h/1.25f),o=fmaxf(0,1-fabsf(h-25)/15); *sr=mul(BR,r); *sm=MS*m; float e=(MS+MA)*m; *ext=v(sr->x+e+OZ.x*o,sr->y+e+OZ.y*o,sr->z+e+OZ.z*o); }
static float toShell(float r,float mu,float R){ float d=r*r*(mu*mu-1)+R*R; return d<0?-1:-r*mu+sqrtf(d); } static float toGround(float r,float mu){ float d=r*r*(mu*mu-1)+RG*RG; if(d<0||mu>0)return -1; float t=-r*mu-sqrtf(d); return t<0?-1:t; }
#define TU 256
#define TV 64
static V TL[TV][TU], MSL[32][32];
static V transN(float r,float mu){ if(toGround(r,mu)>0)return v(0,0,0); float t=toShell(r,mu,RT); V s=v(0,0,0); for(int i=0;i<48;i++){ float q=(i+.5f)/48,x=q*q*t,dx=2*q/48*t,h=sqrtf(r*r+x*x+2*r*x*mu)-RG; V sr,e;float sm; med(h,&sr,&sm,&e); s=add(s,mul(e,-dx)); } return vexp(s); }
static V trans(float r,float mu){ float a=cl((mu+.18f)/1.18f,0,1); a=sqrtf(a)*(TU-1); float b=sqrtf(cl((r-RG)/(RT-RG),0,1))*(TV-1); int i=a,j=b; if(i>TU-2)i=TU-2; if(j>TV-2)j=TV-2; float f=a-i,g=b-j; return add(mul(add(mul(TL[j][i],1-f),mul(TL[j][i+1],f)),1-g),mul(add(mul(TL[j+1][i],1-f),mul(TL[j+1][i+1],f)),g)); }
static V msl(float r,float mu){ float a=cl(mu*.5f+.5f,0,1)*31,b=cl((r-RG)/(RT-RG),0,1)*31; int i=a,j=b; if(i>30)i=30;if(j>30)j=30; float f=a-i,g=b-j; return add(mul(add(mul(MSL[j][i],1-f),mul(MSL[j][i+1],f)),1-g),mul(add(mul(MSL[j+1][i],1-f),mul(MSL[j+1][i+1],f)),g)); }
static inline float hg(float c,float g){ float d=1+g*g-2*g*c; return (1-g*g)/(4*PI*d*sqrtf(d)); }
static V air(V o,V d,float tmax,V*Tout,int n){ float r=sqrtf(dot(o,o)),mu=dot(o,d)/r,t=toShell(r,mu,RT),g=toGround(r,mu); if(g>0)t=g; if(tmax>0&&tmax<t)t=tmax; V L=v(0,0,0),T=v(1,1,1); float c=dot(d,Sun),pr=3/(16*PI)*(1+c*c),pm=hg(c,.80f)*.82f+hg(c,.35f)*.18f; for(int i=0;i<n;i++){ float q0=(float)i/n,q1=(i+1.f)/n,t0=q0*q0*t,t1=q1*q1*t,dt=t1-t0; V p=add(o,mul(d,(t0+t1)*.5f)); float R=sqrtf(dot(p,p)),ms=dot(p,Sun)/R; V sr,e;float sm; med(R-RG,&sr,&sm,&e); V a=vexp(mul(e,-dt)),Ts=trans(R,ms),m=msl(R,ms),S=v((sr.x*pr+sm*pm)*Ts.x+(sr.x+sm)*m.x,(sr.y*pr+sm*pm)*Ts.y+(sr.y+sm)*m.y,(sr.z*pr+sm*pm)*Ts.z+(sr.z+sm)*m.z); L=add(L,v(T.x*S.x*(1-a.x)/e.x,T.y*S.y*(1-a.y)/e.y,T.z*S.z*(1-a.z)/e.z)); T=had(T,a); } if(Tout)*Tout=T; return L; }
static void airInit(void){ MS=3.996e-3f*M.turb; MA=.44e-3f*M.turb; for(int j=0;j<TV;j++)for(int i=0;i<TU;i++){ float a=(float)i/(TU-1),b=(float)j/(TV-1); TL[j][i]=transN(RG+.001f+b*b*(RT-RG-.002f),a*a*1.18f-.18f); }
  #pragma omp parallel for
  for(int j=0;j<32;j++)for(int i=0;i<32;i++){ float r=RG+.01f+(RT-RG-.02f)*j/31,ms=i/31.f*2-1; V s=v(sqrtf(fmaxf(0,1-ms*ms)),ms,0),L2=v(0,0,0),F=v(0,0,0); int N=8; for(int a=0;a<N;a++)for(int b=0;b<N;b++){ float ct=1-2*(a+.5f)/N,ph=2*PI*(b+.5f)/N,st=sqrtf(1-ct*ct); V d=v(st*cosf(ph),ct,st*sinf(ph)); V o=v(0,r,0); float mu=ct,t=toShell(r,mu,RT),g=toGround(r,mu); if(g>0)t=g; V T=v(1,1,1); for(int k=0;k<20;k++){ float dt=t/20; V p=add(o,mul(d,(k+.5f)*dt)); float R=sqrtf(dot(p,p)),m=dot(p,s)/R; V sr,e;float sm; med(R-RG,&sr,&sm,&e); V A=vexp(mul(e,-dt)),Ts=trans(R,m); V sc=v(sr.x+sm,sr.y+sm,sr.z+sm); V q=v((1-A.x)/e.x,(1-A.y)/e.y,(1-A.z)/e.z); L2=add(L2,mul(v(T.x*sc.x*Ts.x*q.x,T.y*sc.y*Ts.y*q.y,T.z*sc.z*Ts.z*q.z),1/(4*PI))); F=add(F,v(T.x*sc.x*q.x,T.y*sc.y*q.y,T.z*sc.z*q.z)); T=had(T,A); } if(g>0){ V p=add(o,mul(d,t)); float m=dot(p,s)/RG; if(m>0)L2=add(L2,mul(had(T,trans(RG+.001f,m)),.18f*m/PI)); } } L2=mul(L2,1.f/(N*N)); F=mul(F,1.f/(N*N)); MSL[j][i]=v(L2.x/(1-F.x),L2.y/(1-F.y),L2.z/(1-F.z)); } }
/* ---------- clouds ---------- */
static float cover(float x,float z){ float a=fbm2(x*.085f+M.seed,z*.085f-M.seed,100,3)*1.5f+fbm2(x*.32f+M.seed*3,z*.32f,140,3)*.75f; return cl(ss(-.42f,.46f,a+(M.cov-.5f)*1.05f),0,1); }
/* Cumulus built the way it grows: turrets on a flat base, bulges on the turrets, bulges on the bulges. Ten of them are kept as distance volumes and scattered about, then roughened with noise while marching. */
#define NPR 10
#define GX 176
#define GY 128
#define BAND .16f
#define CELLS 200
typedef struct { float x, z, s, v, c, n, y; int p; } Puff;
static float *Pr[NPR], PTop[NPR]; static Puff *Pf; static int NPf, *Cl[CELLS*CELLS], Cn[CELLS*CELLS];
static void blob(float*G,V c,float r){ if(sqrtf(c.x*c.x+c.z*c.z)+r>1.64f)return; float k=GX/3.6f; int x0=(c.x+1.8f-r-BAND)*k,x1=(c.x+1.8f+r+BAND)*k+1,y0=(c.y+.2f-r-BAND)*k,y1=(c.y+.2f+r+BAND)*k+1,z0=(c.z+1.8f-r-BAND)*k,z1=(c.z+1.8f+r+BAND)*k+1; if(x0<0)x0=0;if(y0<0)y0=0;if(z0<0)z0=0;if(x1>GX-1)x1=GX-1;if(y1>GY-1)y1=GY-1;if(z1>GX-1)z1=GX-1;
  for(int z=z0;z<=z1;z++)for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){ float X=x/k-1.8f-c.x,Y=y/k-.2f-c.y,Z=z/k-1.8f-c.z,d=sqrtf(X*X+Y*Y+Z*Z)-r,*g=&G[(z*GY+y)*GX+x]; if(d<*g)*g=d; } }
static V dirUp(unsigned*s,float lo){ float y=mixf(lo,1,rnd(s)),a=rnd(s)*6.2832f,q=sqrtf(fmaxf(0,1-y*y)); return v(cosf(a)*q,y,sinf(a)*q); }
static void grow(int i){ unsigned s=hsh(i*977+(unsigned)(M.seed*10)); float*G=Pr[i]=malloc(GX*GY*GX*4); for(int k=0;k<GX*GY*GX;k++)G[k]=BAND; int nt=5+rnd(&s)*6; float tall=.55f+rnd(&s)*.75f; PTop[i]=0;
  for(int t=0;t<nt;t++){ float a=rnd(&s)*6.2832f,q=powf(rnd(&s),.6f)*.92f; float r=mixf(.46f,.24f,q)*(.8f+rnd(&s)*.45f); V c=v(cosf(a)*q,r*.35f,sinf(a)*q); int st=1+(int)((1-q)*tall*3.4f*(.5f+rnd(&s)));
    for(int j=0;j<st;j++){ if(c.y+r*1.35f>1.95f)break; blob(G,c,r); if(c.y+r*1.3f>PTop[i])PTop[i]=c.y+r*1.3f; int n1=20; for(int m=0;m<n1;m++){ V d=dirUp(&s,-.35f); float r1=r*(.24f+.26f*rnd(&s)); V c1=add(c,mul(d,r*(.80f+.22f*rnd(&s)))); if(c1.y<r1*.2f)continue; blob(G,c1,r1); int n2=11; for(int e=0;e<n2;e++){ V d2=nrm(add(dirUp(&s,-.3f),mul(d,.9f))); float r2=r1*(.24f+.28f*rnd(&s)); V c2=add(c1,mul(d2,r1*(.82f+.24f*rnd(&s)))); if(c2.y>0)blob(G,c2,r2); } }
      c=add(c,v((rnd(&s)-.5f)*r*.7f,r*(.75f+.35f*rnd(&s)),(rnd(&s)-.5f)*r*.7f)); r*=.68f+.24f*rnd(&s); } } }
static void covInit(void){
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<NPR;i++)grow(i);
  Pf=malloc(sizeof(Puff)*40000); unsigned s=hsh(4242+(unsigned)(M.seed*100)); float H=(M.top-M.base)*.50f; for(int i=0;i<CELLS*CELLS;i++)Cl[i]=malloc(12*sizeof(int));
  for(float z=-95;z<95;z+=1.35f)for(float x=-95;x<95;x+=1.35f){ float X=x+rnd(&s)*1.35f,Z=z+rnd(&s)*1.35f,c=cover(X,Z),q=rnd(&s),r=rnd(&s); if(q>c*.62f)continue; { V to=nrm(v(X,(M.base+M.top)*.45f,Z)); if(dot(to,Sun)>(Sun.y<.2f?.89f:.984f))continue; } /* the sun stays clear: a small cloud across it burns into a blob */ Puff f; f.x=X;f.z=Z; f.s=H*(.24f+1.0f*powf(r,1.5f)*c); f.s=fminf(f.s,.06f+sqrtf(X*X+Z*Z)*.13f); /* nothing hangs right overhead like a lid */ f.v=.72f+.55f*rnd(&s); float a=rnd(&s)*6.2832f; f.c=cosf(a);f.n=sinf(a); f.p=rnd(&s)*NPR; f.y=M.base+(rnd(&s)-.5f)*.10f; if(NPf>=40000)break; float R=f.s*1.75f; int full=0,i0=X-R+CELLS/2,i1=X+R+CELLS/2,j0=Z-R+CELLS/2,j1=Z+R+CELLS/2; for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++)if(i>=0&&j>=0&&i<CELLS&&j<CELLS&&Cn[j*CELLS+i]>11)full=1; if(full)continue; for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++)if(i>=0&&j>=0&&i<CELLS&&j<CELLS)Cl[j*CELLS+i][Cn[j*CELLS+i]++]=NPf; Pf[NPf++]=f; } }
/* how far to the nearest cloud skin, in km, and how high up its cloud we are */
static inline float skin(V p,float h,float*Hf,float*Sf){ int i=floorf(p.x+CELLS/2),j=floorf(p.z+CELLS/2); if(i<0||j<0||i>=CELLS||j>=CELLS)return .3f; int n=Cn[j*CELLS+i]; float m=.3f; for(int e=0;e<n;e++){ const Puff*f=&Pf[Cl[j*CELLS+i][e]]; float x=(p.x-f->x)/f->s,z=(p.z-f->z)/f->s,y=(h-f->y)/(f->s*f->v); if(y<-.18f||y>PTop[f->p]+.1f)continue; float k=GX/3.6f,X=(x*f->c+z*f->n+1.8f)*k,Z=(-x*f->n+z*f->c+1.8f)*k,Y=(y+.2f)*k; if(X<0||Z<0||Y<0||X>=GX-1||Z>=GX-1||Y>=GY-1)continue; int a=X,b=Y,c=Z; float u=X-a,w=Y-b,t=Z-c; const float*G=Pr[f->p]+(c*GY+b)*GX+a,*Q=G+GY*GX; float d=((G[0]*(1-u)+G[1]*u)*(1-w)+(G[GX]*(1-u)+G[GX+1]*u)*w)*(1-t)+((Q[0]*(1-u)+Q[1]*u)*(1-w)+(Q[GX]*(1-u)+Q[GX+1]*u)*w)*t; d*=f->s*fminf(1,f->v);
    float fl=(f->y-h)+.02f*f->s; if(fl>d)d=fl; if(d<m){ m=d; *Hf=cl(y/PTop[f->p],0,1); *Sf=f->s*fminf(1,f->v); } } return m; }
static inline float dens(V p,float h,int fine,float*Hf,float*gap){ float H=0,big=1,d=skin(p,h,&H,&big); if(Hf)*Hf=H; if(gap)*gap=d; if(d>.15f)return 0; if(!fine)return ss(.03f,-.10f,d);
  float x=p.x+h*.3f,w1=tex(Tb,NB,p.z/3.1f+.3f,h/3.1f,x/3.1f)-.5f,n1=tex(Td,ND,x/1.3f,h/1.3f+w1*.2f,p.z/1.3f)-.5f; float up=ss(.02f,.16f,H); // billows on the crowns, torn wisps at the foot
  float r=n1*mixf(-.10f,.13f,up)+w1*.10f; if(fine>1){ float n2=tex(Td,ND,x/.40f+w1*.4f,h/.40f,p.z/.40f)-.5f; r+=n2*mixf(-.06f,.085f,up)+(tex(Td,ND,x/.155f+n2*.3f,h/.155f,p.z/.155f)-.5f)*.040f; if(fine>2)r+=(tex(Td,ND,x/.055f,h/.055f+n2*.4f,p.z/.055f)-.5f)*.016f; }
  float k=cl(big*.72f,.04f,1); r*=k; // small clouds have small lumps
  float live=ss(-.13f,.10f,w1+(H-.40f)*.22f); // crowns that are still boiling have hard edges, flanks that are drying out go to gauze
  float a=cl((r-d)/(mixf(.17f,.028f,live)*mixf(k,1,.25f)),0,1); return a*mixf(.30f,1,live*a); }
static V clouds(V d,unsigned *sd,float*al,float*dist){ float mu=d.y,t0=toShell(RG+.06f,mu,RG+M.base-.1f),t1=toShell(RG+.06f,mu,RG+M.top+1.2f); if(mu<.001f||t0>85)return *al=0,*dist=0,v(0,0,0); if(t1>110)t1=110; float c=dot(d,Sun); V o=v(0,RG+.06f,0),L=v(0,0,0); float T=1,w=0,dd=0;
  V sunC=mul(trans(RG+1.6f,Sun.y),1.f),sky=air(v(0,RG+1.5f,0),v(0,1,0),-1,0,16),side=air(v(0,RG+1.5f,0),nrm(v(-Sun.x,.35f,-Sun.z)),-1,0,16); V amb=add(mul(sky,.50f),mul(side,.50f)); V bounce=mul(sunC,.045f*fmaxf(Sun.y,.05f));
  float t=t0+rnd(sd)*.03f; while(t<t1&&T>.004f){ float ds=fmaxf(.012f,t*.0022f); V p=add(o,mul(d,t)); float h=sqrtf(dot(p,p))-RG,H,g; V q=v(p.x,h,p.z); float a=dens(q,h,t<9?3:t<30?2:1,&H,&g); if(a<=.002f){ t+=fmaxf(ds,(g-.13f)*.9f)*(.85f+.3f*rnd(sd)); continue; }
    { float sg=a*M.sig,tau=0,l=.022f,x=l*rnd(sd); for(int i=0;i<9;i++){ V s=add(q,mul(Sun,x)); tau+=dens(s,s.y,i<3?(t<14?2:1):i<5?1:0,0,0)*l*M.sig; l*=1.55f; x+=l; }
      float ph=0,A=1,B=1,G=1; for(int i=0;i<4;i++){ ph+=B*(hg(c,.78f*G)*.62f+hg(c,-.22f*G)*.38f)*expf(-tau*A); A*=.30f;B*=.58f;G*=.55f; }
      float up=.34f+.66f*ss(0,.7f,H),dn=1-.75f*ss(0,.5f,H),oc=expf(-a*1.6f)*.5f+.5f; V S=add(mul(sunC,ph*1.55f),add(mul(amb,up*oc*.60f),mul(bounce,dn*oc*2.2f))); float tr=expf(-sg*ds); L=add(L,mul(S,T*(1-tr))); float k=T*(1-tr); dd+=t*k; w+=k; T*=tr; } t+=ds; }
  *al=1-T; *dist=w>0?dd/w:0; return L; }
static float cirrus(V d,float*dist){ if(M.cir<=0||d.y<.01f)return 0; float t=toShell(RG,d.y,RG+8.5f); *dist=t; float x=d.x*t,z=d.z*t; float wx=fbm2(x*.03f+M.seed*2,z*.03f,200,4)*9,wz=fbm2(x*.03f,z*.03f+M.seed,220,4)*9; float a=.7f+M.seed*.31f,u=(x+wx)*cosf(a)+(z+wz)*sinf(a),q=-(x+wx)*sinf(a)+(z+wz)*cosf(a); float m=ss(-.16f,.42f,fbm2(x*.030f-M.seed,z*.030f+4,240,4)+(M.cir-.5f)*.55f); if(m<=0)return 0;
  q+=fbm2(u*.05f,q*.05f,280,4)*5; float f=fbm2(u*.035f,q*.30f,260,8)*1.35f+.5f,g=fbm2(u*.22f+fbm2(u*.4f,q*.4f,290,3)*.5f,q*2.1f,300,5)*.9f+.5f,h=fbm2(x*.35f,z*.35f,310,6)+.5f; return cl(m*(.72f*ss(.22f,1.1f,f)*(.45f+.75f*g)+.28f*m*ss(.3f,.9f,h)),0,1)*.62f; }
/* ---------- an overcast: a lumpy ceiling seen from under, and torn scud below it ---------- */
static float warp(float x,float y,int s){ float a=fbm2(x*.6f+3.1f,y*.6f,s,4),b=fbm2(x*.6f,y*.6f+7.7f,s+9,4); return fbm2(x+a*2.6f,y+b*2.6f,s+20,7); }
static V overcast(V d){ float e=fmaxf(d.y,.004f); float t=toShell(RG,e,RG+1.25f),x=d.x*t,z=d.z*t; float n=warp(x*.24f+2,z*.24f,400)*1.6f+warp(x*.9f,z*.9f+3,430)*.42f; float c=dot(d,Sun); float glow=powf(fmaxf(c,0),5)*.42f; float b=.60f+.46f*n+glow*(1+.8f*n); V top=mul(v(.93f,1.f,1.05f),b);
  float t2=toShell(RG,e,RG+.55f); x=d.x*t2;z=d.z*t2; float s=warp(x*.55f+20,z*.55f+5,460)*1.7f+warp(x*2.1f,z*2.1f,490)*.5f; float a=ss(.10f,.62f,s)*.62f; V low=mul(v(.86f,.97f,1.04f),.40f+.10f*n+glow*.4f); V C=add(mul(top,1-a),mul(low,a)); float f=1-expf(-t2/9.f); V hz=mul(v(.93f,1,1.02f),.60f+glow*.3f); return add(mul(C,1-f),mul(hz,f)); }
static V look(V d,unsigned*sd){ if(!M.day)return overcast(d); V o=v(0,RG+.06f,0),up=d; if(up.y<0)up.y=0; up=nrm(up); V L=air(o,up,-1,0,40);
  float cd,ci=cirrus(up,&cd); if(ci>0){ float c=dot(up,Sun); V Tv,Li=air(o,up,cd,&Tv,14); V s=mul(trans(RG+8.5f,Sun.y),(hg(c,.72f)*.55f+hg(c,.05f)*.6f)*1.25f); V a=mul(air(v(0,RG+8.5f,0),v(0,1,0),-1,0,10),.7f); V C=add(Li,had(Tv,add(s,a))); float k=ci*ss(.015f,.12f,up.y); L=add(mul(L,1-k),mul(C,k)); }
  float al,ds; V C=clouds(up,sd,&al,&ds); if(al>0){ V Tv,Li=air(o,up,ds,&Tv,14); C=add(had(Tv,C),mul(Li,al)); float f=ss(85,38,ds); L=add(mul(L,1-al*f),mul(C,f)); } return L; }
int main(int n,char**a){ if(n<6)return puts("see the top of sky.c"),1; for(int i=0;i<5;i++)if(!strcmp(MM[i].n,a[1]))M=MM[i]; if(!M.n)return 1; if(getenv("COV"))M.cov=atof(getenv("COV")); if(getenv("SEED"))M.seed=atof(getenv("SEED")); if(getenv("CIR"))M.cir=atof(getenv("CIR")); if(getenv("TURB"))M.turb=atof(getenv("TURB")); Sun=nrm(M.sun); int W=atoi(a[3]),H=atoi(a[4]),N=atoi(a[5]); int cam=n>8; float yaw=0,pit=0,fv=1; if(cam){yaw=atof(a[6])*PI/180;pit=atof(a[7])*PI/180;fv=tanf(atof(a[8])*PI/360);} noises(); airInit(); covInit(); V*I=malloc(sizeof(V)*W*H);
  #pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ unsigned sd=hsh(j*W+i+77); V s=v(0,0,0); for(int k=0;k<N;k++){ float x=i+(N>1?rnd(&sd):.5f),y=j+(N>1?rnd(&sd):.5f); V d; if(cam){ float X=(x/W*2-1)*fv*W/H,Y=(1-y/H*2)*fv; V f=v(sinf(yaw)*cosf(pit),sinf(pit),cosf(yaw)*cosf(pit)),r=v(-cosf(yaw),0,sinf(yaw)),u=v(-sinf(yaw)*sinf(pit),cosf(pit),-cosf(yaw)*sinf(pit)); d=nrm(add(f,add(mul(r,X),mul(u,Y)))); } else { float az=x/W*2*PI,el=(powf(1-y/H,1.7f)*91-1)*PI/180; d=v(sinf(az)*cosf(el),sinf(el),cosf(az)*cosf(el)); } s=add(s,look(d,&sd)); } I[j*W+i]=mul(s,1.f/N); }
  FILE*f=fopen(a[2],"wb"); fwrite(I,sizeof(V),W*H,f); fclose(f); return 0; }
