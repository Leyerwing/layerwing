/* LayerWing Flugspiel: Wolkenhimmel als Panorama.
   Haufenwolken aus fraktal gestapelten Ballen in einem Gitter, Sonnenlicht durch das Gitter gerechnet, dann vom Boden aus durchwandert.
   Ausgabe: 3 Kanäle je Bildpunkt als float: S Sonnenlicht (mit Vorwärtsstreuung), A Himmelslicht, T Durchlass.
   Azimut 0 liegt zur Sonne. gcc -O3 -march=native -ffast-math -fopenmp wolken.c -lm -o wolken ; ./wolken preset breite hoehe aus.raw */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef float F;
static int NX=720,NY=720,NZ=96; static F DX=36,DZ=34;            /* 25,9 km im Quadrat, 3,2 km hoch */
static F *D,*OD,*OU;                                              /* Dichte, optische Tiefe zur Sonne, nach oben */
static F BASE=1250, SEL=11.6f*0.0174533f;
#define ID(i,j,k) ((size_t)(k)*NX*NY+(size_t)(j)*NX+(i))
static uint64_t rs=88172645463325252ULL;
static F rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (F)((rs>>11)*(1.0/9007199254740992.0));}
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
static inline F ss(F a,F b,F x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
/* kachelbares 3D-Rauschen: Worley (F1) in drei Oktaven und Perlin, als 128er-Würfel */
#define Q 128
static F W1[Q*Q*Q],W2[Q*Q*Q];
static inline uint32_t h3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static F worley(F x,F y,F z,int per,int sd){int xi=floorf(x),yi=floorf(y),zi=floorf(z);F m=9;
  for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){int X=((xi+a)%per+per)%per,Y=((yi+b)%per+per)%per,Z=((zi+c)%per+per)%per;uint32_t h=h3(X+sd*57,Y+sd*131,Z+sd*17);
    F px=xi+a+(h&1023)/1023.f-x,py=yi+b+((h>>10)&1023)/1023.f-y,pz=zi+c+((h>>20)&1023)/1023.f-z,d=px*px+py*py+pz*pz;if(d<m)m=d;}
  return sqrtf(m);}
static F vn(F x,F y,F z,int per,int sd){int xi=floorf(x),yi=floorf(y),zi=floorf(z);F u=x-xi,v=y-yi,w=z-zi;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);F r=0;
  for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++){int X=((xi+a)%per+per)%per,Y=((yi+b)%per+per)%per,Z=((zi+c)%per+per)%per;r+=(a?u:1-u)*(b?v:1-v)*(c?w:1-w)*((h3(X+sd*57,Y+sd*131,Z+sd*17)&0xffff)/65535.f);}return r;}
static void noise(void){
#pragma omp parallel for
  for(int k=0;k<Q;k++)for(int j=0;j<Q;j++)for(int i=0;i<Q;i++){F x=(F)i/Q,y=(F)j/Q,z=(F)k/Q;
    F a=1-worley(x*5,y*5,z*5,5,1),b=1-worley(x*10,y*10,z*10,10,2),c=1-worley(x*20,y*20,z*20,20,3);W1[(k*Q+j)*Q+i]=a*.58f+b*.28f+c*.14f;
    F p=0,am=.5;int f=4;for(int o=0;o<5;o++){p+=am*vn(x*f,y*f,z*f,f,o+5);am*=.5;f*=2;}W2[(k*Q+j)*Q+i]=p;}}
static inline F tri(const F*T,F x,F y,F z){x=x*Q;y=y*Q;z=z*Q;int xi=floorf(x),yi=floorf(y),zi=floorf(z);F u=x-xi,v=y-yi,w=z-zi;int x0=xi&(Q-1),x1=(xi+1)&(Q-1),y0=(yi&(Q-1))*Q,y1=((yi+1)&(Q-1))*Q,z0=(zi&(Q-1))*Q*Q,z1=((zi+1)&(Q-1))*Q*Q;
  F a=T[z0+y0+x0]*(1-u)+T[z0+y0+x1]*u,b=T[z0+y1+x0]*(1-u)+T[z0+y1+x1]*u,c=T[z1+y0+x0]*(1-u)+T[z1+y0+x1]*u,d=T[z1+y1+x0]*(1-u)+T[z1+y1+x1]*u;
  return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w;}
