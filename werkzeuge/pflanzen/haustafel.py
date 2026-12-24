"""Ansichten der Halle zu drei Tafeln zusammensetzen: Farbe, Lampenlicht, Neigung.  haustafel.py haus.npz images/spiel"""
import numpy as np,cv2,sys,os
from PIL import Image,ImageDraw,ImageFont
z=np.load(sys.argv[1]);O=sys.argv[2];S=1.5;W,H=3072,1536;A=np.zeros((H,W,3),'f');L=np.zeros((H,W,3),'f');Nn=np.zeros((H,W,3),'f')+[.5,.5,1.]
# Felder in 2048x1024-Maßen, dieselben stehen im Spiel (HT)
RT=dict(w=(0,0,816,349),o=(0,349,816,349),s=(816,0,544,510),n=(1360,0,544,510),i=(0,698,520,278),l=(520,698,352,278),r=(872,698,352,278),f=(1224,698,364,247),h=(1588,698,360,276),d=(816,510,620,188),g=(1444,518,184,56),q=(1636,518,64,56),u=(1708,518,64,56))
MAX=3.2
def schrift():
    """die Hausschrift liegt als woff2 im Projekt; Pillow braucht sie als ttf"""
    from fontTools.ttLib import TTFont;import tempfile
    z=os.path.join(tempfile.gettempdir(),'dm-sans.ttf')
    if not os.path.exists(z):t=TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','fonts','dm-sans-latin-opsz-normal.woff2'));t.flavor=None;t.save(z)
    return z
