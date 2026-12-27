"""Aus den Druckteilen eines Modells das Netz für Spiel, 3D-Ansicht und Bilder bauen, eingerichtet für die Vektor 64.
   druckteile.py <Ordner mit den STL-Dateien> <ziel.json>      danach: kanten.py vektor64, zuletzt druckteile.py ordnen <ziel.json>
   Gebraucht werden numpy, scipy, trimesh, embreex und pymeshlab.

   Was passiert: Schlitze in der Haut schließen (sie sagen dem Slicer, wo Rippen stehen), nur behalten, was man von außen sieht, ausdünnen bis 0,05 mm Abweichung,
   Teile an den Stößen ein Zehntel ineinanderschieben, kleine Fasen zuziehen und Stirnflächen einrücken, damit in der tiefen Sonne keine Kanten aufblitzen.
   Kaufteile, Holme, Stifte und der Hebel der Haube kommen nicht aus STL-Dateien, sondern stehen mit ihren Maßen in alle()."""
import sys,os,re,json,base64,zlib,math,struct,numpy as np,trimesh
from collections import defaultdict
ORDNEN=len(sys.argv)>1 and sys.argv[1]=='ordnen'
if not ORDNEN:
    import pymeshlab as ml
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    A=os.path.join(sys.argv[1],'')
Q=.05          # ein Schritt der gespeicherten Koordinaten in mm
X0=404.6       # so weit rutscht das Modell nach hinten, die Nasenspitze liegt danach bei x = 0
# ---------------------------------------------------------------- Druckteile lesen
def roh(n):
    b=open(A+n+'.stl','rb').read();k=struct.unpack('<I',b[80:84])[0]
    return np.frombuffer(b[84:84+50*k],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))['v'].reshape(-1,3).astype(np.float64)
def web(p):return np.stack([p[:,1]+X0,-p[:,0],p[:,2]],1)
def matrix(p,m):
    """Das Zeichenprogramm schreibt die Matrix zeilenweise mit der Verschiebung in der letzten Zeile"""
    M=np.array(m,float).reshape(4,4);return p@M[:3,:3]+M[3,:3]
def netz(n,mat=None,spiegel=False,einheit=1.0):
    p=roh(n)*einheit
    if spiegel:p=p*[-1,1,1]
    if mat is not None:p=matrix(p,mat)
    p=web(p);v=np.round(p,4);u,i=np.unique(v,axis=0,return_inverse=True);f=i.reshape(-1,3)
    f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    if spiegel:f=f[:,::-1]
    return trimesh.Trimesh(u,f,process=False)
# ---------------------------------------------------------------- Was ist von außen zu sehen?
def frei(m,N=256,seed=1,block=2_000_000):
    R=RayMeshIntersector(m,scale_to_box=False);rng=np.random.default_rng(seed)
    n=m.face_normals;c=m.triangles;F=len(c);out=np.zeros(F)
    # gleichmäßig über die Halbkugel verteilte Richtungen
    per=max(1,block//N)
    for a in range(0,F,per):
        b=min(F,a+per);k=b-a;nn=n[a:b];u=rng.random((k,N,2));z=u[...,0];r=np.sqrt(1-z*z);ph=2*np.pi*u[...,1]
        h=np.where(np.abs(nn[:,:1])<.9,[[1.,0,0]],[[0,1.,0]]);t=np.cross(nn,h);t/=np.maximum(np.linalg.norm(t,axis=1),1e-12)[:,None];s=np.cross(nn,t)
        d=(t[:,None]*(r*np.cos(ph))[...,None]+s[:,None]*(r*np.sin(ph))[...,None]+nn[:,None]*np.maximum(z,.02)[...,None])
        w=rng.random((k,N,2));w1=np.sqrt(w[...,0]);w2=w[...,1];q=c[a:b,None,0]*(1-w1)[...,None]+c[a:b,None,1]*(w1*(1-w2))[...,None]+c[a:b,None,2]*(w1*w2)[...,None]
        o=q+nn[:,None]*.004;hit=R.intersects_any(o.reshape(-1,3),d.reshape(-1,3)).reshape(k,N);out[a:b]=1-hit.mean(1)
    return out
# ---------------------------------------------------------------- Ausdünnen
def flecken(adj,sel,F):
    """zusammenhängende Flecken der gewählten Dreiecke"""
    a=adj[sel[adj[:,0]]&sel[adj[:,1]]];g=coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),(F,F));return connected_components(g,directed=False)[1]
