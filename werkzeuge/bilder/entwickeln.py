"""Übrige Bilder der Seite: Auslage, Seitenansicht, Draufsichten und der Flügel auf der Platte. Kontrast, Farbe, dann WebP in passenden Größen.
Filme, Fotos, Druckplatten und Datenblattbilder kommen aus werkzeuge/startfilme.
Nimmt fertig/…, solange es das gibt, sonst die kleine Probe"""
import cv2,numpy as np,os,sys
from PIL import Image
R=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','')+'images/';os.makedirs(R+'foto',exist_ok=True);[os.makedirs(R+d,exist_ok=True) for d in ('film','platten','auslage','oben','bf1','anleitung')]
def lade(*p):
    for q in p:
        if os.path.exists(q):return cv2.imread(q,-1),q
    return None,None
def grad(a,hub=0.,kon=.30,sat=1.12,schein=.22,schwelle=205,warm=0.):
    """a: BGR uint8. S-Kurve in Helligkeit, Sättigung, weiches Überstrahlen"""
    f=a[...,:3].astype(np.float32)
    if schein:
        h,w=f.shape[:2];k=np.clip((f.max(-1)-schwelle)/(255-schwelle),0,1)[...,None]**1.5*f;q=cv2.resize(k,(w//4,h//4),interpolation=cv2.INTER_AREA);b=sum(cv2.GaussianBlur(q,(0,0),w*r)*g for r,g in ((.006,.5),(.02,.35),(.05,.25)));b=cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC);f=255-(255-f)*(255-np.clip(b*schein*2,0,255))/255
    x=np.clip(f/255+hub,0,1);x=x+(x*x*(3-2*x)-x)*kon;l=(x@np.array([.0722,.7152,.2126],np.float32))[...,None];x=l+(x-l)*sat
    if warm:x*=np.array([1-warm,1,1+warm],np.float32)
    x=x*255+(np.random.default_rng(1).random(x.shape[:2],dtype=np.float32)[...,None]-.5)*1.6;return np.clip(x,0,255).astype(np.uint8)
def raus(a,ziel,q=82,w=None,alpha=None):
    if a.shape[-1]==4 and alpha is None:alpha=a[...,3]
    im=Image.fromarray(a[...,:3][...,::-1].copy())
    if alpha is not None:im.putalpha(Image.fromarray(alpha))
    if w and w!=im.width:im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    im.save(ziel,quality=q,method=6,use_sharp_yuv=True,**({'alpha_quality':90} if alpha is not None else {}));return im.size,os.path.getsize(ziel)//1024
def alles():
    a,q=lade('fertig/fluegel-iso.png','o-probe/fluegel-iso.png');print('iso',q,raus(a,R+'platten/fluegel-iso.webp',84))
    for n,w in (('gedruckt',1780),('gekauft',1040)):
        a,q=lade(f'fertig/{n}.png',f'k-probe/{n}.png');print(n,q,raus(a,R+f'auslage/{n}.webp',84))
    a,q=lade('fertig/seite.png','o-probe/seite.png');print('seite',q,raus(a,R+'foto/seite.webp',84))
    M={}
    for m in ('bf1','busch','f2','c160','vl3','vektor7','vektor64'):
        a,q=lade(f'fertig/oben/{m}.png',f'o-probe/{m}.png');h,w=a.shape[:2]
        # der Schatten läuft zum Rand hin aus
        y,x=np.mgrid[0:h,0:w].astype(np.float32);r=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))/(.045*w);r=np.clip(r,0,1);r=r*r*(3-2*r);a=a.copy();a[...,3]=(a[...,3]*r).astype(np.uint8)
        print(m,q,raus(a,R+f'oben/{m}.webp',84));M[m]=(w,h)
    print(M)
if __name__=='__main__':alles()
