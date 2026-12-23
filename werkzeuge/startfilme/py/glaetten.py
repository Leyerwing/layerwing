"""Schichtlinien, die feiner sind als ein Bildpunkt, flimmern und ergeben beim Verkleinern Ringe. Dieses Skript glättet sie auf ruhigen Flächen, Kanten bleiben scharf.
   blender -b --factory-startup --python glaetten.py -- ordner von-bis      (überschreibt die PNGs, merkt sich fertige in ordner/glatt.txt)"""
import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blenden import png16
def glatt(p,np,sig=1.7,lo=.10,hi=.20):
    """p: Bild h,w,3 von 0 bis 1"""
    def schieb(a,k,achse):      # Nachbarzeile oder -spalte, am Rand wiederholt
        if k==0:return a
        n=a.shape[achse];i=np.clip(np.arange(n)+k,0,n-1);return np.take(a,i,axis=achse)
    L=p@np.array([.2126,.7152,.0722],np.float32);hoch=L.copy();tief=L.copy()
    for k in (-2,-1,1,2):q=schieb(L,k,0);np.maximum(hoch,q,hoch);np.minimum(tief,q,tief)
    r=hoch-tief
    for k in (-1,1):np.maximum(r,schieb(hoch-tief,k,1),r)
    t=np.clip((r-lo)/(hi-lo),0,1);w=1-t*t*(3-2*t);w=(schieb(w,-1,0)+2*w+schieb(w,1,0))/4;w=((schieb(w,-1,1)+2*w+schieb(w,1,1))/4)[...,None]
    K=[(k,np.exp(-.5*(k/sig)**2)) for k in range(-5,6)];s=sum(g for _,g in K);b=np.zeros_like(p)
    for k,g in K:b+=schieb(p,k,0)*np.float32(g/s)
    return p+(b-p)*w
def main():
    import bpy,numpy as np
    A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];D=A[0];a,b=[int(v) for v in A[1].split('-')];t0=time.time();n=0
    for i in range(a,b+1):
        f=os.path.join(D,f'{i:04d}.png');m=os.path.join(D,f'glatt-{i:04d}')
        if os.path.exists(m):continue
        im=bpy.data.images.load(f);im.colorspace_settings.name='Non-Color';w,h=im.size;p=np.empty(w*h*4,np.float32);im.pixels.foreach_get(p);bpy.data.images.remove(im);png16(f+'.neu',glatt(p.reshape(h,w,4)[::-1,:,:3],np));os.replace(f+'.neu',f);open(m,'w').close();n+=1
    print('FERTIG',n,'Bilder',round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':main()
