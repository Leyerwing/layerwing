"""Modellnetze der Startseite (data/*.json) nach Blender holen. Einheit: 1 Blender-Meter = 100 mm."""
import sys,json,base64,zlib,numpy as np,bpy,math
from mathutils import Matrix,Vector
DATA=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','data','')
SK=.01
def laden(mid):
    X=json.load(open(DATA+mid+'.json'));raw=base64.b64decode(X['d'])
    try: buf=zlib.decompress(raw)
    except zlib.error: buf=zlib.decompress(raw,-15)
    at=0;T={}
    for h in X['h']:
        name,nv,nt=h[0],h[1],h[2];ne=h[3] if len(h)>3 else 0
        P=np.frombuffer(buf,np.int16,nv*3,at).reshape(-1,3).astype(np.float64)*X['q'];at+=nv*6
        F=np.frombuffer(buf,np.uint16,nt*3,at).reshape(-1,3).astype(np.int32);at+=nt*6;at+=ne*4
        a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]
        if np.einsum('ij,ij->i',a,np.cross(b,c)).sum()<0: F=F[:,[0,2,1]]
        T[name]=(P,F)
    return T
def objekt(name,P,F,mat,smooth=30):
    me=bpy.data.meshes.new(name);me.from_pydata((P*SK).tolist(),[],F.tolist());me.update()
    # doppelte Punkte verschmelzen, damit weiche Normalen möglich sind
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004)
    for e in bm.edges:
        e.smooth=not(len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(smooth))
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if mat:me.materials.append(mat)
    return o
def geraet(s):
    """Grafikkarte nehmen, wenn es eine gibt, sonst Prozessor. Gilt nur für diesen Hintergrundlauf, es wird nichts gespeichert"""
    s.cycles.device='CPU';p=bpy.context.preferences.addons['cycles'].preferences
    for art in dict(darwin=('METAL',),win32=('OPTIX','CUDA','HIP')).get(sys.platform,()):
        try:p.compute_device_type=art
        except TypeError:continue
        p.get_devices();D=[d for d in p.devices if d.type==art]
        if D:
            for d in p.devices:d.use=d.type==art
            s.cycles.device='GPU'
            try:s.cycles.denoising_use_gpu=True
            except Exception:pass
            return
def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';geraet(s);s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [l.name for l in type(s.view_settings).bl_rna.properties['look'].enum_items] else 'None'
    s.world=bpy.data.worlds.new('W');s.world.use_nodes=True
    s.render.threads_mode='AUTO';s.render.use_persistent_data=True
    return s
