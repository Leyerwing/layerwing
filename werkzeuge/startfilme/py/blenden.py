"""Szenen zu einem Film ohne Anfang und Ende aneinanderhängen, mit kurzen Überblendungen: blender -b --factory-startup --python blenden.py -- ziel blende ordner1 von bis ordner2 von bis ...
   Ergebnis: ziel/0000.png ... Bild 0 ist Bild (von+blende) der ersten Szene, die letzte blendet in den Anfang der ersten über. Ganze Bilder sind feste Verweise und kosten keinen Platz"""
import sys,os,zlib,struct,time,json
def plan(S,U):
    """Liste (Bild a, Bild b oder None, Anteil b)"""
    o=[];n=len(S)
    for k,(d,a,b) in enumerate(S):
        o+=[(f'{d}/{i:04d}.png',None,0) for i in range(a+U,b-U+1)];e=S[(k+1)%n]
        for j in range(U):t=(j+1)/(U+1);o.append((f'{d}/{b-U+1+j:04d}.png',f'{e[0]}/{e[1]+j:04d}.png',t*t*(3-2*t)))
    return o
def png16(f,p):
    import numpy as np
    h,w=p.shape[:2];r=(np.clip(p,0,1)*65535+.5).astype('>u2').reshape(h,-1).tobytes();z=w*6;roh=b''.join(b'\0'+r[i*z:(i+1)*z] for i in range(h));k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d));open(f,'wb').write(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>IIBBBBB',w,h,16,2,0,0,0))+k(b'IDAT',zlib.compress(roh,1))+k(b'IEND',b''))
def main():
    import bpy,numpy as np
    A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];Z,U=A[0],int(A[1]);S=[(A[i],int(A[i+1]),int(A[i+2])) for i in range(2,len(A),3)]
    os.makedirs(Z,exist_ok=True);P=plan(S,U);t0=time.time()
    def lade(f):
        im=bpy.data.images.load(f);im.colorspace_settings.name='Non-Color';w,h=im.size;p=np.empty(w*h*4,np.float32);im.pixels.foreach_get(p);bpy.data.images.remove(im);return p.reshape(h,w,4)[::-1,:,:3]
    for i,(a,b,t) in enumerate(P):
        f=os.path.join(Z,f'{i:04d}.png')
        if os.path.exists(f):os.remove(f)
        if b is None:os.link(a,f)
        else:png16(f,lade(a)*(1-t)+lade(b)*t)
    print('FERTIG',len(P),'Bilder',round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':main()
