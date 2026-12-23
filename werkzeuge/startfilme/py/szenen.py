"""Alle Einstellungen der Reels. Jede Funktion baut die Szene und gibt (Szene, setz(i), Angaben) zurück"""
import sys,os,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tisch import *
from mathutils import Quaternion
BAU={}
def einstellung(f):
    """Fliegt eine Einstellung über die neue Landschaft, wandern Kamera und Flugzeug gemeinsam darüber hinweg"""
    def g():
        LAND_[0]=None;s,setz,info=f()
        if not LAND_[0]:return s,setz,info
        ri,v,vs=LAND_[0];w=bpy.data.objects['BF1'];bpy.context.view_layer.update();import landschaft as LS;c=rund(LS.SUN_[0])(ri,0)*v;s.camera.data.clip_end=60000;an=[o for o in (w,s.camera)];info=dict(info);info.setdefault('schwelle',.03);info['format']='exr'
        def neu(i):
            w.location=(0,0,0);setz(i);q=c*(i/30-2.)+Vector((vs[0],vs[1],0))
            for o in an:o.location=o.location+q
        return s,neu,info
    g.__name__=f.__name__;g.__doc__=f.__doc__;BAU[f.__name__]=g;return g
def mix(a,b,t):return a+(b-a)*t
def kl(t):return max(0.,min(1.,t))
def weich(t):t=kl(t);return t*t*(3-2*t)
def weich5(t):t=kl(t);return t*t*t*(t*(t*6-15)+10)
def raus(t,p=3):return 1-(1-kl(t))**p
def wackel(t,p):return math.sin(t*2.1+p)*.5+math.sin(t*3.7+p*2.3)*.3+math.sin(t*6.3+p*1.7)*.12
SONNE={'felder':(-.8106,.2001,-.5504),'kueste':(-.9447,.2083,-.2533),'traeger':(-.9391,.1998,-.2797),'alpen':(.0846,.2334,.9687),'wueste':(.3303,.2588,.9077)}
class Kam:
    """Eine Kamera, die je Bild neu gestellt wird"""
    def __init__(k,s,mm=50,blende=0,hoch=36):
        c=bpy.data.cameras.new('K');c.sensor_fit='VERTICAL';c.sensor_height=hoch;c.lens=mm;c.clip_start=.01;c.clip_end=3000;k.o=bpy.data.objects.new('K',c);s.collection.objects.link(k.o);s.camera=k.o;k.o.rotation_mode='QUATERNION'
        if blende:c.dof.use_dof=True;c.dof.aperture_fstop=blende
    def __call__(k,p,z,mm=None,roll=0,fokus=None):
        p,z=Vector(p),Vector(z);k.o.location=p;q=(z-p).to_track_quat('-Z','Y')
        if roll:q=q@Quaternion((0,0,1),roll)
        if k.o.rotation_quaternion.dot(q)<0:q=-q
        k.o.rotation_quaternion=q
        if mm:k.o.data.lens=mm
        if k.o.data.dof.use_dof:k.o.data.dof.focus_distance=fokus or (z-p).length
LAND_=[None]      # Fahrt über die neue Landschaft: (Richtung zur Sonne in Grad, Tempo in m/s)
def flugszene(ort='felder',licht=.8,sicht=.75,kraft=23,exp=-.22,glut=.46,farbe=(1,.58,.28),dreh_=0.,sonne_=5.2,fahrt=(126,15.),boden=11.,ort_=(0,0),neu=True,nah=None):
    if neu:
        # scharfe Landschaft statt der weichen Rundumbilder. Belichtung und Glühen kommen in der Entwicklung dazu
        import landschaft as LS
        LS.NAHFELD[:]=nah or ([(-420.,420.),(40.,720.),.2] if ort_==(0,0) else [(ort_[0]-420.,ort_[0]+420.),(ort_[1]-110.,ort_[1]+570.),.2])
        s=leer();sun=LS.abendhimmel(s,sonne_,.10,1.,dreh_=dreh_);film(s,.0,'AgX - Medium High Contrast');c=s.cycles;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=4;c.transparent_max_bounces=8;vor=set(bpy.data.objects);LS.landschaft(s,True);land=set(bpy.data.objects)-vor;w,k,T=bf1(stoffe(.54));D=scheibe(76,k,T);flug=set(bpy.data.objects)-vor-land;c1=bpy.data.collections.new('nurFlug');c2=bpy.data.collections.new('nurLand')
        for o in flug:
            if o.type=='MESH':c1.objects.link(o)
        for o in land:
            if o.type=='MESH' and o.name in s.objects:c2.objects.link(o)
        l1=sonne(sun,(1,.66,.36),30,.53);l2=sonne(sun,(1,.66,.36),boden,.53);l1.light_linking.receiver_collection=c1;l2.light_linking.receiver_collection=c2;l1.light_linking.blocker_collection=c1;LAND_[0]=(*fahrt,ort_);return s,rund(sun),w,k,T,D
    LAND_[0]=None
    s=leer();sun=spiel(SONNE[ort]);himmel2(s,ort,licht,sicht);sonne(sun,farbe,kraft,.6);film(s,exp);w,k,T=bf1(stoffe(glut));D=scheibe(76,k,T);return s,rund(sun),w,k,T,D
@einstellung
def vorbei():
    """BF1 gegen die Sonne, zieht dicht an der Kamera vorbei (Aufhänger)"""
    s,r,w,k,T,D=flugszene();K=Kam(s,36.5*36/30);N=100
    def setz(i):
        t=i/30;u=i/(N-1);ca=mix(177,196,u)+wackel(t,.4)*.25;ce=mix(-9,-5,weich(u));cd=mix(16.8,14.6,weich(u));roll=mix(46,28,weich((u-.18)/.82))+wackel(t,2)*1.6;pitch=mix(3,8,weich(u))+wackel(t,1)*.5
        lage(w,r(138,pitch),math.radians(roll));ruder(T,mix(-.02,.2,weich((u-.12)/.35))*(1-weich((u-.7)/.3))+wackel(t,3)*.02,.06+.05*weich(u)+wackel(t,4)*.015);D.rotation_euler=(-t*2*math.pi*1.7,0,0)
        p=r(ca,ce,cd);K(p,p+r(ca-180+mix(1.4,-1.5,u)+wackel(t,5)*.12,-ce-4.6+wackel(t,6)*.12,10))
    return s,setz,{}

# ---------------------------------------------------------------- Flug
@einstellung
def frontal():
    """BF1 kommt aus der Sonne direkt auf die Kamera zu und zieht über sie hinweg (Übergang)"""
    s,r,w,k,T,D=flugszene(exp=-.1);K=Kam(s,34);N=48;d=r(4,7.5);hoch=Vector((0,0,1));quer=d.cross(hoch).normalized()
    def setz(i):
        t=i/30;D0=mix(62,-16,(i/(N-1))**1.12);P=d*D0+quer*(1.1*math.sin(t*2.2)-.5)+hoch*mix(-1.6,1.9,weich(i/40));w.location=P
        lage(w,-d+hoch*.09+quer*.05*math.sin(t*3),math.radians(mix(-24,16,weich(i/36))));ruder(T,.12*math.cos(t*4),.10);D.rotation_euler=(-t*2*math.pi*1.7,0,0)
        st=.10*math.exp(-((D0-2)/9)**2);K((0,0,0),d*10+hoch*(mix(-.9,.6,weich(i/44))+st*math.sin(t*71))+quer*(st*math.cos(t*63)))
    return s,setz,dict(beweg=[w],blende=.6)
@einstellung
def verfolgung():
    """Von schräg hinten oben, der BF1 kurvt über die Felder"""
    s,r,w,k,T,D=flugszene(sicht=.9,licht=1.0,exp=.05,fahrt=(-4,17.),ort_=(150,820));K=Kam(s,52);N=130
    def setz(i):
        t=i/30;u=i/(N-1);na=mix(-34,26,u);roll=mix(6,30,weich(u/.35))-mix(0,44,weich((u-.55)/.4))+wackel(t,1)*2;lage(w,r(na,3+wackel(t,2)),math.radians(-roll))
        ruder(T,.16*math.cos(u*7)+wackel(t,3)*.03,.10+wackel(t,4)*.02);D.rotation_euler=(-t*2*math.pi*1.7,0,0)
        ca=na+180+mix(-24,20,weich(u))+wackel(t,.4)*.5;ce=mix(24,14,weich(u))+wackel(t,2.2)*.3;p=r(ca,ce,mix(24,20.5,weich(u)));K(p,p+r(ca-180+wackel(t,5)*.2,-ce+.6+wackel(t,6)*.2,10))
    return s,setz,{}
