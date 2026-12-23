"""Einstellung B: Der Außenflügel wächst auf der Platte, die Düse fährt die Außenwand ab. Endlos-Schleife: ein Umlauf.
druck.py ziel breite höhe spp bilder|a-b [standbild]"""
import sys,os,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from szene import *
from umriss import linien,gleich
import umriss,schnitt as sch
import numpy as np
ziel,B,Hh,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);wa=sys.argv[5]
N=int(os.environ.get('N') or 132);FPS=30
nr=[int(v) for v in wa.split(',')] if ',' in wa or '-' not in wa else list(range(int(wa.split('-')[0]),int(wa.split('-')[1])+1))
s=leer();film(s,float(os.environ.get('BEL') or .1));s.cycles.transmission_bounces=6;s.cycles.max_bounces=8;s.cycles.diffuse_bounces=4
HK=72.;WB,LH=.46,.2      # Druckhöhe im Bild (mm), Bahnbreite, Schichthöhe
TT=sch.laden('bf1')
def W(p,h):      # Modell (x,z) und Druckhöhe -> Blender
    p=np.asarray(p,float);return np.stack([(p[:,0]-188)*SK,-(p[:,1]-46)*SK,np.full(len(p),h*SK) if np.isscalar(h) else np.asarray(h)*SK],1)
def netz(name,V,F,mat,attr=None,weich=True):
    me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]);
    if attr is not None:
        a=me.attributes.new('weg','FLOAT','POINT');a.data.foreach_set('value',attr.astype(np.float32))
    for p in me.polygons:p.use_smooth=weich
    me.materials.append(mat);o=bpy.data.objects.new(name,me);s.collection.objects.link(o);return o
def wulst(q,h,zu,w=WB,lh=LH,M=10):
    """Bahn aus der Düse: flachgedrückter Strang entlang q (mm) in Höhe h (Oberkante)"""
    n=len(q);t=np.roll(q,-1,0)-np.roll(q,1,0) if zu else np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;nn=np.stack([-t[:,1],t[:,0]],1);V=[];a=np.arange(M)/M*2*np.pi
    ca=np.sign(np.cos(a))*np.abs(np.cos(a))**.7*w/2;sa=np.sign(np.sin(a))*np.abs(np.sin(a))**.7*lh/2
    P=(q[:,None,:]+nn[:,None,:]*ca[None,:,None]).reshape(-1,2);Hz=np.tile(h-lh/2+sa,n);V=W(P,Hz);F=[]
    i=np.arange(n if zu else n-1);j=np.arange(M);I,J=np.meshgrid(i,j,indexing='ij');A=I*M+J;B_=I*M+(J+1)%M;C=((I+1)%n)*M+(J+1)%M;D=((I+1)%n)*M+J;F=np.stack([A,B_,C,D],-1).reshape(-1,4)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];return V,F,np.repeat(d,M)
def sammeln(L):
    V=[];F=[];A=[];o=0
    for v,f,a in L:V.append(v);F.append(f+o);A.append(a);o+=len(v)
    return np.vstack(V),np.vstack(F),np.concatenate(A)
# --- Stoffe
def filament(name,rgb,durch,heiss=False,glanz=.36):
    m=pla(name,rgb,durch,glanz,2,None,LH,.045,(1,.9,.74));
    if heiss:
        n,l=m.node_tree.nodes,m.node_tree.links;out=n['Material Output'];alt=out.inputs['Surface'].links[0].from_socket
        at=n.new('ShaderNodeAttribute');at.attribute_name='weg';v=n.new('ShaderNodeValue');v.name='DUESE';le=n.new('ShaderNodeValue');le.name='LAENGE'
        d=n.new('ShaderNodeMath');d.operation='SUBTRACT';l.new(v.outputs[0],d.inputs[0]);l.new(at.outputs['Fac'],d.inputs[1]);md=n.new('ShaderNodeMath');md.operation='FLOORED_MODULO';l.new(d.outputs[0],md.inputs[0]);l.new(le.outputs[0],md.inputs[1])
        ex=n.new('ShaderNodeMath');ex.operation='MULTIPLY';ex.inputs[1].default_value=-1/16.;l.new(md.outputs[0],ex.inputs[0]);e2=n.new('ShaderNodeMath');e2.operation='EXPONENT';l.new(ex.outputs[0],e2.inputs[0])
        cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=0;cr.color_ramp.elements[0].color=(0,0,0,1);cr.color_ramp.elements[1].position=1;cr.color_ramp.elements[1].color=(1,.62,.16,1);z=cr.color_ramp.elements.new(.45);z.color=(.85,.2,.01,1);l.new(e2.outputs[0],cr.inputs[0])
        em=n.new('ShaderNodeEmission');l.new(cr.outputs[0],em.inputs['Color']);st=n.new('ShaderNodeMath');st.operation='MULTIPLY';st.inputs[1].default_value=float(os.environ.get('GLUT') or 7);l.new(e2.outputs[0],st.inputs[0]);l.new(st.outputs[0],em.inputs['Strength'])
        ad=n.new('ShaderNodeAddShader');l.new(alt,ad.inputs[0]);l.new(em.outputs[0],ad.inputs[1]);l.new(ad.outputs[0],out.inputs['Surface'])
    return m
