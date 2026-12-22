"""LayerWing Flugspiel: Bodenzeichnung aus der Nähe. Acht kachelbare Felder zu 512 Punkten:
0 Wiese, 1 Getreide von oben, 2 Raps von oben, 3 Acker, 4 Schotter, 5 Fels, 6 Sand, 7 Waldboden.
Gespeichert: Farbe (um ein mittleres Grau herum) und Höhe."""
import cairocffi as C, numpy as np, math, random, cv2, os
from PIL import Image
S=512; SS=2; R=random.Random(5); N=S*SS
def surf(bg):
    sf=C.ImageSurface(C.FORMAT_ARGB32,N,N);c=C.Context(sf);c.set_source_rgb(*bg);c.paint();c.set_line_cap(C.LINE_CAP_ROUND);return sf,c
def arr(sf):
    sf.flush();a=np.frombuffer(sf.get_data(),np.uint8).reshape(N,N,4)[...,2::-1].astype(np.float32)/255;return cv2.resize(a,(S,S),interpolation=cv2.INTER_AREA)
def wrap(x,y,r):
    for dx in (-N,0,N):
        for dy in (-N,0,N):
            if -r<x+dx<N+r and -r<y+dy<N+r: yield x+dx,y+dy
mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def blades(c,n,lmin,lmax,w,dk,li,dry,pd,bend=.6,dirv=None):
    for i in range(n):
        z=i/n;x,y=R.random()*N,R.random()*N;a=R.uniform(0,6.283) if dirv is None else dirv+R.gauss(0,.5);l=R.uniform(lmin,lmax);b=R.uniform(-bend,bend)
        cc=mix(dk,dry if R.random()<pd else li,min(1,.08+z*z*.95+R.uniform(-.08,.08)))
        for X,Y in wrap(x,y,l+6):
            x1,y1=X+math.cos(a)*l*.5,Y+math.sin(a)*l*.5;x2,y2=X+math.cos(a+b)*l,Y+math.sin(a+b)*l
            c.set_source_rgb(*cc);c.set_line_width(w*R.uniform(.7,1.2));c.move_to(X,Y);c.curve_to((X+x1)/2,(Y+y1)/2,x1,y1,x2,y2);c.stroke()
def fbm(f0,oc,sd,g=.5):
    r=np.random.RandomState(sd);o=np.zeros((S,S),np.float32);a=1;t=0
    for k in range(oc):
        f=f0*2**k
        if f>S//2: break
        q=r.rand(f,f).astype(np.float32);q=np.pad(q,2,mode='wrap');z=cv2.resize(q,None,fx=S/f,fy=S/f,interpolation=cv2.INTER_CUBIC);m=int(2*S/f);o+=a*z[m:m+S,m:m+S];t+=a;a*=g
    return o/t
def worley(n,sd,k=2):
    r=np.random.RandomState(sd);p=r.rand(n,2)*S;from_=np.concatenate([p+[dx*S,dy*S] for dx in(-1,0,1) for dy in(-1,0,1)]);from scipy.spatial import cKDTree
    ys,xs=np.mgrid[0:S,0:S];d,i=cKDTree(from_).query(np.stack([xs.ravel()+.5,ys.ravel()+.5],1),k=k);return d.reshape(S,S,k).astype(np.float32),(i%n).reshape(S,S,k)
def bl(a,s): 
    b=np.pad(a,((40,40),(40,40)) if a.ndim==2 else ((40,40),(40,40),(0,0)),mode='wrap');b=cv2.GaussianBlur(b,(0,0),s);return b[40:-40,40:-40]
nz=lambda a:(a-a.min())/(a.max()-a.min()+1e-9)
L=[]
# 0 Wiese
sf,c=surf((.10,.13,.06));blades(c,15000,26,74,4.4,(.12,.17,.07),(.46,.55,.24),(.62,.56,.34),.16)
for i in range(260):
    x,y=R.random()*N,R.random()*N;r=R.uniform(7,13);k=R.uniform(.7,1.1)
    for q in range(3):
        a=q*2.094+R.random()
        for X,Y in wrap(x,y,30): c.set_source_rgb(.26*k,.42*k,.17*k);c.arc(X+math.cos(a)*r*.8,Y+math.sin(a)*r*.8,r*.72,0,6.3);c.fill()