@einstellung
def draufsicht():
    """Senkrecht von oben: Platz für das Maß der Spannweite"""
    s,r,w,k,T,D=flugszene('kueste',1.15,.9,17,.05,farbe=(1,.66,.36),sonne_=11,fahrt=(90,15.),ort_=(40,700),nah=[(-130.,210.),(560.,840.),.08]);K=Kam(s,50);N=100
    def setz(i):
        t=i/30;u=i/(N-1);lage(w,r(mix(96,84,u),2),math.radians(wackel(t,1)*4));ruder(T,wackel(t,3)*.06,.05);D.rotation_euler=(-t*2*math.pi*1.7,0,0)
        o=r(mix(96,84,u)+wackel(t,2)*.6,0);p=Vector((0,0,mix(25,21.5,weich(u))))-o*mix(4.4,3.4,u);z=o*.55;q=(z-p).to_track_quat('-Z','Y');K(p,z)
        # Nase nach oben im Bild
        K.o.rotation_quaternion=Matrix((o.cross((p-z).normalized()).normalized(),((p-z).normalized()).cross(o.cross((p-z).normalized()).normalized()).normalized(),(p-z).normalized())).transposed().to_quaternion()
    tip=lambda y:(lambda:w.matrix_world@(Vector((203,y,56))*SK-Vector(BF1['pivot'])*SK))
    return s,setz,dict(anker=dict(l=tip(374),r=tip(-374)))
NEU_=dict(kueste=dict(dreh_=22.,sonne_=4.2),alpen=dict(dreh_=-24.,sonne_=6.5),wueste=dict(dreh_=12.,sonne_=3.6),traeger=dict(dreh_=-12.,sonne_=5.8))
def endbild(ort,na,ka,ke,kd,mm,kraft=23,exp=-.15,licht=.85,sicht=.8,blick=(0,0),n=160):
    s,r,w,k,T,D=flugszene(ort,licht,sicht,kraft,exp,fahrt=(0,18.),**NEU_.get(ort,{}));K=Kam(s,mm)
    def setz(i):
        t=i/30;u=i/(n-1);lage(w,r(na+mix(0,7,u),mix(5,8,u)),math.radians(mix(14,-10,weich(u))+wackel(t,1)*2));ruder(T,-.06+wackel(t,3)*.04,.08);D.rotation_euler=(-t*2*math.pi*1.7,0,0)
        a=ka+mix(0,5,u)+wackel(t,.4)*.3;e=ke+wackel(t,2)*.25;p=r(a,e,mix(kd,kd*1.42,u));K(p,p+r(a-180+blick[0],-e+blick[1],10))
    return s,setz,{}
@einstellung
def ende_felder():return endbild('felder',22,183,-7,24,44,blick=(1.0,9.0))
@einstellung
def ende_kueste():return endbild('kueste',-26,176,-5,24,44,20,-.05,blick=(-1.0,8.5))
@einstellung
def ende_alpen():return endbild('alpen',30,184,-4,24,44,19,.0,blick=(1.0,8.5))
@einstellung
def ende_wueste():return endbild('wueste',-24,172,-4,24,44,18,-.05,blick=(-1.0,8.5))
@einstellung
def ende_traeger():return endbild('traeger',26,184,-5,24,44,18,.05,blick=(1.0,8.8),n=172)
@einstellung
def gegenlicht():
    """Dicht unter dem Flügel entlang, die Sonne dahinter: das Gitter leuchtet"""
    s,r,w,k,T,D=flugszene(glut=.52,exp=-.35);K=Kam(s,58,1.2);N=135
    lage(w,r(96,4),math.radians(-52));bpy.context.view_layer.update()
    def setz(i):
        t=i/30;u=i/(N-1);lage(w,r(96+wackel(t,1)*.5,4),math.radians(-52+3*math.sin(u*3)));bpy.context.view_layer.update();M=w.matrix_world
        a=M@(Vector((205,mix(40,300,weich(u)),52))*SK-Vector(BF1['pivot'])*SK);v=r(180+mix(-9,8,u),-14+mix(-3,3,u));p=a+v*mix(6.2,5.0,weich(u));K(p,a+Vector((0,0,.35)),fokus=(a-p).length)
        D.rotation_euler=(-t*2*math.pi*1.7,0,0);ruder(T,.05*math.sin(t*1.7),.05)
    return s,setz,{}

# ---------------------------------------------------------------- Druck
from druckteil import *
import druckteil as DT
WEISS_=(.86,.86,.83)
def bahnteil(name,fuss,hk,W,mat,rip,kopf=1,ribs=True,aussen=None):
    """Teil bis hk gedruckt: Haut abgeschnitten, oberste Bahnen als echte Stränge. Gibt die Außenbahn zurück"""
    P,F=DT.TT[name];V=W(P[:,[0,2]],(P[:,1]-fuss)*kopf);o=objekt(name,V/SK,F if kopf*W.sp>0 else F[:,::-1],mat,40);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,(hk-.1)*SK),plane_no=(0,0,1),clear_outer=True);bm.to_mesh(o.data);bm.free()
    G=[gleich(l,.7 if i==0 else .5,True,2 if i==0 else 0) for i,l in enumerate(ringe(name,fuss+kopf*hk))];B=[wulst(q,hk-k*LH,True,W) for k in range(1,16) for q in G];netz(name+'-bahnen',*sammeln(B)[:2],mat)
    if len(G)>1:netz(name+'-innen',*sammeln([wulst(q,hk,True,W) for q in G[1:]])[:2],mat)
    V,F,A=wulst(G[0],hk,True,W);netz(name+'-aussen',V,F,aussen or mat,A)
    if ribs:lattice(name,fuss,kopf,hk,W,rip)
    return G[0]
def werklicht(k=(150,70,46)):
    lampe((-1.7,-.9,2.9),(0,0,.6),(2.4,.7),(.88,.94,1),k[0]);lampe((1.9,2.2,1.6),(0,.1,.6),(1.2,.7),(1,.66,.28),k[1]);lampe((-2.4,1.6,1.3),(0,.2,.6),(.6,1.2),(.75,.86,1),k[2])
def dunkel(s,rgb=(.012,.013,.016)):
    w=s.world.node_tree.nodes;b=w['Background'] if 'Background' in w else w.new('ShaderNodeBackground');b.inputs[0].default_value=(*rgb,1);b.inputs[1].default_value=1
class Bahn:
    def __init__(k,q,W):k.q=np.vstack([q,q[:1]]);k.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k.q,axis=0),axis=1))];k.L=k.s[-1];k.W=W
    def __call__(k,d,h):d%=k.L;return Vector(k.W(np.array([[np.interp(d,k.s,k.q[:,i]) for i in (0,1)]]),h)[0])
def duesenszene(kamera_,start,umlauf,n,mm,blende,hk=72.,exp=.85,anker=None,hoch=36.,fps=30,matt=.42,lage_={}):
    s=leer();film(s,exp);s.cycles.transmission_bounces=6;s.cycles.max_bounces=8;s.cycles.diffuse_bounces=4;dunkel(s);W=filament('pla',WEISS_,.3,**lage_);H=filament('heiss',WEISS_,.3,True);R=filament('rippe',WEISS_,.42)
    WR=Lage(188,46);q=bahnteil('Fluegel_rechts',125.,hk,WR,W,R,aussen=H);bahnteil('Fluegel_Mitte',-125.,hk,Lage(178,100),W,R);bahnteil('Fluegel_links',-125.,hk,Lage(194,158),W,R,-1,False)
    bpy.ops.mesh.primitive_plane_add(size=9,location=(0,.4,0));bpy.context.object.data.materials.append(stoff('platte',(.018,.018,.019),matt));kopf=druckkopf();g=glimmen();werklicht();funkeln(s);B=Bahn(q,WR);K=Kam(s,mm,blende,hoch);D=H.node_tree.nodes['DUESE'].outputs[0];H.node_tree.nodes['LAENGE'].outputs[0].default_value=B.L
    def setz(i):
        d=(start+i/n*umlauf)*B.L;kopf.location=B(d,hk);g.location=B(d-2,hk+1.4);D.default_value=d%B.L;kamera_(K,i/(n-1),i/fps,kopf.location)
    return s,setz,dict(beweg=[kopf,g],blende=.5,schwelle=.035,anker={k:Vector(WR(np.array([v[:2]]),v[2])[0]) for k,v in (anker or {}).items()})