WEISS=filament('pla',(.86,.86,.83),.3);HEISS=filament('heiss',(.86,.86,.83),.3,True);RIPPE=filament('rippe',(.86,.86,.83),.42)
def teil(name,fuss,hk,dx=0,dz=0,ribs=True,gluehend=False,kopf=1):
    """Teil steht mit der Schnittfläche y=fuss auf der Platte, gedruckt bis hk mm"""
    P,F=TT[name];yk=fuss+kopf*hk;import bmesh
    V=np.stack([(P[:,0]-188+dx)*SK,-(P[:,2]-46+dz)*SK,(P[:,1]-fuss)*kopf*SK],1);o=objekt(name,V/SK,F if kopf>0 else F[:,::-1],WEISS,40);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,(hk-.1)*SK),plane_no=(0,0,1),clear_outer=True);bm.to_mesh(o.data);bm.free()
    L=[l for l in linien(sch.schnitt(P,F,1,yk),1) if np.linalg.norm(l[0]-l[-1])<.6 and np.linalg.norm(np.diff(l,axis=0),axis=1).sum()>12];ver=np.array([dx,dz]);G=[gleich(l,.7 if i==0 else .5,True,2 if i==0 else 0)+ver for i,l in enumerate(L)]
    B0=[]
    for k in range(1,16):B0+=[wulst(q,hk-k*LH,True) for q in G]
    netz(name+'-bahnen',*[*sammeln(B0)[:2]],WEISS);V,FF,A=sammeln([wulst(q,hk,True) for q in G[1:]]) if len(G)>1 else (None,)*3
    if V is not None:netz(name+'-innen',V,FF,WEISS)
    V,FF,A=wulst(G[0],hk,True);o=netz(name+'-aussen',V,FF,HEISS if gluehend else WEISS,A)
    if ribs:      # 2D-Lattice: zwei Scharen dünner Wände, unter 45° geneigt
        q=G[0]-ver;xs=q[:,0];Hs=np.arange(0,hk+.01,2.);Lb=[];RV=[];RF=[];o0=0
        K={h:linien(sch.schnitt(P,F,1,fuss+kopf*min(h,hk-.05)),1) for h in Hs[::4]}
        def spanne(x,h):
            c=K[Hs[::4][min(len(Hs[::4])-1,int(round(h/8)))]];r=[]
            for li,l in enumerate(c[:4]):
                if np.linalg.norm(l[0]-l[-1])>.6:continue
                a,b=l[:-1],l[1:];m=(a[:,0]-x)*(b[:,0]-x)<0
                if m.any():z=a[m,1]+(b[m,1]-a[m,1])*(x-a[m,0])/(b[m,0]-a[m,0]);r.append((li,z.min(),z.max()))
            au=[v for v in r if v[0]==0]
            if not au:return []
            lo,hi=au[0][1]+.3,au[0][2]-.3;st=[(lo,hi)]
            for li,z0,z1 in r:
                if li==0:continue
                st=[w for a,b in st for w in ((a,min(b,z0)),(max(a,z1),b)) if w[1]-w[0]>.4]
            return st if hi>lo else []
        for sg in (1,-1):
            for k in range(-8,14):
                x0=113+k*42+(9 if sg>0 else 27)
                for h0,h1 in zip(Hs[:-1],Hs[1:]):
                    xa,xb=x0+sg*(hk-h0),x0+sg*(hk-h1);sa,sb=spanne(xa,h0),spanne(xb,h1)
                    if len(sa)!=len(sb):continue
                    for (a0,a1),(b0,b1) in zip(sa,sb):
                        for d in (-.21,.21):
                            v=W(np.array([[xa+d,a0],[xa+d,a1],[xb+d,b1],[xb+d,b0]])+ver,np.array([h0,h0,h1,h1]));RV.append(v);RF.append(np.array([[0,1,2,3]])+o0);o0+=4
                for a,b in spanne(x0,hk):
                    for kk in range(0,10):Lb.append(wulst(np.linspace([x0+sg*kk*LH,a],[x0+sg*kk*LH,b],8)+ver,hk-kk*LH,False))
        if RV:netz(name+'-rippen',np.vstack(RV),np.vstack(RF),RIPPE,None,False)
        if Lb:v,f,_=sammeln(Lb);netz(name+'-rippenbahn',v,f,RIPPE)
    return G[0]
