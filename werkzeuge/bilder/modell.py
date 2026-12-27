"""Alle sechs Modelle für die Fotos: Netze, Werkstoffe, Ruder, Luftschrauben"""
import sys,re;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from szene import *
CFG={
 'busch':dict(pivot=(300,0,40),ctl=r'^(Querruder|Hoehenruder|Seitenruder)',mat={'Motor':'motor','Rad_R':'dunkel','Rad_L':'dunkel'},duenn=r'^(Fluegel|HLW|SLW)',git=(46,2.0),prop=[(152,-17,0,0,1)],spin=0,
   schar={'Querruder_R':((373.5,0,108),(0,1,0)),'Querruder_L':((373.5,0,108),(0,1,0)),'Hoehenruder_R':((815,0,40),(0,1,0)),'Hoehenruder_L':((815,0,40),(0,1,0)),'Seitenruder':((815,0,0),(0,0,1))},vz=dict(Querruder_R=('a',-1),Querruder_L=('a',1),Hoehenruder_R=('e',-1),Hoehenruder_L=('e',-1),Seitenruder=('r',-1))),
 'f2':dict(pivot=(610,0,0),ctl=r'^(QR|HR)_',mat={'Motor':'motor','Spinner':'dunkel','Schiene_R':'dunkel','Schiene_L':'dunkel','Haube_Glas_Druck':'glas'},duenn=r'^(W1|W2|HLW)',git=(34,1.8),prop=[(101.6,1124,0,0,-1)],spin=0,
   schar={'QR_R':((765.13,160,-.83),(.1574,.9875,-.009)),'QR_L':((765.13,-160,-.83),(-.1574,.9875,.009)),'HR_R':((993.74,52,-6),(.4838,.8752,0)),'HR_L':((993.74,-52,-6),(-.4838,.8752,0))},vz=dict(QR_R=('a',-1),QR_L=('a',1),HR_R=('e',-1),HR_L=('e',-1))),
 'c160':dict(pivot=(470,0,35),ctl=r'^(Querruder|Hoehenruder|Seitenruder|Riegel)',mat={'Motor_R':'motor','Motor_L':'motor','Regler_R':'dunkel','Regler_L':'dunkel','Servo_Quer_R':'dunkel','Servo_Quer_L':'dunkel','Servo_Hoehe':'dunkel','Servo_Seite':'dunkel','Servo_Heckklappe':'dunkel','Empfaenger':'dunkel','Akku':'dunkel'},duenn=r'^(Fluegel_[MAB]|HLW|SLW)',git=None,prop=[(101.6,299.5,180,45,1),(101.6,299.5,-180,45,1)],spin=1,
   schar={'Heckklappe':((706.67,0,-35.33),(0,1,0)),'Hoehenruder_L':((981.33,-60,42.67),(0,1,0)),'Hoehenruder_R':((981.33,60,42.67),(0,1,0)),'Querruder_L':((535,-488,81.3),(.0022,.99954,-.0303)),'Querruder_R':((535,488,81.3),(.0022,.99954,.0303)),'Seitenruder':((985.07,0,56.67),(.3098,0,.9508))},vz=dict(Querruder_R=('a',-1),Querruder_L=('a',1),Hoehenruder_R=('e',-1),Hoehenruder_L=('e',-1),Seitenruder=('r',-1),Heckklappe=('k',1))),
 'vl3':dict(pivot=(330,0,0),ctl=r'^(Querruder|Hoehenruder|Seitenruder)',mat={'Motor':'motor','Spinner':'gelb','Haube':'glas','Akku':'dunkel','Regler':'dunkel','Empfaenger':'dunkel','Servo_Hoehe':'dunkel','Servo_Seite':'dunkel','Servo_Quer_R':'dunkel','Servo_Quer_L':'dunkel'},duenn=r'^(Fluegel_\d|HLW|SLW)',git=(38,1.8),prop=[(114.3,30,0,0,1)],spin=0,
   schar={'Querruder_R':((393.35,484.07,-18.05),(-.0563,.9967,.058)),'Querruder_L':((393.35,-484.07,-18.05),(.0563,.9967,-.058)),'Hoehenruder_R':((836,105,5.41),(0,1,-.0047)),'Hoehenruder_L':((836,-105,5.41),(0,1,.0047)),'Seitenruder':((831.67,-4.43,100.75),(.3465,.0183,.9379))},vz=dict(Querruder_R=('a',-1),Querruder_L=('a',1),Hoehenruder_R=('e',-1),Hoehenruder_L=('e',-1),Seitenruder=('r',-1))),
 'vektor64':dict(pivot=(410,0,-5),ctl=r'^(Querruder|Hoehenruder|Seitenruder|Riegel)',mat={'Haube':'dunkel','Impeller':'dunkel','Rotor':'motor'},duenn=r'^(Fluegel_|HLW|SLW)',git=(38,1.8),prop=[],spin=0,
   schar={'Querruder_R':((467.98,224,-29.8),(.16588,.98613,-.00629)),'Querruder_L':((467.98,-224,-29.8),(-.16588,.98613,.00629)),'Seitenruder':((771.76,0,56),(.3821,0,.9241)),**{'Hoehenruder_'+n:((818.68,0,31.28),(0,1,0)) for n in ('innen_R','innen_L','aussen_R','aussen_L')}},vz=dict(Querruder_R=('a',-1),Querruder_L=('a',1),Seitenruder=('r',-1),**{'Hoehenruder_'+n:('e',-1) for n in ('innen_R','innen_L','aussen_R','aussen_L')})),
 'vektor7':dict(pivot=(406,0,-5),ctl=r'^(Querruder|Hoehenruder|Seitenruder|Riegel)',mat={'Haube':'dunkel','Kufe_R':'dunkel','Kufe_L':'dunkel','Impeller':'dunkel','Rotor':'motor','CFK_Rohr':'dunkel','Akku':'dunkel','Regler':'dunkel','Empfaenger':'dunkel','Servo_Hoehe':'dunkel','Servo_Seite':'dunkel','Servo_Quer_R':'dunkel','Servo_Quer_L':'dunkel'},duenn=r'^(Fluegel_|HLW|SLW)',git=(38,1.8),prop=[],spin=0,
   schar={'Querruder_R':((471.32,201.5,-29.39),(.17363,.98481,-.00228)),'Querruder_L':((471.32,-201.5,-29.39),(-.17363,.98481,.00228)),'Seitenruder':((770.96,0,56),(.36597,0,.93063)),**{'Hoehenruder_'+n:((817.88,0,31.28),(0,1,0)) for n in ('innen_R','innen_L','aussen_R','aussen_L')}},vz=dict(Querruder_R=('a',-1),Querruder_L=('a',1),Seitenruder=('r',-1),**{'Hoehenruder_'+n:('e',-1) for n in ('innen_R','innen_L','aussen_R','aussen_L')}))}
