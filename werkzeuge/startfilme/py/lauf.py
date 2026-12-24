"""Eine Einstellung rechnen: blender -b --factory-startup --python lauf.py -- einstellung breite höhe spp bilder [tempo]
   bilder: 0-89, 0-89:2 (jedes zweite) oder 0,5,9. Fertige Bilder werden übersprungen, ein Abbruch schadet also nicht."""
import sys,os,time,importlib
HIER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HIER)
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
name,B,H,SPP,wa=arg[0],int(arg[1]),int(arg[2]),int(arg[3]),arg[4]
def liste(w):
    o=[]
    for t in w.split(','):
        t,_,s=t.partition(':');a,_,b=t.partition('-');o+=list(range(int(a),int(b or a)+1,int(s or 1)))
    return o
import bpy
AUS=os.environ.get('AUS') or os.path.join(HIER,'..','out',name);os.makedirs(AUS,exist_ok=True)
import szenen
try:import szenen_seite
except ImportError as ex:print('ohne Seite',ex)
try:import szenen_blatt
except ImportError as ex:print('ohne Blatt',ex)
t0=time.time();s,setz,info=szenen.BAU[name]();r=s.render
if os.environ.get('SCHIEB'):s.camera.data.shift_y=float(os.environ['SCHIEB'])      # Bildausschnitt verschieben, ohne die Perspektive zu ändern
r.resolution_x=B;r.resolution_y=H;r.resolution_percentage=100;s.cycles.samples=SPP;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=info.get('schwelle',.04)
form=os.environ.get('FORMAT') or info.get('format');endung='exr' if form=='exr' else 'png' if info.get('alpha') or form=='png16' else 'jpg'
if endung=='jpg':r.image_settings.file_format='JPEG';r.image_settings.quality=97
elif endung=='exr':r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.exr_codec='DWAA'
elif form=='png16':r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.compression=10
else:r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.compression=15
print('AUFBAU',name,round(time.time()-t0,1),'s',s.cycles.device,flush=True)
beweg=info.get('beweg') or []
def schluessel(i):
    """Bewegungsunschärfe: Lage zu diesem und zum nächsten Bild als Schlüssel setzen"""
    for o in beweg:o.animation_data_clear()
    for k in (i+1,i):
        setz(k)
        for o in beweg:
            o.keyframe_insert('location',frame=k);o.keyframe_insert({'QUATERNION':'rotation_quaternion','AXIS_ANGLE':'rotation_axis_angle'}.get(o.rotation_mode,'rotation_euler'),frame=k)
    for o in beweg:
        a=o.animation_data.action
        try:F=a.fcurves
        except AttributeError:F=[f for l in a.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves]
        for f in F:
            for p in f.keyframe_points:p.interpolation='LINEAR'
    r.use_motion_blur=True;r.motion_blur_shutter=info.get('blende',.5);r.motion_blur_position='START';s.frame_set(i)
if info.get('anker') is not None and len(info['anker']):
    import json
    from bpy_extras.object_utils import world_to_camera_view as w2c
    J={}
    for i in range(info.get('n',200)):
        setz(i);bpy.context.view_layer.update();J[i]={k:[round(v,5) for v in w2c(s,s.camera,p() if callable(p) else p)][:2] for k,p in info['anker'].items()}
    json.dump(J,open(os.path.join(AUS,'anker.json'),'w'))
n=0;ta=time.time()
for i in liste(wa):
    f=os.path.join(AUS,f'{i:04d}.{endung}')
    if os.path.exists(f) and os.path.getsize(f)>4000:continue
    if os.path.exists(os.path.join(HIER,'..','halt')):print('HALT',name,i,flush=True);sys.exit(9)
    if beweg:schluessel(i)
    else:setz(i)
    r.filepath=os.path.join(AUS,f't{i:04d}.{endung}');t1=time.time();bpy.ops.render.render(write_still=True);os.replace(r.filepath,f);n+=1;print('BILD',name,i,round(time.time()-t1,2),flush=True)
print('FERTIG',name,n,'Bilder',round(time.time()-ta,1),'s',flush=True)
# Übersicht zum Ansehen: KONTAKT=datei.jpg,breite,spalten
if os.environ.get('KONTAKT'):
    import numpy as np
    z,b,sp=os.environ['KONTAKT'].split(',');b,sp=int(b),int(sp);h=b*H//B;K=[]
    for i in liste(wa):
        im=bpy.data.images.load(os.path.join(AUS,f'{i:04d}.{endung}'));im.scale(b,h);p=np.empty(b*h*4,np.float32);im.pixels.foreach_get(p);K.append(p.reshape(h,b,4))
    while len(K)%sp:K.append(np.zeros_like(K[0]))
    M=np.vstack([np.hstack(K[r*sp:r*sp+sp]) for r in reversed(range(len(K)//sp))]);M[...,3]=1
    o=bpy.data.images.new('kontakt',M.shape[1],M.shape[0]);o.pixels.foreach_set(M.ravel());o.filepath_raw=os.path.join(HIER,'..',z);o.file_format='JPEG';o.save()