/* ein Ballen: weiche Kugel ins Gitter, Maximum bilden; unterhalb der Basis abgeschnitten */
static void puff(F x,F y,F z,F r,F dn){int i0=floorf((x-r)/DX),i1=ceilf((x+r)/DX),j0=floorf((y-r)/DX),j1=ceilf((y+r)/DX),k0=floorf((z-r)/DZ),k1=ceilf((z+r)/DZ);if(k0<0)k0=0;if(k1>NZ-1)k1=NZ-1;
  for(int k=k0;k<=k1;k++)for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){F a=(i+.5f)*DX-x,b=(j+.5f)*DX-y,c=((k+.5f)*DZ-z)*1.18f,d=sqrtf(a*a+b*b+c*c)/r;if(d>=1)continue;
    F v=dn*ss(1.f,.30f,d);int I=((i%NX)+NX)%NX,J=((j%NY)+NY)%NY;F*p=&D[ID(I,J,k)];if(v>*p)*p=v;}}
static void grow(F x,F y,F z,F r,F dn,int lv){puff(x,y,z,r,dn);if(lv<=0||r<80)return;int n=4+(int)(rnd()*4);
  for(int q=0;q<n;q++){F a=rnd()*6.2832f,u=rnd()*1.15f-.15f,s=sqrtf(fmaxf(0,1-u*u)),rr=r*(.45f+.3f*rnd()),d=r*(.62f+.3f*rnd());F nz=z+u*d*.95f;if(nz<0)continue;grow(x+cosf(a)*s*d,y+sinf(a)*s*d,nz,rr,dn,lv-1);}}
static void cloud(F x,F y,F R,F H,F dn,F st,F sa){int n=8+(int)(R/75);F ca=cosf(sa),si=sinf(sa);
  for(int q=0;q<n;q++){F a=rnd()*6.2832f,d=powf(rnd(),.7f)*R,ux=cosf(a)*d*st,uy=sinf(a)*d/st*.8f,k=1-d/R;F r=R*(.17f+.2f*rnd())*(.5f+.7f*k)+85,z=r*.25f+k*sqrtf(k)*H*rnd();grow(x+ux*ca-uy*si,y+ux*si+uy*ca,z,r,dn,3);}
  /* flacher Sockel */ for(int q=0;q<n;q++){F a=rnd()*6.2832f,d=sqrtf(rnd())*R*1.05f,ux=cosf(a)*d*st,uy=sinf(a)*d/st*.8f;puff(x+ux*ca-uy*si,y+ux*si+uy*ca,60,170+R*.16f*rnd(),dn*.75f);}}
static inline F gs(const F*G,F x,F y,F z){ /* x,y m periodisch, z ab Basis */F fx=x/DX-.5f,fy=y/DX-.5f,fz=z/DZ-.5f;if(fz<0)fz=0;if(fz>NZ-1.001f)return 0;int i=floorf(fx),j=floorf(fy),k=(int)fz;F u=fx-i,v=fy-j,w=fz-k;
  int i0=((i%NX)+NX)%NX,i1=i0+1==NX?0:i0+1,j0=((j%NY)+NY)%NY,j1=j0+1==NY?0:j0+1;size_t a=(size_t)k*NX*NY,b=a+(size_t)NX*NY;
  F p=G[a+(size_t)j0*NX+i0]*(1-u)+G[a+(size_t)j0*NX+i1]*u,q=G[a+(size_t)j1*NX+i0]*(1-u)+G[a+(size_t)j1*NX+i1]*u,r=G[b+(size_t)j0*NX+i0]*(1-u)+G[b+(size_t)j0*NX+i1]*u,s=G[b+(size_t)j1*NX+i0]*(1-u)+G[b+(size_t)j1*NX+i1]*u;
  return (p*(1-v)+q*v)*(1-w)+(r*(1-v)+s*v)*w;}
