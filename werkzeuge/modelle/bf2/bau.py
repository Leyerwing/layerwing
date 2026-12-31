"""BF2 aus den Druckteilen zusammensetzen (nur privat). Web-Achsen in mm: x nach hinten, y nach rechts, z nach oben; x=0 Motorspant, z=0 Motorachse"""
import sys,os;HIER=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HIER,os.path.join(HIER,'..')];O=os.path.join(os.environ['BF2'],'')      # BF2 = privater Arbeitsordner außerhalb des Projekts

import pickle,numpy as np,trimesh
T=pickle.load(open(O+'teile.pkl','rb'))
F_='Flossen links und rechts (Steg dazwischen abtrennen)'
def roh(n):return trimesh.Trimesh(T[n][0].copy(),T[n][1].copy(),process=False)
def lege(m,ax,ay,az,t):
    """ax,ay,az: wohin die Druckachsen x,y,z im Web zeigen"""
    R=np.array([ax,ay,az],float).T;R=R;assert abs(np.linalg.det(R)-1)<1e-3,np.linalg.det(R)
    return trimesh.Trimesh(m.vertices@R.T+np.array(t,float),m.faces,process=False)
A,Re,U=np.eye(3)
D=15.                                   # Motorachse über der Mitte des Spants
P={}
P['Rumpf_vorne']=lege(roh('Rumpf vorne'),Re,U,A,(124.25,0,-D))
XM=124.25+109.3+125
P['Rumpf_Mitte']=lege(roh('Rumpf Mitte'),Re,U,A,(XM,0,2.95-D))
XH=XM+125+105.9
P['Rumpf_hinten']=lege(roh('Rumpf hinten'),Re,-U,-A,(XH,0,-D))
# Flügel: rechts Druckachse z = rechts, -y = oben; Lage aus den Rastzungen (Druck-x -63.4 und 18.6 gegen die Kerben im Sattel)
XW=XM-5.1                               # aus Zapfen und Rastzungen im Sattel
ZW=40.06+2.95-D
def fluegel(n,dy,yo,xo=0,s=1):
    m=roh(n)
    return lege(m,A,-U,Re,(XW+xo,dy,ZW+yo)) if s>0 else lege(m,-A,-U,-Re,(XW+xo,-dy,ZW+yo))
for s,a,b in((1,'rechts','rechts'),(-1,'links','links')):
    P['Fluegel_innen_'+b]=fluegel('Flügel innen '+a,125,0,0,s)
    P['Fluegel_aussen_'+b]=fluegel('Flügel außen '+a,374.05,26.68,0,s)
    P['Fluegelende_'+b]=fluegel('Flügelende '+a,374.05+124+32.03,26.68+16.03,0,s)
gegen=lambda m:trimesh.Trimesh(m.vertices*[1,-1,1],m.faces[:,::-1],process=False)
for n in('Fluegel_innen','Fluegel_aussen','Fluegelende'):P[n+'_links']=gegen(P[n+'_rechts'])
# V-Leitwerk 38°
c,sn=.7877,.6161
m=roh(F_);teile=m.split(only_watertight=False)
gut=[]
v=m.vertices
for s,n in((1,'rechts'),(-1,'links')):
    # Steg abtrennen: Dreiecke je Flosse über y wählen
    y=m.triangles[:,:,1];k=(y.min(1)>7.85) if s>0 else (y.max(1)<-7.85)
    f=m.copy();f.update_faces(k);f.remove_unreferenced_vertices();f.vertices[:,1]-=12*s
    d=np.array([0,s*c,sn]);e=np.cross(d,A)
    # Fuß 12.25 vom Rumpfpunkt (Druck 0,0) entlang d, Mitte der Dicke -9.43 -> e
    fuss=12.3+119.75
    q=np.array([0,s*.6161*-9.43*1.,.7877*9.43])     # Versatz quer zur Flosse (oben)
    P['Flosse_'+n]=lege(f,A,e,d,np.array([XH+70.15,0,-D])+d*fuss+q)

# ---- Ruder am V-Leitwerk: Spitze bündig mit der Flosse, Scharnierlinie an deren Hinterkante
def ort_flosse(n,s):
    d=np.array([0,s*c,sn]);mitte=np.array([XH+70.15,0,-D])+d*(12.3+119.75)+np.array([0,s*.6161*-9.43,.7877*9.43]);return d,mitte