def srgb(l):return np.where(l<.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
def feld(k):x,y,w,h=[int(round(v*S)) for v in RT[k]];return slice(y,y+h),slice(x,x+w),(w,h)
dreh=dict(s=lambda n:(n[...,0],n[...,2],-n[...,1]),w=lambda n:(-n[...,1],n[...,2],-n[...,0]),o=lambda n:(n[...,1],n[...,2],n[...,0]),n=lambda n:(-n[...,0],n[...,2],n[...,1]),h=lambda n:(n[...,0],n[...,1],n[...,2]))
for k in 'wosn':
    ys,xs,g=feld(k);A[ys,xs]=cv2.resize((z[f'haus_{k}_f'].astype('f')/255)**2,g,interpolation=cv2.INTER_AREA);L[ys,xs]=cv2.resize((z[f'haus_{k}_l'].astype('f')/65535)**2*16,g,interpolation=cv2.INTER_AREA)*1.0
    n=z[f'haus_{k}_n'].astype('f')/127.5-1;t=np.stack(dreh[k](n),-1);t/=np.maximum(np.linalg.norm(t,axis=-1,keepdims=True),1e-3);Nn[ys,xs]=cv2.resize(t*.5+.5,g,interpolation=cv2.INTER_AREA)
for k in 'ilrf':
    ys,xs,g=feld(k);l=(z[f'haus_{k}_l'].astype('f')/65535)**2*16;hh,ww=l.shape[:2];u0,u1,v0,v1=dict(l=(.03,.74,.02,.985),r=(.27,.955,.02,.985),f=(.04,.80,.33,.93),i=(0,.995,0,.995))[k];l=cv2.resize(l[int(hh*v0):int(hh*v1),int(ww*u0):int(ww*u1)],g,interpolation=cv2.INTER_AREA)      # nur freie Wand und freier Boden, die Werkbank steht schon auf der Rückwand
    L[ys,xs]=l*(2.3 if k!='f' else 1.7);A[ys,xs]=.02
ys,xs,g=feld('h');A[ys,xs]=cv2.resize((z['haus_h_f'].astype('f')/255)**2,g,interpolation=cv2.INTER_AREA);n=z['haus_h_n'].astype('f')/127.5-1;Nn[ys,xs]=cv2.resize(n*.5+.5,g,interpolation=cv2.INTER_AREA)
# Dach: Stehfalzblech, eine Falz alle 2,6 Einheiten, dazu leichte Unterschiede je Bahn
ys,xs,(w,h)=feld('d');r=np.random.default_rng(4);nb=20;x=(np.arange(w)+.5)/w*nb;q=np.abs(x-np.round(x));bahn=np.floor(x).astype(int);ton=1+.10*(r.random(nb+1)[bahn]-.5);ws=cv2.resize(r.random((h//6+1,w//40+1)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC);falz=np.clip(1-q/.045,0,1);sch=np.clip(1-q/.12,0,1);A[ys,xs]=(np.array([.046,.048,.051])[None,None]*ton[None,:,None]*(.86+.28*ws[...,None]))*(1-.55*(sch*(1-falz))[None,:,None])*(1+.5*falz[None,:,None]);s=np.sign(x-np.round(x))*np.clip(1-np.abs(q-.05)/.045,0,1)*.75;Nn[ys,xs]=np.stack([.5+.5*np.broadcast_to(s,(h,w)),np.full((h,w),.5),.5+.5*np.sqrt(np.clip(1-np.broadcast_to(s,(h,w))**2,0,1))],-1)
ys,xs,_=feld('g');A[ys,xs]=[.030,.031,.033];ys,xs,_=feld('q');A[ys,xs]=[.02,.016,.012];L[ys,xs]=[.16,.105,.06];ys,xs,_=feld('u');L[ys,xs]=[3.2,2.8,2.3]
# Schild: dunkle Tafel über dem Tor mit Zeichen und Schriftzug, Buchstaben leuchten schwach
def sx(x):return (816+(x+16)/32*544)*S
def sy(zz):return (510-zz/30*510)*S
x0,x1,y0,y1=[int(round(v)) for v in (sx(-9),sx(9),sy(18.6),sy(15.0))];K=4;bw,bh=(x1-x0)*K,(y1-y0)*K;im=Image.new('L',(bw,bh),0);d=ImageDraw.Draw(im);f=ImageFont.truetype(schrift(),int(bh*.60));f.set_variation_by_axes([14,700]);tb=d.textbbox((0,0),'LayerWing',font=f);mk=bh*.50/22;mw=36*mk;ges=mw+bh*.22+(tb[2]-tb[0]);ox=(bw-ges)/2;d.text((ox+mw+bh*.22-tb[0],bh/2-(tb[1]+tb[3])/2),'LayerWing',font=f,fill=255)
def bez(p0,p1,p2,p3,n=40):t=np.linspace(0,1,n)[:,None];return (1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3)
P=np.concatenate([bez((2,12),(8,4),(20,3),(34,10)),bez((34,10),(20,12),(10,14),(2,12))]);T=lambda q:[(ox+a*mk,bh/2+(b-11.5)*mk) for a,b in q];d.line(T(P)+T(P[:2]),fill=255,width=int(2*mk),joint='curve');d.line(T([(6,16.5),(28,16.5)]),fill=255,width=int(1.6*mk));d.line(T([(11,19),(23,19)]),fill=255,width=int(1.6*mk));m=np.asarray(im.resize((x1-x0,y1-y0),Image.LANCZOS)).astype('f')[...,None]/255
A[y0:y1,x0:x1]=np.array([.016,.016,.017])*(1-m)+np.array([.78,.76,.70])*m;L[y0:y1,x0:x1]=m*np.array([.95,.86,.70]);Nn[y0:y1,x0:x1]=[.5,.5,1.]
u8=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1'));a,l,n=u8(srgb(np.clip(A,0,1))),u8(srgb(np.clip(L/MAX,0,1))),u8(Nn)
a.save(O+'/haus.webp',quality=88,method=6);l.save(O+'/haus-l.webp',quality=86,method=6);n.resize((2048,1024),Image.LANCZOS).save(O+'/haus-n.webp',quality=84,method=6)
a.resize((1536,768),Image.LANCZOS).save(O+'/haus-k.webp',quality=78,method=6);l.resize((1536,768),Image.LANCZOS).save(O+'/haus-k-l.webp',quality=78,method=6)
for f in ('haus','haus-l','haus-n','haus-k','haus-k-l'):print(f,os.path.getsize(f'{O}/{f}.webp')//1024,'KB')