bahn=teil('Fluegel_rechts',125.,HK,gluehend=True)
if os.environ.get('NACHBAR')!='0':teil('Fluegel_Mitte',-125.,HK,dx=10,dz=-54);teil('Fluegel_links',-125.,HK,dx=-6,dz=-112,kopf=-1,ribs=False)
L=np.linalg.norm(np.roll(bahn,-1,0)-bahn,axis=1).sum();weg=np.r_[0,np.cumsum(np.linalg.norm(np.roll(bahn,-1,0)-bahn,axis=1))];ring=np.vstack([bahn,bahn[:1]])
def ort(d):d%=L;return np.array([np.interp(d,weg,ring[:,i]) for i in (0,1)])
# --- Platte
bpy.ops.mesh.primitive_plane_add(size=9,location=(0,.4,0));pl=bpy.context.object;pl.data.materials.append(stoff('platte',(.018,.018,.019),.42))
# --- Düse mit Silikonsocke
import bmesh
kopf=bpy.data.objects.new('Kopf',None);s.collection.objects.link(kopf)
def dreh(prof,mat,seg=48,name='D'):
    bm=bmesh.new();r=[[bm.verts.new((x*math.cos(2*math.pi*i/seg)*SK,x*math.sin(2*math.pi*i/seg)*SK,z*SK)) for i in range(seg)] for x,z in prof]
    for a,b in zip(r[:-1],r[1:]):
        for i in range(seg):bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    bm.faces.new(r[0][::-1]);bm.faces.new(r[-1]);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    me.materials.append(mat);o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.parent=kopf;return o
def kiste(c,g,mat,r=1.2,name='K'):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((g[0]*SK,g[1]*SK,g[2]*SK,1)));bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r*SK,segments=4,affect='EDGES',profile=.5);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    me.materials.append(mat);o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.parent=kopf;o.location=Vector(c)*SK;return o
stahl=stoff('stahl',(.42,.40,.37),.22,1);sil=stoff('silikon',(.012,.012,.013),.55);alu=stoff('alu',(.55,.55,.56),.3,1);kunst=stoff('kunst',(.02,.02,.022),.38);gelb=stoff('gelb',(.90,.55,.012),.4)
dreh([(.42,0),(.55,.05),(3.1,3.0),(3.5,3.2),(3.5,5.5)],stahl);kiste((0,1.5,10),(19,16,12),sil,2.2);dreh([(6.5,15.8),(6.5,16.6),(3,16.8),(3,19.5),(8,19.8),(8,21),(3.4,21.2),(3.4,23),(8,23.2),(8,24.4),(3.4,24.6),(3.4,26.4),(8,26.6),(8,27.8)],alu,40);kb=[kiste((0,3,52),(40,34,40),kunst,5),kiste((0,-14.2,50),(10,1.4,20),gelb,.6)]
for q_ in kb:q_.visible_shadow=False
kiste((0,17,12),(26,5,26),kunst,2)
# --- Licht
def flaeche(p,z,g,rgb,kraft):
    La=bpy.data.lights.new('F','AREA');La.shape='RECTANGLE';La.size,La.size_y=g;La.color=rgb;La.energy=kraft;o=bpy.data.objects.new('F',La);s.collection.objects.link(o);o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(p)-Vector(z)).to_track_quat('Z','Y');return o
LI=[float(v) for v in (os.environ.get('LICHT') or '90,60,30').split(',')]
flaeche((-1.7,-.9,2.9),(0,0,.6),(2.4,.7),(.88,.94,1),LI[0]);flaeche((1.9,2.2,1.6),(0,.1,.6),(1.2,.7),(1,.66,.28),LI[1]);flaeche((-2.4,1.6,1.3),(0,.2,.6),(.6,1.2),(.75,.86,1),LI[2])
w=s.world.node_tree;w.nodes['Background'].inputs[0].default_value=(.012,.013,.016,1) if 'Background' in w.nodes else (0,0,0,1)
import random;random.seed(4)
for i in range(16):
    m=bpy.data.materials.new('b');n,l=knoten(m);n.clear();o_=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');warm=random.random()<.62;e.inputs[0].default_value=(1,.52,.16,1) if warm else (.62,.78,1,1);e.inputs[1].default_value=random.uniform(4,14);l.new(e.outputs[0],o_.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(.03,.055),location=(random.uniform(-5,5),random.uniform(6,10),random.uniform(-1.4,2.6)),segments=12,ring_count=8);bpy.context.object.data.materials.append(m)
