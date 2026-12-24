"""Böden zusammensetzen: wie weit jede Stelle vom Mittel abweicht (Helligkeit, Farbstich) und ihre Höhe.  bodentafel.py boden.npz images/spiel"""
import numpy as np,cv2,sys,os
from PIL import Image
z=np.load(sys.argv[1]);O=sys.argv[2];S=512;L=['wiese','getreide','raps','acker','schotter','fels','sand','wald','asphalt','deck','kies','karg'];lu=np.zeros((S*3,S*4),'f');hu=lu.copy();hh=lu.copy();AX=[]
bl=lambda a,s:cv2.GaussianBlur(np.pad(a,60,mode='wrap'),(0,0),s)[60:-60,60:-60]
for k,f in enumerate(L):
    l=(z[f+'_f'][...,:3].astype('f')/255)**2;h=z[f+'_h'].astype('f');h=bl(h,dict(wiese=.9,getreide=1.0,wald=.8,asphalt=.6).get(f,.35));W=np.array([.3,.55,.15],'f')
    # große Helligkeitswolken herausnehmen, sie verraten die Kachel
    Y=np.maximum(l@W,1e-4);gr=bl(Y,42);l=l/(gr/Y.mean())[...,None]**.75
    m=l.reshape(-1,3).mean(0);q=np.maximum(l/m,.02);Y=q@W;r=np.log(q)-np.log(Y)[...,None];r=np.clip(r,-1.6,1.6);r-=r.reshape(-1,3).mean(0);w,v=np.linalg.eigh(np.cov(r.reshape(-1,3).T));v=v[:,2];p=r@v;pm=np.percentile(np.abs(p),99)+1e-5;AX.append([round(float(t*pm),3) for t in v])
    y,x=(k//4)*S,(k%4)*S;lu[y:y+S,x:x+S]=np.clip(Y/Y.mean()*.25,0,1)**.5;hu[y:y+S,x:x+S]=np.clip(.5+.5*p/pm,0,1);a,b=np.percentile(h,.3),np.percentile(h,99.7);hh[y:y+S,x:x+S]=np.clip((h-a)/(b-a),0,1);print(f,'Mittel',m.round(3),'Streuung',round(float(Y.std()/Y.mean()),2),'Neigung',round(float(np.abs(np.diff(hh[y:y+S,x:x+S],axis=1)).mean()),4))
print('AX=',AX);G=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1'))
G(lu).save(O+'/boden.webp',quality=70,method=6);G(hh).save(O+'/boden-h.webp',quality=60,method=6);G(hu).resize((1024,768),Image.LANCZOS).save(O+'/boden-f.webp',quality=70,method=6);G(lu).resize((1024,768),Image.LANCZOS).save(O+'/boden-k.webp',quality=72,method=6);G(hh).resize((1024,768),Image.LANCZOS).save(O+'/boden-k-h.webp',quality=66,method=6)
for f in ('boden','boden-h','boden-f','boden-k','boden-k-h'):print(f,os.path.getsize(f'{O}/{f}.webp')//1024,'KB')