def huelle(m,g,N=256,insel=12.,loch=60.):
    f=frei(m,N);F=len(f);adj=m.face_adjacency;ar=m.area_faces+1e-9
    # Rauschen der Strahlen glätten, aber nicht über Kanten
    w=(np.einsum('ij,ij->i',m.face_normals[adj[:,0]],m.face_normals[adj[:,1]])>.8)*1.
    W=coo_matrix((np.r_[w,w]*ar[np.r_[adj[:,1],adj[:,0]]],(np.r_[adj[:,0],adj[:,1]],np.r_[adj[:,1],adj[:,0]])),(F,F)).tocsr();s=np.asarray(W.sum(1)).ravel()+2*ar
    for _ in range(4):f=(W@f+2*ar*f)/s
    sel=f>g
    for an,gr in ((False,loch),(True,insel)):
        q=sel if an else ~sel;c=flecken(adj,q,F);A=np.bincount(c[q],ar[q],minlength=c.max()+1);k=q&(A[c]<gr);sel[k]=not an
    k=m.copy();k.update_faces(sel);k.remove_unreferenced_vertices();return k
def _set(m):
    s=ml.MeshSet();s.add_mesh(ml.Mesh(m.vertices,m.faces));return s
def dezimiert(m,n,rand=1.5):
    s=_set(m);s.meshing_merge_close_vertices(threshold=ml.PureValue(.004));s.meshing_remove_duplicate_faces();s.meshing_remove_null_faces()
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n),qualitythr=.3,preserveboundary=True,boundaryweight=rand,preservenormal=True,optimalplacement=True,planarquadric=True,planarweight=.002,autoclean=True)
    c=s.current_mesh();q=trimesh.Trimesh(c.vertex_matrix(),c.face_matrix(),process=False);q.remove_unreferenced_vertices();return q
def abst(a,b,N=20000):
    p=trimesh.sample.sample_surface(a,N,seed=4)[0];d=trimesh.proximity.closest_point(b,p)[1];return np.percentile(d,99.7),d.max()
def genug(m,tol,lo=60,hi=None):
    """kleinste Zahl von Dreiecken, bei der 99,7 % der Fläche näher als tol liegen"""
    hi=hi or min(len(m.faces),16000);best=dezimiert(m,hi) if hi<len(m.faces) else m;a=np.log(lo);b=np.log(hi)
    for _ in range(9):
        c=(a+b)/2;q=dezimiert(m,np.exp(c))
        if len(q.faces)<4:a=c;continue
        d1,_=abst(m,q,6000);d2,_=abst(q,m,3000)
        if max(d1,d2)<tol:b=c;best=q
        else:a=c
        if b-a<.05:break
    return best
# ---------------------------------------------------------------- Schlitze schließen
def rand(k):
    u,c=np.unique(k.edges_sorted,axis=0,return_counts=True);return u[c==1]
