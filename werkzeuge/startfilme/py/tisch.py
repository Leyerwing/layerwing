"""Gemeinsames für Druckplatten, Auslage und Draufsichten: Druckausrichtung, Tischlicht, Schattenfänger, durchsichtiger Grund"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from modell import *
import bmesh
def stoffe2(durch=.12):
    k=dict(weiss=pla('w',(.86,.86,.84),durch,.40,None,None),gelb=pla('g',(.93,.54,.014),durch*.8,.40,None,None),motor=stoff('motor',(.035,.035,.04),.3,.85),dunkel=stoff('dunkel',(.012,.012,.014),.32))
    return k
def dreh4(a,b,c):      # Zeilen: Blender-Achsen aus Modellachsen
    return Matrix(((*a,0),(*b,0),(*c,0),(0,0,0,1)))
NASE_UNTEN=dreh4((0,1,0),(0,0,1),(1,0,0));HECK_UNTEN=dreh4((0,1,0),(0,0,-1),(-1,0,0));WURZEL_R=dreh4((1,0,0),(0,0,-1),(0,1,0));WURZEL_L=dreh4((1,0,0),(0,0,1),(0,-1,0));SEITE=dreh4((0,1,0),(0,0,1),(1,0,0));LIEGT=dreh4((1,0,0),(0,1,0),(0,0,1))
NETZ=laden('bf1')
def leg(name,mat,M,ort,dreh=0,neig=None,unten=0.,glatt=30):
    """Teil mit der Drehung M auf den Tisch legen: Mitte der Grundfläche nach ort (mm), Unterkante auf unten"""
    P,F=NETZ[name];R=np.array([[M[i][j] for j in range(3)] for i in range(3)])
    if neig:
        a,ax=neig;q=Matrix.Rotation(math.radians(a),3,ax);R=R@np.array([[q[i][j] for j in range(3)] for i in range(3)])
    Q=P@R.T;w=math.radians(dreh);D=np.array([[math.cos(w),-math.sin(w),0],[math.sin(w),math.cos(w),0],[0,0,1]]);Q=Q@D.T;lo,hi=Q.min(0),Q.max(0);Q=Q-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])+np.array([*ort,unten])
    return objekt(name,Q,F,mat,glatt)
def kiste(ort,g,mat,r=1.,dreh=0,unten=0,name='K'):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((g[0]*SK,g[1]*SK,g[2]*SK,1)))
    if r:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,min(g)*.45)*SK,segments=3,affect='EDGES',profile=.5)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.location=(ort[0]*SK,ort[1]*SK,(unten+g[2]/2)*SK);o.rotation_euler=(0,0,math.radians(dreh));return o
def rohr(pts,r,mat,name='R'):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r*SK;c.bevel_resolution=4;c.use_fill_caps=True;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(q[0]*SK,q[1]*SK,q[2]*SK,1)
    c.materials.append(mat);o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);return o
def zyl(ort,r,h,mat,unten=0,seg=48,liegend=None,name='Z'):
    bm=bmesh.new();M=Matrix.Identity(4) if liegend is None else Matrix.Rotation(math.radians(liegend),4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')
    bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r*SK,radius2=r*SK,depth=h*SK,matrix=M);ed=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>1.2];bmesh.ops.bevel(bm,geom=ed,offset=min(r,h)*.09*SK,segments=2,affect='EDGES',profile=.5)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=len(p.vertices)<12
    me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.location=(ort[0]*SK,ort[1]*SK,(unten+(h/2 if liegend is None else r))*SK);return o
def lampe(p,z,g,rgb,kraft):
    La=bpy.data.lights.new('F','AREA');La.shape='RECTANGLE';La.size,La.size_y=g;La.color=rgb;La.energy=kraft;o=bpy.data.objects.new('F',La);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(p)-Vector(z)).to_track_quat('Z','Y');return o
def grund(gr=60,schatten=True):
    bpy.ops.mesh.primitive_plane_add(size=gr,location=(0,0,0));o=bpy.context.object;o.is_shadow_catcher=schatten;return o
def studio(s,umgebung=.22,exp=0,look='AgX - Medium High Contrast'):
    s.render.film_transparent=True;w=s.world.node_tree.nodes;b=w['Background'] if 'Background' in w else w.new('ShaderNodeBackground');b.inputs[0].default_value=(.9,.95,1,1);b.inputs[1].default_value=umgebung
    if 'World Output' in w:s.world.node_tree.links.new(b.outputs[0],w['World Output'].inputs[0])
    film(s,exp,look);s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
import numpy as np