@einstellung
def duese():
    """Die Düse fährt die Nase des Flügels ab, Blick in das Gitter"""
    def kam(K,u,t,p):K(Vector((mix(-.62,-.38,weich(u)),-1.55,mix(1.72,1.62,u))),Vector((mix(-.42,-.16,weich(u)),.06,.60)),fokus=(Vector((mix(-.42,-.2,weich(u)),-.06,.72))-Vector((mix(-.62,-.38,weich(u)),-1.55,1.7))).length)
    return duesenszene(kam,.93,.62,170,52,1.6)
@einstellung
def duese_tief():
    """Flach über der Oberkante, die Düse kommt auf die Kamera zu"""
    def kam(K,u,t,p):
        o=Vector((mix(-1.18,-1.02,u),mix(-.66,-.52,u),mix(.98,.93,u)));z=Vector((mix(-.30,-.18,u),.0,.735));K(o,z,fokus=(p-o).length)
    return duesenszene(kam,.47,-.18,90,46,1.3)
import platten as PL
def ohne(o):
    if o:
        me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
def flaeche_licht(L):
    for p,z,g,rgb,kr in L:lampe(p,z,g,rgb,kr)
def drei_fluegel(W,R,hk=250.,ripp=True):
    """Platte 3: die drei Flügelteile stehend, wie im Projekt"""
    WR=Lage(188,46,-6,-64,16);WM=Lage(188,46,0,2,16);WL=Lage(188,46,8,68,16,-1);O=[]
    for n,f,k,w in (('Fluegel_rechts',125.,1,WR),('Fluegel_Mitte',-125.,1,WM),('Fluegel_links',-125.,-1,WL)):
        P,F=DT.TT[n];V=w(P[:,[0,2]],(P[:,1]-f)*k);O.append(objekt(n,V/SK,F if k*w.sp>0 else F[:,::-1],W,40))
        if ripp:O.append(lattice(n,f,k,hk,w,R,dh=5.,weit=(-12,20)))
    return WR,O
def verlauf(s,unten=(.0012,.0013,.0018),oben=(.030,.034,.046)):
    """Hintergrund: am Horizont fast schwarz, nach oben ein kühles Grau"""
    w=s.world.node_tree;n,l=w.nodes,w.links;n.clear();o=n.new('ShaderNodeOutputWorld');b=n.new('ShaderNodeBackground');tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0]);cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.0;cr.color_ramp.elements[0].color=(*unten,1);cr.color_ramp.elements[1].position=.55;cr.color_ramp.elements[1].color=(*oben,1);l.new(sp.outputs[2],cr.inputs[0]);l.new(cr.outputs[0],b.inputs[0]);l.new(b.outputs[0],o.inputs[0])
@einstellung
def wachsen_kurz():return wachsen_(144)
@einstellung
def wachsen():return wachsen_(256)
def wachsen_(N):
    """Platte 3 wächst von null auf 250 mm, die Kamera steigt mit und schaut in die Flügel"""
    s=leer();film(s,.55);s.cycles.transparent_max_bounces=96;s.cycles.max_bounces=7;s.cycles.diffuse_bounces=3;s.cycles.transmission_bounces=4;verlauf(s);DT.KAPPE.clear()
    W=filament('pla',WEISS_,.22,tiefe=.05,schicht=.8,kappe=True);R=filament('rippe',WEISS_,.36,kappe=True,tiefe=0);H=filament('heiss',WEISS_,.3,True);H.node_tree.nodes['SCHWEIF'].inputs[1].default_value=-1/34.;H.node_tree.nodes['GLUT'].inputs[1].default_value=9
    WR,O=drei_fluegel(W,R);PL.platte();bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.02));bpy.context.object.data.materials.append(stoff('tisch',(.016,.016,.018),.5));kopf=druckkopf();g=glimmen();g.data.energy=.8;bk=bpy.data.objects.new('Balken',None);s.collection.objects.link(bk)
    for m in bpy.data.materials:
        if m.name.startswith('pei'):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.045,.048,1)
    for c,gr,m,z in (((0,27),(2400,11,20),stoff('schiene',(.016,.016,.018),.36),34),((0,20.6),(2400,3,7),stoff('fuehrung',(.5,.5,.52),.25,1),40),((0,19),(2400,1.2,5),stoff('riemen',(.008,.008,.008),.7),52)):o=kiste(c,gr,m,1,0,z);o.parent=bk
    flaeche_licht((((-4.2,-3.2,5.6),(0,0,1.2),(2.6,2.0),(.90,.95,1),620),((3.8,3.6,3.4),(0,0,1.4),(1.6,2.6),(1,.68,.32),330),((-4.6,3.4,2.6),(0,0,1.4),(1.2,2.6),(.72,.84,1),130)));K=Kam(s,50,2.2)
    Q={h:gleich(ringe('Fluegel_rechts',125.+h)[0],1.,True,2) for h in range(1,250,3)};DN=[H.node_tree.nodes['DUESE'].outputs[0],H.node_tree.nodes['LAENGE'].outputs[0]];alt=[None]
    def hoehe(i):return .8+248.*(.0*i/(N-1)+1.*(weich(i/(N-1))*.55+.45*i/(N-1)))
    def setz(i):
        u=i/(N-1);h=min(248.8,hoehe(i));q=Q[min(Q,key=lambda k:abs(k-h))];B=Bahn(q,WR);d=(i/30*.92%1)*B.L;kopf.location=B(d,h);bk.location=(0,kopf.location.y,kopf.location.z);g.location=B(d-3,h+1.6);DN[0].default_value=d;DN[1].default_value=B.L
        for v in DT.KAPPE:v.outputs[0].default_value=h*SK-.0004
        ohne(alt[0]);V,F,A=wulst(q,h,True,WR,w=.7,lh=.6,M=8);alt[0]=netz('ring',V,F,H,A)
        a=math.radians(mix(-128,-62,u)+wackel(i/30,.4)*.4);hz=h*SK;dist=mix(5.3,7.7,weich(u*1.1));z=Vector((mix(-.12,.0,u),mix(-.35,-.05,u),hz*.80+mix(.10,-.12,u)));K(z+Vector((math.cos(a)*dist,math.sin(a)*dist,mix(1.15,3.15,weich(u)))),z,fokus=(Vector((math.cos(a)*dist,math.sin(a)*dist,mix(1.15,3.15,weich(u))))).length-.4)
    return s,setz,dict(schwelle=.04)

# ---------------------------------------------------------------- Drucker im Zimmer
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts','')
def leuchtstoff(name,rgb,st):
    m=bpy.data.materials.new(name);n,l=knoten(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');e.name='E';e.inputs[0].default_value=(*rgb,1);e.inputs[1].default_value=st;l.new(e.outputs[0],o.inputs[0]);return m
def scheibenglas(name='glas_tuer',anteil=.10):
    m=bpy.data.materials.new(name);n,l=knoten(m);n.clear();o=n.new('ShaderNodeOutputMaterial');t=n.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.93,.95,.96,1);g=n.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.04;f=n.new('ShaderNodeFresnel');f.inputs[0].default_value=1.22;x=n.new('ShaderNodeMixShader');l.new(f.outputs[0],x.inputs[0]);l.new(t.outputs[0],x.inputs[1]);l.new(g.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);return m