#define SIG .040f
static F EROS=.80f;
static inline F dens(F x,F y,F z,int fine){
  {F a=tri(W2,x/1500.f,y/1500.f,z/1500.f)-.48f,b=tri(W2,x/1500.f+.37f,y/1500.f+.61f,z/1500.f+.2f)-.48f,c=tri(W2,x/520.f+.7f,y/520.f,z/520.f+.4f)-.48f,e=tri(W2,x/520.f+.1f,y/520.f+.5f,z/520.f+.9f)-.48f;
   x+=a*520+c*190;y+=b*520+e*190;F q=ss(0,300,z);z+=(b*240+c*120)*q;}
  F d=gs(D,x,y,z);if(d<=.003f)return 0;
  F lo=ss(0,260,z);                                                             /* unten glatter, oben blumenkohlig */
  F w=tri(W1,x/1450.f,y/1450.f,z/1450.f+.3f);F e=(1-w)*EROS*(.55f+.45f*lo);
  if(fine){F w2=tri(W1,x/410.f+.2f,y/410.f,z/410.f+.7f),p=tri(W2,x/170.f,y/170.f,z/170.f);e+=((1-w2)*.40f+(p-.5f)*.34f)*(.45f+.55f*lo);}
  d=(d-e*.74f)/(1-e*.62f);d*=ss(0,80,z);return d<=0?0:d>1?1:sqrtf(d)*.85f;}
static inline F hg(F c,F g){F g2=g*g;return (1-g2)/powf(1+g2-2*g*c,1.5f);}       /* ohne 1/4pi: isotrop = 1 */
static inline F phase(F c,F k){return .86f*hg(c,.80f*k)+.14f*hg(c,-.28f*k);}
int main(int ac,char**av){const char*ps=ac>1?av[1]:"heiter";int W=ac>2?atoi(av[2]):4096,H=ac>3?atoi(av[3]):1024;const char*out=ac>4?av[4]:"aus.raw";
  size_t n=(size_t)NX*NY*NZ;D=calloc(n,4);OD=calloc(n,4);OU=calloc(n,4);noise();
  F L=NX*DX,ciS=.8f,ciA2=.8f;int sd=7,nc=0;F gap=1050;
  if(!strcmp(ps,"heiter")){sd=11;ciS=.9f;ciA2=.55f;}
  else if(!strcmp(ps,"dramatisch")){sd=23;BASE=1150;ciS=.9f;ciA2=1.0f;}
  else if(!strcmp(ps,"klar")){sd=37;BASE=1900;ciS=1.25f;ciA2=.35f;}
  for(int i=0;i<sd*31;i++)rnd();
  /* Wolken setzen: Gruppen, dazwischen freie Fläche; die Achse zur Sonne bleibt frei */
  int want=!strcmp(ps,"heiter")?46:!strcmp(ps,"dramatisch")?64:20;F cx[200],cy[200],cr[200];
  F gx[24],gy[24];int ng=!strcmp(ps,"klar")?5:11;for(int g=0;g<ng;g++){gx[g]=rnd()*L;gy[g]=rnd()*L;}
  for(int t=0;t<20000&&nc<want;t++){int g=(int)(rnd()*ng);F a=rnd()*6.2832f,q=rnd(),d=sqrtf(-2*logf(q+1e-4f))*2100;F x=gx[g]+cosf(a)*d*1.5f,y=gy[g]+sinf(a)*d;x-=floorf(x/L)*L;y-=floorf(y/L)*L;
    F big=rnd(),R=!strcmp(ps,"dramatisch")?480+1500*powf(big,1.8f):!strcmp(ps,"heiter")?330+1150*powf(big,2.1f):260+620*big*big;
    F yy=y-L/2,xx=x-L/2;if(xx>0&&fabsf(yy)<gap*(.45f+.55f*xx/(L/2))+R*1.05f)continue;if(hypotf(xx,yy)<2300+R*1.5f)continue;                 /* Beobachter in der Mitte: über ihm frei */
    int ok=1;for(int k=0;k<nc;k++){F dx=fabsf(cx[k]-x),dy=fabsf(cy[k]-y);if(dx>L/2)dx=L-dx;if(dy>L/2)dy=L-dy;if(hypotf(dx,dy)<(cr[k]+R)*.92f){ok=0;break;}}if(!ok)continue;
    cx[nc]=x;cy[nc]=y;cr[nc]=R;nc++;F Hh=R*(.32f+.5f*rnd());if(!strcmp(ps,"dramatisch")&&R>1000)Hh=R*(.75f+.5f*rnd());if(Hh>2200)Hh=2200;
    cloud(x,y,R,Hh,1.f,1.1f+.35f*rnd(),rnd()*3.14f);}
  fprintf(stderr,"%d Wolken\n",nc);
  /* optische Tiefe zur Sonne: Sonne steht in +x-Richtung, Höhe SEL. Von der Sonnenseite her durch das Gitter wandern */
  F tn=tanf(SEL),step=DX/cosf(SEL);F*E=malloc(n*4);
#pragma omp parallel for
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++)E[ID(i,j,k)]=dens((i+.5f)*DX,(j+.5f)*DX,(k+.5f)*DZ,0)*SIG;
  for(int ps2=0;ps2<2;ps2++)for(int ii=NX-1;ii>=0;ii--){int ip=(ii+1)%NX;F sh=tn*DX/DZ;
#pragma omp parallel for
    for(int k=0;k<NZ;k++){F fk=k+sh;int k0=(int)fk;F w=fk-k0;for(int j=0;j<NY;j++){F up=0;if(k0<NZ-1)up=OD[ID(ip,j,k0)]*(1-w)+OD[ID(ip,j,k0+1)]*w,up+=(E[ID(ip,j,k0)]*(1-w)+E[ID(ip,j,k0+1)]*w)*step*.5f;OD[ID(ii,j,k)]=up+E[ID(ii,j,k)]*step*.5f;}}}
