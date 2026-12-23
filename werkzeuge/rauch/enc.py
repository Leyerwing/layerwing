"""puff.raw aus puff.c als eine Tafel speichern: oben und Mitte das Licht aus sechs Richtungen, unten die Deckung."""
import numpy as np,cv2,os,sys
from PIL import Image
a=np.fromfile('puff.raw',np.float32).reshape(512,1024,7);al=a[...,6]
def fill(cc,w):
    w=w[...,None];lv=[(cc*w,w)]
    for i in range(8): p2=cv2.resize(lv[-1][0],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);w2=cv2.resize(lv[-1][1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None];lv.append((p2,w2))
    cur=lv[-1][0]/np.maximum(lv[-1][1],1e-5)
    for p,ww in lv[-2::-1]: up=cv2.resize(cur,(p.shape[1],p.shape[0]));k=np.clip(ww*6,0,1);cur=up*(1-k)+p/np.maximum(ww,1e-5)*k
    return cur
A=fill(a[...,0:3].copy(),al);B=fill(a[...,3:6].copy(),al);print('max',a[...,:6].max(),'mittel',[round(float((a[...,i]*al).sum()/al.sum()),2) for i in range(6)])
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','images','spiel')+'/';G=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
# eine Tafel: oben Licht A, Mitte Licht B, unten Deckung (grau)
t=np.concatenate([G(A),G(B),np.repeat(G(al)[...,None],3,-1)],0);Image.fromarray(t).save(O+'rauch.webp',quality=82,method=6);print(os.path.getsize(O+'rauch.webp')//1024,'KB')
L=np.array([.7,.5,.5]);L/=np.linalg.norm(L);w=L*L;lit=(a[...,0]*w[0]+a[...,2]*w[1]+a[...,4]*w[2])[...,None]*np.array([1.6,1.05,.62])+np.array([.2,.24,.34]);bg=np.array([.25,.42,.7]);im=lit*al[...,None]+bg*(1-al[...,None]);Image.fromarray(G(im**.6)).save('v.jpg',quality=88)