def holz():
    m=bpy.data.materials.new('holz');n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.46;tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.32,3.2,1);l.new(tc.outputs['Object'],mp.inputs[0])
    no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.7;no.inputs['Detail'].default_value=9;no.inputs['Roughness'].default_value=.62;no.inputs['Distortion'].default_value=.7;l.new(mp.outputs[0],no.inputs['Vector'])
    cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.30;cr.color_ramp.elements[0].color=(.150,.080,.040,1);cr.color_ramp.elements[1].position=.72;cr.color_ramp.elements[1].color=(.36,.215,.118,1);l.new(no.outputs[0],cr.inputs[0]);l.new(cr.outputs[0],b.inputs['Base Color'])
    bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.006;l.new(no.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);return m
class Drucker:
    """Eigener, neutraler Entwurf: geschlossenes Gehäuse mit Glastür, Bett fährt nach unten, Kopf auf einer X-Schiene. Keine Marke, kein Logo"""
    ZD=3.22      # Höhe der Düse
    def __init__(k,s,teile=(1,2,3,4,5),tuer=True):
        k.s=s;C=s.collection;sw=stoff('gehaeuse',(.022,.022,.024),.42);in_=stoff('innen',(.085,.087,.092),.55);al=stoff('alu2',(.45,.45,.47),.32,1);du=stoff('dunkel2',(.012,.012,.013),.35);k.M=dict(sw=sw)
        K=lambda c,g,m,u,r=2.:kiste(c,g,m,r,0,u)
        K((0,0),(390,390,30),sw,8,5);K((0,190),(390,12,447),sw,8,5)
        for x in (-189,189):K((x,0),(12,390,447),sw,8,5)
        for x in (-180,180):K((x,-188),(30,14,447),sw,8,5)
        K((0,-188),(390,14,46),sw,8,5);K((0,-188),(390,16,46),sw,409,5)
        for c,g in (((0,-176),(390,38,14)),((0,182),(390,26,14)),((-178,0),(34,390,14)),((178,0),(34,390,14))):K(c,g,sw,443,5)
        K((0,182),(366,4,390),in_,38,0)
        for i in range(9):K((-160+i*40,179),(3,3,380),stoff('rippe%d'%i,(.055,.056,.06),.6),44,.5)
        for x in (-182,182):K((x,0),(3,366,390),in_,38,0)
        K((0,0),(366,366,4),in_,37,0)
        for x,y in ((-165,-165),(165,-165),(-165,165),(165,165)):zyl((x,y),16,8,du,0)
        gl=scheibenglas();d=kiste((0,-198),(336,4,360),gl,.6,0,50);k.tuer=d
        if not tuer:d.hide_render=True
        K((150,-203),(7,8,64),al,190,2.4);dk=kiste((0,-2),(330,330,4),stoff('deckel',(.017,.017,.018),.16),1,0,449)
        k.led=leuchtstoff('led',(.86,.93,1),26);K((0,-158),(262,5,5),k.led,436,.6);K((-158,20),(5,240,5),k.led,436,.6)
        L=bpy.data.lights.new('Led','AREA');L.shape='RECTANGLE';L.size,L.size_y=2.6,2.6;L.color=(.86,.93,1);o=bpy.data.objects.new('Led',L);C.objects.link(o);o.location=(-.1,-.35,4.30);k.ledl=L;L.energy=95
        L2=bpy.data.lights.new('Led2','AREA');L2.shape='RECTANGLE';L2.size,L2.size_y=2.4,.3;L2.color=(.88,.94,1);o=bpy.data.objects.new('Led2',L2);C.objects.link(o);o.location=(0,-1.55,4.15);o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector((0,-1.55,4.15))-Vector((0,.4,2.2))).to_track_quat('Z','Y');k.ledv=L2;L2.energy=26
        for x,y in ((-146,158),(146,158),(0,168)):zyl((x,y),4,372,al,42,24)
        for x in (-158,158):K((x,0),(9,330,9),al,368,1)
        k.bett=bpy.data.objects.new('Bett',None);C.objects.link(k.bett);vor=set(bpy.data.objects);PL.platte();kiste((0,0),(266,266,7),stoff('bettalu',(.09,.09,.095),.45,.6),1.5,0,-9.5);kiste((0,150),(300,22,14),sw,3,0,-18);kiste((-128,60),(20,180,10),sw,3,0,-18);kiste((128,60),(20,180,10),sw,3,0,-18)
        for o in set(bpy.data.objects)-vor:o.parent=k.bett
        for m in bpy.data.materials:
            if m.name.startswith('pei'):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.045,.048,1)
        DT.KAPPE.clear();W=pla('dw',(.86,.86,.84),.10,.42,2,None,.8,.03);G=pla('dg',(.93,.54,.014),.08,.42,2,None,.8,.03);kappen(W,.9,1.4);kappen(G,.9,1.4);k.T={};k.HO={}
        for nr in teile:
            vor=set(bpy.data.objects);PL.teile(nr,dict(weiss=W,gelb=G));O=list(set(bpy.data.objects)-vor);bpy.context.view_layer.update();k.HO[nr]=max((o.matrix_world@Vector(c)).z for o in O for c in o.bound_box)/SK
            q=[(o.matrix_world@Vector(c)) for o in O for c in o.bound_box];k.T[nr]=(O,(min(v.x for v in q),max(v.x for v in q),min(v.y for v in q),max(v.y for v in q)))
            for o in O:o.parent=k.bett
        k.kopf=druckkopf();k.kopf.scale=(1.35,)*3;k.balken=bpy.data.objects.new('Balken',None);C.objects.link(k.balken)
        for c,g,m,z in (((0,34),(322,14,24),du,44),((0,26),(322,4,8),al,52),((-150,34),(26,40,26),du,40),((150,34),(26,40,26),du,40)):o=kiste(c,g,m,2,0,z);o.parent=k.balken
        c=bpy.data.curves.new('Schlauch','CURVE');c.dimensions='3D';c.bevel_depth=2.1*SK;c.bevel_resolution=4;c.use_fill_caps=True;sp=c.splines.new('POLY');sp.points.add(23);c.materials.append(stoff('ptfe',(.62,.63,.62),.4));k.schl=bpy.data.objects.new('Schlauch',c);C.objects.link(k.schl)
        # kleine Anzeige vorn links
        K((-128,-197),(74,3,32),stoff('schirm',(.004,.004,.005),.12),410,2);k.fort=leuchtstoff('fortschritt',(1,.60,.05),3.2);kiste((-128,-199),(58,.6,4),stoff('leiste',(.05,.05,.05),.5),0,0,417);k.leiste=kiste((-128,-199.6),(58,.6,4),k.fort,0,0,417);k.leer=leuchtstoff('schrift',(.9,.9,.86),1.6)
        t=bpy.data.curves.new('Txt','FONT');t.body='BF1';t.size=.13;t.font=bpy.data.fonts.load(FONT+'DMSans-Fett.ttf');t.materials.append(k.leer);o=bpy.data.objects.new('Txt',t);C.objects.link(o);o.location=(-1.57,-1.996,4.26);o.rotation_euler=(math.radians(90),0,0)
        # Spule rechts neben dem Gehäuse
        pw=pla('spulenfaden',(.86,.86,.84),.0,.36);sp_=stoff('spule',(.05,.05,.052),.45);k.spule=bpy.data.objects.new('Spule',None);C.objects.link(k.spule);k.spule.location=(2.36,.45,2.75)
        for x,r,h,m in ((-31,100,4,sp_),(31,100,4,sp_),(0,82,58,pw)):o=zyl((0,0),r,h,m,0,96,0);o.parent=k.spule;o.location=(x*SK,0,0)
        for i in range(6):o=kiste((0,0),(5,26,46),stoff('steg%d'%i,(.03,.03,.032),.5),6);o.parent=k.spule;a=i*math.pi/3;o.location=(.335,math.cos(a)*.52,math.sin(a)*.52);o.rotation_euler=(a,0,0)
        zyl((195,45),9,40,sw,266,32,0);k.stelle(1,.0,Vector((0,0,0)))
    def stelle(k,nr,p,xy):
        """Platte nr zu Anteil p gedruckt, Kopf über xy (Blender-Einheiten auf der Platte)"""
        h=max(.2,k.HO.get(nr,250)*p);k.bett.location=(0,0,k.ZD-h*SK)
        for v in DT.KAPPE:v.outputs[0].default_value=k.ZD+.0005
        for n,(O,_) in k.T.items():
            for o in O:o.hide_render=n!=nr
        k.kopf.location=(xy[0],xy[1],k.ZD);k.balken.location=(0,xy[1],k.ZD);k.leiste.scale=(max(.01,p),1,1);k.leiste.location.x=-1.28-.29*(1-max(.01,p))
        a=Vector((xy[0],xy[1]+.05,k.ZD+.96));b=Vector((1.5,1.55,4.36));P=k.schl.data.splines[0].points
        for i in range(24):
            u=i/23;q=a.lerp(b,u);q.z+=.10*math.sin(math.pi*u);P[i].co=(*q,1)
        k.spule.rotation_euler=(p*3,0,0)
    def licht(k,an):
        k.led.node_tree.nodes['E'].inputs[1].default_value=26*an;k.ledl.energy=95*an;k.ledv.energy=26*an
