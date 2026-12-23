"""oben.py ziel px/mm spp modell,.. : Draufsicht im gemeinsamen Maßstab, durchsichtiger Grund mit weichem Schatten"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from tisch import *
ziel,q,SPP=sys.argv[1],float(sys.argv[2]),int(sys.argv[3])
for mid in sys.argv[4].split(','):
    s=leer();studio(s,.42,.05,'AgX - Medium High Contrast');w,k,T=modell(mid,.0001,stehend=True)
    # Nase nach oben im Bild: Modell -x -> Blender +y
    w.rotation_mode='XYZ';w.rotation_euler=(0,0,-math.pi/2);bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for n,o in T.items() if hasattr(o,'bound_box') and not str(n).startswith(('Prop','_')) and o.type=='MESH' and not o.hide_render for c in o.bound_box];x0,x1=min(p.x for p in pts),max(p.x for p in pts);y0,y1=min(p.y for p in pts),max(p.y for p in pts);z0=min(p.z for p in pts)
    rand=.75;B,H=(x1-x0)+2*rand,(y1-y0)+2*rand;g=grund(80);g.location=(0,0,z0-.06)
    lampe((-5,5,15),(0,0,0),(4,4),(1,.98,.95),3300);lampe((8,-3,7),(0,0,0),(4,4),(.86,.92,1),520)
    c=bpy.data.cameras.new('K');c.type='ORTHO';c.ortho_scale=max(B,H);o=bpy.data.objects.new('K',c);s.collection.objects.link(o);s.camera=o;o.location=((x0+x1)/2,(y0+y1)/2,30);o.rotation_euler=(0,0,0)
    W,Hp=int(round(B*100*q)),int(round(H*100*q));s.cycles.adaptive_threshold=.03;bild(f'{ziel}/{mid}.png',W,Hp,SPP);print('MASS',mid,W,Hp,round(B*100))
