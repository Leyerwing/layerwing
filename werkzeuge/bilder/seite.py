"""seite.py ziel breite spp : BF1 von der Seite, Nase links, 640 x 240 mm im Bild"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from tisch import *
ziel,B,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);s=leer();studio(s,.30,.25);w,k,T=modell('bf1',.02,stehend=True)
w.location=(0,0,0);k.location=(0,0,0);T['Prop'].rotation_mode='XYZ';T['Prop'].rotation_euler=(1.35,0,0)
c=bpy.data.cameras.new('K');c.type='ORTHO';c.ortho_scale=6.4;o=bpy.data.objects.new('K',c);s.collection.objects.link(o);s.camera=o;o.location=((-95+320)*SK,-30,30*SK);o.rotation_euler=(math.pi/2,0,0)
lampe((-1,-6,7),(2,0,0),(5,2),(1,.98,.95),1500);lampe((8,-4,2),(3,0,0),(2,3),(1,.78,.5),420);lampe((2,5,4),(2,0,0),(6,1.2),(.8,.9,1),700)
s.cycles.adaptive_threshold=.03;bild(f'{ziel}/seite.png',B,int(B*240/640),SPP)