def naehen(k,br=.16,runden=3):
    """Randecken auf die gegenüberliegende Randkante legen: dort wird die Kante geteilt, danach fallen beide Ecken zusammen"""
    v=k.vertices.copy();f=k.faces.copy()
    for _ in range(runden):
        m=trimesh.Trimesh(v,f,process=False);r=rand(m)
        if not len(r):break
        eck=np.unique(r);A,B=v[r[:,0]],v[r[:,1]];AB=B-A;L2=np.maximum((AB**2).sum(1),1e-12)
        # Kandidaten: Randkanten in der Nähe jeder Randecke
        n=np.maximum(1,np.ceil(np.sqrt(L2)/.5)).astype(int);pi=np.repeat(np.arange(len(r)),n);t=np.concatenate([(np.arange(c)+.5)/c for c in n]);S=A[pi]+AB[pi]*t[:,None];tr=cKDTree(S)
        teil={};lege={}
        for e,c in zip(eck,tr.query_ball_point(v[eck],.5)):
            best=None
            for i in set(pi[c]):
                if e in r[i]:continue
                q=np.clip((v[e]-A[i])@AB[i]/L2[i],0,1);p=A[i]+AB[i]*q;d=np.linalg.norm(p-v[e])
                if d<br and (best is None or d<best[0]):best=(d,i,q,p)
            if best:
                d,i,q,p=best;l=np.sqrt(L2[i])
                if q*l>.05 and (1-q)*l>.05:teil.setdefault(i,[]).append((q,e))
        if not teil:break
        # Dreieck an der Randkante auffächern
        key={tuple(x):j for j,x in enumerate(map(tuple,np.sort(r,1)))};neu=[];weg=set()
        E=np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,3,2),2)
        for t in range(len(f)):
            for j in range(3):
                i=key.get(tuple(E[t,j]))
                if i in teil and t not in weg:
                    a,b=f[t][j],f[t][(j+1)%3];c=f[t][(j+2)%3];z=sorted(teil[i]);z=z if r[i][0]==a else [(1-q,e) for q,e in reversed(z)]
                    kette=[a]
                    for q,e in z:
                        v=np.vstack([v,v[a]+(v[b]-v[a])*q]);kette.append(len(v)-1)
                    kette.append(b);weg.add(t);neu+=[(kette[x],kette[x+1],c) for x in range(len(kette)-1)];break
        f=np.vstack([np.delete(f,list(weg),0),np.array(neu,int)])
        s=ml.MeshSet();s.add_mesh(ml.Mesh(v,f));s.meshing_merge_close_vertices(threshold=ml.PureValue(br));s.meshing_remove_duplicate_faces();s.meshing_remove_null_faces();s.meshing_remove_unreferenced_vertices();c=s.current_mesh();v,f=c.vertex_matrix().copy(),c.face_matrix().copy()
    return trimesh.Trimesh(v,f,process=False)
def waende(m,br=.22,N=7,seed=3):
    """Anteil der Fläche, der dicht vor sich eine Gegenwand hat"""
    R=RayMeshIntersector(m,scale_to_box=False);F=len(m.faces);n=m.face_normals;c=m.triangles;rng=np.random.default_rng(seed);z=np.zeros(F)
    for i in range(N):
        w=rng.random((F,2));a=np.sqrt(w[:,0]);p=c[:,0]*(1-a)[:,None]+c[:,1]*(a*(1-w[:,1]))[:,None]+c[:,2]*(a*w[:,1])[:,None];o=p+n*.0015
        t,r=R.intersects_id(o,n,multiple_hits=False,return_locations=False)[:2]
        # Abstand über die getroffene Ebene
        q=c[t,0];d=np.einsum('ij,ij->i',q-o[r],n[t])/np.where(np.abs(np.einsum('ij,ij->i',n[r],n[t]))<1e-6,1e-6,np.einsum('ij,ij->i',n[r],n[t]));g=(np.einsum('ij,ij->i',n[r],n[t])<-.85)&(d<br);z[r[g]]+=1
    return z/N
def glatt(m,br=.22,lochkanten=40,st=True):
    w=waende(m,br);k=m.copy();k.update_faces(w<.5);k.remove_unreferenced_vertices();k=naehen(k,.17,4)
    s=ml.MeshSet();s.add_mesh(ml.Mesh(k.vertices,k.faces));s.meshing_remove_duplicate_faces();s.meshing_remove_null_faces()
    try:s.meshing_repair_non_manifold_edges();s.meshing_repair_non_manifold_vertices();s.meshing_close_holes(maxholesize=lochkanten,selfintersection=False,refinehole=False)
    except Exception as e:print('  Löcher:',str(e)[:80])
    c=s.current_mesh();return trimesh.Trimesh(c.vertex_matrix().copy(),c.face_matrix().copy(),process=False),(w>=.5).sum(),k
# ---------------------------------------------------------------- Teile zusammenstellen
def druck(n,g,tol,**k):
    """ein Druckteil: g ist der kleinste Anteil Himmel, den ein Dreieck sehen muss, tol die erlaubte Abweichung in mm"""
    m=netz(n,**k);m.merge_vertices()
    if len(m.faces)>5000:m=glatt(m)[0]
    q=genug(huelle(m,g,200),tol);print(n,len(q.faces),flush=True);return q
