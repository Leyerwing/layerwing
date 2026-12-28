"""Druckplatte und die fünf Belegungen des BF1 (Version 3.5)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tisch import *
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
    W=M['weiss']
    def echt(*w):
        """Teile genau wie im Bambu-Projekt, Lage aus dem privaten Netz data/bf1-platten.json (Namen "Platte|Teil|Stück"). Es liegt nicht in diesem Verzeichnis"""
        for n,(P,F) in laden('bf1-platten').items():
            if int(n.split('|')[0])==nr and (not w or any(q in n for q in w)):objekt('P'+n,P,F,W,30)
    if nr==1:leg('Rumpf_vorne',W,NASE_UNTEN,(0,0),205);echt('Akkuplatte')      # Rumpf für das Bild gedreht, damit man ins Akkufach sieht
    if nr==2:leg('Rumpf_hinten_VLeitwerk',W,HECK_UNTEN,(0,0),12)
    if nr==3:
        for n,A,o in (('Fluegel_links',WURZEL_L,(18,70)),('Fluegel_Mitte',WURZEL_R,(0,4)),('Fluegel_rechts',WURZEL_R,(-18,-62))):leg(n,W,A,o,16)
    if nr in (4,5):echt()