HL={};HH={}
for s,n in((1,'rechts'),(-1,'links')):
    d,mi=ort_flosse(n,s);runter=np.array([0,s*sn,-c])      # zeigt unter die Flosse
    m=roh('Leitwerksruder rechts')                         # Druck: x nach hinten, -y nach außen, +z unten
    V=m.vertices;W=mi+A*50.8+(V[:,:1]+27.95+.7)*A-(V[:,1:2]+114.7-119.75)*0+(-(V[:,1:2]+114.7)+119.75)*d+V[:,2:]*runter
    P['Ruder_'+n]=trimesh.Trimesh(W,m.faces if s>0 else m.faces[:,::-1],process=False)
    HL[n]=mi+A*(50.8+.35);HH[n]=(d,runter)
    h=roh('Ruderhorn rechts');V=h.vertices
    span=lambda y:-(y+114.7)+119.75
    z0=span(96.7)
    W=mi+A*50.8+(V[:,:1]-2.2-20.25+27.95+.7)*A+(z0+V[:,2:]+3.3)*d+(2-(V[:,1:2]-5.65))*runter
    P['Ruderhorn_'+n]=trimesh.Trimesh(W,h.faces if s>0 else h.faces[:,::-1],process=False)
    loch=np.array([-5.5,-2.34,-3.3]);HORN=mi+A*(50.8+loch[0]-2.2-20.25+27.95+.7)+(z0)*d+(2-(loch[1]-5.65))*runter;HL['horn_'+n]=HORN
    # Gelenke als einfache Körper
    g=[]
    for y in(-95.4,-34.9,25.6,86.1):
        p=mi+A*(50.8+.9)+span(y)*d;w=np.array([A,np.cross(d,A),d]).T;M4=np.eye(4);M4[:3,:3]=w;M4[:3,3]=p
        z=trimesh.creation.cylinder(radius=2.0,height=12.6,sections=20);k=trimesh.creation.box((15,1.1,8));k.apply_translation((.2,0,0));g+=[z.apply_transform(M4),k.apply_transform(M4)]
    P['Scharnier_heck_'+n]=trimesh.util.concatenate(g)
# ---- Querruder: starr eingepasst zwischen Außenflügel und Flügelende
def ohne_boden(m,z):
    m=m.copy();m.merge_vertices();return m.slice_plane((0,0,z),(0,0,1))
def unten(m,x,z):
    s=m.section((0,0,1),(0,0,z));d=max(s.discrete,key=lambda d:np.ptp(d,0).max());L=[]
    for i in range(len(d)-1):
        p,q=d[i],d[i+1]
        if (p[0]-x)*(q[0]-x)<=0 and p[0]!=q[0]:L.append(p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0]))
    return max(L),min(L)
wa=roh('Flügel außen rechts');we=roh('Flügelende rechts')
ziel=[];quelle=[];q='Querruder rechts mit Scharnier';qr=ohne_boden(roh(q),-103.6);vz=19.05
def web(x,y,z):return np.array([XW+x,374.05+z,ZW+26.68-y])
for z,mm,zz,yo in((-88,wa,-88,0),(124.05,we,-31.9,-16.03)):
    for x in(56,99.5):
        u,o=unten(mm,x,zz);ziel.append(web(x,(u+o)/2+yo,z))
        y=x-76.2;s=qr.section((0,0,1),(0,0,-60));d=max(s.discrete,key=len);e=[]
        for i in range(len(d)-1):
            p,r=d[i],d[i+1]
            if (p[1]-y)*(r[1]-y)<=0 and p[1]!=r[1]:e.append(p[0]+(r[0]-p[0])*(y-p[1])/(r[1]-p[1]))
        quelle.append([(max(e)+min(e))/2,y,z-vz])
