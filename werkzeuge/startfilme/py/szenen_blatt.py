"""Bilder für die Datenblätter: alle sechs Modelle im selben dunklen Studio, durchsichtiger Grund mit Schatten. blatt_<modell>_<ansicht>, Bild 0"""
from szenen import *
import modell as MO,json
BL_=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'blatt.json')))
#  Modell, Richtung der Kamera (Grad um die Hochachse von der Nase aus, Höhe), Brennweite, wie weit zerlegt, Besonderes
SICHT={'bf1_gesamt':('bf1',-38,27,85,0,''),'bf1_hinten':('bf1',142,20,85,0,''),'bf1_explosion':('bf1',-36,34,85,1,''),
 'busch_gesamt':('busch',-36,17,85,0,''),'busch_explosion':('busch',-34,26,85,1,''),
 'f2_gesamt':('f2',-42,23,85,0,''),'f2_heck':('f2',140,24,85,0,''),'f2_explosion':('f2',-40,33,85,1,''),
 'c160_gesamt':('c160',-37,21,85,0,''),'c160_explosion':('c160',-35,30,85,1,''),'c160_haube':('c160',-30,34,85,0,'haube'),'c160_klappe':('c160',146,-8,85,0,'klappe'),
 'vl3_gesamt':('vl3',-38,23,85,0,''),'vl3_explosion':('vl3',-36,33,85,1,''),'vl3_haube':('vl3',156,50,85,0,'offen'),
 'vektor64_gesamt':('vektor64',-38,24,85,0,''),'vektor64_explosion':('vektor64',-38,34,85,1,''),'vektor64_haube':('vektor64',-30,40,85,0,'offen'),'vektor64_heck':('vektor64',143,15,85,0,'')}
def quader(M_,groesse,mat,eltern,n='Q'):
    import bmesh
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((*[g*SK for g in groesse],1)));bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.5*SK,segments=2,affect='EDGES');me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();me.materials.append(mat);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.parent=eltern;o.matrix_local=M_;return o
def stab(a,b,r,mat,eltern,n='Stab'):
    import bmesh
    a,b=Vector(a)*SK,Vector(b)*SK;d=b-a;bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=20,radius1=r*SK,radius2=r*SK,depth=d.length,matrix=Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4());me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    me.materials.append(mat);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.parent=eltern;return o
def servos(mid,k,ex,OFF):
    """Servos mit Hebel und Gestänge wie in der 3D-Ansicht; zerlegt ohne Gestänge"""
    ma=dict(koerper=stoff('servoblau',(.018,.05,.20),.42),arm=stoff('arm',(.8,.8,.8),.45),draht=stoff('draht',(.5,.5,.52),.3,1))
    for sv in BL_.get(mid+'_servos',[]):
        off=Vector(OFF.get(sv['host'],[0,0,0,0])[:3])*ex;a=Vector(sv['a']).normalized();d=Vector(sv['d']).normalized();c=Vector(sv['c'])+off;S=Vector(sv['S'])+off;sz=sv['s'];g=sv.get('g',0)
        quader(Matrix.Translation(c*SK),sz,ma['koerper'],k,'Servo');ai=max(range(3),key=lambda i:abs(a[i]));al=[i for i in range(3) if i!=ai];li=max(al,key=lambda i:sz[i]);tab=list(sz);tab[li]+=10;tab[ai]=2.4;quader(Matrix.Translation((c+a*(sz[ai]/2-5.2))*SK),tab,ma['koerper'],k,'Lasche')
        if g:stab(S,S+a*g,5.9,ma['koerper'],k)
        stab(S+a*g,S+a*(g+2.4),2.6,ma['arm'],k);p=S+a*(g+2.6);y=a.cross(d);R=Matrix((d,y,a)).transposed().to_4x4();quader(Matrix.Translation((p+d*(sv['r']/2))*SK)@R,(sv['r']+4,4,1.6),ma['arm'],k,'Hebel')
        if not ex:stab(p+d*sv['r'],sv['H'],.8,ma['draht'],k,'Draht')
