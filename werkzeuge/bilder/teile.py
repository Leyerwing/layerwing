"""Einstellung C: Die Teile finden über dem Werktisch zusammen, dann hebt das Flugzeug ab. teile.py ziel breite höhe spp bilder|a-b"""
import sys,os,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from tisch import *
ziel,B,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);wa=sys.argv[5];N=96;FPS=30
nr=[int(v) for v in wa.split(',')] if ',' in wa or '-' not in wa else list(range(int(wa.split('-')[0]),int(wa.split('-')[1])+1))
s=leer();studio(s,.05,.25,'AgX - Medium High Contrast');s.render.film_transparent=False;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,1,1)
M=dict(weiss=pla('w',(.86,.86,.84),.02,.38,None),gelb=pla('g',(.93,.52,.012),.02,.38,None),motor=stoff('motor',(.05,.05,.055),.3,.85),dunkel=stoff('dunkel',(.02,.02,.022),.32),servo=stoff('servo',(.015,.05,.2),.4));M['rumpf']=M['weiss'];M['innen']=M['weiss']
w,k,T=bf1(M);T['Prop'].rotation_mode='XYZ';w.location=(0,0,0)
# Werktisch: dunkle Schneidematte mit feinen Linien
m=bpy.data.materials.new('matte');n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.62;tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sp.inputs[0]);L=[]
for ax,ab,br in ((0,1.,.006),(1,1.,.006),(0,.2,.0022),(1,.2,.0022)):
    p=n.new('ShaderNodeMath');p.operation='PINGPONG';p.inputs[1].default_value=ab/2;l.new(sp.outputs[ax],p.inputs[0]);r=n.new('ShaderNodeMath');r.operation='LESS_THAN';r.inputs[1].default_value=br;l.new(p.outputs[0],r.inputs[0]);g=n.new('ShaderNodeMath');g.operation='MULTIPLY';g.inputs[1].default_value=.09 if ab>.5 else .035;l.new(r.outputs[0],g.inputs[0]);L.append(g)
a=L[0]
for q in L[1:]:
    x=n.new('ShaderNodeMath');x.operation='MAXIMUM';l.new(a.outputs[0],x.inputs[0]);l.new(q.outputs[0],x.inputs[1]);a=x
ad=n.new('ShaderNodeMath');ad.operation='ADD';ad.inputs[1].default_value=.026;l.new(a.outputs[0],ad.inputs[0]);co=n.new('ShaderNodeCombineColor');[l.new(ad.outputs[0],co.inputs[i]) for i in range(3)];l.new(co.outputs[0],b.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-1.0));bpy.context.object.data.materials.append(m)
lampe((-5,6,9),(0,0,0),(3,3),(1,.95,.88),1500);lampe((8,-3,3.4),(0,0,0),(1,4),(1,.66,.28),520);lampe((-7,-5,4),(0,0,0),(1.2,4),(.7,.82,1),210)
# Versatz am Anfang (mm), Drehung (Grad), Einsatz (0..1)
V={'Rumpf_vorne':((-120,0,0),0,0),'Motor_A2212':((-330,60,0),40,.30),'Haube':((-150,-210,60),-24,.34),'Rumpf_hinten_VLeitwerk':((230,0,0),0,.04),'Ruder_rechts':((430,110,20),18,.40),'Ruder_links':((430,-110,20),-18,.44),'Fluegel_Mitte':((40,-20,170),0,.16),'Holmverbinder_rechts':((-60,150,90),14,.22),'Holmverbinder_links':((-60,-150,90),-14,.22),'Raststift_rechts':((160,190,90),30,.26),'Raststift_links':((160,-190,90),-30,.26),'Fluegel_rechts':((0,330,120),16,.28),'Fluegel_links':((0,-330,120),-16,.28),'Querruder_rechts':((210,420,120),26,.46),'Querruder_links':((210,-420,120),-26,.46),'Prop':((-460,0,0),70,.5),'Spinner':((-560,-30,0),30,.54),'Servo1':((330,170,0),30,.36),'Servo-1':((330,-170,0),-30,.36)}
ORT={n:(o.location.copy(),) for n,o in T.items()};MI={}
for n,o in T.items():
    if o.type=='MESH' and len(o.data.vertices):c=sum((Vector(q) for q in o.bound_box),Vector())/8;MI[n]=c
def weich(t):t=max(0,min(1,t));return t*t*t*(t*(t*6-15)+10)
Q={}
for n,o in T.items():
    q=bpy.data.objects.new('H_'+n,None);s.collection.objects.link(q);q.parent=k;q.location=o.location+MI[n] if o.rotation_mode!='AXIS_ANGLE' else o.location+MI[n];o.parent=q;o.location=o.location-q.location;Q[n]=(q,q.location.copy())
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;s.render.resolution_x=B;s.render.resolution_y=H;s.cycles.samples=SPP;s.cycles.adaptive_threshold=.05;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
cam=None
for i in nr:
    t=i/FPS;f=f'{ziel}/{i:04d}.jpg'
    if os.path.exists(f) and os.path.getsize(f)>9000:continue
    for n,(q,o0) in Q.items():
        (dx,dy,dz),dr,a=V[n];e=1-weich((t/2.35-a*.62)/(1-.62*.54));q.location=o0+Vector((dx,dy,dz))*SK*e;q.rotation_euler=(0,0,math.radians(dr)*e)
    h=weich((t-2.35)/1.3);w.location=(0,0,2.3*h);w.rotation_mode='XYZ';w.rotation_euler=(math.radians(7*h),math.radians(6*h),math.radians(-40-6*t));T['Prop'].rotation_euler=(.4+max(0,t-2.2)**2*14,0,0)
    if cam:bpy.data.objects.remove(cam)
    z=Vector((-2.6,.1,0));cam=kamera(z+Vector((.0,-4.6,20.6-.5*t)),z,42)
    s.render.filepath=f'{ziel}/t{i:04d}.jpg';t0=time.time();bpy.ops.render.render(write_still=True);os.replace(f'{ziel}/t{i:04d}.jpg',f);print('BILD',i,round(time.time()-t0,1),flush=True)