quelle=np.array(quelle);ziel=np.array(ziel);qm,zm=quelle.mean(0),ziel.mean(0);u_,_,vt=np.linalg.svd((quelle-qm).T@(ziel-zm));RR=vt.T@np.diag([1,1,np.sign(np.linalg.det(vt.T@u_.T))])@u_.T
ans=(quelle-qm)@RR.T+zm;print('Querruder Restfehler',np.round(ans-ziel,2).tolist())
kq=lambda p:(np.asarray(p,float)-qm)@RR.T+zm
P['Querruder_rechts']=trimesh.Trimesh(kq(qr.vertices),qr.faces,process=False)
le=ohne_boden(roh(q+' #38'),-94.6);V=le.vertices.copy();V[:,1]+=-26.29-0.0+ (0-(-0.0));
P['Scharnier_quer_rechts']=trimesh.Trimesh(kq(V),le.faces,process=False)
QA=(kq([3.71,-26.28,0]),kq([3.71,-26.28,1])-kq([3.71,-26.28,0]))
gegen=lambda m:trimesh.Trimesh(m.vertices*[1,-1,1],m.faces[:,::-1],process=False)
for n in('Querruder','Scharnier_quer'):P[n+'_links']=gegen(P[n+'_rechts'])
# ---- Haube, Schieber, Akkuplatte
P['Haube']=lege(roh('Haube'),-Re,-U,A,(124.25-44.,0,20.58-D))
P['Haubenschieber']=lege(roh('Haubenschieber mit Feder'),A,Re,U,(124.25+58,0,26.6-D))
P['Akkuplatte']=lege(roh('Akkuplatte (oben liegt auf dem Bett)'),A,-Re,-U,(124.25-52,0,-15.2-D))
P['Keilscheibe']=lege(roh('Keilscheibe Motor (Dreieck nach oben)'),Re,U,A,(-1.16,0,0))
# ---- Holme, Stifte, Deckel
P['Holmverbinder_Mitte']=lege(roh('Holmverbinder Mitte'),Re,U,A,(XW-48.5,0,ZW+1.9))
hx=lambda n,x,lat,z:lege(roh(n),Re,U,A,(XW+x,lat,z))
P['Holmverbinder_rechts']=hx('Holmverbinder außen 1',-48.5,250,ZW+18.3)
P['Passstift_Mitte']=hx('Passstift Mitte',28.5,0,ZW-4.8)
P['Passstift_innen_rechts']=hx('Passstift 1',28.5,250,ZW+14.85)
P['Passstift_aussen_v_rechts']=hx('Passstift 2',-51.55,498.05,ZW+26.68+5.5)
P['Passstift_aussen_h_rechts']=hx('Passstift 3',20.4,498.05,ZW+26.68+6.5)
nl=np.array([0,.99692,.07846]);ZU=ZW+26.68-(unten(wa,-11.2,42.55)[0]+unten(wa,-11.2,-37.45)[0])/2
P['Servodeckel_rechts']=lege(roh('Servodeckel rechts'),A,nl,np.cross(A,nl),(XW-11.2,376.6,ZU+.45))
for n in('Servodeckel','Holmverbinder','Passstift_innen','Passstift_aussen_v','Passstift_aussen_h'):P[n+'_links']=gegen(P[n+'_rechts'])
for s,n,x in((1,'rechts',-16.5),(-1,'links',-5.5)):
    d,mi=ort_flosse(n,s);m=roh('Leitwerksholm 1');mm=mi-d*(12.3+119.75)+d*33.2;mm=mm+A*x
    P['Leitwerksholm_'+n]=lege(m,d,np.cross(A,d),A,mm)

import json,base64,zlib
X=json.load(open(os.path.join(HIER,'..','..','..','data','bf1.json')));b_=zlib.decompress(base64.b64decode(X['d']));at=0
for n,nv,nt,ne in X['h']:
    v_=np.frombuffer(b_,'<i2',nv*3,at).reshape(-1,3)*X['q'];at+=nv*6;t_=np.frombuffer(b_,'<u2',nt*3,at).reshape(-1,3).astype(int);at+=nt*6+ne*4
    if n=='Motor_A2212':P['Motor']=trimesh.Trimesh(v_+[-2.3,0,0],t_,process=False)
LAGE={'pivot':[round(XW-100+70,1),10]}
for s,n in((1,'rechts'),(-1,'links')):
    d,mi=ort_flosse(n,s);LAGE['Ruder_'+n]=[np.round(mi+A*51.15,2).tolist(),np.round(d,4).tolist()]
    LAGE['Querruder_'+n]=[np.round(QA[0]*[1,s,1],2).tolist(),np.round(QA[1]*[1,s,1],4).tolist()]
    LAGE['Servo_quer_'+n]=dict(c=np.round([XW-11.2,s*367.3,ZU+7.3],2).tolist(),S=np.round([XW-5.7,s*381.6,ZU+7.3],2).tolist(),H=np.round(kq([-11.4,-21.9,-6.7])*[1,s,1],2).tolist())
    LAGE['Servo_heck_'+n]=dict(c=np.round([XH-9.3,s*12,-3.25],2).tolist(),S=np.round([XH-3.9,s*23.35,-3.25],2).tolist(),H=np.round(HL['horn_'+n],2).tolist())
if __name__=='__main__':
    from sicht import *
    0 and print({k:np.round(v,2).tolist() if not isinstance(v,tuple) else [np.round(q,3).tolist() for q in v] for k,v in {**HL,**HH,'QA':QA}.items()});print(json.dumps(LAGE));al=trimesh.util.concatenate(list(P.values()));print(al.bounds)
    B=[];N=[]
    for t,a,o,px in(('Seite',(0,-1,0),(0,0,1),2),('oben',(0,0,-1),(0,-1,0),1.4),('vorn',(1,0,0),(0,0,1),1.5),('schräg',(1,-.8,-.7),(0,0,1),1.6),('hinten unten',(-1,-.6,.5),(0,0,1),1.6)):
        B.append(bild(al.vertices,al.faces,a,o,px)[0]);N.append(t)
    tafel(B,N,O+'ansicht.png',1750)