a=arr(sf);L.append((a,nz(bl(a.mean(-1),.8))))
# 1 Getreide von oben: Reihen, Blätter, Ähren
sf,c=surf((.08,.10,.05));blades(c,5200,60,130,6,(.13,.19,.08),(.36,.46,.22),(.5,.5,.28),.2,.5)
for i in range(2100):
    row=R.randrange(16);x=(row+.5)*N/16+R.gauss(0,13);y=R.random()*N;a=R.uniform(-.7,.7)+1.57;l=R.uniform(34,52);k=R.uniform(.75,1.12)
    for X,Y in wrap(x,y,60):
        c.set_source_rgb(.72*k,.70*k,.42*k);c.set_line_width(9);c.move_to(X,Y);c.line_to(X+math.cos(a)*l,Y+math.sin(a)*l);c.stroke()
        for q in range(5): c.set_source_rgb(.84*k,.80*k,.54*k);c.set_line_width(1.8);b=a+R.gauss(0,.35);c.move_to(X+math.cos(a)*l*.6,Y+math.sin(a)*l*.6);c.line_to(X+math.cos(a)*l*.6+math.cos(b)*38,Y+math.sin(a)*l*.6+math.sin(b)*38);c.stroke()
a=arr(sf);L.append((a,nz(bl(a.mean(-1),1))))
# 2 Raps von oben
sf,c=surf((.10,.15,.06));blades(c,2600,40,90,16,(.12,.2,.09),(.28,.4,.18),(.34,.42,.2),.2,.8)
for i in range(620):
    x,y=R.random()*N,R.random()*N;rr=R.uniform(16,34);
    for j in range(int(rr*1.5)):
        a=R.uniform(0,6.283);d=abs(R.gauss(0,.55))*rr;k=R.uniform(.72,1.08);s=R.uniform(4.2,7)
        for X,Y in wrap(x+math.cos(a)*d,y+math.sin(a)*d,10): c.set_source_rgb(min(1,.95*k),.80*k,.12*k);c.arc(X,Y,s,0,6.3);c.fill()
