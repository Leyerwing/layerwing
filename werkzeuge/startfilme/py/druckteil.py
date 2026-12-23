"""Flügelteile im Druck: Außenhaut, Bahnen, 2D-Lattice, Düse. Einheit mm, Druckhöhe nach oben"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tisch import *
from umriss import linien,gleich
import schnitt as sch
import numpy as np
TT=sch.laden('bf1');WB,LH=.46,.2
def netz(name,V,F,mat,attr=None,weich=True):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(V).tolist(),[],[list(map(int,f)) for f in F])
    if attr is not None:
        a=me.attributes.new('weg','FLOAT','POINT');a.data.foreach_set('value',np.asarray(attr,np.float32))
    me.polygons.foreach_set('use_smooth',[weich]*len(me.polygons));me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
class Lage:
    """Modellpunkt (x,z im Querschnitt) auf die Platte: Mitte (cx,cz) nach (px,py), Drehung w Grad, spiegel für den linken Flügel"""
    def __init__(k,cx,cz,px=0,py=0,w=0,sp=1):k.c=(cx,cz);k.p=(px,py);k.w=math.radians(w);k.sp=sp
    def __call__(k,q,h):
        q=np.asarray(q,float);x,y=q[:,0]-k.c[0],-(q[:,1]-k.c[1])*k.sp;c,s=math.cos(k.w),math.sin(k.w);X=c*x-s*y+k.p[0];Y=s*x+c*y+k.p[1]
        return np.stack([X*SK,Y*SK,np.broadcast_to(np.asarray(h,float)*SK,X.shape)],1)
def wulst(q,h,zu,W,w=WB,lh=LH,M=10):
    q=np.asarray(q,float);n=len(q);t=np.roll(q,-1,0)-np.roll(q,1,0) if zu else np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;nn=np.stack([-t[:,1],t[:,0]],1);a=np.arange(M)/M*2*np.pi
    ca=np.sign(np.cos(a))*np.abs(np.cos(a))**.7*w/2;sa=np.sign(np.sin(a))*np.abs(np.sin(a))**.7*lh/2
    P=(q[:,None,:]+nn[:,None,:]*ca[None,:,None]).reshape(-1,2);H=(np.broadcast_to(np.asarray(h,float),(n,))[:,None]-lh/2+sa[None]).reshape(-1);V=W(P,H)
    i=np.arange(n if zu else n-1);j=np.arange(M);I,J=np.meshgrid(i,j,indexing='ij');F=np.stack([I*M+J,I*M+(J+1)%M,((I+1)%n)*M+(J+1)%M,((I+1)%n)*M+J],-1).reshape(-1,4)
    return V,F,np.repeat(np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))],M)
def sammeln(L):
    V=[];F=[];A=[];o=0
    for v,f,a in L:V.append(v);F.append(f+o);A.append(a);o+=len(v)
    return np.vstack(V),np.vstack(F),np.concatenate(A)
def ringe(name,y,mind=12):
    P,F=TT[name];return [l for l in linien(sch.schnitt(P,F,1,y),1) if np.linalg.norm(l[0]-l[-1])<.6 and np.linalg.norm(np.diff(l,axis=0),axis=1).sum()>mind]
def filament(name,rgb,durch,heiss=False,glanz=.36,tiefe=.045,schicht=LH,kappe=False):
    """kappe: alles oberhalb der Höhe KAPPE (Welt, in Blender-Einheiten) ist noch nicht gedruckt und unsichtbar, die Kante glimmt"""
    m=pla(name,rgb,durch,glanz,2,None,schicht,tiefe,(1,.9,.74));n,l=m.node_tree.nodes,m.node_tree.links;out=n['Material Output']
    if heiss:
        alt=out.inputs['Surface'].links[0].from_socket;at=n.new('ShaderNodeAttribute');at.attribute_name='weg';v=n.new('ShaderNodeValue');v.name='DUESE';le=n.new('ShaderNodeValue');le.name='LAENGE'
        d=n.new('ShaderNodeMath');d.operation='SUBTRACT';l.new(v.outputs[0],d.inputs[0]);l.new(at.outputs['Fac'],d.inputs[1]);md=n.new('ShaderNodeMath');md.operation='FLOORED_MODULO';l.new(d.outputs[0],md.inputs[0]);l.new(le.outputs[0],md.inputs[1])
        ex=n.new('ShaderNodeMath');ex.name='SCHWEIF';ex.operation='MULTIPLY';ex.inputs[1].default_value=-1/16.;l.new(md.outputs[0],ex.inputs[0]);e2=n.new('ShaderNodeMath');e2.operation='EXPONENT';l.new(ex.outputs[0],e2.inputs[0])
        cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=0;cr.color_ramp.elements[0].color=(0,0,0,1);cr.color_ramp.elements[1].position=1;cr.color_ramp.elements[1].color=(1,.62,.16,1);z=cr.color_ramp.elements.new(.45);z.color=(.85,.2,.01,1);l.new(e2.outputs[0],cr.inputs[0])
        em=n.new('ShaderNodeEmission');l.new(cr.outputs[0],em.inputs['Color']);st=n.new('ShaderNodeMath');st.name='GLUT';st.operation='MULTIPLY';st.inputs[1].default_value=7;l.new(e2.outputs[0],st.inputs[0]);l.new(st.outputs[0],em.inputs['Strength'])
        ad=n.new('ShaderNodeAddShader');l.new(alt,ad.inputs[0]);l.new(em.outputs[0],ad.inputs[1]);l.new(ad.outputs[0],out.inputs['Surface'])
    if kappe:kappen(m)
    return m
KAPPE=[]
def kappen(m,rand=.6,staerke=1.6):
    """Alles über der Druckhöhe durchsichtig machen; die oberste Schicht glimmt warm. Höhe über KAPPE-Knoten setzen"""
    n,l=m.node_tree.nodes,m.node_tree.links;out=n['Material Output'];alt=out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else n['Principled BSDF'].outputs[0]
    g=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],sp.inputs[0]);v=n.new('ShaderNodeValue');v.name='KAPPE';v.outputs[0].default_value=1e6;KAPPE.append(v)
    d=n.new('ShaderNodeMath');d.operation='SUBTRACT';l.new(v.outputs[0],d.inputs[0]);l.new(sp.outputs[2],d.inputs[1]);weg=n.new('ShaderNodeMath');weg.operation='LESS_THAN';weg.inputs[1].default_value=0;l.new(d.outputs[0],weg.inputs[0])
    r=n.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=0;r.inputs['From Max'].default_value=rand*SK;r.inputs['To Min'].default_value=staerke;r.inputs['To Max'].default_value=0;l.new(d.outputs[0],r.inputs['Value'])
    em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=(1,.36,.07,1);l.new(r.outputs[0],em.inputs['Strength']);ad=n.new('ShaderNodeAddShader');l.new(alt,ad.inputs[0]);l.new(em.outputs[0],ad.inputs[1])
    tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');l.new(weg.outputs[0],mx.inputs[0]);l.new(ad.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs['Surface']);return v
def lattice(name,fuss,kopf,hk,W,mat,ab=42.,dicke=.42,dh=2.,weit=(-8,16)):
    """2D-Lattice des Flügels: zwei Scharen dünner Wände unter 45 Grad, an der Haut und an Kanälen abgeschnitten"""
    P,F=TT[name];Hs=np.arange(0,hk+.01,dh);stufe=max(1,int(round(8/dh)));KH=Hs[::stufe];K=[linien(sch.schnitt(P,F,1,fuss+kopf*min(max(h,.05),hk-.05)),1) for h in KH];RV=[];RF=[];o0=0
    def spanne(x,h):
        c=K[min(len(KH)-1,int(round(h/(dh*stufe))))];r=[]
        for li,l in enumerate(c[:4]):
            if np.linalg.norm(l[0]-l[-1])>.6:continue
            a,b=l[:-1],l[1:];m=(a[:,0]-x)*(b[:,0]-x)<0
            if m.any():z=a[m,1]+(b[m,1]-a[m,1])*(x-a[m,0])/(b[m,0]-a[m,0]);r.append((li,z.min(),z.max()))
        au=[v for v in r if v[0]==0]
        if not au:return []
        lo,hi=au[0][1]+.3,au[0][2]-.3;st=[(lo,hi)]
        for li,z0,z1 in r:
            if li:st=[w for a,b in st for w in ((a,min(b,z0)),(max(a,z1),b)) if w[1]-w[0]>.4]
        return st if hi>lo else []
    for sg in (1,-1):
        for k in range(*weit):
            x0=113+k*ab+(9 if sg>0 else 27)
            for h0,h1 in zip(Hs[:-1],Hs[1:]):
                xa,xb=x0-sg*h0,x0-sg*h1
                if max(xa,xb)<100 or min(xa,xb)>280:continue
                sa,sb=spanne(xa,h0),spanne(xb,h1)
                if len(sa)!=len(sb):continue
                for (a0,a1),(b0,b1) in zip(sa,sb):
                    for d in (-dicke/2,dicke/2):
                        v=W(np.array([[xa+d,a0],[xa+d,a1],[xb+d,b1],[xb+d,b0]]),np.array([h0,h0,h1,h1]));RV.append(v);RF.append(np.array([[0,1,2,3]])+o0);o0+=4
    return netz(name+'-lattice',np.vstack(RV),np.vstack(RF),mat,None,False)
def druckkopf(farbe=True):
    """Düse mit Silikonsocke, Kühlkörper und Haube; Ursprung in der Düsenspitze. Eigener Entwurf ohne fremde Marke"""
    s=bpy.context.scene;kopf=bpy.data.objects.new('Kopf',None);s.collection.objects.link(kopf)
    def dreh(prof,mat,seg=48):
        bm=bmesh.new();r=[[bm.verts.new((x*math.cos(2*math.pi*i/seg)*SK,x*math.sin(2*math.pi*i/seg)*SK,z*SK)) for i in range(seg)] for x,z in prof]
        for a,b in zip(r[:-1],r[1:]):
            for i in range(seg):bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
        bm.faces.new(r[0][::-1]);bm.faces.new(r[-1]);me=bpy.data.meshes.new('D');bm.to_mesh(me);bm.free()
        for p in me.polygons:p.use_smooth=len(p.vertices)==4
        me.materials.append(mat);o=bpy.data.objects.new('D',me);s.collection.objects.link(o);o.parent=kopf;return o
    def kst(c,g,mat,r=1.2):
        o=kiste((0,0),g,mat,r);o.parent=kopf;o.location=Vector(c)*SK;return o
    stahl=stoff('stahl',(.42,.40,.37),.22,1);sil=stoff('silikon',(.012,.012,.013),.55);alu=stoff('alu',(.55,.55,.56),.3,1);kunst=stoff('kunst',(.02,.02,.022),.38);gelb=stoff('gelbkopf',(.90,.55,.012),.4)
    dreh([(.42,0),(.55,.05),(3.1,3.0),(3.5,3.2),(3.5,5.5)],stahl);kst((0,1.5,10),(19,16,12),sil,2.2);dreh([(6.5,15.8),(6.5,16.6),(3,16.8),(3,19.5),(8,19.8),(8,21),(3.4,21.2),(3.4,23),(8,23.2),(8,24.4),(3.4,24.6),(3.4,26.4),(8,26.6),(8,27.8)],alu,40)
    kb=[kst((0,3,52),(40,34,40),kunst,5),kst((0,-14.2,50),(10,1.4,20),gelb,.6)]
    for q in kb:q.visible_shadow=False
    kst((0,17,12),(26,5,26),kunst,2);return kopf
def funkeln(s,seed=4,n=16,y=(6,10),x=(-5,5),z=(-1.4,2.6)):
    random_=__import__('random').Random(seed)
    for i in range(n):
        m=bpy.data.materials.new('b');nn,l=knoten(m);nn.clear();o_=nn.new('ShaderNodeOutputMaterial');e=nn.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.52,.16,1) if random_.random()<.62 else (.62,.78,1,1);e.inputs[1].default_value=random_.uniform(4,14);l.new(e.outputs[0],o_.inputs[0])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random_.uniform(.03,.055),location=(random_.uniform(*x),random_.uniform(*y),random_.uniform(*z)),segments=12,ring_count=8);bpy.context.object.data.materials.append(m)
def glimmen():
    g=bpy.data.lights.new('G','POINT');g.color=(1,.42,.1);g.energy=.32;g.shadow_soft_size=.012;o=bpy.data.objects.new('G',g);bpy.context.scene.collection.objects.link(o);return o
