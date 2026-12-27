"""Luftkanal der Vektor 64 im fertigen Schaubild schließen: kanal.py ../../data/vektor64.json     (letzter Schritt, nach grob.py)
   Beim Ausdünnen bleibt nur stehen, was man von außen gut sieht. Im Einlauf und im Schubrohr fehlten deshalb Stücke der Wand, und um den Impeller herum schauten Fetzen heraus.
   Hier werden diese Reste entfernt und durch glatte Wände ersetzt. Die Umrisse sind an den verbliebenen Stücken gemessen (mm, Nase = 0, y nach rechts, z nach oben)."""
import sys,json,base64,zlib,numpy as np,trimesh
# rechter Einlauf bei x: 20 Punkte rundum, angefangen an der Innenwand, dann oben, außen, unten
EIN={352:[(33.6,0),(34.2,12),(34.6,20),(37,23.6),(42,24.4),(46.5,23.6),(56,15.5),(68,5.5),(74,.5),(76.6,-5),(77,-14),(76.5,-20),(73,-25.5),(68,-27),(55,-27),(45,-27),(37,-26.6),(34,-25),(33,-20),(33.2,-10)],
 358:[(31.9,0),(32,12),(32.4,21),(34.6,25.2),(39.5,26.3),(46,23.6),(56,15.8),(67,7.3),(72.4,3.2),(74.6,-3),(74.6,-10),(73,-16.5),(69,-20.5),(62,-24),(54,-26.7),(46,-27),(37,-26.9),(33,-25),(31.6,-20),(31.7,-10)],
 366:[(28.9,0),(28.9,12),(29.2,22.5),(31.2,26.6),(35.5,27.6),(43,25.6),(54,18.8),(65,10.6),(68.6,6.5),(69.8,0),(69.6,-8),(67.6,-14.5),(64,-20),(59,-24.2),(52,-26.9),(45,-27.2),(36,-27.2),(31,-25.8),(28.9,-21),(28.8,-10)],
 374:[(25,0),(25,12),(25.2,23),(27,27),(31.5,28),(39,27),(50,22),(59,14.5),(62.4,8),(63.4,0),(63.2,-8),(61.6,-15),(58.5,-21),(53.5,-25.6),(47,-27.5),(40,-27.6),(32,-27.5),(27.5,-26.2),(25.2,-22),(25,-10)],
 382:[(21.5,0),(21.5,12),(21.7,23.5),(23.4,27.4),(27.5,28.3),(35,27.4),(45,23),(53,15.8),(56.6,9),(57.6,1),(57.2,-7),(55.4,-14),(52,-20.4),(47,-25.2),(41,-27.5),(35,-27.7),(28,-27.6),(23.8,-26.3),(21.7,-22.2),(21.5,-10)],
 390:[(18,0),(18,12),(18.2,24),(19.8,27.8),(24,28.7),(31,28),(40,24),(47.4,17),(51.2,10),(52.3,2),(51.9,-6),(50,-13),(46.5,-19.4),(41.5,-24.4),(36,-27.2),(30,-27.8),(24,-27.7),(20,-26.4),(18.1,-22.4),(18,-10)],
 400:[(13.7,0),(13.7,12),(13.9,24.5),(15.5,28.4),(19.5,29.3),(26.5,28.8),(35,25),(42,18),(45.4,10.5),(46.4,2.5),(46,-5.5),(44,-12.5),(40.5,-18.6),(35.5,-23.9),(30.5,-27),(25,-28),(19.5,-28),(15.6,-26.6),(13.8,-22.8),(13.7,-10)],
 408:[(10.1,0),(10.1,12),(10.3,26),(11.8,29.7),(15.5,30.7),(22.5,30.1),(31,26.3),(38.4,18.8),(41.9,11),(43,3),(42.5,-5),(40.4,-12),(36.7,-18.2),(31.6,-23.5),(26.3,-26.9),(20.8,-28.1),(15.5,-28.1),(11.9,-26.9),(10.2,-23),(10.1,-10)],
 416:[(7.2,0),(7.2,12),(7.4,28),(8.6,31.2),(11.8,32.1),(19,31.2),(28,27.4),(36,19.6),(39.9,11.3),(41,3),(40.5,-5),(38.3,-12),(34.3,-18.4),(28.6,-23.9),(23,-26.9),(17.5,-28.2),(12.4,-28.3),(8.6,-27.1),(7.3,-23.4),(7.2,-10)],
 424:[(5,0),(5,12),(5.1,29.5),(5.9,32.6),(8.6,33.6),(16,32.3),(25.5,28),(33.8,19.8),(37.9,11.4),(39,3),(38.4,-5),(36.2,-12),(32.1,-18.4),(26.3,-23.9),(20.5,-26.9),(14.8,-28.3),(9.8,-28.5),(6.3,-27.6),(5.2,-24),(5,-10)],
 436:[(2.8,0),(2.8,12),(2.9,31.5),(3.5,34.3),(5.6,35.1),(13,33.8),(22.6,28.9),(30.8,20.2),(34.9,11.6),(36,3),(35.4,-5),(33.2,-12),(29.2,-18.4),(23.5,-23.9),(17.5,-27),(11.6,-28.7),(7,-29.1),(4,-28.3),(3,-24.6),(2.8,-10)],
 440.4:[(2,0),(2,12),(2.1,33.5),(2.6,36.5),(4.6,37.2),(12.2,35.6),(21.8,30.4),(29.8,21),(33.5,12),(34.6,3.3),(34,-5),(31.8,-12.4),(27.8,-19.4),(22,-25.6),(16,-29),(10.4,-30.8),(6,-31.2),(3.2,-30.4),(2.1,-26.5),(2,-10)]}