glow=bpy.data.lights.new('G','POINT');glow.color=(1,.42,.1);glow.energy=.32;glow.shadow_soft_size=.012;go=bpy.data.objects.new('G',glow);s.collection.objects.link(go)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;s.render.resolution_x=B;s.render.resolution_y=Hh;s.cycles.samples=SPP;s.cycles.adaptive_threshold=float(os.environ.get('TH') or .05)
MODUS=os.environ.get('MODUS') or 'ganz'      # ganz: alles in einem Bild, grund: ohne Düse, duese: nur der Ausschnitt um die Düse
kz=os.environ.get('KAM');kp=[float(v) for v in kz.split(',')] if kz else [.55,-2.15,1.55, .06,.02,.66, 70, .9]
cam=kamera(kp[:3],kp[3:6],kp[6],kp[7]);cam.data.dof.focus_distance=(Vector((kp[8] if len(kp)>8 else 0,-.04,HK*SK))-Vector(kp[:3])).length
START=float(os.environ.get('START') or 0);UMLAUF=float(os.environ.get('UMLAUF') or 1);bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as w2c
def setz(i):
    d=(START+i/N*UMLAUF)*L%L;p=ort(d);x,y=(p[0]-188)*SK,-(p[1]-46)*SK;kopf.location=(x,y,HK*SK);HEISS.node_tree.nodes['DUESE'].outputs[0].default_value=d;HEISS.node_tree.nodes['LAENGE'].outputs[0].default_value=L
    q=ort(d-2.);go.location=((q[0]-188)*SK,-(q[1]-46)*SK,(HK+1.4)*SK);return Vector((x,y,HK*SK))
if MODUS=='grund':
    for o in kopf.children:o.hide_render=True
    go.hide_render=True;setz(0);HEISS.node_tree.nodes['LAENGE'].outputs[0].default_value=1e9;HEISS.node_tree.nodes['DUESE'].outputs[0].default_value=-1e6
    s.render.filepath=f'{ziel}/grund.jpg';s.render.image_settings.quality=98;t0=time.time();bpy.ops.render.render(write_still=True);print('BILD grund',round(time.time()-t0,1),flush=True)
    print('PUNKTE',{k:[round(v,4) for v in w2c(s,cam,Vector(q))][:2] for k,q in {'nase':(-.75,0,HK*SK),'ende':(.75,0.02,HK*SK)}.items()})
else:
    kasten=open(f'{ziel}/kasten.txt','a') if MODUS=='duese' else None
    for i in nr:
        f=f'{ziel}/{i:04d}.jpg'
        if os.path.exists(f) and os.path.getsize(f)>5000:continue
        P=setz(i)
        if MODUS!='ganz' or os.environ.get('WISCH'):
            for o_ in (kopf,go):o_.animation_data_clear()
            setz(i+1);bpy.context.view_layer.update()
            for o_ in (kopf,go):o_.keyframe_insert('location',frame=i+1)
            setz(i)
            for o_ in (kopf,go):o_.keyframe_insert('location',frame=i)
            for o_ in (kopf,go):
                try:
                    for fc in o_.animation_data.action.fcurves:
                        for kp_ in fc.keyframe_points:kp_.interpolation='LINEAR'
                except AttributeError:pass
            s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5;s.frame_set(i)
        if MODUS=='duese':
            bpy.context.view_layer.update();a=w2c(s,cam,P);b1=w2c(s,cam,P+Vector((.36,0,0)));w_=abs(b1.x-a.x)+.02;s.render.use_border=True;s.render.use_crop_to_border=True
            s.render.border_min_x=max(0,a.x-w_);s.render.border_max_x=min(1,a.x+w_);s.render.border_min_y=max(0,a.y-.17);s.render.border_max_y=1
            if s.render.border_max_x-s.render.border_min_x<.01:continue
            x0=int(round(s.render.border_min_x*B));y1=int(round((1-s.render.border_min_y)*Hh));kasten.write(f'{i} {x0} {y1} {a.x:.5f} {a.y:.5f}\n');kasten.flush()
        s.render.filepath=f'{ziel}/t{i:04d}.jpg';t0=time.time();bpy.ops.render.render(write_still=True);os.replace(f'{ziel}/t{i:04d}.jpg',f);print('BILD',i,round(time.time()-t0,1),flush=True)