class Zimmer:
    """Tisch, Wand, Fenster links. stunde() stellt Sonne und Himmel nach der Uhr"""
    def __init__(k,s):
        k.s=s;C=s.collection;bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0));o=bpy.context.object;o.scale=(30,14,1);o.location=(0,-1.4,0);o.data.materials.append(holz())
        w=stoff('wand',(.50,.47,.43),.9);kiste((0,470),(3000,10,1600),w,0,0,-300);r=stoff('rahmen',(.7,.68,.64),.6)
        for c,g,u in (((-950,-520),(12,700,1500),-200),((-950,560),(12,500,1500),-200),((-950,20),(12,600,330),-200),((-950,20),(12,600,700),820)):kiste(c,g,w,0,0,u)
        kiste((-945,60),(16,10,690),r,0,0,130);kiste((-945,60),(16,600,10),r,0,0,470)
        k.sonne=bpy.data.lights.new('So','SUN');k.sonne.angle=math.radians(1.2);k.so=bpy.data.objects.new('So',k.sonne);C.objects.link(k.so);k.so.rotation_mode='QUATERNION'
        k.f=bpy.data.lights.new('Fenster','AREA');k.f.shape='RECTANGLE';k.f.size,k.f.size_y=6.,6.8;o=bpy.data.objects.new('Fenster',k.f);C.objects.link(o);o.location=(-9.2,.4,4.8);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((-1,0,0)).to_track_quat('Z','Y')
        k.r=bpy.data.lights.new('Raum','AREA');k.r.shape='RECTANGLE';k.r.size,k.r.size_y=9,9;o=bpy.data.objects.new('Raum',k.r);C.objects.link(o);o.location=(2.5,-9,9);o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector((2.5,-9,9))-Vector((0,0,1.5))).to_track_quat('Z','Y')
        dunkel(s,(.004,.005,.008));k.sch=bpy.data.lights.new('Schein','AREA');k.sch.shape='RECTANGLE';k.sch.size,k.sch.size_y=3.2,.6;k.sch.color=(.80,.90,1);o=bpy.data.objects.new('Schein',k.sch);C.objects.link(o);o.location=(0,2.4,4.7);o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector((0,2.4,4.7))-Vector((0,4.7,7.2))).to_track_quat('Z','Y');k.sch.energy=9
    def stunde(k,h):
        """h in Stunden, läuft über Mitternacht weiter (24 = 0 Uhr). Sonne von 6:30 bis 19:30"""
        t=h%24;tag=(t-6.5)/13;oben=math.sin(math.pi*kl(tag)) if 0<tag<1 else 0;hell=weich(oben/.35);warm=1-weich(oben/.75)
        el=math.radians(6+40*oben);az=math.radians(mix(34,-22,kl(tag)));d=Vector((-math.cos(el)*math.cos(az),-math.cos(el)*math.sin(az),math.sin(el)));k.so.rotation_quaternion=d.to_track_quat('Z','Y')
        k.sonne.energy=9.5*hell;k.sonne.color=(1,mix(.90,.50,warm),mix(.76,.20,warm));daem=weich((t-5.6)/1.6)*(1-weich((t-18.9)/1.7))
        k.f.energy=mix(70,560,daem*(.35+.65*hell));k.f.color=(mix(.26,.86,daem),mix(.40,.93,daem),1);k.r.energy=mix(11,150,daem*(.3+.7*hell));k.r.color=(mix(.45,1,daem),mix(.58,.97,daem),mix(1,.93,daem))
def kopfweg(D,nr,i,t=None):
    """Zeitraffer: der Kopf ist in jedem Bild woanders über dem Teil"""
    b=D.T[nr][1];R=random.Random(nr*1000+i);return Vector((mix(b[0],b[1],.12+.76*R.random()),mix(b[2],b[3],.12+.76*R.random()),0))
PLAN=[(1,8.,4+22/60),(2,12.5,4+21/60),(4,17.,3+35/60),(3,20.75,8.),(5,32.,3+7/60)]      # Platte, Beginn in Stunden, Dauer
def zimmerszene(exp=.05,teile=(1,2,3,4,5),**k):
    s=leer();film(s,exp,'AgX - Medium High Contrast');s.cycles.transparent_max_bounces=48;s.cycles.max_bounces=7;s.cycles.diffuse_bounces=4;return s,Zimmer(s),Drucker(s,teile,**k)
@einstellung
def wochenende():
    """Zeitraffer in einem Stück: Samstag 8 Uhr bis Sonntag 11:07 Uhr, fünf Platten. Bild 0-59 Anlauf, 60-600 laufen 27 Stunden, danach Stand"""
    s,Z,D=zimmerszene();K=Kam(s,45,6.3);W=stoffe2(.08);A={}
    def ab(nr,*L):A[nr]=[leg(n,W['gelb'] if n.startswith(('Ruder','Quer')) else W['weiss'],M,o,d,ne,u) for n,M,o,d,ne,u in L]
    ab(1,('Rumpf_vorne',LIEGT,(-128,-30),97,None,453));ab(2,('Rumpf_hinten_VLeitwerk',LIEGT,(42,-8),176,None,453))
    ab(4,('Haube',LIEGT,(-150,-262),196,None,0),('Ruder_rechts',LIEGT,(158,-292),62,(-35,'X'),0),('Ruder_links',LIEGT,(140,-262),70,(35,'X'),0),('Holmverbinder_rechts',SEITE,(-128,-318),-14,None,0),('Holmverbinder_links',SEITE,(-122,-336),-10,None,0))
    ab(3,('Fluegel_Mitte',LIEGT,(2,-345),90,None,0),('Fluegel_rechts',LIEGT,(-6,-341),94,None,23),('Fluegel_links',LIEGT,(8,-337),266,None,46));ab(5,('Querruder_rechts',LIEGT,(-22,-352),88,None,72),('Querruder_links',LIEGT,(24,-330),95,None,70))
    def zeit(i):return 8.+(max(0,min(i,600)-60))*(27+7/60)/540
    def setz(i):
        h=zeit(i) if i>=60 else 8.-.03*(1-i/60);Z.stunde(h);nr,p=1,.0
        for n,b,d in PLAN:
            if h>=b-1e-6:nr,p=n,kl((h-b)/d)
        laeuft=p<1 and i>=34;D.stelle(nr,max(p,.004),kopfweg(D,nr,i) if laeuft else Vector((1.18,1.22,0)))
        for n,b,d in PLAN:
            f0=60+(b+d-8.)*540/(27+7/60);n1=[q[1] for q in PLAN if q[1]>b];weg=60+(min(n1)-8.)*540/(27+7/60) if n1 else 1e9;da=weich((i-min(weg,f0+(1e9 if n==5 else 0))+2)/7) if n!=5 else 0
            if n==3:da=weich((i-weg+2)/7)
            if n==5:da=weich((i-612)/8)
            for j,o in enumerate(A[n]):
                o.hide_render=da<=0
                if '_z' not in o:o['_z']=o.location.z
                o.location.z=o['_z']+(1-da)**2*.5
        if i>=612:
            for o in D.T[5][0]:o.hide_render=True
        u=i/660;K(Vector((mix(1.35,-1.05,u),mix(-13.6,-12.6,weich(u)),mix(5.6,5.2,u))),Vector((mix(.12,-.05,u),-.3,2.92)),fokus=12.0)
    return s,setz,dict(beweg=[D.kopf,D.balken],blende=.35)
