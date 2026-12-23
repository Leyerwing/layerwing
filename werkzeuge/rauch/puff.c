/* LayerWing Flugspiel: acht Rauchballen, aus sechs Richtungen beleuchtet. Tafel 4x2 zu 256 Punkten.
   Ausgabe float, je Punkt: rechts, links, oben, unten, vorn, hinten, Deckung. gcc -O3 -march=native -ffast-math -fopenmp puff.c -lm -o puff */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
typedef float F;
#define N 128
#define S 256
static inline uint32_t h3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;} static inline F ss(F a,F b,F x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static F vn(F x,F y,F z){int X=floorf(x),Y=floorf(y),Z=floorf(z);F u=x-X,v=y-Y,w=z-Z;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);F r=0;for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)r+=(a?u:1-u)*(b?v:1-v)*(c?w:1-w)*((h3(X+a,Y+b,Z+c)&0xffff)/65535.f);return r;}
static F wo(F x,F y,F z){int X=floorf(x),Y=floorf(y),Z=floorf(z);F m=9;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){uint32_t h=h3(X+a,Y+b,Z+c);F p=X+a+(h&1023)/1023.f-x,q=Y+b+((h>>10)&1023)/1023.f-y,r=Z+c+((h>>20)&1023)/1023.f-z,d=p*p+q*q+r*r;if(d<m)m=d;}return sqrtf(m);}
static F D[N][N][N],L[6][N][N][N];
int main(void){static F O[S*2][S*4][7];
 for(int p=0;p<8;p++){F o=p*17.3f+3;
#pragma omp parallel for
  for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){F x=(i+.5f)/N*2-1,y=(j+.5f)/N*2-1,z=(k+.5f)/N*2-1;
    F wx=x+(vn(x*1.7f+o,y*1.7f,z*1.7f)-.5f)*.62f,wy=y+(vn(x*1.7f+o,y*1.7f+9,z*1.7f)-.5f)*.62f,wz=z+(vn(x*1.7f+o,y*1.7f,z*1.7f+5)-.5f)*.62f;
    F r=sqrtf(wx*wx+wy*wy+wz*wz),f=(1-wo(wx*2.6f+o,wy*2.6f,wz*2.6f))*.55f+(1-wo(wx*5.4f+o,wy*5.4f+3,wz*5.4f))*.3f+vn(wx*11+o,wy*11,wz*11)*.15f;
    F d=ss(.93f,.12f,r+(.62f-f)*.95f)*(1-ss(.80f,.97f,sqrtf(x*x+y*y+z*z)));D[k][j][i]=d;}
  F sg=7.5f*2/N; /* optische Dichte je Zelle */
  memset(L,0,sizeof L);
#pragma omp parallel for
  for(int a=0;a<N;a++)for(int b=0;b<N;b++){F s;
   s=0;for(int i=N-1;i>=0;i--){s+=D[a][b][i]*sg;L[0][a][b][i]=s;}
   s=0;for(int i=0;i<N;i++){s+=D[a][b][i]*sg;L[1][a][b][i]=s;}
   s=0;for(int j=0;j<N;j++){s+=D[a][j][b]*sg;L[2][a][j][b]=s;}         /* oben = j klein */
   s=0;for(int j=N-1;j>=0;j--){s+=D[a][j][b]*sg;L[3][a][j][b]=s;}
   s=0;for(int k=0;k<N;k++){s+=D[k][a][b]*sg;L[4][k][a][b]=s;}         /* vorn = k klein (zur Kamera) */
   s=0;for(int k=N-1;k>=0;k--){s+=D[k][a][b]*sg;L[5][k][a][b]=s;}}
#pragma omp parallel for
  for(int y=0;y<S;y++)for(int x=0;x<S;x++){F fx=(x+.5f)/S*N-.5f,fy=(y+.5f)/S*N-.5f;int i=cl(floorf(fx),0,N-2),j=cl(floorf(fy),0,N-2);F u=cl(fx-i,0,1),v=cl(fy-j,0,1);
    F T=1,A[6]={0};for(int k=0;k<N;k++){
#define SM(G) ((G[k][j][i]*(1-u)+G[k][j][i+1]*u)*(1-v)+(G[k][j+1][i]*(1-u)+G[k][j+1][i+1]*u)*v)
      F d=SM(D);if(d<.002f)continue;F e=1-expf(-d*sg*2.f);for(int q=0;q<6;q++){F od=SM(L[q])*1.9f;A[q]+=T*e*(.55f*expf(-od)+.3f*expf(-od*.35f)+.15f*expf(-od*.1f));}T*=1-e;}
    F al=1-T;F*q=O[(p/4)*S+y][(p%4)*S+x];for(int c=0;c<6;c++)q[c]=al>1e-3f?A[c]/al:0;q[6]=al;}}
 FILE*f=fopen("puff.raw","wb");fwrite(O,4,sizeof O/4,f);fclose(f);return 0;}
