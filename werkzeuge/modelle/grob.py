"""Grobe Netze für Website und Spiel.   grob.py <Ordner mit den feinen Netzen> <Zielordner> modell [modell…]

   data/*.json ist öffentlich: Jeder kann die Dateien laden. Deshalb liegt dort nur ein grobes Schaubild der Modelle, nie die Konstruktion.
   Aus den feinen Netzen (druckteile.py) bleibt nur die sichtbare Haut. Taschen, Schlitze, Kabelkanäle und das ganze Innenleben fallen weg, der Rest wird auf
   0,4 mm Abweichung ausgedünnt und in überlappende Schuppen zerlegt. So sieht das Modell aus wie vorher, taugt aber nicht als Druckdatei.
   Die feinen Netze gehören NICHT in dieses Verzeichnis. Gebraucht werden numpy, scipy, trimesh, embreex, shapely und pymeshlab."""
import sys,os,json,base64,zlib,time,numpy as np,trimesh,pymeshlab as ml
from collections import deque,defaultdict
from multiprocessing import Pool
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from trimesh.ray.ray_pyembree import RayMeshIntersector
from shapely.geometry import Polygon
Q=.1          # ein Schritt der gespeicherten Koordinaten in mm
TOL=.4        # erlaubte Abweichung in mm
GEKAUFT=('Motor','Akku','Regler','Empfaenger','Servo','CFK','Impeller','Rotor','Spinner')      # Kaufteile: einfache Körper, bleiben wie sie sind; Impellerklappe und Servodeckel sind gedruckt
# Rümpfe, Hauben und Klappen sind offen: man schaut hinein, deshalb bleibt dort stehen, was man von innen sieht. Bei BF1 und BF2 fällt auch das weg
HOHL=('Rumpf','R1_','R2_','R3_','R4_','R5_','R6_','Haube','Gondel','Akkuklappe','Revisionsklappe','Heckklappe','Motorspant','Motorhalter','Flaechenauflage','Fahrwerksschuh')
STRENG=lambda mo,n:mo in ('bf1','bf2') or mo=='vektor64' and n.startswith('Rumpf')      # hier kommen mehr Nähte dazu: bei BF1 und BF2 überall, bei der Vektor 64 in den Rümpfen mit ihren Luftkanälen
gekauft=lambda n:n.startswith(GEKAUFT) and not n.startswith(('Motorhalter','Motorspant','Impellerklappe','Servodeckel','Akkuplatte'))
# ---------------------------------------------------------------- Lesen
def lies(p):
    X=json.load(open(p));b=zlib.decompress(base64.b64decode(X['d']));at=0;T=[]
    for row in X['h']:
        nv,nt=row[1:3];ne=row[3] if len(row)>3 else None;q=np.frombuffer(b,'<i2',nv*3,at).reshape(-1,3);at+=nv*6;t=np.frombuffer(b,'<u2',nt*3,at).reshape(-1,3);at+=nt*6;e=None
        if ne is not None:e=np.frombuffer(b,'<u2',ne*2,at).reshape(-1,2);at+=ne*4
        T.append((row[0],q*X['q'],t.astype(int),e))
    return X['q'],T
def netz(v,t,q):
    u,i=np.unique(np.round(v/q).astype(int),axis=0,return_inverse=True);f=i.reshape(-1)[t];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    m=trimesh.Trimesh(u*q,f,process=False);p=m.triangles-m.vertices.mean(0)
    return m if np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()>=0 else trimesh.Trimesh(m.vertices,m.faces[:,::-1],process=False)