def blatt_(sicht):
    mid,az,el,mm,ex,bes=SICHT[sicht];s=leer();film(s,.0,'AgX - Medium High Contrast');c=s.cycles;c.max_bounces=6;c.diffuse_bounces=4;c.transparent_max_bounces=12;s.render.film_transparent=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.9,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.10
    w,k,T=MO.modell(mid,.05,stehend=True,scheiben=False);OFF=BL_[mid]
    if mid=='bf1':
        for n in ('Servo1','Servo-1'):bpy.data.objects.remove(T.pop(n))
    servos(mid,k,ex,OFF)
    # Propeller und Spinner: zum nächsten Motor gehören sie zusammen
    sp=[o for o in bpy.data.objects if o.type=='MESH' and (o.name=='Sp' or o.name.startswith('Sp.'))]
    def schieb(o,n):o.location=o.location+Vector(OFF.get(n,(0,0,0,0))[:3])*SK*ex
    for n,o in list(T.items()):
        if n.startswith('_') or not hasattr(o,'location'):continue
        if n.startswith('Prop'):
            m='Prop_L' if mid=='c160' and n=='Prop1' else 'Prop'
            for q in sp:
                if (q.location-o.location).length<.4:schieb(q,m)
            schieb(o,m);o.rotation_mode='XYZ';o.rotation_euler=(math.radians(62 if mid!='c160' else (62 if n=='Prop0' else -62)),0,0)
        elif n=='Spinner' and mid=='bf1':schieb(o,'Prop')
        else:schieb(o,n)
    if bes=='haube':
        for n,v in (('Akkuklappe',(-34,-150,70)),('Riegel',(-34,-150,70))):T[n].location=T[n].location+Vector(v)*SK;T[n].rotation_mode='XYZ'
    if bes=='klappe':MO.stellung(mid,T,0,0,0,1.0)
    if bes=='offen':
        for n in ('Haube',)+(('Haubenzunge',) if mid=='vektor64' else ()):T[n].hide_render=True
    for m_ in bpy.data.materials:
        if m_.name.startswith('dunkel'):m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.030,.031,.034,1);m_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.36
    bpy.context.view_layer.update();O=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render];dg=bpy.context.evaluated_depsgraph_get();P=[]
    for o in O:
        me=o.data;V=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);M4=np.array(o.matrix_world);P.append(V@M4[:3,:3].T+M4[:3,3])
    P=np.vstack(P);unten=P[:,2].min();mi=(P.min(0)+P.max(0))/2;L=float(np.linalg.norm(P.max(0)-P.min(0)))/11.
    # Boden nimmt nur den Schatten auf
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,unten-(.9 if ex else .0)*L));b=bpy.context.object;b.is_shadow_catcher=True;b.data.materials.append(stoff('boden',(.03,.03,.03),.6))
    if el<0:b.hide_render=True
    # Kamera: Nase zeigt nach -x. Richtung az=0 heißt genau von vorn
    a=math.radians(180+az);e=math.radians(el);r=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));z=Vector(mi);hk=36*s.render.resolution_y/s.render.resolution_x if s.render.resolution_x else 24
    B,H=[int(x) for x in __import__('os').environ.get('BH','2000,1375').split(',')];hk=36*H/B;K=Kam(s,mm,0,hk);K.o.data.clip_end=4000
    vor=-r;re=vor.cross(Vector((0,0,1))).normalized();ob=re.cross(vor);AX=np.array([re,ob,vor]);rand=.90;tx,ty=18/mm*rand,hk/2/mm*rand
    Q=(P[::max(1,len(P)//60000)] if len(P)>60000 else P)
    if bes=='offen':
        n=T['Haube'];V=np.array([n.matrix_world@v.co for v in n.data.vertices]);Q=np.vstack([V+(0,0,0)]);z=Vector(V.mean(0));tx*=.80;ty*=.80
    d=40.*L
    for _ in range(14):
        c_=z+r*d;q=(Q-np.array(c_))@AX.T;x=q[:,0]/q[:,2];y=q[:,1]/q[:,2];mx,my=(x.max()+x.min())/2,(y.max()+y.min())/2;z=z+re*(mx*d)+ob*(my*d);g=max((x.max()-x.min())/2/tx,(y.max()-y.min())/2/ty);d*=g
    K(z+r*d,z)
    # Licht: großes weiches Licht von links oben vor dem Modell, warme Kante von hinten rechts, kühles Gegenlicht, wenig von unten
    m=Vector(mi);li=-re
    def L_(seite,hoch_,tief,gr,rgb,kr):p=m+re*seite*L+Vector((0,0,1))*hoch_*L+Vector((r.x,r.y,0)).normalized()*tief*L;return (tuple(p),tuple(m),(gr[0]*L,gr[1]*L),rgb,kr*L*L)
    flaeche_licht((L_(-6.4,6.4,2.2,(4.2,4.2),(1,.975,.94),1650),L_(8.5,3.0,-5.0,(2.2,6),(1,.70,.38),1250),L_(-8,4.2,-7,(2.2,6),(.74,.86,1),760),L_(2,-5.5 if el>=0 else -7,6,(7,7),(.9,.94,1),150 if el>=0 else 760)))
    def setz(i):pass
    return s,setz,dict(alpha=True,schwelle=.012)
for _n in SICHT:einstellung(type(blatt_)(blatt_.__code__,blatt_.__globals__,'blatt_'+_n,(_n,)))
