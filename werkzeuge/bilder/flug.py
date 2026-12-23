"""Einstellung A: Vorbeiflug im Gegenlicht. flug.py ziel breite höhe spp bild,bild,…|a-b [hoch]"""
import sys,os;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from szene import *
ziel,B,Hh,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);wa=sys.argv[5];hoch='hoch' in sys.argv
N=144;FPS=30
nr=[int(v) for v in wa.split(',')] if ',' in wa or '-' not in wa else list(range(int(wa.split('-')[0]),int(wa.split('-')[1])+1))
s=leer();sun=spiel((-.8106,.2001,-.5504));himmel2(s,'felder',.8,.75);sonne(sun,(1,.58,.28),23,.6);film(s,-.22)
w,k,T=bf1(stoffe(.46));D=scheibe(76,k,T);r=rund(sun)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;s.render.resolution_x=B;s.render.resolution_y=Hh;s.cycles.samples=SPP;s.cycles.adaptive_threshold=.05
def mix(a,b,t):return a+(b-a)*t
def weich(t):t=max(0,min(1,t));return t*t*(3-2*t)
def wackel(t,p):return math.sin(t*2.1+p)*.5+math.sin(t*3.7+p*2.3)*.3+math.sin(t*6.3+p*1.7)*.12
cam=None
for i in nr:
    t=i/FPS;u=i/(N-1);ca=mix(177,200,u)+wackel(t,.4)*.25;ce=mix(-9,-4,weich(u));cd=mix(16.5,15.0 if hoch else 14.2,weich(u))
    roll=mix(46,24,weich((u-.18)/.82))+wackel(t,2)*1.6;pitch=mix(3,8,weich(u))+wackel(t,1)*.5
    lage(w,r(138,pitch),math.radians(roll));ruder(T,mix(-.02,.2,weich((u-.12)/.35))*(1-weich((u-.7)/.3))+wackel(t,3)*.02,.06+.05*weich(u)+wackel(t,4)*.015)
    D.rotation_euler=(-t*2*math.pi*1.7,0,0)
    if cam:bpy.data.objects.remove(cam)
    p=r(ca,ce,cd);mm=42
    if hoch: off,el,mm=(mix(1.4,-1.9,u),-ce-4.6,36.5) # schwenkt mit, damit das Flugzeug im schmalen Bild ganz bleibt
    else: off,el=(mix(6.6,5.0,u),-ce-mix(3.2,2.4,u))
    cam=kamera(p,p+r(ca-180+off+wackel(t,5)*.12,el+wackel(t,6)*.12,10),mm)
    if hoch:cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=30
    f=f'{ziel}/{i:04d}.jpg';
    if os.path.exists(f) and os.path.getsize(f)>9000: continue
    s.render.filepath=ziel+f'/t{i:04d}.jpg';t0=__import__('time').time();bpy.ops.render.render(write_still=True);os.replace(ziel+f'/t{i:04d}.jpg',f);print('BILD',i,round(__import__('time').time()-t0,1),flush=True)