# ---------------------------------------------------------------- Was ist verdeckt?
def frei(m,N=260,seed=1,block=1_500_000):
    """Anteil des Himmels, den jedes Dreieck sieht"""
    R=RayMeshIntersector(m,scale_to_box=False);rng=np.random.default_rng(seed);n=m.face_normals;c=m.triangles;F=len(c);out=np.zeros(F);per=max(1,block//N)
    for a in range(0,F,per):
        b=min(F,a+per);k=b-a;nn=n[a:b];u=rng.random((k,N,2));z=u[...,0];r=np.sqrt(1-z*z);ph=2*np.pi*u[...,1]
        h=np.where(np.abs(nn[:,:1])<.9,[[1.,0,0]],[[0,1.,0]]);t=np.cross(nn,h);t/=np.maximum(np.linalg.norm(t,axis=1),1e-12)[:,None];s=np.cross(nn,t)
        d=(t[:,None]*(r*np.cos(ph))[...,None]+s[:,None]*(r*np.sin(ph))[...,None]+nn[:,None]*np.maximum(z,.02)[...,None])
        w=rng.random((k,N,2));w1=np.sqrt(w[...,0]);w2=w[...,1];q=c[a:b,None,0]*(1-w1)[...,None]+c[a:b,None,1]*(w1*(1-w2))[...,None]+c[a:b,None,2]*(w1*w2)[...,None]
        hit=R.intersects_any((q+nn[:,None]*.01).reshape(-1,3),d.reshape(-1,3)).reshape(k,N);out[a:b]=1-hit.mean(1)
    return out
def flecken(adj,sel,F):
    a=adj[sel[adj[:,0]]&sel[adj[:,1]]];return connected_components(coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),(F,F)),directed=False)[1]
def taschen(m,f,g0=.2,g1=.6,mittel=.4,insel=20.,loch=8.):
    """Dreiecke in Taschen, Kanälen und im Inneren: von den verdeckten aus bis an den Rand der Öffnung"""
    F=len(f);adj=m.face_adjacency;w=np.degrees(m.face_adjacency_angles);hart=m.face_adjacency_convex&(w>25);ar=m.area_faces
    nach=[[] for _ in range(F)]
    for (a,b),h in zip(adj,hart):
        if not h:nach[a].append(b);nach[b].append(a)
    weg=f<g0;q=deque(np.nonzero(weg)[0])
    while q:
        a=q.popleft()
        for b in nach[a]:
            if not weg[b] and f[b]<g1:weg[b]=True;q.append(b)
    # flache Mulden bleiben: im Mittel sehen sie genug Himmel
    c=flecken(adj,weg,F);A=np.bincount(c[weg],ar[weg],minlength=c.max()+1);M=np.bincount(c[weg],(ar*f)[weg],minlength=c.max()+1)/np.maximum(A,1e-9);weg[weg&((A[c]<loch)|(M[c]>mittel))]=False
    c=flecken(adj,~weg,F);A=np.bincount(c[~weg],ar[~weg],minlength=c.max()+1);M=np.bincount(c[~weg],(ar*f)[~weg],minlength=c.max()+1)/np.maximum(A,1e-9);weg[~weg&(A[c]<min(insel,m.area*.1))&(M[c]<.7)]=True
    return weg
# ---------------------------------------------------------------- Ausdünnen
def dezimiert(m,n,rand=.6):
    s=ml.MeshSet();s.add_mesh(ml.Mesh(m.vertices,m.faces));s.meshing_merge_close_vertices(threshold=ml.PureValue(.03));s.meshing_remove_duplicate_faces();s.meshing_remove_null_faces()
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n),qualitythr=.3,preserveboundary=True,boundaryweight=rand,preservenormal=True,optimalplacement=True,planarquadric=True,planarweight=.002,autoclean=True)
    c=s.current_mesh();q=trimesh.Trimesh(c.vertex_matrix(),c.face_matrix(),process=False);q.remove_unreferenced_vertices();return q
def abst(a,b,N):
    p=trimesh.sample.sample_surface(a,N,seed=4)[0];return np.percentile(trimesh.proximity.closest_point(b,p)[1],99.5)
def genug(m,tol,lo=12):
    """kleinste Zahl von Dreiecken, bei der 99,5 % der Fläche näher als tol liegen"""
    hi=min(len(m.faces),5000);best=dezimiert(m,hi);a=np.log(lo);b=np.log(hi)
    for _ in range(9):
        c=(a+b)/2;q=dezimiert(m,np.exp(c))
        if len(q.faces)<4:a=c;continue
        if max(abst(m,q,3000),abst(q,m,1500))<tol:b=c;best=q
        else:a=c
        if b-a<.06:break
    return best
# ---------------------------------------------------------------- Kantenlinien
def wurzel(p,a):
    while p[a]!=a:p[a]=p[p[a]];a=p[a]
    return a
