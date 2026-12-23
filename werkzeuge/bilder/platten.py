"""platten.py ziel größe spp nr[,nr] : die fünf Druckplatten des BF1 mit ihren Teilen in Druckausrichtung"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from tisch import *
ziel,G,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def platte():
    m=bpy.data.materials.new('pei');n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(.17,.17,.18,1);b.inputs['Roughness'].default_value=.46
    tc=n.new('ShaderNodeTexCoord');no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=260;l.new(tc.outputs['Object'],no.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0012;l.new(no.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal'])
    bm=bmesh.new();r=9;c=128
    def ecke(cx,cy,a0):return [((cx+r*math.cos(math.radians(a0+i*15))),(cy+r*math.sin(math.radians(a0+i*15)))) for i in range(7)]
    u=ecke(c-r,c-r,0)+ecke(-c+r,c-r,90)+ecke(-c+r,-c+r,180)+[(-46,-c),(-38,-c-13),(38,-c-13),(46,-c)]+ecke(c-r,-c+r,270)
    f=bm.faces.new([bm.verts.new((x*SK,y*SK,-1.6*SK)) for x,y in u]);e=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,1.6*SK));bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('Platte');bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new('Platte',me);bpy.context.scene.collection.objects.link(o)
    li=stoff('linie',(.36,.36,.36),.5)
    for i in range(-4,5):
        for q in (0,1):
            g=(236,.35,.05) if q==0 else (.35,236,.05);kiste((0,i*28) if q==0 else (i*28,0),g,li,0,0,0)
    ge=stoff('ecke',(.90,.55,.012),.5)
    for sx in (1,-1):
        for sy in (1,-1):kiste((sx*108,sy*117),(18,1.6,.08),ge,0);kiste((sx*117,sy*108),(1.6,18,.08),ge,0)
def teile(nr,M):
    W=Y=M['weiss']
    if nr==1:leg('Rumpf_vorne',W,NASE_UNTEN,(0,0),205)
    if nr==2:leg('Rumpf_hinten_VLeitwerk',W,HECK_UNTEN,(0,0),12)
    if nr==3:
        for n,A,o in (('Fluegel_links',WURZEL_L,(18,70)),('Fluegel_Mitte',WURZEL_R,(0,4)),('Fluegel_rechts',WURZEL_R,(-18,-62))):leg(n,W,A,o,16)
    if nr==4:
        leg('Haube',W,HECK_UNTEN,(74,58),200)
        for i,n in enumerate(('Holmverbinder_rechts','Holmverbinder_links')):leg(n,W,SEITE,(-18+i*22,34-i*20),-32 if i==0 else 148)
        leg('Ruder_rechts',Y,LIEGT,(-70,-44),-34,(-35,'X'));leg('Ruder_links',Y,LIEGT,(-34,-72),-34,(35,'X'))
        for i,n in enumerate(('Raststift_rechts','Raststift_links')):leg(n,W,SEITE,(10+i*14,92),0)
        for i in range(4):kiste((44+(i%2)*24,-64-(i//2)*13),(18,8,1.6),W,.5,-32)
        for i in range(2):kiste((92,-10-i*16),(12,9,4),Y,.6,-32)
    if nr==5:
        leg('Querruder_rechts',Y,WURZEL_R,(30,44),24);leg('Querruder_links',Y,WURZEL_L,(58,-6),24)
        for i in range(20):kiste((-104+(i%4)*24,74-(i//4)*20),(20,12,.7),W,.2,0)
for nr in [int(v) for v in sys.argv[4].split(',')]:
    s=leer();studio(s,.16,.35);M=stoffe2();platte();teile(nr,M);grund()
    lampe((-3.4,-2.2,5.2),(0,0,.8),(2.6,2.6),(1,.97,.92),330);lampe((3.6,2.8,3.2),(0,0,.8),(1.4,2.4),(1,.80,.52),190);lampe((-3.5,3.4,2.4),(0,0,1),(1,2),(.72,.84,1),80)
    kamera((-4.2,-7.9,5.7),(0,-.05,.98),92);s.cycles.adaptive_threshold=.025;bild(f'{ziel}/platte-{nr}.png',G,G,SPP)