def modell(mid,glut=.4,stehend=False,scheiben=True):
    M=stoffe(glut);M['glas']=stoff('glas',(.012,.014,.018),.06)
    if mid=='bf1':
        w,k,T=bf1(M)
        if scheiben and not stehend:scheibe(76,k,T).rotation_euler=(.7,0,0)
        return w,k,T
    c=CFG[mid]
    if c['git']:M['weiss']=pla('w2',(.84,.84,.81),glut,.42,1,c['git'],.8,.02,(1,.8,.55));M['gelb']=pla('g2',(.95,.56,.015),glut*.8,.42,1,c['git'],.8,.02,(1,.72,.2))
    else:M['weiss']=pla('w2',(.84,.84,.81),glut*.4,.42,1,None,.8,.02,(1,.8,.55));M['gelb']=pla('g2',(.95,.56,.015),glut*.4,.42,1,None,.8,.02,(1,.72,.2))
    w=bpy.data.objects.new(mid,None);bpy.context.scene.collection.objects.link(w);k=bpy.data.objects.new('K',None);bpy.context.scene.collection.objects.link(k);k.parent=w;k.location=-Vector(c['pivot'])*SK;T={}
    for n,(P,F) in laden(mid).items():
        m=M[c['mat'][n]] if n in c['mat'] else M['gelb'] if re.match(c['ctl'],n) else M['weiss'] if re.match(c['duenn'],n) and 'verbinder' not in n else M['rumpf']
        o=objekt(n,P,F,m,28);o.parent=k;T[n]=o
        if n in c['schar']:drehteil(o,*c['schar'][n])
    T['_m']=M;T['_cfg']=c
    for i,(r,x,y,z,vor) in enumerate(c['prop']):
        if stehend or not scheiben:
            p=propeller(r,M['dunkel']);p.parent=k;p.location=(x*SK,y*SK,z*SK);p.rotation_mode='XYZ';p.rotation_euler=(.6+i*.5,0,0);T['Prop%d'%i]=p
        else:
            t={'Prop':propeller(r,M['dunkel'])};d=scheibe(r,k,t);d.location=(x*SK,y*SK,z*SK);d.rotation_euler=(.6+i*.9,0,0);t['Prop'].parent=k
            for q in bpy.data.objects:
                if q.name.startswith('Nabe') and q.parent==k and not q.get('ok'):q.location=(x*SK,y*SK,z*SK);q['ok']=1
            T['Scheibe%d'%i]=d
        if c['spin']:
            import bmesh
            bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=36,radius1=14*SK,radius2=2*SK,depth=26*SK,matrix=Matrix.Translation((-14*SK,0,0))@Matrix.Rotation(-math.pi/2,4,'Y'));me=bpy.data.meshes.new('Sp');bm.to_mesh(me);bm.free()
            for q in me.polygons:q.use_smooth=len(q.vertices)==4
            me.materials.append(M['dunkel']);o=bpy.data.objects.new('Sp',me);bpy.context.scene.collection.objects.link(o);o.parent=k;o.location=(x*SK,y*SK,z*SK)
    return w,k,T
def stellung(mid,T,a=0,e=0,r=0,k=0):
    if mid=='bf1':return ruder(T,a,e,r)
    c=CFG[mid];v=dict(a=a,e=e,r=r,k=k)
    for n,(w,s) in c['vz'].items():T[n].rotation_axis_angle=(s*v[w],*c['schar'][n][1])