@einstellung
def drucker_an():
    """Dunkles Zimmer, die Lampe im Drucker springt an, die Kamera fährt langsam heran"""
    s,Z,D=zimmerszene(1.0,(3,));K=Kam(s,45,3.2);Z.stunde(22.5);N=130
    Z.sch.energy=0;Z.f.energy=210;Z.r.energy=42;L0=(D.ledl.energy,D.ledv.energy)
    def setz(i):
        an=0 if i<14 else [1,.15,.9,.25,1][min(4,(i-14)//2)] if i<24 else 1;D.licht(an*1.15);Z.sch.energy=9*an;D.fort.node_tree.nodes['E'].inputs[1].default_value=3.2*(i>=24);D.leer.node_tree.nodes['E'].inputs[1].default_value=1.6*(i>=20);D.stelle(3,.0,Vector((mix(1.18,-.2,weich((i-58)/26)),mix(1.22,-.35,weich((i-66)/28)),0)))
        for o in D.T[3][0]:o.hide_render=True
        D.bett.location.z=mix(1.55,D.ZD-.03,weich5((i-46)/60));u=weich(i/N);K(Vector((mix(-2.5,-1.0,u),mix(-12.6,-9.0,u),mix(4.4,4.55,u))),Vector((0,-.2,mix(2.35,2.62,u))),fokus=mix(11.0,7.6,u))
    return s,setz,dict(beweg=[D.kopf,D.balken])
@einstellung
def drucker_nah():
    """Durch die Glastür: der Kopf legt Bahnen, das Bett sinkt"""
    s,Z,D=zimmerszene(.55,(3,));K=Kam(s,45,2.6);Z.stunde(21.6);D.licht(.62);Z.r.energy=95;Z.r.color=(1,.80,.58);Z.f.energy=160;N=120;WR=Lage(188,46,-18,-62,16);B=Bahn(gleich(ringe('Fluegel_rechts',200.)[0],1.,True,2),WR)
    def setz(i):
        u=i/(N-1);p=mix(.10,.62,weich(u)*.4+u*.6);q=B((i/30*1.15%1)*B.L,0);D.stelle(3,p,Vector((q.x,q.y,0)));K(Vector((mix(1.5,.3,u),mix(-7.2,-6.5,u),mix(4.45,4.2,u))),Vector((mix(.05,-.12,u),-.2,mix(3.25,2.96,u))),fokus=mix(6.4,5.8,u))
    return s,setz,dict(beweg=[D.kopf,D.balken])
@einstellung
def platten_reihe(takt=15,N=246):
    """Fünf Platten landen nacheinander auf dem Tisch: 2-2-1, je Schlag eine"""
    s=leer();film(s,.25,'AgX - Medium High Contrast');s.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.8,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.05;M=stoffe2(.10);G=[]
    for nr,x,y in ((1,-1.52,2.95),(2,1.52,2.95),(4,-1.52,0),(3,1.52,0),(5,0,-2.95)):
        vor=set(bpy.data.objects);PL.platte();PL.teile(nr,M);e=bpy.data.objects.new('P%d'%nr,None);s.collection.objects.link(e)
        for o in set(bpy.data.objects)-vor-{e}:o.parent=e
        e['o']=(x,y);G.append(e)
    for m in bpy.data.materials:
        if m.name.startswith('pei'):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.045,.048,1)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.03));bpy.context.object.data.materials.append(stoff('grund',(.030,.031,.034),.55))
    flaeche_licht((((-5.5,-3.5,9),(0,0,0),(3.4,3.4),(1,.97,.92),1500),((6,4.5,5),(0,0,.5),(2,4.5),(1,.74,.42),620),((-6,5.5,4),(0,0,.5),(1.6,4),(.70,.83,1),300)));K=Kam(s,45.5)
    def setz(i):
        for j,e in enumerate(G):
            t=(i-(takt-9)-takt*j)/15;x,y=e['o'];f=max(0,1-t/.62) if t>0 else 1;z=5.2*f*f if t<.62 else .16*math.sin(math.pi*kl((t-.62)/.36));e.location=(x,y,z);e.rotation_euler=(math.radians(mix(0,-9,f)),0,math.radians(mix(0,14 if j%2 else -14,f)))
            for o in e.children:o.hide_render=t<=0
        u=i/(N-1);a=math.radians(mix(-97,-84,u));K(Vector((math.cos(a)*10.0,math.sin(a)*10.0,mix(12.0,11.0,u))),Vector((0,mix(.95,1.02,u),.45)))
    return s,setz,{}
@einstellung
def erste_schicht():
    """Von oben: die Düse zieht Rand und Umriss des Flügels auf die leere Platte"""
    s=leer();film(s,.55);s.cycles.transparent_max_bounces=16;verlauf(s);PL.platte()
    for m in bpy.data.materials:
        if m.name.startswith('pei'):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.045,.048,1)
    H=filament('heiss',WEISS_,.15,True);WR=Lage(188,46,0,0,16);q=gleich(ringe('Fluegel_rechts',125.4)[0],1.,True,2);t=np.roll(q,-1,0)-np.roll(q,1,0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.stack([t[:,1],-t[:,0]],1);c=q.mean(0)
    if ((q-c)*nn).sum(1).mean()<0:nn=-nn
    R=[]
    for k in range(9,-1,-1):R.append(q+nn*(k*.92+.0))
    P=np.vstack([np.vstack([r,r[:1]]) for r in R]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L=d[-1];V,F,A=wulst(P,.42,False,WR,w=.86,lh=.42,M=8);netz('lage1',V,F,H,A)
    n,l=H.node_tree.nodes,H.node_tree.links;out=n['Material Output'];alt=out.inputs['Surface'].links[0].from_socket;at=n.new('ShaderNodeAttribute');at.attribute_name='weg';v=n.new('ShaderNodeValue');v.name='WEG';g=n.new('ShaderNodeMath');g.operation='GREATER_THAN';l.new(at.outputs['Fac'],g.inputs[0]);l.new(v.outputs[0],g.inputs[1]);tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');l.new(g.outputs[0],mx.inputs[0]);l.new(alt,mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs['Surface'])
    n['LAENGE'].outputs[0].default_value=1e7;n['SCHWEIF'].inputs[1].default_value=-1/40.;n['GLUT'].inputs[1].default_value=8;kopf=druckkopf();gl=glimmen();gl.data.energy=.6
    flaeche_licht((((-3.4,-2.6,4.2),(0,0,0),(2.4,1.6),(.90,.95,1),330),((3.4,3.0,2.4),(0,0,0),(1.4,2.4),(1,.68,.32),190),((-3.6,3.2,2.2),(0,0,0),(1,2.4),(.72,.84,1),70)));K=Kam(s,50,2.4);N=130
    def setz(i):
        u=i/(N-1);w=L*(.02+.98*(u**1.55));j=min(len(d)-2,max(0,int(np.searchsorted(d,w))-1));p=P[j]+(P[j+1]-P[j])*((w-d[j])/max(1e-6,d[j+1]-d[j]));x=WR(np.array([p]),.42)[0];kopf.location=x;y=WR(np.array([p]),1.6)[0];gl.location=y;n['DUESE'].outputs[0].default_value=w;v.outputs[0].default_value=w
        a=math.radians(mix(-104,-80,u));z=Vector((mix(-.10,.02,u),mix(-.02,.05,u),.12));K(z+Vector((math.cos(a)*mix(2.5,3.6,weich(u)),math.sin(a)*mix(2.5,3.6,weich(u)),mix(2.7,4.4,weich(u)))),z)
    return s,setz,dict(beweg=[kopf,gl],blende=.28)
@einstellung
def tisch_teile():
    """Die 20 Teile finden über der Schneidematte zusammen, Hochformat"""
    s=leer();studio(s,.05,.25,'AgX - Medium High Contrast');s.render.film_transparent=False;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,1,1);s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3
    M=dict(weiss=pla('w',(.86,.86,.84),.02,.38,None),gelb=pla('g',(.93,.52,.012),.02,.38,None),motor=stoff('motor',(.05,.05,.055),.3,.85),dunkel=stoff('dunkel',(.02,.02,.022),.32),servo=stoff('servo',(.015,.05,.2),.4));M['rumpf']=M['weiss'];M['innen']=M['weiss'];w,k,T=bf1(M);T['Prop'].rotation_mode='XYZ'
    m=matte();bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-1.0));bpy.context.object.data.materials.append(m)
    flaeche_licht((((-5,6,9),(0,0,0),(3,3),(1,.95,.88),1500),((8,-3,3.4),(0,0,0),(1,4),(1,.66,.28),520),((-7,-5,4),(0,0,0),(1.2,4),(.7,.82,1),210)))
    V={'Rumpf_vorne':((-120,0,0),0,0),'Motor_A2212':((-330,60,0),40,.30),'Haube':((-150,-210,60),-24,.34),'Rumpf_hinten_VLeitwerk':((230,0,0),0,.04),'Ruder_rechts':((430,110,20),18,.40),'Ruder_links':((430,-110,20),-18,.44),'Fluegel_Mitte':((40,-20,170),0,.16),'Holmverbinder_rechts':((-60,150,90),14,.22),'Holmverbinder_links':((-60,-150,90),-14,.22),'Raststift_rechts':((160,190,90),30,.26),'Raststift_links':((160,-190,90),-30,.26),'Fluegel_rechts':((0,330,120),16,.28),'Fluegel_links':((0,-330,120),-16,.28),'Querruder_rechts':((210,420,120),26,.46),'Querruder_links':((210,-420,120),-26,.46),'Prop':((-460,0,0),70,.5),'Spinner':((-560,-30,0),30,.54),'Servo1':((330,170,0),30,.36),'Servo-1':((330,-170,0),-30,.36)}
    Q={}
    for n,o in T.items():
        c=sum((Vector(q) for q in o.bound_box),Vector())/8;q=bpy.data.objects.new('H_'+n,None);s.collection.objects.link(q);q.parent=k;q.location=o.location+c;o.parent=q;o.location=o.location-q.location;Q[n]=(q,q.location.copy())
    K=Kam(s,42,0);N=170
    def setz(i):
        t=i/30
        for n,(q,o0) in Q.items():(dx,dy,dz),dr,a=V[n];e=1-weich5((t/3.1-a*.62)/(1-.62*.54));q.location=o0+Vector((dx,dy,dz))*SK*e;q.rotation_euler=(0,0,math.radians(dr)*e)
        h=weich5((t-3.15)/1.5);w.location=(0,0,2.0*h);w.rotation_mode='XYZ';w.rotation_euler=(math.radians(6*h),math.radians(6*h),math.radians(56-7*t));T['Prop'].rotation_euler=(.4+max(0,t-3.0)**2*14,0,0)
        z=Vector((mix(.35,.1,weich(t/5)),.55,0));K(z+Vector((0,-3.6,mix(18.6,18.2,weich(t/5)))),z)
    return s,setz,{}
