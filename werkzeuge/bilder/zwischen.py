"""Zwischenbilder aus zwei Nachbarn: Bewegung vorwärts und rückwärts schätzen, beide zur Mitte schieben, mischen"""
import cv2,numpy as np
dis=None
def fluss(a,b):
    global dis
    if dis is None:
        dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);dis.setFinestScale(0);dis.setPatchSize(12);dis.setPatchStride(4);dis.setGradientDescentIterations(25);dis.setVariationalRefinementIterations(5)
    f=dis.calc(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),None).copy()
    return np.dstack([cv2.medianBlur(cv2.medianBlur(f[...,i].copy(),5),5) for i in (0,1)])
def mitte(a,b):
    h,w=a.shape[:2];gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));f,g=fluss(a,b),fluss(b,a)
    A=cv2.remap(a,gx-f[...,0]*.5,gy-f[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);B=cv2.remap(b,gx-g[...,0]*.5,gy-g[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A,.5,B,.5,0)
def bei(a,b,t,_c={}):
    """Bild zwischen a und b beim Anteil t; die Bewegung wird je Paar nur einmal geschätzt"""
    k=(id(a),id(b))
    if _c.get('k')!=k:_c.clear();_c.update(k=k,f=fluss(a,b),g=fluss(b,a))
    h,w=a.shape[:2];gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));f,g=_c['f'],_c['g']
    A=cv2.remap(a,gx-f[...,0]*t,gy-f[...,1]*t,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);B=cv2.remap(b,gx-g[...,0]*(1-t),gy-g[...,1]*(1-t),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A,1-t,B,t,0)
if __name__=='__main__':
    a,m,b=[cv2.imread(f'a-test/{i:04d}.jpg') for i in (60,61,62)];x=mitte(a,b);cv2.imwrite('Z.jpg',np.vstack([np.hstack([m[80:560,700:1400],x[80:560,700:1400]])]),[1,92]);d=cv2.absdiff(m,x);print('Abweichung im Mittel',d.mean(),'max',d.max(),'zum Vergleich Nachbarbild',cv2.absdiff(a,m).mean())
