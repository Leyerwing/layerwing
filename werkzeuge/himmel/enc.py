"""Die drei gerechneten Himmel (heiter.raw, dramatisch.raw, klar.raw) als Bilder fürs Spiel speichern: Licht der Wolken und ihre Dichte getrennt."""
import numpy as np,sys,os,cv2
from PIL import Image
from comp import load
W,H=4096,1024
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
for q in ['heiter','dramatisch','klar']:
    a=load(q+'.raw',W,H); S,A,Tr=a[...,0],a[...,1],np.clip(a[...,2],0,1); o=1-Tr; k=np.maximum(o,1e-4)
    c=np.stack([S/k,A/k],-1).astype(np.float32); c=fill(c,o.astype(np.float32)); s=np.sqrt(np.clip(c[...,0],0,4)/4); m=np.sqrt(np.clip(c[...,1],0,1))
    im=Image.fromarray((np.stack([s,m,s*.5+m*.5],-1)*255+.5).astype(np.uint8)); t=Image.fromarray((o*255+.5).astype(np.uint8))
    for sfx,sz,qc,qt in (('',None,80,84),('-k',(2048,512),82,86)):
        i2,t2=(im,t) if sz is None else (im.resize(sz,Image.LANCZOS),t.resize(sz,Image.LANCZOS))
        f1,f2=f'{D}/himmel-{q}{sfx}.webp',f'{D}/himmel-{q}{sfx}-t.webp'; i2.save(f1,quality=qc,method=6); t2.save(f2,quality=qt,method=6); print(f1.split('/')[-1],os.path.getsize(f1)//1024,os.path.getsize(f2)//1024)
