"""Kantenlinien der Modelle durchkämmen.  kanten.py bf1 busch f2 c160 vl3 vektor64
   In den feinen Netzen (<modell>.json, nicht öffentlich) liegen neben den Netzen feine Linien für Stöße, Klappen und Ruder. Aus der Verschneidung der Druckteile bleiben dort auch tausende
   winzige Kanten übrig, die im Bild wie Gekritzel aussehen. Behalten wird eine Kante nur, wenn beide Nachbarflächen groß genug sind und sie zu einem langen Zug gehört.
   Zweimal angewendet ändert sich nichts mehr."""
import json,base64,zlib,sys,os,numpy as np
from collections import defaultdict
D=os.environ.get('FEIN') or sys.exit('FEIN=<privater Ordner mit den feinen Netzen> setzen')
def lies(m):
    X=json.load(open(os.path.join(D,m+'.json')));b=zlib.decompress(base64.b64decode(X['d']));at=0;T=[]
    for row in X['h']:
        nv,nt=row[1:3];ne=row[3] if len(row)>3 else None;q=np.frombuffer(b,'<i2',nv*3,at).reshape(-1,3);at+=nv*6;t=np.frombuffer(b,'<u2',nt*3,at).reshape(-1,3);at+=nt*6;e=None
        if ne is not None:e=np.frombuffer(b,'<u2',ne*2,at).reshape(-1,2);at+=ne*4
        T.append((q,t,e))
    return X,T
def wurzel(p,a):
    while p[a]!=a:p[a]=p[p[a]];a=p[a]
    return a
def zuege(q,t,e,mm,tol=.12,knick=38,lang=22,winkel=30,fleck=25):
    """tol: Punkte zusammenlegen (mm), winkel: ab hier ist es eine Kante, fleck: kleinste Fläche daneben (mm²), knick: so weit darf ein Zug abbiegen, lang: Mindestlänge (mm)"""
    v=q*mm;w={};idx=np.array([w.setdefault(tuple(k),len(w)) for k in np.round(v/tol).astype(int)]);P=np.zeros((len(w),3));P[idx]=v
    p=v[t];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);A=np.linalg.norm(n,axis=1);n=n/np.maximum(A,1e-9)[:,None];F=defaultdict(list)
    for k,(a,b,c) in enumerate(t):
        if A[k]<1e-6:continue
        for x,y in ((a,b),(b,c),(c,a)):F[tuple(sorted((idx[x],idx[y])))].append(k)
    # glatte Flecken: Dreiecke, die ohne Knick aneinanderhängen
    pf=list(range(len(t)));G=defaultdict(float)
    for f in F.values():
        if len(f)==2 and n[f[0]]@n[f[1]]>.9:pf[wurzel(pf,f[0])]=wurzel(pf,f[1])
    for k in range(len(t)):G[wurzel(pf,k)]+=A[k]/2
    E={}
    for a,b in e:
        i,j=idx[a],idx[b];k=(min(i,j),max(i,j));f=F.get(k,[])
        if i==j or len(f)<2 or min(G[wurzel(pf,x)] for x in f)<fleck:continue
        if len(f)==2 and np.degrees(np.arccos(np.clip(n[f[0]]@n[f[1]],-1,1)))<winkel:continue
        E[k]=(a,b)
    ks=list(E);N=defaultdict(list)
    for m,(i,j) in enumerate(ks):N[i].append(m);N[j].append(m)
    V=np.array([P[j]-P[i] for i,j in ks]).reshape(-1,3);L=np.linalg.norm(V,axis=1);V=V/np.maximum(L,1e-9)[:,None];par=list(range(len(ks)));c0=np.cos(np.radians(knick))
    # an jedem Punkt läuft ein Zug in die geradeste Kante weiter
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
    for m in range(len(ks)):S[wurzel(par,m)]+=L[m]
    return np.array([E[ks[m]] for m in range(len(ks)) if S[wurzel(par,m)]>=lang],dtype='<u2').reshape(-1,2)
if __name__=='__main__':
    for m in sys.argv[1:]:
        X,T=lies(m);out=[];H=[];a=b=0
        for row,(q,t,e) in zip(X['h'],T):
            out+=[q.astype('<i2').tobytes(),t.astype('<u2').tobytes()]
            if e is None:H.append(row[:3]);continue
            k=zuege(q,t,e,X['q']) if len(e) else e;a+=len(e);b+=len(k);H.append([*row[:3],len(k)]);out.append(np.asarray(k,'<u2').tobytes())
        X['h']=H;X['d']=base64.b64encode(zlib.compress(b''.join(out),9)).decode();json.dump(X,open(os.path.join(D,m+'.json'),'w'),ensure_ascii=False,separators=(',',':'));print(m,a,'->',b,'Kanten')