def linien(m,alt,winkel=34,knick=38,lang=22.,fleck=25.,nah=1.1):
    """lange Kanten und Ränder als Eckenpaare; Gekritzel aus kleinen Resten fällt weg, ebenso alles, wo im feinen Netz keine Linie war"""
    n=m.face_normals;ar=m.area_faces;adj=m.face_adjacency;w=np.degrees(m.face_adjacency_angles);c=np.zeros(len(m.faces),int)
    a=adj[w<25];c=connected_components(coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),(len(n),len(n))),directed=False)[1];G=np.bincount(c,ar)[c]
    ks=[tuple(e) for e,(x,y),g in zip(m.face_adjacency_edges,adj,w) if g>=winkel and min(G[x],G[y])>=fleck]
    es=np.sort(m.faces[:,[0,1,1,2,2,0]].reshape(-1,3,2),2).reshape(-1,2);u,inv,z=np.unique(es,axis=0,return_inverse=True,return_counts=True);inv=inv.reshape(-1)
    # Ränder zählen nur, wo wirklich eine Öffnung ist: läuft die Haut dahinter weiter, ist es bloß ein haarfeiner Riss im Netz
    r=np.nonzero(z[inv]==1)[0];r=r[G[r//3]>=fleck]
    if len(r):
        t=r//3;A=m.vertices[m.faces[t,r%3]];B=m.vertices[m.faces[t,(r%3+1)%3]];q=np.cross(B-A,n[t]);q/=np.maximum(np.linalg.norm(q,axis=1),1e-9)[:,None];d=trimesh.proximity.closest_point(m,(A+B)/2+q*1.2)[1];r=r[d>.6];ks+=[tuple(es[x]) for x in r]
    if ks and len(alt):
        L=np.linalg.norm(alt[:,1]-alt[:,0],axis=1);k=np.maximum(2,np.ceil(L/.8).astype(int)+1);S=np.concatenate([a+(b-a)*np.linspace(0,1,i)[:,None] for (a,b),i in zip(alt,k)]);tr=cKDTree(S);A=m.vertices[np.array(ks)]
        d=np.max([tr.query(A[:,0]*(1-t)+A[:,1]*t)[0] for t in (.15,.5,.85)],0);ks=[e for e,x in zip(ks,d) if x<nah]
    if not ks or not len(alt):return np.zeros((0,2),int)
    P=m.vertices;V=np.array([P[j]-P[i] for i,j in ks]);L=np.linalg.norm(V,axis=1);V=V/np.maximum(L,1e-9)[:,None];par=list(range(len(ks)));c0=np.cos(np.radians(knick));N=defaultdict(list)
    for k,(i,j) in enumerate(ks):N[i].append(k);N[j].append(k)
    for pt,ms in N.items():
        c=[]
        for x in range(len(ms)):
            for y in range(x+1,len(ms)):
                a,b=ms[x],ms[y];s=-((V[a]*(1 if ks[a][0]==pt else -1))@(V[b]*(1 if ks[b][0]==pt else -1)))
                if s>c0:c.append((s,a,b))
        weg=set()
        for s,a,b in sorted(c,reverse=True):
            if a not in weg and b not in weg:weg|={a,b};par[wurzel(par,a)]=wurzel(par,b)
    S=defaultdict(float)
    for k in range(len(ks)):S[wurzel(par,k)]+=L[k]
    return np.array([ks[k] for k in range(len(ks)) if S[wurzel(par,k)]>=lang],int).reshape(-1,2)
# ---------------------------------------------------------------- Räder
def drehkoerper(m,n=40,k=34):
    """Reifen und Felge als glatter Drehkörper um die y-Achse, ohne Profil und Speichen"""
    p=trimesh.sample.sample_surface(m,60000,seed=2)[0];p=np.vstack([p,m.vertices]);lo,hi=m.bounds;c=(lo+hi)/2;r=np.hypot(p[:,0]-c[0],p[:,2]-c[2]);y=np.linspace(lo[1],hi[1],k);w=(y[1]-y[0])*.45;ri=np.percentile(r,.2);prof=[]
    for q in y:
        s=np.abs(p[:,1]-q)<w
        if s.any():prof.append((q,min(r[s].max(),(hi[0]-lo[0])/2)))
    prof=[(y[0],ri)]+prof+[(y[-1],ri),(y[0],ri)];P=np.array(prof);a=np.arange(n)*2*np.pi/n;v=np.stack([(c[0]+P[:,1][:,None]*np.cos(a)).ravel(),np.repeat(P[:,0],n),(c[2]+P[:,1][:,None]*np.sin(a)).ravel()],1);f=[]
    for i in range(len(P)-1):
        for j in range(n):
            q=(j+1)%n;f+=[(i*n+j,(i+1)*n+j,(i+1)*n+q),(i*n+j,(i+1)*n+q,i*n+q)]
    q=trimesh.Trimesh(v,f,process=False);q.merge_vertices();q.update_faces(q.nondegenerate_faces(height=1e-6))
    return q if q.volume>0 else trimesh.Trimesh(q.vertices,q.faces[:,::-1],process=False)
# ---------------------------------------------------------------- Schuppen
def geteilt(v,f,ax,h):
    """Dreiecke an der Ebene ax = h durchschneiden; gemeinsame Kanten bekommen gemeinsame Ecken"""
    d=v[:,ax]-h;d=np.where(np.abs(d)<.02,0,d);v=v.copy();v[d==0,ax]=h;sg=np.sign(d)[f];quer=(sg.min(1)<0)&(sg.max(1)>0);neu=[];V=list(v);K={}
    def ecke(i,j):
        k=(min(i,j),max(i,j))
        if k not in K:t=d[k[0]]/(d[k[0]]-d[k[1]]);p=v[k[0]]+(v[k[1]]-v[k[0]])*t;p[ax]=h;K[k]=len(V);V.append(p)
        return K[k]
    for t in f[quer]:
        q=[]
        for i in range(3):
            i0,i1=t[i],t[(i+1)%3];q.append((i0,np.sign(d[i0])))
            if d[i0]*d[i1]<0:q.append((ecke(i0,i1),0))
        for z in (1,-1):
            p=[k for k,g in q if g*z>=0]
            neu+=[(p[0],p[i],p[i+1]) for i in range(1,len(p)-1)]
    return np.array(V),np.vstack([f[~quer],np.array(neu,int).reshape(-1,3)])
def schuppe(m,ax,teil=None,breit=4.,tief=.16):
    """Das Teil quer zu ax in zwei Hälften teilen. An der Naht läuft jede ein Stück unter die andere: von außen unsichtbar, aber der Schnitt ist nicht mehr geschlossen"""
    lo,hi=m.bounds[:,ax];w=min(breit,(hi-lo)*.22);h=np.average(m.triangles_center[:,ax],weights=m.area_faces) if teil is None else lo+(hi-lo)*teil;h=np.clip(h,lo+(hi-lo)*.2,lo+(hi-lo)*.8)+.013
    v,f=geteilt(np.asarray(m.vertices),np.asarray(m.faces),ax,h);k=trimesh.Trimesh(v,f,process=False);k.update_faces(k.nondegenerate_faces(height=1e-6));f=np.asarray(k.faces);n=k.vertex_normals;sm=v[f][:,:,ax].mean(1)-h;out=[]
    if (sm>0).sum()<1 or (sm<0).sum()<1:return [m]
    for z in (1,-1):
        eig=f[sm*z>0];an=f[sm*z<0];v2,f2=geteilt(v,an,ax,h-z*w);n2=np.vstack([n,n[cKDTree(v).query(v2[len(v):])[1]]]) if len(v2)>len(v) else n
        s2=(v2[f2][:,:,ax].mean(1)-h)*-z;f2=f2[s2<w];t=np.clip((v2[:,ax]-h)*-z/w,0,1);v3=v2-n2*(tief*t)[:,None]
        P=np.vstack([v,v3]);auf=np.abs(v2[:,ax]-h)<1e-9;idx=np.arange(len(v2))+len(v);idx[:len(v)][auf[:len(v)]]=np.nonzero(auf[:len(v)])[0]
        q=trimesh.Trimesh(P,np.vstack([eig,idx[f2]]),process=False);q.remove_unreferenced_vertices();out.append(q)
    return out
def schnitt(m,ax,h):
    """Fläche, die ein Slicer in dieser Höhe füllen würde: Schnittlinien verketten, offene Enden bis 2 mm schließen"""
    n=np.zeros(3);n[ax]=1;s=trimesh.intersections.mesh_plane(m,n,n*h)
    if not len(s):return 0.
    s=np.delete(s,ax,2);k=np.round(s/.02).astype(int);nach=defaultdict(list);offen=np.ones(len(s),bool);P=[]
    for i,(a,b) in enumerate(k):nach[tuple(a)].append((i,0));nach[tuple(b)].append((i,1))
    for i in range(len(s)):
        if not offen[i]:continue
        offen[i]=False;L=deque([s[i][0],s[i][1]]);e=[tuple(k[i][0]),tuple(k[i][1])]
        for seite in (1,0):
            while True:
                z=next(((j,q) for j,q in nach[e[seite]] if offen[j]),None)
                if z is None:break
                j,q=z;offen[j]=False;e[seite]=tuple(k[j][1-q]);(L.append if seite else L.appendleft)(s[j][1-q])
        L=np.array(L)
        if len(L)>3 and (e[0]==e[1] or np.linalg.norm(L[0]-L[-1])<2):
            g=Polygon(L);g=g if g.is_valid else g.buffer(0)
            if g.area>1:P.append(g)
    P.sort(key=lambda g:-g.area);r=Polygon()
    for g in P:r=r.symmetric_difference(g)
    return r.area
def hoehen(m,N=9):
    return [(ax,h) for ax in range(3) for h in np.linspace(*(m.bounds[:,ax]+(np.array([.06,-.06])*m.extents[ax])),N)+.0137]
def taugt(ref,H,hauts):
    """Anteil der Schichten, aus denen noch etwas Brauchbares würde, über alle drei Drucklagen"""
    k=trimesh.util.concatenate(hauts) if len(hauts)>1 else hauts[0];z=[(b>a*.7)&(b<a*1.3) for (ax,h),a in H if a>5 for b in [schnitt(k,ax,h)]];return np.mean(z) if z else 0.
def schuppen(m,fein,ziel=.3,mehr=None):
    """In der Hauptrichtung des Teils erst längs, dann quer teilen; wo danach noch geschlossene Schnitte übrig sind (Leitwerke, Streben), kommen weitere Nähte dazu"""
    c=np.average(m.triangles_center,axis=0,weights=m.area_faces);p=(m.triangles_center-c)*np.sqrt(m.area_faces)[:,None];R=np.linalg.svd(p.T@p)[0]      # Spalten: lang, mittel, dünn
    if np.linalg.det(R)<0:R[:,2]*=-1
    dreh=lambda x,zu:trimesh.Trimesh((x.vertices-c)@R if zu else x.vertices@R.T+c,x.faces,process=False)
    mehr=mehr or (2 if len(m.faces)>900 else 3 if len(m.faces)>200 else 4);H=[((ax,h),schnitt(fein,ax,h)) for ax,h in hoehen(fein)];T=[dreh(m,1)];rest=1.;folge=[(1,None),(0,None),(2,None),(1,.3),(0,.3),(1,.7),(0,.7),(2,.35),(2,.65)];nr=0
    for ax,wo in folge:
        neu=[y for x in T for y in (schuppe(x,ax,wo) if x.extents[ax]>4 else [x])];r=taugt(fein,H,[dreh(x,0) for x in neu])
        if nr<2 or r<rest-.02:T=neu;rest=r;nr+=1
        if nr>=2 and rest<ziel or nr>=mehr:break
    return [dreh(x,0) for x in T],rest
# ---------------------------------------------------------------- Schreiben
def getrennt(m,grad=34):
    """Ecken an harten Kanten verdoppeln, damit jede Fläche ihre eigene Richtung behält"""
    v,f=np.asarray(m.vertices),np.asarray(m.faces);w=np.degrees(m.face_adjacency_angles);par=np.arange(len(f)*3);eck=lambda t,k:t*3+int(np.nonzero(f[t]==k)[0][0])
    for (a,b),(i,j),g in zip(m.face_adjacency,m.face_adjacency_edges,w<grad):
        if g:
            for k in (i,j):par[wurzel(par,eck(a,k))]=wurzel(par,eck(b,k))
    r=np.array([wurzel(par,a) for a in range(len(par))]);u,nf=np.unique(r,return_inverse=True);return v[f.ravel()[u]],nf.reshape(-1,3)
def ordnen(v,f,e):
    """Dreiecke und Ecken in eine Reihenfolge bringen, die sich gut packen lässt"""
    F=len(f);kante=defaultdict(list)
    for t,(a,b,c) in enumerate(f.tolist()):
        for x,y in ((a,b),(b,c),(c,a)):kante[(x,y) if x<y else (y,x)].append(t)
    nach=[[] for _ in range(F)]
    for l in kante.values():
        if len(l)==2:nach[l[0]].append(l[1]);nach[l[1]].append(l[0])
    offen=np.ones(F,bool);folge=[];mitte=v[f].mean(1);start=np.lexsort((mitte[:,2],mitte[:,1],mitte[:,0]))
    for s in start:
        st=[int(s)]
        while st:
            t=st.pop()
            if not offen[t]:continue
            offen[t]=False;folge.append(t);st+=[n for n in nach[t] if offen[n]]
    neu=np.full(len(v),-1);z=0;ord_=[];g=[]
    for tri in f[folge].tolist():
        q=[]
        for a in tri:
            if neu[a]<0:neu[a]=z;z+=1;ord_.append(a)
            q.append(int(neu[a]))
        k=q.index(max(q));g.append(q[(k+1)%3:]+q[:(k+1)%3])
    e=neu[e] if len(e) else e;e=e[np.lexsort((e[:,1],e[:,0]))] if len(e) else e;return v[ord_],np.array(g),e
def teil(a):
    mo,n,v,t,e,q0=a;m=netz(v,t,q0);z0=time.time();alt=v[e.astype(int)] if e is not None and len(e) else np.zeros((0,2,3))
    if gekauft(n):hauts=[m];L=linien(m,alt);b=m;info=''
    elif n.startswith(('Rad_','Felge_')):b=drehkoerper(m);hauts=[b];L=np.zeros((0,2),int);info=f'{n:24s} {len(m.faces):6d} -> Drehkörper {len(b.faces)}'
    else:
        f=frei(m);w=taschen(m,f,*((.05,.12,.1) if mo not in ('bf1','bf2') and n.startswith(HOHL) else (.2,.6,.4)));k=m.copy();k.update_faces(~w);k.remove_unreferenced_vertices()
        b=genug(k,TOL);b=trimesh.Trimesh(np.round(b.vertices/Q)*Q,b.faces,process=False);b.merge_vertices();b.update_faces(b.nondegenerate_faces(height=1e-6));b.remove_unreferenced_vertices()
        L=linien(b,alt);hauts,rest=schuppen(b,m,.15,4) if STRENG(mo,n) else schuppen(b,m);info=f'{n:24s} {len(m.faces):6d} -> Haut {len(k.faces):6d} -> {len(b.faces):5d} -> {sum(len(h.faces) for h in hauts):5d} in {len(hauts):2d} Schuppen, druckbar {100*rest:3.0f} %  weg {m.area_faces[w].sum()/100:5.0f} von {m.area/100:5.0f} cm²  {time.time()-z0:4.1f} s'
    vs=[];fs=[];at=0
    for h in hauts:
        vv,ff=getrennt(h);vs.append(np.round(vv/Q).astype(int));fs.append(ff+at);at+=len(vv)
    v2,f2=np.vstack(vs),np.vstack(fs);wo={}
    for i,p in enumerate(map(tuple,v2)):wo.setdefault(p,i)
    B=np.round(b.vertices/Q).astype(int);E=np.array([(wo[tuple(B[i])],wo[tuple(B[j])]) for i,j in L if tuple(B[i]) in wo and tuple(B[j]) in wo],int).reshape(-1,2)
    v2,f2,E=ordnen(v2,f2,E);return n,v2,f2,E,info
if __name__=='__main__':
    ein,aus=sys.argv[1:3];os.makedirs(aus,exist_ok=True)
    with Pool(2) as pool:
        for mo in sys.argv[3:]:
            q0,T=lies(os.path.join(ein,mo+'.json'));H=[];B=[];s=0
            for n,v,f,e,info in pool.imap(teil,[(mo,n,v,t,e,q0) for n,v,t,e in T]):
                if info:print(info,flush=True)
                assert len(v)<65536;H.append([n,len(v),len(f),len(e)]);B+=[v.astype('<i2').tobytes(),f.astype('<u2').tobytes(),e.astype('<u2').tobytes()];s+=len(f)
            j=json.dumps({'r':1,'h':H,'q':Q,'d':base64.b64encode(zlib.compress(b''.join(B),9)).decode()},ensure_ascii=False,separators=(',',':'));open(os.path.join(aus,mo+'.json'),'w').write(j);print(mo,len(H),'Teile',s,'Dreiecke',len(j)//1000,'KB',flush=True)
