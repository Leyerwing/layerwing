"""boden.py name : fürs Licht den Boden im Rundumbild entfärben (weiße Teile sollen von unten nicht grün werden)"""
import sys,cv2,numpy as np
n=sys.argv[1];a=np.load(f'pano/{n}.npy').astype(np.float32);H,W=a.shape[:2];la=(np.pi/2-(np.arange(H)+.5)/H*np.pi)[:,None,None]
k=np.clip((.02-la)/.12,0,1);g=a.mean(-1,keepdims=True)*np.array([1.08,.98,.86],np.float32);a=a*(1-.72*k)+g*.72*k
cv2.imwrite(f'pano/{n}-licht.hdr',np.minimum(a,60)[...,::-1].astype(np.float32))
