import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np,json,base64,zlib
from PIL import Image,ImageDraw
def laden(mid):
    X=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','')+'data/'+mid+'.json'));raw=base64.b64decode(X['d']);buf=zlib.decompress(raw);at=0;T={}
    for h in X['h']:
        name,nv,nt=h[0],h[1],h[2];ne=h[3] if len(h)>3 else 0
        P=np.frombuffer(buf,np.int16,nv*3,at).reshape(-1,3)*X['q'];at+=nv*6;F=np.frombuffer(buf,np.uint16,nt*3,at).reshape(-1,3).astype(int);at+=nt*6+ne*4;T[name]=(P,F)
    return T
def schnitt(P,F,ax,h):
    V=P[F];d=V[:,:,ax]-h;s=d>0;m=(s.sum(1)%3)!=0;o=[]
    for v,dd in zip(V[m],d[m]):
        q=[]
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):t=dd[i]/(dd[i]-dd[j]);q.append(v[i]+(v[j]-v[i])*t)
        if len(q)==2:o.append(q)
    return np.array(o)
if __name__=='__main__':
    T=laden('bf1');im=Image.new('RGB',(1500,1500),(20,20,20));d=ImageDraw.Draw(im)
    for k,(n,h) in enumerate((('Fluegel_rechts',140),('Fluegel_rechts',200),('Fluegel_rechts',235),('Fluegel_rechts',300),('Fluegel_Mitte',60),('Fluegel_Mitte',110))):
        S=schnitt(*T[n],1,h);print(n,h,len(S));ox,oy=30+(k%2)*750,250+(k//2)*480
        for a,b in S:d.line([(ox+(a[0]-113)*4.5,oy-(a[2]-30)*4.5),(ox+(b[0]-113)*4.5,oy-(b[2]-30)*4.5)],fill=(244,198,31),width=2)
        d.text((ox,oy+60),f'{n} y={h}',fill=(255,255,255))
    im.save('S.jpg',quality=88)