# Schubrohr hinter dem Impeller: x, Höhe der Mitte, Radius
ROHR={'Rumpf_3':[(513.4,3.45,32.15),(519,3.35,31.75),(536,3.05,31.45),(564,2.43,31.05),(592,1.64,30.7),(628,.6,30.35)],
 'Rumpf_4':[(624,.72,30.4),(648,.12,30),(676,-.35,29.7),(704,-.75,29.4),(732,-1,29.05),(760,-1,28.65),(788,-.75,28.3),(810.8,-.35,28.15)]}
KANAL='Rumpf_2'
def ring(P,n):
    """geschlossene Linie glätten (Catmull-Rom) und in gleich viele Stücke je Abschnitt teilen"""
    P=np.array(P,float);k=len(P);m=n//k;a,b,c,d=(np.roll(P,s,0) for s in (1,0,-1,-2));t=np.arange(m)/m
    return np.concatenate([.5*(2*b[i]+np.outer(t,c[i]-a[i])+np.outer(t*t,2*a[i]-5*b[i]+4*c[i]-d[i])+np.outer(t**3,3*b[i]-a[i]-3*c[i]+d[i])) for i in range(k)])
def schlauch(R):
    """Wand zwischen den Ringen, die Flächen zeigen nach innen"""
    n=len(R[0]);v=np.vstack(R);f=[]
    for i in range(len(R)-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;f+=[(a,b,a+n),(b,b+n,a+n)]
    f=np.array(f);m=trimesh.Trimesh(v,f,process=False);c=np.repeat([r.mean(0) for r in R[:-1]],2*n,0)
    if (np.einsum('ij,ij->i',m.face_normals,c-m.triangles_center)<0).mean()>.5:m=trimesh.Trimesh(v,f[:,::-1],process=False)
    return m
def einlauf(s):
    X=sorted(EIN);R=[]
    for x in X:
        p=ring(EIN[x],40);c=p.mean(0);d=c-p;p=p+d/np.linalg.norm(d,axis=1)[:,None]*.15;R.append(np.column_stack([np.full(len(p),x),p[:,0]*s,p[:,1]]))
    return schlauch(R)
def rohr(L,n=64):
    w=np.arange(n)*2*np.pi/n;return schlauch([np.column_stack([np.full(n,x),r*np.cos(w),z+r*np.sin(w)]) for x,z,r in L])
def lesen(p):
    X=json.load(open(p));b=zlib.decompress(base64.b64decode(X['d']));at=0;T=[]
    for n,nv,nt,ne in X['h']:
        v=np.frombuffer(b,'<i2',nv*3,at).reshape(-1,3)*X['q'];at+=nv*6;f=np.frombuffer(b,'<u2',nt*3,at).reshape(-1,3).astype(int);at+=nt*6;e=np.frombuffer(b,'<u2',ne*2,at).reshape(-1,2).astype(int);at+=ne*4;T.append([n,v,f,e])
    return X,T
def schreiben(p,X,T):
    H=[];B=[]
    for n,v,f,e in T:assert len(v)<65536;H.append([n,len(v),len(f),len(e)]);B+=[np.round(v/X['q']).astype('<i2').tobytes(),f.astype('<u2').tobytes(),e.astype('<u2').tobytes()]
    X['h']=H;X['d']=base64.b64encode(zlib.compress(b''.join(B),9)).decode();json.dump(X,open(p,'w'),ensure_ascii=False,separators=(',',':'));print(len(H),'Teile',sum(h[2] for h in H),'Dreiecke',len(X['d'])//1000,'KB')
def ersetzen(t,wand,x0,x1,nah=1.6,neu=True):
    """alte Stücke an der neuen Wand entfernen und die neue einsetzen; dazu fällt alles weg, was mit einem Teil in den Kanal hineinragt"""
    n,v,f,e=t;m=trimesh.Trimesh(v,f,process=False);D=m.triangles;c=m.triangles_center;k=(D[:,:,0].max(1)>x0)&(c[:,0]<x1);weg=np.zeros(len(f),bool)
    B=np.array([[1,1,1],[2.94,.03,.03],[.03,2.94,.03],[.03,.03,2.94],[1.5,1.5,0],[0,1.5,1.5],[1.5,0,1.5]])/3
    for w in wand:
        i=np.nonzero(k&((D.max(1)>w.bounds[0])&(D.min(1)<w.bounds[1])).all(1))[0]
        for b in B if len(i) else ():
            q=np.einsum('j,ijk->ik',b,D[i]);p,d,o=trimesh.proximity.closest_point(w,q);N=w.face_normals[o];r=(q[:,0]>x0)&(q[:,0]<x1);weg[i[r&(d<10)&(np.einsum('ij,ij->i',N,q-p)>.25)]]=True
            if neu and b[0]==b[1]==b[2]:weg[i[r&(d<nah)&(np.einsum('ij,ij->i',N,m.face_normals[i])>.35)]]=True
    f=f[~weg];teile=[(v,f)]+([(w.vertices,w.faces) for w in wand] if neu else []);V=np.vstack([a for a,_ in teile]);s=np.cumsum([0]+[len(a) for a,_ in teile]);F=np.vstack([b+o for (_,b),o in zip(teile,s)])
    nutz=np.zeros(len(V),bool);nutz[F]=True;e=e[nutz[e].all(1)] if len(e) else e;nr=np.cumsum(nutz)-1;print(n,'entfernt',int(weg.sum()),'neu',len(F)-len(f));return [n,V[nutz],nr[F],nr[e] if len(e) else e]
if __name__=='__main__':
    X,T=lesen(sys.argv[1]);ein=[einlauf(1),einlauf(-1)]
    for i,t in enumerate(T):
        if t[0]==KANAL:T[i]=ersetzen(t,ein,355,440.3)
        elif t[0].startswith('Fluegel_innen'):T[i]=ersetzen(t,ein,355,440.3,neu=False)
        elif t[0] in ROHR:T[i]=ersetzen(t,[rohr(ROHR[t[0]])],ROHR[t[0]][0][0]-2,810.9)
    schreiben(sys.argv[1],X,T)
