"""Datenblatt-Bild: gerechnetes Modell (durchsichtig) auf den dunklen Grund der Galerie, in der Mitte ein weicher Lichtkegel, der vor dem Rand ausläuft"""
import cv2,numpy as np
GRUND=(27,28,25)   # rgb, gleich der Farbe von .g-main und .sheet
def grund(b,h,staerke=30.):
    y,x=np.mgrid[0:h,0:b].astype(np.float32);u=(x-b*.5)/(b*.5);v=(y-h*.52)/(h*.48);r=np.clip(1-np.sqrt((u/.98)**2+(v/.98)**2),0,1);k=(r*r*(3-2*r))[...,None]*staerke
    return np.array(GRUND,np.float32)[None,None]+k*np.array([1.,1.,.96],np.float32)
def mischen(a,rng=np.random.default_rng(3)):
    """a: BGRA uint8/uint16 mit geradem Alpha"""
    t=65535. if a.dtype==np.uint16 else 255.;f=a.astype(np.float32)/t;al=f[...,3:];rgb=f[...,2::-1]*255.;g=grund(a.shape[1],a.shape[0]);o=rgb*al+g*(1-al)
    return np.clip(o+rng.uniform(-.5,.5,o.shape[:2]+(1,)),0,255).round().astype(np.uint8)[...,::-1]