def matte():
    m=bpy.data.materials.new('matte');n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.62;tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sp.inputs[0]);L=[]
    for ax,ab,br in ((0,1.,.006),(1,1.,.006),(0,.2,.0022),(1,.2,.0022)):
        p=n.new('ShaderNodeMath');p.operation='PINGPONG';p.inputs[1].default_value=ab/2;l.new(sp.outputs[ax],p.inputs[0]);r=n.new('ShaderNodeMath');r.operation='LESS_THAN';r.inputs[1].default_value=br;l.new(p.outputs[0],r.inputs[0]);g=n.new('ShaderNodeMath');g.operation='MULTIPLY';g.inputs[1].default_value=.09 if ab>.5 else .035;l.new(r.outputs[0],g.inputs[0]);L.append(g)
    a=L[0]
    for q in L[1:]:x=n.new('ShaderNodeMath');x.operation='MAXIMUM';l.new(a.outputs[0],x.inputs[0]);l.new(q.outputs[0],x.inputs[1]);a=x
    ad=n.new('ShaderNodeMath');ad.operation='ADD';ad.inputs[1].default_value=.026;l.new(a.outputs[0],ad.inputs[0]);co=n.new('ShaderNodeCombineColor');[l.new(ad.outputs[0],co.inputs[i]) for i in range(3)];l.new(co.outputs[0],b.inputs['Base Color']);return m
