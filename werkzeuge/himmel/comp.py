"""Vorschau: einen gerechneten Himmel mit den Farben des Spiels einfärben. comp.py heiter.raw 4096 1024 vorschau.jpg"""
import numpy as np,sys
from PIL import Image
def load(fn,W,H): return np.fromfile(fn,np.float32).reshape(H,W,3)
def comp(fn,W,H,out,crop=None,sunc=(1.0,.62,.34),amb=(.46,.50,.66)):
    a=load(fn,W,H);S,A,Tr=a[...,0],a[...,1],a[...,2]
    v=1-(np.arange(H)+.5)/H; el=np.radians(-1.5+91.5*v**1.6)[:,None]; az=((np.arange(W)+.5)/W*2*np.pi-np.pi)[None,:]
    n=np.stack([np.cos(el)*np.cos(az),np.sin(el)*np.ones_like(az),np.cos(el)*np.sin(az)],-1)
    e=np.radians(11.6); s=np.array([np.cos(e),np.sin(e),0]); c=(n*s).sum(-1); h=np.clip(n[...,1],0,1)
    def lin(x): x=np.array([(x>>16)&255,(x>>8)&255,x&255])/255.; return np.where(x>.04045,((x+.055)/1.055)**2.4,x/12.92)
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
    k=c*.5+.5
    hz=mix(lin(0xAEBDD2)[None,None],lin(0xE2D2C6)[None,None],ss(0,.75,k));hz=mix(hz,lin(0xF7CE9C)[None,None],ss(.55,1,k));hz=mix(hz,lin(0xFFAE62)[None,None],np.maximum(c,0)**7*.85)
    col=mix(hz,lin(0x8CAAD0)[None,None],ss(0,.26,h));col=mix(col,lin(0x3A64A2)[None,None],ss(.12,.92,h))
    g=np.maximum(c,0);col+=np.array([1,.6,.28])*(g**5*.22+g**36*.45+g**300*1.2)[...,None]*(1-.6*h)[...,None]
    cl=S[...,None]*np.array(sunc)*1.15+A[...,None]*np.array(amb)*1.0
    far=np.exp(-np.maximum(h,1e-3)*22)[...,None]*.85
    cl=cl*(1-far)+hz*far*(1-Tr[...,None])
    col=col*Tr[...,None]+cl
    col=np.where((c>.99955)[...,None],np.array([1,.85,.6])*30*Tr[...,None]+col,col)
    t=np.where(col>.6,.6+.4*((col-.6)/.4)/(1+(col-.6)/.4),col)
    o=np.where(t<.0031308,t*12.92,1.055*np.maximum(t,1e-6)**(1/2.4)-.055);o=o*.66+.34*o*o*(3-2*o)
    im=Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8))
    if crop: im=im.crop(crop)
    im.save(out,quality=90)
if __name__=='__main__': comp(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
