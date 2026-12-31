import numpy as np,trimesh
from PIL import Image,ImageDraw
from trimesh.ray.ray_pyembree import RayMeshIntersector
def bild(v,f,achse,oben,px=4,rand=6,farbe=None,schnitt=None):
    """Orthografisch: Blick entlang achse (Vektor vom Auge zum Teil), oben = Bildrichtung hoch"""
    a=np.array(achse,float);a/=np.linalg.norm(a);o=np.array(oben,float);o-=a*(o@a);o/=np.linalg.norm(o);r=np.cross(a,o)
    m=trimesh.Trimesh(v,f,process=False);R=RayMeshIntersector(m,scale_to_box=False)
    U,V,W=v@r,v@o,v@a;u0,u1,v0,v1=U.min()-rand,U.max()+rand,V.min()-rand,V.max()+rand
    w,h=int((u1-u0)*px),int((v1-v0)*px);uu,vv=np.meshgrid(u0+(np.arange(w)+.5)/px,v1-(np.arange(h)+.5)/px)
    start=(W.min()-5) if schnitt is None else schnitt
    O=uu.ravel()[:,None]*r+vv.ravel()[:,None]*o+start*a;D=np.tile(a,(len(O),1))
    t,ri,l=R.intersects_id(O,D,multiple_hits=False,return_locations=True)
    img=np.full((h*w,3),245.);n=m.face_normals[t];s=np.abs(n@a);li=np.abs(n@(( -a+.5*o-.6*r)/np.linalg.norm(-a+.5*o-.6*r)))
    c=60+90*s+70*li;back=(n@a)>0;d=((l@a)-(W.min()))/(np.ptp(W)+1e-6)
    C=np.stack([c*(1-.3*d)]*3,1);C[back]*=[.75,.85,1.05];img[ri]=np.clip(C,0,240)
    return Image.fromarray(img.reshape(h,w,3).astype('uint8')),(u0,v1,px,r,o)
def tafel(bilder,titel,datei,breite=1800):
    x=y=0;zh=0;P=[]
    for b,t in zip(bilder,titel):
        if x+b.width>breite:x=0;y+=zh+22;zh=0
        P.append((x,y,b,t));x+=b.width+8;zh=max(zh,b.height)
    I=Image.new('RGB',(breite,y+zh+22),'white');d=ImageDraw.Draw(I)
    for x,y,b,t in P:I.paste(b,(x,y+16));d.text((x+2,y+2),t,fill='red')
    I.save(datei);print(datei,I.size)
