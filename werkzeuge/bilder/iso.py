"""iso.py ziel größe spp : die drei Flügelteile auf der Platte in paralleler Ansicht, 400 x 400 mm im Bild, für den gezeichneten Bauraum"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from tisch import *
ziel,G,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);s=leer();studio(s,.30,.05);M=stoffe2(.02);W=M['weiss']
for n,A,o in (('Fluegel_links',WURZEL_L,(16,58)),('Fluegel_Mitte',WURZEL_R,(0,0)),('Fluegel_rechts',WURZEL_R,(-16,-58))):leg(n,W,A,o,16)
al,el=math.radians(-118),math.radians(20);d=Vector((math.cos(el)*math.cos(al),math.cos(el)*math.sin(al),math.sin(el)));hoch=Vector((-math.sin(el)*math.cos(al),-math.sin(el)*math.sin(al),math.cos(el)))
c=bpy.data.cameras.new('K');c.type='ORTHO';c.ortho_scale=4.0;o=bpy.data.objects.new('K',c);s.collection.objects.link(o);s.camera=o;o.location=d*30+hoch*1.3;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y')
lampe((-5,-2.5,6),(0,0,1),(2.6,2.6),(1,.98,.95),700);lampe((4,-5,3),(0,0,1),(3,3),(.88,.93,1),190)
s.cycles.adaptive_threshold=.03;bild(f'{ziel}/fluegel-iso.png',G,G,SPP)