@einstellung
def waage():
    """Der fertige BF1 setzt auf der Küchenwaage auf, die Anzeige läuft auf 730 g"""
    s=leer();film(s,.15,'AgX - Medium High Contrast');verlauf(s,(.002,.002,.003),(.05,.056,.07));M=stoffe(.10);M['innen']=M['rumpf'];w,k,T=bf1(M);T['Prop'].rotation_mode='XYZ';T['Prop'].rotation_euler=(math.pi/2+.15,0,0)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0));bpy.context.object.data.materials.append(matte());sw=stoff('waage',(.020,.020,.022),.4);gl=stoff('teller',(.80,.80,.79),.16);al=stoff('ring',(.5,.5,.52),.28,1);kiste((0,-18),(196,262,16),sw,7,0,4);tel=[kiste((0,14),(176,170,5),gl,2.4,0,24),kiste((0,14),(120,120,5),al,1,0,19)]
    for x,y in ((-76,-130),(76,-130),(-76,94),(76,94)):zyl((x,y),9,5,sw,0)
    kiste((0,-118),(122,46,3),stoff('fenster',(.003,.003,.004),.08),1.4,0,18.4);an=leuchtstoff('ziffer',(1,.66,.10),5.);aus=stoff('ziffer_aus',(.010,.010,.011),.4)
    SEG={'a':(0,1,1),'b':(1,.5,0),'c':(1,-.5,0),'d':(0,-1,1),'e':(-1,-.5,0),'f':(-1,.5,0),'g':(0,0,1)};ZI={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg',' ':''};D=[]
    for j in range(3):
        for z,(x,y,q) in SEG.items():D.append((j,z,kiste((-35+j*24+x*6.9,-118+y*13.2),(11.6,2.9,.7) if q else (2.9,11.2,.7),an,.3,0,21.3)))
    t=bpy.data.curves.new('g','FONT');t.body='g';t.size=.27;t.font=bpy.data.fonts.load(FONT+'DMSans-Halbfett.ttf');t.materials.append(an);o=bpy.data.objects.new('g',t);s.collection.objects.link(o);o.location=(.37,-1.275,.216)
    flaeche_licht((((-5.5,-3.0,8.5),(0,0,.6),(3.4,3.0),(1,.97,.92),1150),((6.5,3.6,4.0),(0,0,.8),(1.6,4),(1,.68,.34),620),((-6,4.5,3.4),(0,0,.8),(1.4,4),(.70,.83,1),240)));K=Kam(s,50,4.5);N=150;bpy.context.view_layer.update();w.rotation_mode='XYZ'
    tief=min((o.matrix_world@Vector(c)).z for n,o in T.items() if n.startswith('Rumpf') for c in o.bound_box);w0=w.location.z
    def setz(i):
        f=(i-8)/9;fall=1.3*max(0,1-max(0,f)**2) if i>=8 else 1.3;n=i-17;fe=-.018*math.exp(-n/5)*math.cos(n*1.1) if n>=0 else 0;auf_=n>=0
        w.rotation_euler=(0,math.radians(2.0*math.exp(-max(0,n)/6)*math.cos(max(0,n)*.8)) if auf_ else math.radians(2.0),math.radians(52));w.location=(-.10,.52,.29-tief+fall+fe)
        for j,q in enumerate(tel):q.location.z=(.24+.025 if j==0 else .19+.025)+min(0,fe)-(.012 if auf_ else 0)
        g=0 if n<2 else 730*(1-math.exp(-(n-2)/5.5)*math.cos((n-2)*.42)*1.0) if n<34 else 730
        if n<34 and g>0:g=round(g/2)*2+(n%2)
        txt=f'{int(max(0,min(999,g))):3d}'
        for j,z,q in D:
            m=an if z in ZI[txt[j]] else aus
            if q.data.materials[0]!=m:q.data.materials[0]=m
        u=i/(N-1);a=math.radians(mix(-100,-84,u));K(Vector((math.cos(a)*mix(9.8,8.9,weich(u)),math.sin(a)*mix(9.8,8.9,weich(u)),mix(6.9,6.3,u))),Vector((mix(-.1,-.05,u),mix(-.05,-.2,u),mix(.06,.02,u))),fokus=mix(10.2,9.3,u))
    return s,setz,dict(beweg=[w],blende=.4)

# ---------------------------------------------------------------- Handy
def handy(s,breite=71.,hoehe=153.,dick=8.,rad=11.,gross=4.):
    """Schlichtes Handy ohne Marke. Bildschirm zeigt ein Bild, das je Einstellung gewechselt wird. gross: Maßstab in der Szene"""
    e=bpy.data.objects.new('Handy',None);s.collection.objects.link(e);e.scale=(gross,)*3
    def platte_(b,h,d,r,mat,z,fase=0):
        bm=bmesh.new();P=[]
        for cx,cy,a0 in ((b/2-r,h/2-r,0),(-b/2+r,h/2-r,90),(-b/2+r,-h/2+r,180),(b/2-r,-h/2+r,270)):P+=[(cx+r*math.cos(math.radians(a0+q*7.5)),cy+r*math.sin(math.radians(a0+q*7.5))) for q in range(13)]
        f=bm.faces.new([bm.verts.new((x*SK,y*SK,z*SK)) for x,y in P])
        if d:
            g=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,verts=[v for v in g['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,d*SK));bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            if fase:bmesh.ops.bevel(bm,geom=[k for k in bm.edges if len(k.link_faces)==2 and k.calc_face_angle(0)>1.2],offset=fase*SK,segments=4,affect='EDGES',profile=.6)
        uv=bm.loops.layers.uv.new('UV')
        for f in bm.faces:
            for l in f.loops:l[uv].uv=(l.vert.co.x/(b*SK)+.5,l.vert.co.y/(h*SK)+.5)
        me=bpy.data.meshes.new('H');bm.to_mesh(me);bm.free()
        for p in me.polygons:p.use_smooth=len(p.vertices)<8 and bool(fase)
        me.materials.append(mat);o=bpy.data.objects.new('H',me);s.collection.objects.link(o);o.parent=e;return o
    platte_(breite,hoehe,dick,rad,stoff('rahmen',(.10,.10,.105),.28,1),-dick/2,1.6);platte_(breite-1.6,hoehe-1.6,.5,rad-.8,stoff('front',(.004,.004,.005),.05),dick/2-.35)
    m=bpy.data.materials.new('schirm');n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(.002,.002,.002,1);b.inputs['Roughness'].default_value=.06;t=n.new('ShaderNodeTexImage');t.name='BILD';t.interpolation='Cubic';t.extension='EXTEND'
    l.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.0;sb,sh=breite-5.,hoehe-5.;platte_(sb,sh,0,rad-2.6,m,dick/2+.22)
    for y,h in ((22,18),(-4,9)):o=kiste((0,0),(1.4,h,3),stoff('taste',(.10,.10,.105),.3,1),.6);o.parent=e;o.location=((breite/2+.3)*SK,y*SK,0)
    return e,t,m
class Schirm:
    """Bildfolge auf dem Handy: Ordner mit 0000.jpg … Es wird je Bild eine Datei geladen. AgX dunkelt helle Flächen ab, deshalb wird vorher gegengerechnet"""
    def __init__(k,t,ordner,n):k.t=t;k.o=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','schirm',ordner);k.n=n;k.im=None
    def __call__(k,i):
        f=os.path.join(k.o,f'{max(0,min(k.n-1,int(i))):04d}.jpg')
        if k.im is None:k.im=bpy.data.images.load(f);k.t.image=k.im
        elif k.im.filepath!=f:k.im.filepath=f;k.im.reload()

@einstellung
def platten_18():return platten_reihe(18,150)
@einstellung
def oben_drauf():
    """Von oben in den Flügel: Kabelkanal, Holmtasche, Gitter. Für die Beschriftung"""
    def kam(K,u,t,p):
        o=Vector((mix(-.27,-.19,weich(u)),mix(-1.17,-1.07,u),mix(2.82,2.76,u)));z=Vector((mix(-.21,-.13,weich(u)),-.13,.70));K(o,z,fokus=(z-o).length)
    return duesenszene(kam,.40,.42,170,46,2.8,anker={'kanal':(127.5,46.,72.),'holm':(161.,46.,72.),'gitter':(203.,46.,71.),'wand':(180.,35.,72.)})
# ---- Handy im Bild
def handyszene(ort=None):
    s=leer();s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;c=s.cycles;c.max_bounces=5;c.caustics_reflective=False;c.use_adaptive_sampling=True
    if ort:himmel2(s,ort,.55,.42);sonne(spiel(SONNE[ort]),(1,.62,.34),2.2,3)
    else:
        verlauf(s,(.004,.0045,.006),(.018,.02,.026));bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-9));bpy.context.object.data.materials.append(stoff('boden',(.020,.020,.022),.42))
        flaeche_licht((((-6,-5,7),(0,0,0),(3,3),(.86,.93,1),700),((6.5,3.5,1.5),(0,0,-1),(2,5),(1,.62,.26),900),((-6,5,0),(0,0,-1),(1.4,5),(.6,.78,1),420)))
    e,t,m=handy(s);m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.96;e.rotation_mode='QUATERNION';return s,e,t
def halten(e,blickvon,kipp,dreh,roll=0):
    """Handy zur Kamera drehen: kipp nach hinten, dreh zur Seite, roll in der Bildebene (90 = quer)"""
    v=Vector(blickvon).normalized();re=Vector((0,0,1)).cross(v).normalized();ob=v.cross(re);M=Matrix((re,ob,v)).transposed().to_quaternion();e.rotation_quaternion=M@Quaternion((0,1,0),math.radians(dreh))@Quaternion((1,0,0),math.radians(kipp))@Quaternion((0,0,1),math.radians(roll))
@einstellung
def handy_kauf():
    """Das Handy steigt ins Bild, LayerWing wird durchgescrollt, dann der Tipp auf Jetzt kaufen"""
    s,e,t=handyszene();S=Schirm(t,'seite_kauf',180);K=Kam(s,60);N=190
    def setz(i):
        u=i/(N-1);S(i);a=raus(i/18,4);tief=weich5((i-168)/18);e.location=(0,0,mix(-9,-1.75,a)-9*tief);halten(e,(0,-1,.0),mix(-30,-4,a)+1.2*math.sin(i*.035),mix(26,-8,raus(i/28,3))+mix(0,13,weich(u))+1.1*math.sin(i*.043),mix(-7,0,a)+.5*math.sin(i*.03));st=.988 if 135<=i<143 else 1;e.scale=(5.15*st,)*3
        K(Vector((0,mix(-17.2,-15.9,weich(u)),.35)),Vector((0,0,.0)))
    return s,setz,{}
@einstellung
def handy_seite():
    """Aus dem laufenden Spiel zurück: der Bildschirm füllt erst das Bild, dann sieht man das Handy, darauf die Webseite"""
    s,e,t=handyszene();A=Schirm(t,'spiel_ziele',80);S=Schirm(t,'seite_modelle',180);K=Kam(s,60);r=rund(Vector((0,1,.2)));N=230;akt=[0];G=5.15;sb,sh=.66*G,1.48*G;D=16.4
    def setz(i):
        d=weich5(i/26)
        if i<20:A(56+i)
        else:
            if not akt[0]:S.im=None;akt[0]=1
            S(max(0,(i-24)*180/206))
        kv=r(170+4*math.sin(3.58+i*.008)*d,-3*d,1);hb=2*D*math.tan(math.atan(18/60))*9/16;f0=sb/hb;nah=f0+(1-f0)*d;p=kv*D*nah
        # am Anfang: Bildschirmbreite = Bildbreite, Oberkante = Bildoberkante
        oben=sh/2-(D*f0*math.tan(math.atan(18/60)));re=Vector((0,0,1)).cross(kv).normalized();ob=kv.cross(re)
        halten(e,kv,mix(0,-4+1.5*math.sin(i*.041),d),mix(0,-9+15*weich((i-26)/190)+1.5*math.sin(i*.03),d),mix(0,.7*math.sin(i*.033),d));e.scale=(G,)*3;e.location=ob*(-(oben)*(1-d)+(-1.65+.05*math.sin(i*.05))*d)-kv*(.0422*G)
        K(p,Vector((0,0,0)))
    return s,setz,{}
