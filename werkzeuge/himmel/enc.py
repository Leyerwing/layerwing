"""Die drei gerechneten Himmel (heiter.raw, dramatisch.raw, klar.raw) als Bilder fürs Spiel speichern: Licht der Wolken und ihre Dichte getrennt."""
import numpy as np,sys,os,cv2
from PIL import Image
from comp import load
W,H=8192,2048
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','images','spiel'); os.makedirs(D,exist_ok=True)
def fill(c,a):
    """Farbe in die leeren Bereiche hineinziehen (verkleinern und wieder vergrössern)"""
    w=np.clip(a,0,1)[...,None]; p=c*w; lv=[(p,w)]
    for i in range(9):
        p2=cv2.resize(lv[-1][0],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); w2=cv2.resize(lv[-1][1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        if w2.ndim==2: w2=w2[...,None]
        lv.append((p2,w2))
    cur=lv[-1][0]/np.maximum(lv[-1][1],1e-5)
    for p,w in lv[-2::-1]:
        up=cv2.resize(cur.astype(np.float32),(p.shape[1],p.shape[0]),interpolation=cv2.INTER_LINEAR); k=np.clip(w*4,0,1); cur=up*(1-k)+(p/np.maximum(w,1e-5))*k
    return cur
def loecher(S,A,o,klein=250,gross=1500):
    """Einzelne Gucklöcher mitten in einer Wolke schließen: ein eckiges Stück Himmel ringsum in dichter Wolke sieht nach Fehler aus. Lücken am Rand und zwischen Wolken bleiben"""
    z=int(H*.845); n,L,st,_=cv2.connectedComponentsWithStats((o[:z]<.5).astype(np.uint8),connectivity=4); zahl=0; E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    for i in range(1,n):
        x,y,b,h,f=st[i]
        if not klein<f<gross or x<60 or x+b>W-60 or y<60 or y+h>z-60: continue
        s=np.s_[y-50:y+h+50,x-50:x+b+50]; loch=(L[s]==i).astype(np.uint8); ring=(cv2.dilate(loch,E(17))>0)&(cv2.dilate(loch,E(7))==0)
        if (o[s][ring]>.5).mean()<.97 or (o[s][ring]>.8).mean()<.83: continue
        m=cv2.dilate(loch,E(8)); weich=cv2.GaussianBlur(m.astype(np.float32),(0,0),3.); weich=np.clip(weich*1.6,0,1); k=np.maximum(o[s],1e-4); n2=np.maximum(o[s],weich)
        for F in (S,A):
            r=F[s]/k; v=(np.clip(r/4,0,1)*255).astype(np.uint8); voll=cv2.GaussianBlur(cv2.inpaint(v,m,11,cv2.INPAINT_TELEA).astype(np.float32),(0,0),3.)/255*4; F[s]=(r*(1-weich)+voll*weich)*n2
        o[s]=n2; zahl+=1
    print(zahl,'Löcher geschlossen'); return S,A,o
for q in sys.argv[1].split(',') if len(sys.argv)>1 else ['heiter','dramatisch','klar']:
    a=load(q+'.raw',W,H).copy(); S,A,o=loecher(a[...,0],a[...,1],1-np.clip(a[...,2],0,1)); k=np.maximum(o,1e-4)
    c=np.stack([S/k,A/k],-1).astype(np.float32); c=fill(c,o.astype(np.float32)); s=np.sqrt(np.clip(c[...,0],0,4)/4); m=np.sqrt(np.clip(c[...,1],0,1))
    im=Image.fromarray((np.stack([s,m,s*.5+m*.5],-1)*255+.5).astype(np.uint8)); t=Image.fromarray((o*255+.5).astype(np.uint8))
    for sfx,sz,qc,qt in (('-g',None,72,78),('',(4096,1024),80,84),('-k',(2048,512),82,86)):      # -g für starke Grafikkarten, -k fürs Handy
        i2,t2=(im,t) if sz is None else (im.resize(sz,Image.LANCZOS),t.resize(sz,Image.LANCZOS))
        f1,f2=f'{D}/himmel-{q}{sfx}.webp',f'{D}/himmel-{q}{sfx}-t.webp'; i2.save(f1,quality=qc,method=6); t2.save(f2,quality=qt,method=6); print(f1.split('/')[-1],os.path.getsize(f1)//1024,os.path.getsize(f2)//1024)