#pragma omp parallel for
  for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){F a=0;for(int k=NZ-1;k>=0;k--){a+=E[ID(i,j,k)]*DZ;OU[ID(i,j,k)]=a;}}
  /* Hülle zum Überspringen der leeren Luft: um die Reichweite der Verwirbelung (350 m zur Seite, 180 m in der Höhe) aufgeweitet.
     Ohne das endeten manche Wolken an den Würfelkanten des Gitters, als gerade Schnittkante am Himmel */
  uint8_t*HU=calloc(n,1),*H2=calloc(n,1);{const int RX=10,RZ=6;
#pragma omp parallel for
    for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){uint8_t v=0;for(int q=-RX;q<=RX&&!v;q++)v=D[ID(((i+q)%NX+NX)%NX,j,k)]>.003f;HU[ID(i,j,k)]=v;}
#pragma omp parallel for
    for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){uint8_t v=0;for(int q=-RX;q<=RX&&!v;q++)v=HU[ID(i,((j+q)%NY+NY)%NY,k)];H2[ID(i,j,k)]=v;}
#pragma omp parallel for
    for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){uint8_t v=0;for(int q=-RZ;q<=RZ&&!v;q++)if(k+q>=0&&k+q<NZ)v=H2[ID(i,j,k+q)];HU[ID(i,j,k)]=v;}}
  F*O=calloc((size_t)W*H*3,4);F sx=cosf(SEL),sz=sinf(SEL),TOP=NZ*DZ;
#pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++){F v=1-(y+.5f)/H;F el=(-1.5f+91.5f*powf(v,1.6f))*0.0174533f,ce=cosf(el),se=sinf(el);if(se<.0045f)se=.0045f;
    for(int x=0;x<W;x++){F az=(x+.5f)/W*6.2831853f-3.14159265f;F dx=ce*cosf(az),dy=ce*sinf(az),dz=se;F c=dx*sx+dz*sz;
      F ph[4]={phase(c,1.f),phase(c,.55f),phase(c,.3f),phase(c,.16f)};
      F T=1,S=0,A=0;F t0=BASE/dz,t1=(BASE+TOP)/dz;if(t1>70000)t1=70000;F t=t0;uint32_t hh=h3(x,y,3);t+=((hh&255)/255.f)*24;int empty=0;
      while(t<t1&&T>.012f){F ds=cl(t*.0021f,13,110);F px=dx*t+L/2,py=dy*t+L/2,pz=dz*t-BASE;
        int hi=(int)floorf(px/DX),hj=(int)floorf(py/DX),hk=(int)(pz/DZ);hi=(hi%NX+NX)%NX;hj=(hj%NY+NY)%NY;if(hk<0)hk=0;if(hk>=NZ)hk=NZ-1;
        if(!HU[ID(hi,hj,hk)]){t+=ds*2.2f;empty=1;continue;}if(empty){t-=ds*1.1f;empty=0;px=dx*t+L/2;py=dy*t+L/2;pz=dz*t-BASE;}
        F d=dens(px,py,pz,1);if(d>.002f){F od=gs(OD,px,py,pz);
          /* kurzer Weg zur Sonne mit feiner Zeichnung: gibt den Rändern Licht und Schatten */
          F s2=0,l=11;for(int q=0;q<4;q++){s2+=dens(px+sx*l,py,pz+sz*l,q<3)*(q<3?14:22);l+=16+q*7;}od=od*.72f+s2*SIG*.9f;
          F e=0,a=1,b=1;for(int q=0;q<4;q++){e+=a*expf(-od*b)*ph[q];a*=.52f;b*=.32f;}
          F up=gs(OU,px,py,pz),am=.30f+.70f*expf(-up*.10f);am*=.62f+.38f*ss(0,700,pz);
          F ex=d*SIG*ds,tr=expf(-ex),k=T*(1-tr);S+=k*e;A+=k*am;T*=tr;}
        t+=ds;}
      /* Schäfchenwolken in 4,6 km Höhe: Zellen in Feldern, von der Sonne seitlich beschienen */
      if(T>.02f&&dz>.03f&&ciA2>0){F t2=4600/dz;F X=dx*t2,Y=dy*t2,fp=t2*.0016f/dz;F tau=0,sh2=0;
        for(int q=0;q<4;q++){F xx=X+sx*q*150,yy=Y;F mm=ss(.47f,.70f,tri(W2,xx/52000.f+.15f+sd*.07f,yy/52000.f+.4f,.6f)*.72f+tri(W2,xx/17000.f+.6f,yy/17000.f+.3f,.15f)*.28f);
          F wx=xx+(tri(W2,xx/9000.f,yy/9000.f,.8f)-.5f)*2600,wy=yy+(tri(W2,xx/9000.f+.5f,yy/9000.f+.2f,.35f)-.5f)*2600;
          F c1=tri(W1,wx/3900.f,wy/5200.f,.22f),c2=tri(W1,wx/1500.f+.3f,wy/1900.f,.61f),c3=tri(W2,wx/900.f,wy/900.f,.5f);F fd=1-ss(120,420,fp);
          F f=c1*.62f+(c2-.5f)*.5f*(.3f+.7f*fd)+(c3-.5f)*.3f*fd+.12f;F v=mm*ss(.44f-.12f*mm,.80f,f);if(q==0)tau=v;else sh2+=v;}
        tau*=ciA2*1.5f*ss(.03f,.10f,dz);if(tau>.001f){F tr=expf(-tau*(1+.25f/fmaxf(dz,.18f))),k=T*(1-tr),od=sh2*1.15f;F e=.75f*expf(-od)*(.55f+.45f*hg(c,.72f))+.35f*expf(-od*.35f)*(.6f+.4f*hg(c,.4f));S+=k*e*1.5f;A+=k*(.55f+.3f*expf(-tau));T*=tr;}}
      /* Federwolken in 9 km Höhe: faserige Bahnen */
      if(T>.02f&&dz>.02f){F tc=9000/dz;if(tc<170000){F X=dx*tc/1000,Y=dy*tc/1000;F r=.5f,ca=cosf(r),sa=sinf(r),U=X*ca+Y*sa,V=-X*sa+Y*ca;
        F w1=tri(W2,U/120.f+.1f,V/120.f+.4f,.31f)-.5f,w2=tri(W2,U/44.f+.6f,V/44.f+.2f,.77f)-.5f,w3=tri(W2,U/15.f+.6f,V/15.f+.2f,.47f)-.5f;F u2=U+w1*22+w2*8,v2=V+w1*17+w2*3.4f+w3*1.1f;
        F f=tri(W2,u2/260.f,v2/58.f,.12f)*.50f+tri(W2,u2/150.f+.3f,v2/19.f+.1f,.55f)*.26f+tri(W2,u2/90.f+.7f,v2/6.6f,.9f)*.17f+tri(W2,u2/52.f+.2f,v2/2.5f,.33f)*.11f;
        F m=ss(.36f,.66f,tri(W2,X/210.f+.2f+sd*.13f,Y/210.f+.8f,.4f)*.7f+tri(W2,X/80.f+.5f,Y/80.f+.1f,.2f)*.3f);
        F ta=ciS*m*powf(ss(.40f,.78f,f),1.6f)*.95f*ss(.02f,.14f,dz);F tr=expf(-ta*(1+.3f/fmaxf(dz,.2f)));F k=T*(1-tr);S+=k*(.62f+.34f*hg(c,.62f));A+=k*.55f;T*=tr;}}
      F*p=&O[((size_t)y*W+x)*3];p[0]=S;p[1]=A;p[2]=T;}}
  FILE*f=fopen(out,"wb");fwrite(O,4,(size_t)W*H*3,f);fclose(f);F mx=0;for(size_t i=0;i<(size_t)W*H;i++)if(O[i*3]>mx)mx=O[i*3];fprintf(stderr,"S max %.2f\n",mx);return 0;}
