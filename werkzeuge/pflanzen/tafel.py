"""LayerWing Flugspiel: gerechnete Pflanzen zu einer Bildtafel zusammensetzen (Farbe, Deckung, Neigung).  tafel.py pflanzen.npz images/spiel"""
import numpy as np,cv2,sys,os
from PIL import Image
z=np.load(sys.argv[1]);O=sys.argv[2];S=2048;C=np.zeros((S,S,3),'f');A=np.zeros((S,S),'f');Nn=np.full((S,S,2),.5,'f')
def srgb(l):return np.where(l<.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
PL=dict(ast=(0,0),hang=(1024,0),l1=(0,512),l2=(512,512),ki=(1024,512),hk=(1536,512),rasen=(0,1024),gras=(0,1280),gras2=(512,1024),korn=(1024,1024),raps=(1536,1024),tro=(0,1536),schilf=(512,1536),alm=(1024,1536))
def halb(a):                                                                                    # Höhe halbieren, nach Deckung gewichtet
    q=np.concatenate([a[...,:3]**2*a[...,3:],a[...,3:]],-1);q=(q[0::2]+q[1::2])/2;return np.concatenate([np.sqrt(q[...,:3]/np.maximum(q[...,3:],1e-4)),q[...,3:]],-1)
for f,(x,y) in PL.items():
    a=z[f+'_f'].astype('f')/255
    if f=='gras':a=halb(a)                                                                       # Büschel und Streifen teilen sich ein Feld: oben der Streifen, unten das Büschel
    h,w=a.shape[:2];C[y:y+h,x:x+w]=a[...,:3]**2;al=a[...,3].copy()
    if f not in ('hk',):
        r=np.clip(np.minimum(np.arange(w),w-1-np.arange(w))/7.,0,1);al*=r[None]                     # am Feldrand weich aus
    A[y:y+h,x:x+w]=al;n=z[f+'_n'].astype('f')/255;n=(n[0::2]+n[1::2])/2 if f=='gras' else n;Nn[y:y+h,x:x+w]=n[...,:2] if f in ('ast','hang','l1','l2','ki','hk') else n[...,[0,2]]
# Rinde: längs laufende Borke, kachelbar in der Breite
def fbm(h,w,fy,fx,ok,sd,g=.55):
    r=np.random.default_rng(sd);o=np.zeros((h,w),'f');a=1.;t=0
    for k in range(ok):
        py,px=fy*2**k,fx*2**k
        if py>h//2 or px>w//2:break
        q=r.random((py,px)).astype('f');q=np.pad(q,2,mode='wrap');m=cv2.resize(q,None,fx=w/px,fy=h/py,interpolation=cv2.INTER_CUBIC);oy,ox=int(2*h/py),int(2*w/px);o+=a*m[oy:oy+h,ox:ox+w];t+=a;a*=g
    return o/t
h=w=512;ri=1-np.abs(2*fbm(h,w,5,22,5,3)-1);ri=ri*.7+.3*(1-np.abs(2*fbm(h,w,16,40,4,4)-1));ri=np.clip((ri-.45)/.5,0,1);H=ri**.7+.12*fbm(h,w,64,64,3,5);t=fbm(h,w,6,6,5,6)[...,None];c=(np.array([.105,.082,.062])*(1-t)+np.array([.215,.185,.150])*t)*(.30+.85*ri[...,None]);mo=np.clip((fbm(h,w,5,5,5,7)-.6)/.1,0,1)[...,None]*.35;c=c*(1-mo)+np.array([.10,.115,.05])*mo
C[1536:,1536:]=c;A[1536:,1536:]=1;gx=(np.roll(H,1,1)-np.roll(H,-1,1))*2.2;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*2.2;l=np.sqrt(gx*gx+gy*gy+1);Nn[1536:,1536:,0]=.5+.5*gx/l;Nn[1536:,1536:,1]=.5+.5*gy/l
def fuellen(c,a):
    ww=(a>.35).astype('f')[...,None]*a[...,None];lv=[(c*ww,ww)]
    for i in range(9):p=cv2.resize(lv[-1][0],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);q=cv2.resize(lv[-1][1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None];lv.append((p.reshape(q.shape[0],q.shape[1],-1),q))
    cur=lv[-1][0]/np.maximum(lv[-1][1],1e-5)
    for p,ww in lv[-2::-1]:u=cv2.resize(cur,(p.shape[1],p.shape[0]),interpolation=cv2.INTER_LINEAR).reshape(p.shape);k=np.clip(ww*3,0,1);cur=u*(1-k)+p/np.maximum(ww,1e-5)*k
    return cur
# jedes Feld für sich auffüllen, damit keine fremde Farbe hereinläuft
for y in range(0,S,512):
    for x in range(0,S,512):C[y:y+512,x:x+512]=fuellen(C[y:y+512,x:x+512],A[y:y+512,x:x+512]);Nn[y:y+512,x:x+512]=fuellen(Nn[y:y+512,x:x+512],A[y:y+512,x:x+512])
u8=lambda a:(np.clip(a,0,1)*255+.5).astype('u1');im=Image.fromarray(u8(srgb(np.clip(C,0,1))));am=Image.fromarray(u8(A));nk=cv2.resize(Nn,(1024,1024),interpolation=cv2.INTER_AREA);nm=Image.fromarray(u8(np.concatenate([nk[...,0],nk[...,1]],1)))
im.save(O+'/laub.webp',quality=80,method=6);am.save(O+'/laub-t.webp',quality=50,method=6);nm.save(O+'/laub-n.webp',quality=62,method=6);im.resize((1024,1024),Image.LANCZOS).save(O+'/laub-k.webp',quality=80,method=6);am.resize((1024,1024),Image.LANCZOS).save(O+'/laub-k-t.webp',quality=76,method=6)
for f in ('laub','laub-t','laub-n','laub-k','laub-k-t'):print(f,os.path.getsize(f'{O}/{f}.webp')//1024,'KB')
for f,(x,y) in list(PL.items())+[('rinde',(1536,1536))]:h,w=(512,1024) if f in ('ast','hang') else (256,512) if f in ('gras','rasen') else (512,512);a=A[y:y+h,x:x+w];m=a>.44;print(f,'Deckung',round(float(m.mean()),2),'Mittel',C[y:y+h,x:x+w][m].mean(0).round(3))