def gegen(m):
    """gespiegelt auf die andere Seite"""
    return trimesh.Trimesh(m.vertices*[1,-1,1],m.faces[:,::-1],process=False)
lage=lambda x,y,z,r=0:[*((1,0,0,0,0,1,0,0) if not r else (0,1,0,0,-1,0,0,0)),0,0,1,0,x,y,z,1]
def kasten(c,s):
    b=trimesh.creation.box(extents=s);b.apply_translation(c);return b
def rohr(a,b,r,n=16):
    return trimesh.creation.cylinder(radius=r,segment=np.array([a,b],float),sections=n)
def dreh(prof,n=40):
    """Drehkörper um die x-Achse: prof = [(x, r), …] geschlossen von innen nach außen"""
    p=np.array(prof,float);w=np.arange(n)*2*np.pi/n;v=np.stack([np.repeat(p[:,0],n),(p[:,1][:,None]*np.cos(w)).ravel(),(p[:,1][:,None]*np.sin(w)).ravel()],1);f=[];k=len(p)
    for i in range(k-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n;c,d=a+n,b+n
            if p[i,1]>1e-6:f.append((a,b,c))
            if p[i+1,1]>1e-6:f.append((b,d,c))
    m=trimesh.Trimesh(v,f,process=False);m.merge_vertices();m.fix_normals();return m
def fluegelrad(n,ri,ra,x,tiefe,w0,w1,dick=1.3):
    """n Schaufeln zwischen Nabe und Rand, innen steil, außen flach angestellt"""
    out=[]
    for i in range(n):
        v=[];R=np.linspace(ri-1,ra,5)
        for r in R:
            t=(r-ri)/(ra-ri);w=w0+(w1-w0)*t;h=tiefe*(1-.18*t)/2
            for s,e in ((-1,-1),(1,-1),(1,1),(-1,1)):
                d=dick*(1-.45*t)/2*e;q=s*h;v.append((x+q*math.cos(w)-d*math.sin(w),q*math.sin(w)+d*math.cos(w),r))
        f=[]
        for k in range(4):
            for j in range(4):
                a,b=k*4+j,k*4+(j+1)%4;f+=[(a,b,b+4),(a,b+4,a+4)]
        f+=[(0,2,1),(0,3,2),(16,17,18),(16,18,19)];m=trimesh.Trimesh(v,f,process=False);m.apply_transform(trimesh.transformations.rotation_matrix(i*2*np.pi/n,(1,0,0)));m.fix_normals();out.append(m)
    return trimesh.util.concatenate(out)
def achse(m,x,z,neig=.015648):
    """Impeller an seinen Platz: Achse leicht geneigt"""
    m.apply_transform(trimesh.transformations.rotation_matrix(-math.asin(neig),(0,1,0)));m.apply_translation((x,0,z));return m
OHNE=('Impeller','Rotor','Akku','Regler','Empfaenger','CFK_Rohr','Servo_Hoehe','Servo_Seite')
def zug(S):
    """Körper durch gleich viele Punkte je Schnitt, an beiden Enden geschlossen"""
    n=len(S[0]);v=np.vstack(S);f=[(0,j,j+1) for j in range(1,n-1)]+[((len(S)-1)*n,(len(S)-1)*n+j+1,(len(S)-1)*n+j) for j in range(1,n-1)]
    for i in range(len(S)-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;f+=[(a,a+n,b),(b,a+n,b+n)]
    m=trimesh.Trimesh(v,f,process=False);m.fix_normals();return m
def acht(l,q0,q1,z0,z1,c,quer=True):
    """Achteck mit Fase c: quer=True liegt längs der Fläche (y=l), sonst längs des Rumpfs (x=l)"""
    P=[(q0+c,z0),(q1-c,z0),(q1,z0+c),(q1,z1-c),(q1-c,z1),(q0+c,z1),(q0,z1-c),(q0,z0+c)];return np.array([(q,l,z) if quer else (l,q,z) for q,z in P],float)
def leiste(l0,l1,q0,q1,z0,z1,c=.9,quer=True):
    """gerade Leiste mit gebrochenen Kanten"""
    return zug([acht(l0,q0+.4,q1-.4,z0+.4,z1-.4,c,quer),acht(l0+.4,q0,q1,z0,z1,c,quer),acht(l1-.4,q0,q1,z0,z1,c,quer),acht(l1,q0+.4,q1-.4,z0+.4,z1-.4,c,quer)])
def hebel():
    """Hebel hinter der Haube: die Oberseite folgt dem Rumpfrücken, vier Rillen für den Finger"""
    y=np.array([-7.7,-6,-4,-2,0,2,4,6,7.7]);w=np.array([.72,.44,.19,.05,0,.05,.19,.44,.72]);X=[(301.9,0)]
    for x in (306.,309.4,312.8,316.2):X+=[(x,0),(x+.35,.7),(x+1.25,.7),(x+1.6,0)]
    X+=[(329.7,0)];S=[]
    for x,t in X:o=70.2-(x-301.9)*.0362-w-t;S.append(np.vstack([np.stack([np.full(9,x),y,o],1),np.stack([np.full(9,x),y[::-1],o[::-1]-3+t],1)]))
    return zug(S)
def alle():
    T={};R,F=.02,.06
    T['Rumpf_2']=druck('r3',R,.07);T['Rumpf_1']=druck('r1',R,F);T['Rumpf_3']=druck('r4',R,F);T['Rumpf_4']=druck('r5',R,F)
    T['Nasenkappe']=druck('nase',.05,F);T['Haube']=druck('haube',.03,.05);T['Haubenzunge']=druck('zunge',.05,.03);T['Riegel']=hebel();T['Impellerklappe']=druck('klappe',.02,F)
    for a,n,g in (('Fluegel_innen','fi_r',.08),('Fluegel_aussen','fa_r',.08),('HLW','hf_r',.08),('Querruder','qr_r',.05),('Servodeckel_Quer','sd_r',.05)):
        m=druck(n,g,.05);T[a+'_R']=m;T[a+'_L']=gegen(m)
    for a,k in (('innen','h1'),('aussen','h2')):
        for s in 'RL':T[f'Hoehenruder_{a}_{s}']=druck(k+s.lower(),.05,.05)
    T['SLW']=druck('sf',.08,.05);T['Seitenruder']=druck('sr',.05,.05)
    # Holme und Stifte: Lage und Maße aus der Konstruktion
    u=-32.55;m=zug([acht(l,437.1+e,444.3-e,u+e,o-e,.9) for l,o,e in ((19.3,-30.21,.4),(20,-29.91,0),(33.5,-24.2,0),(68,-23.3,0),(263.3,-24.92,0),(264,-24.93,.4))]);T['Holmverbinder_R']=m;T['Holmverbinder_L']=gegen(m)
    m=leiste(270.2,350.2,437.1,444.3,-33.8,-25.8);T['Holmverbinder_aussen_R']=m;T['Holmverbinder_aussen_L']=gegen(m)
    for n,m in (('Rumpf',leiste(422.6,458.6,2.6,8.6,38.15,45.15,1.2,False)),('innen',leiste(54,90,419,425,-30.7,-23.7,1.2)),('aussen',leiste(292.2,328.2,409.6,415.6,-33.9,-26.9,1.2))):T[f'Raststift_{n}_R']=m;T[f'Raststift_{n}_L']=gegen(m)
    T['CFK_Rohr']=rohr((380.1,-227,-31.95),(380.1,227,-31.95),2.5)
    # Kaufteile: Impeller 64 mm als Platzhalter aus der Konstruktion, der Rest als Kästen in echter Größe
    T['Impeller']=netz('imp');T['Rotor']=netz('rot')
    T['Akku']=kasten((206.8,0,-2.8),(106.7,35,35.3));T['Regler']=kasten((339.6,0,-8.7),(66,34,14));T['Empfaenger']=kasten((267.6,-22.9,-5.1),(38,10,21))
    T['Servo_Hoehe']=kasten((304.1,-20.1,13.2),(22.8,12.2,23.7));T['Servo_Seite']=kasten((304.1,20.1,13.2),(22.8,12.2,23.7));return T
def stoesse(T,nur=None,br=.17,ueber=.08):
    """Wo zwei Teile aneinanderliegen, greifen sie ein Zehntel ineinander: nach dem Ausdünnen blieben an den Stößen sonst haarfeine Spalte, durch die die Sonne blitzt"""
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    ns=[n for n in T if n not in OHNE];R={n:RayMeshIntersector(T[n],scale_to_box=False) for n in ns};neu={};z=0
    for n in ns:
        m=T[n];N=m.face_normals;V=np.zeros((len(m.vertices),3));W=np.zeros(len(m.vertices));lo,hi=m.bounds[0]-1,m.bounds[1]+1;pkt=[m.triangles_center]+[m.triangles_center*.4+m.triangles[:,i]*.6 for i in range(3)]
        for b in ns:
            if b==n or (T[b].bounds[0]>hi).any() or (T[b].bounds[1]<lo).any():continue
            for p in pkt:
                o=p-N*.3;t,r,q=R[b].intersects_id(o,N,multiple_hits=False,return_locations=True)
                if not len(t):continue
                g=np.einsum('ij,ij->i',q-p[r],N[r]);k=(g>-.08)&(g<br)&(np.einsum('ij,ij->i',T[b].face_normals[t],N[r])<-.9);r,g=r[k],g[k]
                for f,d in zip(r,g):
                    s=max(d,0)/2+ueber
                    for e in m.faces[f]:V[e]+=N[f]*s;W[e]+=1
        k=W>0;D=np.zeros_like(V);D[k]=V[k]/W[k][:,None];z+=int(k.sum());neu[n]=trimesh.Trimesh(m.vertices+D,m.faces,process=False)
    for n in ns:T[n]=neu[n]
    print('an Stößen verschoben:',z,'Ecken');return T
FEST=re.compile(r'^(Nasenkappe|Rumpf_|Haube|Impellerklappe|Fluegel_|HLW_|SLW|Servodeckel)')
def fugen_zu(T,br=.95,ueber=.07):
    """Kleine Fasen an den Stößen (bis knapp 1 mm) zuziehen: der Rand der Haut wandert bis an das Nachbarteil. Im Spiel blitzten diese Fugen sonst in der tiefen Sonne"""
    ns=[n for n in T if FEST.match(n)];neu={};z=0
    for n in ns:
        m=T[n];adj=m.face_adjacency;h=m.face_adjacency_angles>.5;ek=np.unique(m.face_adjacency_edges[h]);v=m.vertices.copy();ar=m.area_faces;N=m.face_normals
        # Richtung der Haut an jeder Ecke: das größte angrenzende Dreieck
        gr=np.full(len(v),-1);best=np.zeros(len(v))
        for i in range(3):
            o=np.argsort(ar);e=m.faces[o,i];k=ar[o]>best[e];np.maximum.at(best,e,ar[o])
        for i in range(3):
            e=m.faces[:,i];k=ar>=best[e]-1e-12;gr[e[k]]=np.nonzero(k)[0]
        P=v[ek];D=np.full(len(ek),9.);Z=P.copy();lo,hi=m.bounds[0]-1,m.bounds[1]+1
        for b in ns:
            if b==n or (T[b].bounds[0]>hi).any() or (T[b].bounds[1]<lo).any():continue
            k=((P>T[b].bounds[0]-1)&(P<T[b].bounds[1]+1)).all(1);ii=np.nonzero(k)[0]
            if not len(ii):continue
            p,d,t=trimesh.proximity.closest_point(T[b],P[ii]);q=p-P[ii];ok=(d>.01)&(d<br)&(d<D[ii])&(np.abs(np.einsum('ij,ij->i',q,N[gr[ek[ii]]]))<.35*np.maximum(d,1e-9))
            j=ii[ok];D[j]=d[ok];Z[j]=p[ok]+q[ok]/d[ok][:,None]*ueber
        k=D<9;v[ek[k]]=Z[k];z+=int(k.sum());neu[n]=trimesh.Trimesh(v,m.faces,process=False)
    print('Fugen zugezogen:',z,'Ecken');return {n:neu.get(n,T[n]) for n in T}
def einruecken(T,tief=.35):
    """Stirnflächen, die am Nachbarteil anliegen, von der Haut lösen und ein Stück ins Teil schieben: so schaut an den Stößen keine Kante mehr hervor, die das Sonnenlicht fängt"""
    ns=[n for n in T if FEST.match(n) or n.startswith('Hoehenruder')];R={n:RayMeshIntersector(T[n],scale_to_box=False) for n in ns};out=dict(T);z=z2=0
    for n in ns:
        m=T[n];N=m.face_normals;f=np.zeros(len(m.faces),int);lo,hi=m.bounds[0]-1,m.bounds[1]+1;pkt=[m.triangles_center]+[m.triangles_center*.4+m.triangles[:,i]*.6 for i in range(3)]
        for b in ns:
            if b==n or (T[b].bounds[0]>hi).any() or (T[b].bounds[1]<lo).any():continue
            for p in pkt:
                o=p-N*.6;t,r,q=R[b].intersects_id(o,N,multiple_hits=False,return_locations=True)
                if not len(t):continue
                g=np.einsum('ij,ij->i',q-p[r],N[r]);k=(g>-.45)&(g<.22)&(np.einsum('ij,ij->i',T[b].face_normals[t],N[r])<-.8);np.add.at(f,r[k],1)
        k=f>=2
        if not k.any():continue
        v=m.vertices;fa=m.faces.copy();nv=len(v);D=np.zeros((nv,3));W=np.zeros(nv);ar=m.area_faces
        for i in range(3):np.add.at(D,fa[k][:,i],N[k]*ar[k][:,None]);np.add.at(W,fa[k][:,i],ar[k])
        u=W>0;D[u]/=np.maximum(np.linalg.norm(D[u],axis=1),1e-9)[:,None];v2=v.copy();v2[u]-=D[u]*tief;fa[k]+=nv;P_=np.vstack([v,v2]);lip=[]
        # Lippe: wo die Haut an so eine Fläche stieß, taucht sie mit einem schmalen Streifen unter die Haut des Nachbarn
        adj=m.face_adjacency;ed=m.face_adjacency_edges;w=k[adj[:,0]]!=k[adj[:,1]];hf=np.where(k[adj[w][:,0]],adj[w][:,1],adj[w][:,0]);he=ed[w]
        if len(he):
            f0=m.faces[hf];ia=np.array([list(x).index(y) for x,y in zip(f0,he[:,0])]);vor=f0[np.arange(len(f0)),(ia+1)%3]==he[:,1];A=np.where(vor,he[:,0],he[:,1]);B=np.where(vor,he[:,1],he[:,0])
            e=v[B]-v[A];L=np.linalg.norm(e,axis=1);gut=L>1e-6;A,B,hf,e,L=A[gut],B[gut],hf[gut],e[gut],L[gut];t_=np.cross(e/L[:,None],N[hf])      # zeigt von der Haut weg
            TT=np.zeros((nv,3));NN=np.zeros((nv,3))
            for q_ in (A,B):np.add.at(TT,q_,t_*L[:,None]);np.add.at(NN,q_,N[hf]*L[:,None])
            nrm=lambda x:x/np.maximum(np.linalg.norm(x,axis=1),1e-9)[:,None];TT,NN=nrm(TT),nrm(NN);P_[nv:]-=NN*.2;b=len(P_);P_=np.vstack([P_,v+TT*.32-NN*.13]);lip=np.vstack([np.stack([B,A,A+b],1),np.stack([B,A+b,B+b],1)]);z2+=len(lip)
        q=trimesh.Trimesh(P_,np.vstack([fa,lip]) if len(lip) else fa,process=False);q.remove_unreferenced_vertices();out[n]=q;z+=int(k.sum())
    print('Stirnflächen eingerückt:',z,'Lippen:',z2);return out
# ---------------------------------------------------------------- Schreiben
def getrennt(m,grad=34):
    """Ecken an harten Kanten verdoppeln, damit jede Fläche ihre eigene Richtung behält; dazu die Kanten selbst"""
    v,f=np.asarray(m.vertices),np.asarray(m.faces);adj=m.face_adjacency;w=np.degrees(m.face_adjacency_angles);ed=m.face_adjacency_edges;glatt=w<grad
    par=np.arange(len(f)*3)
    def wz(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    eck=lambda t,k:t*3+int(np.nonzero(f[t]==k)[0][0])
    for (a,b),(i,j),g in zip(adj,ed,glatt):
        if g:
            for k in (i,j):par[wz(eck(a,k))]=wz(eck(b,k))
    r=np.array([wz(a) for a in range(len(par))]);u,nf=np.unique(r,return_inverse=True);nv=v[f.ravel()[u]];nf=nf.reshape(-1,3)
    E=[(nf[a][list(f[a]).index(i)],nf[a][list(f[a]).index(j)]) for (a,b),(i,j),g in zip(adj,ed,glatt) if not g];return nv,nf,np.array(E,int).reshape(-1,2)
def schreibe(T,aus,ohne=()):
    H=[];B=[];s=0
    for n,m in T.items():
        m=trimesh.Trimesh(np.round(m.vertices/Q)*Q,m.faces,process=False);m.merge_vertices();m.update_faces(m.nondegenerate_faces(height=1e-6));m.remove_unreferenced_vertices();v,f,e=getrennt(m);assert len(v)<65536,n
        if n in ohne:e=e[:0]
        H.append([n,len(v),len(f),len(e)]);B+=[np.round(v/Q).astype('<i2').tobytes(),f.astype('<u2').tobytes(),e.astype('<u2').tobytes()];s+=len(f)
    j=json.dumps({'h':H,'q':Q,'d':base64.b64encode(zlib.compress(b''.join(B),9)).decode()},ensure_ascii=False,separators=(',',':'));open(aus,'w').write(j);print(len(T),'Teile',s,'Dreiecke',sum(h[1] for h in H),'Ecken',len(j)//1000,'KB')
def ordnen(v,f,e):
    F=len(f);kante=defaultdict(list)
    for t,(a,b,c) in enumerate(f.tolist()):
        for x,y in ((a,b),(b,c),(c,a)):kante[(x,y) if x<y else (y,x)].append(t)
    nach=[[] for _ in range(F)]
    for l in kante.values():
        if len(l)==2:nach[l[0]].append(l[1]);nach[l[1]].append(l[0])
    offen=np.ones(F,bool);rest=np.array([len(n) for n in nach]);folge=[];mitte=v[f].mean(1);start=np.lexsort((mitte[:,2],mitte[:,1],mitte[:,0]))
    si=0;stapel=[]
    while len(folge)<F:
        while stapel and not offen[stapel[-1]]:stapel.pop()
        if stapel:t=stapel.pop()
        else:
            while not offen[start[si]]:si+=1
            t=int(start[si])
        while True:
            offen[t]=False;folge.append(t)
            k=[n for n in nach[t] if offen[n]]
            for n in nach[t]:rest[n]-=1
            if not k:break
            k.sort(key=lambda n:rest[n]);stapel+=k[1:];t=k[0]
    f=f[folge];neu=np.full(len(v),-1);z=0;ord_=[]
    g=[]
    for tri in f.tolist():
        q=[]
        for a in tri:
            if neu[a]<0:neu[a]=z;z+=1;ord_.append(a)
            q.append(int(neu[a]))
        m=q.index(max(q));g.append(q[(m+1)%3:]+q[:(m+1)%3])      # höchste Nummer ans Ende, der Umlauf bleibt
    e=neu[e] if len(e) else e;e=e[np.lexsort((e[:,1],e[:,0]))] if len(e) else e
    return v[ord_],np.array(g),e
def ordne_datei(p):
    X=json.load(open(p));b=zlib.decompress(base64.b64decode(X['d']));at=0;B=[]
    for r in X['h']:
        nv,nt,ne=r[1:];q=np.frombuffer(b,'<i2',nv*3,at).reshape(-1,3);at+=nv*6;t=np.frombuffer(b,'<u2',nt*3,at).reshape(-1,3);at+=nt*6;e=np.frombuffer(b,'<u2',ne*2,at).reshape(-1,2).astype(int);at+=ne*4
        q2,t2,e2=ordnen(q,t,e);B+=[q2.astype('<i2').tobytes(),t2.astype('<u2').tobytes(),e2.astype('<u2').tobytes()]
    X['d']=base64.b64encode(zlib.compress(b''.join(B),9)).decode();json.dump(X,open(p,'w'),ensure_ascii=False,separators=(',',':'));print(len(X['d'])//1000,'KB')
if __name__=='__main__':
    if ORDNEN:ordne_datei(sys.argv[2])
    else:schreibe(einruecken(fugen_zu(stoesse(alle()))),sys.argv[2],OHNE)
