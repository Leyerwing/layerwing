"""blur.py name grad : Rundumbild mit runder Unschärfe (Bokeh) für den Hintergrund"""
import sys,numpy as np,cv2
n,g=sys.argv[1],float(sys.argv[2]);a=np.load(f'pano/{n}.npy').astype(np.float32);H,W=a.shape[:2]
a=np.minimum(a,60)
a=np.concatenate([a[:,-200:],a,a[:,:200]],1)
o=np.zeros_like(a);r=g/180*H
# zeilenweise breiter Kern: gleiche Winkelgröße trotz Rundumprojektion, in Bändern
for y0 in range(0,H,6):
    y1=min(H,y0+6);la=abs((y0+y1)/2/H-.5)*np.pi;rx=min(180,r/max(np.cos(la),.08));ry=r
    kx,ky=int(np.ceil(rx)),int(np.ceil(ry));yy,xx=np.mgrid[-ky:ky+1,-kx:kx+1];k=((xx/rx)**2+(yy/ry)**2);k=np.clip((1.08-k)/.16,0,1).astype(np.float32);k*=1+.25*np.clip(((xx/rx)**2+(yy/ry)**2),0,1);k/=k.sum()
    t0,t1=max(0,y0-ky-1),min(H,y1+ky+1);o[y0:y1]=cv2.filter2D(a[t0:t1],-1,k,borderType=cv2.BORDER_REPLICATE)[y0-t0:y0-t0+y1-y0]
o=o[:,200:-200];cv2.imwrite(f'pano/{n}-weich.hdr',o[...,::-1])
