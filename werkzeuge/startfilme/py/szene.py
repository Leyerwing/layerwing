"""Bausteine für die Bilder: Filament, Himmel aus dem Spiel, Sonne, Kamera"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from netz import *
PANO=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','pano','')
SPANN=('Fluegel','Querruder','W1','W2','QR')      # stehen beim Druck auf der Wurzel: Schichten laufen quer zur Spannweite
def knoten(m):
    m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;return n,l
def pla(name,rgb,durch=.0,rau=.42,achse=None,gitter=None,schicht=.2,tiefe=.0,trans=(1,.86,.62),leitwerk=0):
    """gedrucktes PLA. durch: Anteil Licht, der durch die dünne Wand scheint; gitter=(Abstand mm, Breite mm): 2D-Lattice, das im Gegenlicht als dunkle Linien erscheint;
       achse: Druckrichtung (0,1,2) im Modell, tiefe: Stärke der Schichtlinien"""
    m=bpy.data.materials.new(name);n,l=knoten(m);b=n['Principled BSDF'];out=n['Material Output']
    b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rau;b.inputs['Specular IOR Level'].default_value=.45
    tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sep.inputs[0])
    if tiefe and achse is not None:
        w=n.new('ShaderNodeMath');w.operation='MULTIPLY';w.inputs[1].default_value=2*math.pi/(schicht*SK);l.new(sep.outputs[achse],w.inputs[0])
        s=n.new('ShaderNodeMath');s.operation='SINE';l.new(w.outputs[0],s.inputs[0])
        bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=1;bu.inputs['Distance'].default_value=tiefe*SK;l.new(s.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal'])
    if durch:
        t=n.new('ShaderNodeBsdfTranslucent');t.inputs['Color'].default_value=(*[trans[i]*rgb[i]**.5 for i in range(3)],1)
        mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=durch;l.new(b.outputs[0],mx.inputs[1]);l.new(t.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs['Surface'])
        if gitter:
            ab,br=gitter;lin=[]
            for sg in (1,-1):
                a=n.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=sg;l.new(sep.outputs[1],a.inputs[0]);l.new(sep.outputs[0],a.inputs[2])
                p=n.new('ShaderNodeMath');p.operation='PINGPONG';p.inputs[1].default_value=ab*SK/2;l.new(a.outputs[0],p.inputs[0])
                r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs['From Min'].default_value=br*SK*.35;r.inputs['From Max'].default_value=br*SK*1.4;r.inputs['To Min'].default_value=.22;r.inputs['To Max'].default_value=1;l.new(p.outputs[0],r.inputs['Value']);lin.append(r)
            mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';l.new(lin[0].outputs[0],mu.inputs[0]);l.new(lin[1].outputs[0],mu.inputs[1])
            mf=n.new('ShaderNodeMath');mf.operation='MULTIPLY';mf.inputs[1].default_value=durch;l.new(mu.outputs[0],mf.inputs[0]);l.new(mf.outputs[0],mx.inputs[0])
    if leitwerk:
        ay=n.new('ShaderNodeMath');ay.operation='ABSOLUTE';l.new(sep.outputs[1],ay.inputs[0]);r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs['From Min'].default_value=15*SK;r.inputs['From Max'].default_value=30*SK;r.inputs['To Min'].default_value=durch;r.inputs['To Max'].default_value=leitwerk
        l.new(ay.outputs[0],r.inputs['Value']);hx=n.new('ShaderNodeMath');hx.operation='GREATER_THAN';hx.inputs[1].default_value=372*SK;l.new(sep.outputs[0],hx.inputs[0]);rr=n.new('ShaderNodeMix');l.new(hx.outputs[0],rr.inputs[0]);rr.inputs[2].default_value=durch;l.new(r.outputs[0],rr.inputs[3]);r=rr;lin=[]
        for sg in (1,-1):
            a=n.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=sg;l.new(ay.outputs[0],a.inputs[0]);l.new(sep.outputs[0],a.inputs[2])
            p=n.new('ShaderNodeMath');p.operation='PINGPONG';p.inputs[1].default_value=13*SK;l.new(a.outputs[0],p.inputs[0])
            q=n.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs['From Min'].default_value=.5*SK;q.inputs['From Max'].default_value=2.2*SK;q.inputs['To Min'].default_value=.3;q.inputs['To Max'].default_value=1;l.new(p.outputs[0],q.inputs['Value']);lin.append(q)
        mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';l.new(lin[0].outputs[0],mu.inputs[0]);l.new(lin[1].outputs[0],mu.inputs[1]);mf=n.new('ShaderNodeMath');mf.operation='MULTIPLY';l.new(mu.outputs[0],mf.inputs[0]);l.new(r.outputs[0],mf.inputs[1]);l.new(mf.outputs[0],mx.inputs[0])
    return m
def stoff(name,rgb,rau=.4,metall=0,**k):
    m=bpy.data.materials.new(name);n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rau;b.inputs['Metallic'].default_value=metall
    for a,v in k.items():b.inputs[a].default_value=v
    return m
def spiel(v): return Vector((-v[2],-v[0],v[1]))      # Richtung im Spiel -> Richtung in Blender
def himmel(s,name,staerke=1,dreh=0):
    w=s.world.node_tree;n,l=w.nodes,w.links;bg=n['Background'] if 'Background' in n else n.new('ShaderNodeBackground')
    e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(PANO+name+'.hdr');e.interpolation='Cubic'
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,dreh);l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs[0],e.inputs[0]);l.new(e.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=staerke
    return e
def sonne(d,rgb=(1,.72,.45),kraft=4,gr=1.2):
    L=bpy.data.lights.new('Sonne','SUN');L.energy=kraft;L.color=rgb;L.angle=math.radians(gr);o=bpy.data.objects.new('Sonne',L);bpy.context.scene.collection.objects.link(o)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(d).to_track_quat('Z','Y');return o
def kamera(p,z,mm=50,blende=0,fokus=None,roll=0):
    s=bpy.context.scene;c=bpy.data.cameras.new('K');c.lens=mm;c.sensor_width=36;c.clip_start=.01;c.clip_end=2000;o=bpy.data.objects.new('K',c);s.collection.objects.link(o);s.camera=o
    o.location=p;o.rotation_mode='QUATERNION';q=(Vector(z)-Vector(p)).to_track_quat('-Z','Y');o.rotation_quaternion=q
    if roll:
        from mathutils import Quaternion
        o.rotation_quaternion=q@Quaternion((0,0,1),roll)
    if blende:c.dof.use_dof=True;c.dof.aperture_fstop=blende;c.dof.focus_distance=fokus or (Vector(z)-Vector(p)).length
    return o
def bild(pfad,w,h,spp=64,fmt='PNG'):
    s=bpy.context.scene;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=spp;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02
    s.render.image_settings.file_format=fmt;s.render.filepath=pfad
    import time;t=time.time();bpy.ops.render.render(write_still=True);print('FERTIG',pfad,round(time.time()-t,1),'s',flush=True)
def propeller(r,mat,n=2):
    """Luftschraube, Blatt entlang y, Drehachse x (mm)"""
    import bmesh
    bm=bmesh.new();N=14
    for k in range(n):
        ring=[]
        for i in range(N):
            u=i/(N-1);rr=r*(.08+.92*u);c=r*(.1+.13*math.sin(math.pi*min(1,u*1.15))**.8)*(1-u**6*.8);tw=math.radians(38*(1-u)+11);th=c*.13
            pr=[]
            for j in range(10):
                a=j/10*2*math.pi;px=math.cos(a)*c/2;pz=math.sin(a)*th/2*(1 if math.sin(a)>0 else .5)
                X=px*math.sin(tw)+pz*math.cos(tw);Z=px*math.cos(tw)-pz*math.sin(tw);ang=k*2*math.pi/n
                y,z=rr,Z;pr.append(bm.verts.new((X*SK,(y*math.cos(ang)-z*math.sin(ang))*SK,(y*math.sin(ang)+z*math.cos(ang))*SK)))
            ring.append(pr)
        for i in range(N-1):
            for j in range(10):bm.faces.new((ring[i][j],ring[i][(j+1)%10],ring[i+1][(j+1)%10],ring[i+1][j]))
        bm.faces.new(ring[0][::-1]);bm.faces.new(ring[-1])
    bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r*.1*SK,radius2=r*.1*SK,depth=r*.1*SK,matrix=Matrix.Rotation(math.pi/2,4,'Y'))
    me=bpy.data.meshes.new('Prop');bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    me.materials.append(mat);o=bpy.data.objects.new('Prop',me);bpy.context.scene.collection.objects.link(o);return o
def himmel2(s,name,staerke=1.,sicht=1.,dreh=0.):
    """Licht vom scharfen Rundumbild, die Kamera sieht das weichgezeichnete"""
    w=s.world.node_tree;n,l=w.nodes,w.links;n.clear();out=n.new('ShaderNodeOutputWorld')
    def env(f,st):
        e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(PANO+f+'.hdr',check_existing=True);e.interpolation='Cubic'
        tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,dreh);l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs[0],e.inputs[0])
        b=n.new('ShaderNodeBackground');l.new(e.outputs[0],b.inputs['Color']);b.inputs['Strength'].default_value=st;return b,mp
    a,m1=env(name+'-licht',staerke);b,m2=env(name+'-weich',sicht);lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(a.outputs[0],mx.inputs[1]);l.new(b.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0])
    return m1,m2
def drehteil(o,p,a):
    """Netz so verschieben, dass die Scharnierachse durch den Ursprung läuft; danach dreht o.rotation_axis_angle das Ruder"""
    o.data.transform(Matrix.Translation(-Vector(p)*SK));o.location=Vector(p)*SK;o.rotation_mode='AXIS_ANGLE';o.rotation_axis_angle=(0,*a)
C5,S5=math.cos(math.radians(5)),math.sin(math.radians(5))
BF1={'pivot':(165,0,35),'scharnier':{'Querruder_rechts':((229.8,125-7*S5,30+7*C5),(0,C5,S5)),'Querruder_links':((229.8,-(125-7*S5),30+7*C5),(0,-C5,S5)),'Ruder_rechts':((477.3,10.95,20.66),(0,.8192,.5736)),'Ruder_links':((477.3,-10.95,20.66),(0,-.8192,.5736))}}
def bf1(mats,prop=True,servos=True):
    """BF1 mit Drehpunkt im Schwerpunkt. mats: rumpf, weiss, gelb, motor, dunkel, servo"""
    w=bpy.data.objects.new('BF1',None);bpy.context.scene.collection.objects.link(w);k=bpy.data.objects.new('Koerper',None);bpy.context.scene.collection.objects.link(k);k.parent=w;k.location=-Vector(BF1['pivot'])*SK
    T={}
    for n,(P,F) in laden('bf1').items():
        mat=mats['motor'] if 'Motor' in n else mats['gelb'] if n.startswith(('Querruder','Ruder','Gelenke')) else mats['weiss'] if n.startswith('Fluegel') else mats['innen'] if n.startswith(('Holm','Rast')) and 'innen' in mats else mats['heck'] if 'heck' in mats and 'hinten' in n else mats['rumpf']
        o=objekt(n,P,F,mat);o.parent=k;T[n]=o
        if n in BF1['scharnier']:drehteil(o,*BF1['scharnier'][n])
    if prop:
        p=propeller(76,mats['dunkel']);p.parent=k;p.location=(-40*SK,0,0);T['Prop']=p
        import bmesh
        bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=13*SK,radius2=1.5*SK,depth=26*SK,matrix=Matrix.Translation((-54*SK,0,0))@Matrix.Rotation(-math.pi/2,4,'Y'));me=bpy.data.meshes.new('Spinner');bm.to_mesh(me);bm.free()
        for q in me.polygons:q.use_smooth=len(q.vertices)==4
        me.materials.append(mats['dunkel']);o=bpy.data.objects.new('Spinner',me);bpy.context.scene.collection.objects.link(o);o.parent=k;T['Spinner']=o
    if servos and 'servo' in mats:
        for sg in (1,-1):
            me=bpy.data.meshes.new('Servo');import bmesh
            bm=bmesh.new();bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(Vector((347,sg*15.75,11.8))*SK)@Matrix.Diagonal((22.8*SK,22.7*SK,12.2*SK,1)));bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(Vector((352.4,sg*31,15.5))*SK)@Matrix.Diagonal((4*SK,1.8*SK,14*SK,1)));bm.to_mesh(me);bm.free();me.materials.append(mats['servo']);o=bpy.data.objects.new('Servo',me);bpy.context.scene.collection.objects.link(o);o.parent=k;T['Servo%d'%sg]=o
    return w,k,T
def ruder(T,da=0,de=0,dr=0):
    """da Querruder (rechts rollen +), de Höhe (ziehen +), dr Seite; Vorzeichen wie auf der Startseite"""
    for n,a in (('Querruder_rechts',-da),('Querruder_links',-da),('Ruder_rechts',-(de+dr)),('Ruder_links',de-dr)):
        o=T[n];o.rotation_axis_angle=(a,*BF1['scharnier'][n][1])
def lage(w,vor,roll=0):
    """Nase zeigt in Richtung vor, Querlage roll (rechts +)"""
    v=Vector(vor).normalized();hoch=Vector((0,0,1));re=v.cross(hoch).normalized();ob=re.cross(v)
    from mathutils import Quaternion
    # Modell: Nase -x, rechts +y, oben +z
    M=Matrix((-v,re,ob)).transposed();q=Quaternion(v,roll)@M.to_quaternion();w.rotation_mode='QUATERNION';w.rotation_quaternion=q

def film(s,exp=0,look='AgX - Punchy'):
    try:s.view_settings.look=look
    except Exception:pass
    s.view_settings.exposure=exp;c=s.cycles;c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=2;c.transmission_bounces=5;c.transparent_max_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.use_light_tree=False;c.use_adaptive_sampling=True;c.adaptive_min_samples=4
def stoffe(glut=.42):
    return dict(weiss=pla('weiss',(.84,.84,.81),glut,.42,1,(42,1.7),.8,.02,(1,.8,.55)),rumpf=pla('rumpf',(.84,.84,.81),.07,.42,0,None,.8,.02,(1,.8,.55)),heck=pla('heck',(.84,.84,.81),.07,.42,0,None,.8,.02,(1,.8,.55),leitwerk=glut),gelb=pla('gelb',(.95,.56,.015),glut*.85,.42,1,(28,1.4),.8,.02,(1,.72,.2)),
      motor=stoff('motor',(.05,.05,.055),.35,.8),dunkel=stoff('dunkel',(.012,.012,.014),.3),servo=stoff('servo',(.03,.07,.2),.4))
def rund(sun):
    az=math.atan2(sun.y,sun.x)
    def r(a,e,d=1): a=az+math.radians(a);e=math.radians(e);return Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*d
    return r

def scheibe(r,k,T):
    """laufender Propeller: zarte Scheibe, deren Deckung der wirklichen Blattbreite entspricht, mit einem Hauch Schlieren"""
    import bmesh
    m=bpy.data.materials.new('Scheibe');n,l=knoten(m);b=n['Principled BSDF'];out=n['Material Output'];b.inputs['Base Color'].default_value=(.02,.02,.022,1);b.inputs['Roughness'].default_value=.35
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sp.inputs[0])
    at=n.new('ShaderNodeMath');at.operation='ARCTAN2';l.new(sp.outputs[1],at.inputs[0]);l.new(sp.outputs[2],at.inputs[1])
    ln=n.new('ShaderNodeVectorMath');ln.operation='LENGTH';l.new(tc.outputs['Object'],ln.inputs[0])
    rad=n.new('ShaderNodeMapRange');rad.inputs['From Min'].default_value=.1*r*SK;rad.inputs['From Max'].default_value=r*SK;rad.inputs['To Min'].default_value=.42;rad.inputs['To Max'].default_value=.13;l.new(ln.outputs['Value'],rad.inputs['Value'])
    co=n.new('ShaderNodeMath');co.operation='MULTIPLY_ADD';co.inputs[1].default_value=2;l.new(at.outputs[0],co.inputs[0]);co.inputs[2].default_value=0;cs=n.new('ShaderNodeMath');cs.operation='COSINE';l.new(co.outputs[0],cs.inputs[0])
    ma=n.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.42;ma.inputs[2].default_value=1;l.new(cs.outputs[0],ma.inputs[0]);mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';l.new(ma.outputs[0],mu.inputs[0]);l.new(rad.outputs[0],mu.inputs[1])
    tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');l.new(mu.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(b.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs['Surface'])
    bm=bmesh.new();bmesh.ops.create_circle(bm,cap_ends=True,segments=96,radius=r*SK,matrix=Matrix.Rotation(math.pi/2,4,'Y'));me=bpy.data.meshes.new('Scheibe');bm.to_mesh(me);bm.free();me.materials.append(m)
    o=bpy.data.objects.new('Scheibe',me);bpy.context.scene.collection.objects.link(o);o.parent=k;o.location=(-40*SK,0,0);o.rotation_mode='XYZ';o.visible_shadow=False
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=7.5*SK,radius2=7.5*SK,depth=12*SK,matrix=Matrix.Rotation(math.pi/2,4,'Y'));me=bpy.data.meshes.new('Nabe');bm.to_mesh(me);bm.free();me.materials.append(T['Prop'].data.materials[0]);h=bpy.data.objects.new('Nabe',me);bpy.context.scene.collection.objects.link(h);h.parent=k;h.location=(-40*SK,0,0)
    T['Prop'].hide_render=True;T['Scheibe']=o;return o
