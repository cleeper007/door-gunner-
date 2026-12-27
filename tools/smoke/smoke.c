/* Bakes the four loose smoke puffs in tex/smoke.webp from real 3D density, so they are shaded by the light that gets through them.
     gcc -O3 -march=native -ffast-math -fopenmp smoke.c -o smoke -lm && ./smoke smoke.ppm      (then save as webp, quality 92)
   red: light from the right against light from the left, green: from above against below, blue: how much the puff hides. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define N 256
#define C 512
#define I(x,y,z) (((size_t)(z)*N+(y))*N+(x))
static unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;} static float h(int x,int y,int z,int s){return hs((unsigned)x*73856093u^(unsigned)y*19349663u^(unsigned)z*83492791u^(unsigned)s*2654435761u)*(1.f/4294967296.f);}
static float cl(float x){return x<0?0:x>1?1:x;} static float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static float vn(float x,float y,float z,int s){int i=floorf(x),j=floorf(y),k=floorf(z);float f=x-i,g=y-j,e=z-k;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);e=e*e*e*(e*(e*6-15)+10);float q=0;for(int a=0;a<8;a++)q+=h(i+(a&1),j+(a>>1&1),k+(a>>2),s)*((a&1)?f:1-f)*((a>>1&1)?g:1-g)*((a>>2)?e:1-e);return q*2-1;}
static float wo(float x,float y,float z,int s){int i=floorf(x),j=floorf(y),k=floorf(z);float m=9;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){float dx=i+a+h(i+a,j+b,k+c,s)-x,dy=j+b+h(i+a,j+b,k+c,s+1)-y,dz=k+c+h(i+a,j+b,k+c,s+2)-z,d=dx*dx+dy*dy+dz*dz;if(d<m)m=d;}return sqrtf(m);}
static float fb(float x,float y,float z,int s,int o){float p=0,a=.5;for(int i=0;i<o;i++){p+=a*vn(x,y,z,s+i);x*=2.03f;y*=2.03f;z*=2.03f;a*=.5;}return p;}
int main(int n,char**v){float*D=malloc(sizeof(float)*N*N*N);static unsigned char P[2*C][2*C][3];
  for(int q=0;q<4;q++){int s=q*100+7;
    #pragma omp parallel for schedule(dynamic,4)
    for(int z=0;z<N;z++)for(int y=0;y<N;y++)for(int x=0;x<N;x++){float X=(x+.5f)/N*2-1,Y=(y+.5f)/N*2-1,Z=(z+.5f)/N*2-1,r=sqrtf(X*X+Y*Y+Z*Z);if(r>.97f){D[I(x,y,z)]=0;continue;}
      float wx=fb(X*1.7f+q*9,Y*1.7f,Z*1.7f,s+40,3),wy=fb(X*1.7f,Y*1.7f+q*7,Z*1.7f,s+50,4),wz=fb(X*1.7f,Y*1.7f,Z*1.7f+q*5,s+60,4);float a=X+wx*.42f,b=Y+wy*.42f,c=Z+wz*.42f;
      float w=1-wo(a*2.6f+q*3,b*2.6f,c*2.6f,s),w2=1-wo(a*5.8f,b*5.8f+q,c*5.8f,s+10),w3=1-wo(a*13,b*13,c*13+q,s+20),f=fb(a*5,b*5,c*5,s+70,6);
      float R=sqrtf(a*a*1.1f+b*b*1.2f+c*c);float d=.60f-R+(w-.42f)*.62f+(w2-.42f)*.34f+(w3-.42f)*.13f+f*.12f;D[I(x,y,z)]=ss(0,.30f,d)*(.35f+.65f*ss(0,.5f,d))*ss(.97f,.74f,r);}
    float k=2.f/N;
    #pragma omp parallel for schedule(dynamic,4)
    for(int j=0;j<C;j++)for(int i=0;i<C;i++){float X=(i+.5f)/C*N-.5f,Y=(1-(j+.5f)/C)*N-.5f;int x0=X<0?0:X,y0=Y<0?0:Y;if(x0>N-2)x0=N-2;if(y0>N-2)y0=N-2;float fx=X-x0,fy=Y-y0,T=1,L=0,U=0,W=0;
      for(int z=N-1;z>=0;z--){float d=(D[I(x0,y0,z)]*(1-fx)+D[I(x0+1,y0,z)]*fx)*(1-fy)+(D[I(x0,y0+1,z)]*(1-fx)+D[I(x0+1,y0+1,z)]*fx)*fy;if(d<.004f)continue;float t[4]={0,0,0,0};for(int m=0;m<4;m++){int dx=m==0?1:m==1?-1:0,dy=m==2?1:m==3?-1:0;float st=1.2f;float px=x0,py=y0;for(int e=0;e<13;e++){px+=dx*st;py+=dy*st;if(px<0||py<0||px>=N||py>=N)break;t[m]+=D[I((int)px,(int)py,z)]*st*k*6.5f;st*=1.22f;}}
        float a=1-exp(-d*k*9.5f),g=T*a;L+=g*(expf(-t[0])-expf(-t[1]));U+=g*(expf(-t[2])-expf(-t[3]));W+=g;T*=1-a;if(T<.003f)break;}
      if(W>1e-4f){L/=W;U/=W;}unsigned char*p=P[(q>>1?0:C)+j][(q&1)*C+i];p[0]=cl(.45f+L*.62f)*255+.5f;p[1]=cl(.45f+U*.62f)*255+.5f;p[2]=cl(W)*255+.5f;}
  }
  FILE*f=fopen(v[1],"wb");fprintf(f,"P6 %d %d 255\n",2*C,2*C);fwrite(P,1,sizeof P,f);fclose(f);return 0;}