a=arr(sf);L.append((a,nz(bl(a.mean(-1),1))))
# 3 Acker: Schollen in Furchen
d,i=worley(520,3);cl=np.clip(d[...,1]-d[...,0],0,9)/9;ys,xs=np.mgrid[0:S,0:S];fur=.5+.5*np.cos(xs/S*2*math.pi*6+(fbm(4,3,8)-.5)*2.2)
h=.42*fur+.34*np.sqrt(cl)*(.6+.8*fbm(12,3,4))+.3*fbm(16,5,5,.62);h=nz(h);al=.30+.34*h+.16*(fbm(5,5,6)-.5);a=np.stack([al*1.22,al*.98,al*.74],-1);st=worley(90,9)[0][...,0]<2.6;a[st]=a[st]*1.5+.06;L.append((a,h))
# 4 Schotter
d,i=worley(2600,11);r=np.random.RandomState(1).rand(2600);e=np.clip((d[...,1]-d[...,0])/4.2,0,1);h=np.sqrt(e)*(.55+.45*r[i[...,0]]);v=.34+.46*r[i[...,0]]*e+.10*fbm(8,4,3);v*=.45+.55*e**.6;w=(np.random.RandomState(4).rand(2600)[i[...,0]]-.5)*.12;L.append((np.stack([v*(1.04+w),v,v*(.93-w)],-1),nz(h)))
# 5 Fels: gestufte Rippen, Risse, Körnung
rd=lambda f,o,s:1-np.abs(2*fbm(f,o,s,.55)-1)
b=rd(3,6,21)*.5+rd(6,6,22)*.3+fbm(24,4,23,.6)*.2;w=(fbm(3,5,24)-.5)*46;ys,xs=np.mgrid[0:S,0:S];wx,wy=((xs+w)%S).astype(np.float32),((ys+(fbm(3,5,25)-.5)*46)%S).astype(np.float32)
d,i=worley(70,26);ed=np.clip((d[...,1]-d[...,0])/5,0,1);ed=cv2.remap(np.pad(ed,1,mode='wrap'),wx+1,wy+1,cv2.INTER_LINEAR);ds,i2=worley(420,27);e2=np.clip((ds[...,1]-ds[...,0])/3,0,1);e2=cv2.remap(np.pad(e2,1,mode='wrap'),wx+1,wy+1,cv2.INTER_LINEAR)
h=nz(b*.72+.2*ed**.7+.08*e2);al=.40+.26*(b-.5)+.12*(fbm(10,5,28,.6)-.5)*2;al*=(.55+.45*ed**.5)*(.8+.2*e2**.5);w2=(fbm(4,4,29)-.5)*.16;L.append((np.stack([al*(1.03+w2),al,al*(.95-w2)],-1),h))
# 6 Sand: Rippel und Körner
ph=ys/S*2*math.pi*11+(fbm(3,4,31)-.5)*11;rp=.5+.5*np.sin(ph);rp=rp**1.5;h=nz(rp*.7+.3*fbm(20,5,32,.7));al=.5+.12*(rp-.5)+.14*(np.random.RandomState(5).rand(S,S).astype(np.float32)-.5)+.12*(fbm(4,4,33)-.5);L.append((np.stack([al*1.05,al,al*.92],-1),h))
# 7 Waldboden: Nadeln, Zapfen, Moos
sf,c=surf((.16,.12,.08));blades(c,9000,18,46,2.8,(.18,.12,.08),(.50,.36,.23),(.34,.42,.18),.22,.2)
for i in range(130):
    x,y=R.random()*N,R.random()*N;r=R.uniform(16,44)
    for j in range(60):
        for X,Y in wrap(x+R.gauss(0,r*.5),y+R.gauss(0,r*.5),12): k=R.uniform(.6,1.1);c.set_source_rgb(.30*k,.40*k,.16*k);c.arc(X,Y,R.uniform(3,7),0,6.3);c.fill()
a=arr(sf);L.append((a,nz(bl(a.mean(-1),.8))))
lin=lambda x:np.where(x>.04045,((np.maximum(x,0)+.055)/1.055)**2.4,x/12.92)
lu=np.zeros((S*2,S*4),np.float32);hu=lu.copy();hh=lu.copy();AX=[]
for k,(a,h) in enumerate(L):
    l=lin(np.clip(a,0,1));m=l.reshape(-1,3).mean(0);q=np.maximum(l/m,.02);Y=q@np.array([.3,.55,.15],np.float32);r=np.log(q)-np.log(Y)[...,None];r=np.clip(r,-1.6,1.6);r-=r.reshape(-1,3).mean(0)
    w,v=np.linalg.eigh(np.cov(r.reshape(-1,3).T));v=v[:,2];p=r@v;pm=np.percentile(np.abs(p),99)+1e-5;AX.append([round(float(t*pm),3) for t in v])
    y,x=(k//4)*S,(k%4)*S;lu[y:y+S,x:x+S]=np.clip(Y/Y.mean()*.25,0,1)**.5;hu[y:y+S,x:x+S]=np.clip(.5+.5*p/pm,0,1);hh[y:y+S,x:x+S]=h
print('AX=',AX)
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','images','spiel');G=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
G(lu).save(O+'/boden.webp',quality=70,method=6);G(hh).save(O+'/boden-h.webp',quality=62,method=6);G(hu).resize((1024,512),Image.LANCZOS).save(O+'/boden-f.webp',quality=70,method=6)
G(lu).resize((1024,512),Image.LANCZOS).save(O+'/boden-k.webp',quality=72,method=6);G(hh).resize((1024,512),Image.LANCZOS).save(O+'/boden-k-h.webp',quality=66,method=6)
for f in ('boden','boden-h','boden-f','boden-k','boden-k-h'): print(f,os.path.getsize(f'{O}/{f}.webp')//1024,'KB')
