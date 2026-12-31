"""Einstellungen für die Startseite: 60 Bilder je Sekunde, eigene Abendlandschaft statt der weichen Rundumbilder"""
from szenen import *
import landschaft as LS
import modell as MO
def abend(kraft=30,exp=.15,glut=.54,hoch_=5.2,himmel_=.10,wolken=1.,baeume=True,farbe=(1,.66,.36),mm=50,hoch=36,boden=11.,dreh_=0.,wer='bf1',schleife=None):
    s=leer();sun=LS.abendhimmel(s,hoch_,himmel_,wolken,dreh_=dreh_);film(s,exp,'AgX - Medium High Contrast');c=s.cycles;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=4;c.transparent_max_bounces=8;vor=set(bpy.data.objects);e=__import__('landschaft_s').landschaft_s(s,schleife) if schleife else LS.landschaft(s,baeume);land=set(bpy.data.objects)-vor;w,k,T=bf1(stoffe(glut)) if wer=='bf1' else MO.modell(wer,glut);D=scheibe(76,k,T) if wer=='bf1' else None
    # zwei Sonnen aus derselben Richtung: eine für das Flugzeug, eine schwächere für die Landschaft
    flug=set(bpy.data.objects)-vor-land;c1=bpy.data.collections.new('nurFlug');c2=bpy.data.collections.new('nurLand')
    for o in flug:
        if o.type=='MESH':c1.objects.link(o)
    for o in land:
        if o.type=='MESH' and o.name in s.objects:c2.objects.link(o)
    l1=sonne(sun,farbe,kraft,.53);l2=sonne(sun,farbe,boden,.53);l1.light_linking.receiver_collection=c1;l2.light_linking.receiver_collection=c2;l1.light_linking.blocker_collection=c1;K=Kam(s,mm,0,hoch);K.o.data.clip_end=60000;return s,rund(sun),w,k,T,D,K,e
@einstellung
def land_test():
    """nur Landschaft und Himmel zum Abstimmen: Bild 0 quer Richtung Sonne, 1 tiefer, 2 seitlich"""
    s,r,w,k,T,D,K,e=abend(mm=34,hoch=20.25)
    for o in list(T.values())+[D]:o.hide_render=True
    def setz(i):a,ne=[(0,-2),(-8,-9),(22,1),(0,14)][i%4];K((0,0,0),r(a,ne,10));e.location=(0,0,0)
    return s,setz,{}
def schleife(S,T):
    """glatte, geschlossene Bahn durch Stützwerte [(Zeit, Werte...)], Dauer T"""
    t=np.array([q[0] for q in S],float);V=np.array([q[1:] for q in S],float);n=len(t)
    def f(x):
        x=x%T;i=int(np.searchsorted(t,x,side='right')-1)%n;t0=t[i];t1=t[i+1] if i+1<n else t[0]+T;h=t1-t0;u=(x-t0)/h;P=[V[(i+k)%n] for k in (-1,0,1,2)];tm=(t0-t[i-1]) if i>0 else (t0+T-t[-1]);tp=(t[(i+2)%n]-t1)%T;m0=.5*((P[1]-P[0])/tm+(P[2]-P[1])/h)*h;m1=.5*((P[2]-P[1])/h+(P[3]-P[2])/tp)*h;u2=u*u;u3=u2*u;return (2*u3-3*u2+1)*P[1]+(u3-2*u2+u)*m0+(-2*u3+3*u2)*P[2]+(u3-u2)*m1
    return f
import numpy as np
TA=10.      # Länge der Schleife in Sekunden
def auftakt_(quer,fps=60,ueber=72,bahn=None,flug=126,mm=None,TA=TA,basis=0.,tempo=15.,land=None,**k):
    """Auftakt: der BF1 schwingt durch den Abendhimmel, die Kamera fliegt mit. Geschlossene Schleife, nur die Landschaft zieht weiter"""
    if land:k['schleife']=__import__('landschaft_s').Schleife(flug,tempo*TA,**land)
    s,r,w,kk,T,D,K,e=abend(mm=mm or (25.5 if quer else 27.),hoch=20.25 if quer else 36.,**k);N=int(TA*fps)+ueber
    #          Zeit  rechts  hoch  Abstand  Richtung  Nase  Rollen  Kamera: Seite, Höhe
    if bahn:B=schleife(bahn,TA)
    elif quer:B=schleife([(0.,3.95,.90,14.0,137,4,37,1.2,-2.7),(1.9,3.5,1.00,13.2,133,7,41,.2,-2.4),(3.7,2.9,1.20,12.9,125,9,29,-1.2,-2.1),(5.4,2.85,1.30,13.8,121,4,16,-1.8,-2.1),(7.1,3.75,1.25,15.0,127,-1,19,-.9,-2.5),(8.6,4.35,1.00,15.0,135,0,29,.6,-2.8)],TA)
    else:B=schleife([(0.,.15,2.5,16.4,137,4,43,0.,-1.6),(1.9,0.,2.7,15.6,133,7,49,-.6,-1.4),(3.7,-.5,2.9,15.2,125,9,34,-1.6,-1.1),(5.4,-.6,2.8,16.2,121,4,20,-2.0,-1.1),(7.1,.1,2.4,17.8,127,-1,23,-1.2,-1.4),(8.6,.4,2.2,17.6,135,0,34,-.3,-1.7)],TA)
    v=Vector(r(flug+basis,0))*tempo;FE=bpy.data.objects.get('Ferne')
    def setz(i):
        t=i/fps;X,Y,A,ri,na,ro,ks,kh=B(t);ri+=basis;ks+=basis;bl=r(ks+math.sin(t*2*math.pi/TA*3+1)*.10,kh+math.sin(t*2*math.pi/TA*4)*.08,1);re=bl.cross(Vector((0,0,1))).normalized();ob=re.cross(bl);c=v*(t-TA*.5);p=c+bl*A+re*X+ob*Y
        FE and setattr(FE,'location',(c.x,c.y,0));w.location=p;lage(w,r(ri,na+math.sin(t*2*math.pi/TA*5)*.5),math.radians(ro+math.sin(t*2*math.pi/TA*4+.6)*1.4));d=.02;ro2=B(t+d)[5];rate=(ro2-ro)/d;ruder(T,max(-.32,min(.32,rate*.010))+math.sin(t*2*math.pi/TA*7)*.015,.05+max(-.12,min(.16,(B(t+d)[4]-na)/d*.012)));D.rotation_euler=(-t*2*math.pi*2,0,0);K(c,c+bl*10)
    return s,setz,dict(n=N,schwelle=.03)
@einstellung
def auftakt_quer():return auftakt_(True)
@einstellung
def auftakt_hoch():return auftakt_(False)

@einstellung
def schluss_breit():
    """Schlussbild: hinter dem BF1 her, der Sonne entgegen. Geschlossene Schleife von 8 s"""
    return auftakt_(True,flug=0,TA=8.,mm=27,bahn=[(0.,2.2,-.15,11.2,26,3,20,-2.,-7.2),(1.6,2.6,.05,10.9,33,5,29,-1.4,-6.9),(3.1,2.8,.10,11.2,28,3,10,-1.0,-6.6),(4.7,2.4,-.10,11.9,15,1,-13,-1.6,-7.0),(6.2,1.9,-.25,11.9,14,2,-7,-2.3,-7.4)])
WI=float(__import__('os').environ.get('WINKEL','112'));FOTO=dict(dreh_=WI,kraft=7.6,boden=9.,exp=.0,glut=.15,himmel_=.12,hoch_=11.,farbe=(1,.74,.48))
@einstellung
def buehne_bf1():
    """Bühne: der BF1 im Fotolicht, Sonne schräg hinter der Kamera. Schleife von 8 s, 16:10"""
    return auftakt_(True,flug=150,TA=8.,mm=40,basis=WI,bahn=[(0.,.0,.15,14.2,148,3,-14,0.,-15.),(1.6,-.2,.05,13.6,143,5,-24,1.6,-16.),(3.1,.1,-.05,13.8,150,3,-10,2.4,-16.4),(4.7,.3,.0,14.6,158,0,6,1.4,-15.4),(6.3,.2,.15,14.9,156,0,0,-.4,-14.6)],**FOTO)
def BUEHNE_LAND():return dict(saat=int(__import__('os').environ.get('SAAT','16')),fluss=[(150.,46.,9.)])
@einstellung
def buehne_s():
    """Bühne ohne sichtbaren Übergang: die Landschaft wiederholt sich nach genau einem Umlauf"""
    return auftakt_(True,flug=150,TA=8.,mm=40,basis=WI,tempo=30.,land=BUEHNE_LAND(),bahn=[(0.,.0,.15,14.2,148,3,-14,0.,-15.),(1.6,-.2,.05,13.6,143,5,-24,1.6,-16.),(3.1,.1,-.05,13.8,150,3,-10,2.4,-16.4),(4.7,.3,.0,14.6,158,0,6,1.4,-15.4),(6.3,.2,.15,14.9,156,0,0,-.4,-14.6)],**FOTO)
def saat_(n):return int(__import__('os').environ.get('SAAT',n))
@einstellung
def auftakt_s():
    """Auftakt quer über der Landschaft, die sich wiederholt"""
    return auftakt_(True,tempo=25.,land=dict(saat=saat_(31),fluss=[(175.,50.,9.)],kamm=(1500.,46.)))
@einstellung
def auftakt_sh():return auftakt_(False,tempo=25.,land=dict(saat=saat_(31),fluss=[(175.,50.,9.)],kamm=(1500.,46.)))
@einstellung
def schluss_s():
    """Schlussbild über dem Fluss, der Sonne entgegen"""
    return auftakt_(True,flug=40,TA=8.,mm=27,tempo=25.,land=dict(saat=saat_(11),fluss=[(215.,50.,9.)],kamm=(1500.,46.)),bahn=[(0.,2.2,-.15,11.2,26,3,20,-2.,-7.2),(1.6,2.6,.05,10.9,33,5,29,-1.4,-6.9),(3.1,2.8,.10,11.2,28,3,10,-1.0,-6.6),(4.7,2.4,-.10,11.9,15,1,-13,-1.6,-7.0),(6.2,1.9,-.25,11.9,14,2,-7,-2.3,-7.4)])
FOTOS={'bf2':(148,4,-16,23.,-15.,60),'busch':(150,5,-16,25.,-14.,60),'f2':(146,6,-26,21.5,-13.,58),'c160':(148,4,-15,29.,-13.5,60),'vl3':(150,5,-17,25.,-13.,60),'vektor64':(148,6,-20,24.0,-13.5,60),'bf1':(148,3,-16,15.5,-15.,58)}
def foto_(wer,hk=36*10/16):
    """Standbild eines Modells in derselben Landschaft und im selben Licht wie die Bühne"""
    ri,na,ro,A,kh,mm=FOTOS[wer];s,r,w,k,T,D,K,e=abend(mm=mm,hoch=hk,wer=wer,schleife=__import__('landschaft_s').Schleife(150,240.,**BUEHNE_LAND()),**FOTO);X={'bf2':(0,-.1),'busch':(0,-.35),'f2':(0,-.1),'c160':(0,-.3),'vl3':(0,-.1),'vektor64':(-.5,-.15),'bf1':(0,0)}[wer]
    if wer=='vektor64':
        import szenen_blatt as SB;SB.servos(wer,k,0,{})      # die Servos sitzen oben im Flügel, Hebel und Gestänge sind zu sehen
    def setz(i):
        bl=r(WI,kh);re=bl.cross(Vector((0,0,1))).normalized();ob=re.cross(bl);w.location=bl*A+re*X[0]+ob*X[1];lage(w,r(WI+ri,na),math.radians(ro));MO.stellung(wer,T,.07,.07,.02,.4 if wer=='c160' else 0);K(Vector((0,0,0)),bl*10)
    return s,setz,{}
for _w in FOTOS:einstellung((lambda q:type(foto_)(foto_.__code__,foto_.__globals__,'foto_'+q,(q,36*10/16)))(_w))

BF2_BILD={'quer':(True,25.5,126,TA,0.,15.,None,(4.15,1.05,20.5,137,4,33,1.2,-2.7)),'hoch':(False,27.,126,TA,0.,15.,None,(.1,3.4,23.5,137,4,40,0.,-1.6)),
 'schluss':(True,27.,40,8.,0.,25.,dict(saat=11,fluss=[(215.,50.,9.)],kamm=(1500.,46.)),(2.9,-.25,17.5,26,3,20,-2.,-7.2))}
def bild_bf2(art):
    """Standbilder mit dem BF2 an der Stelle der Filme: Startbild quer und hoch, Schlussbild. Erstes Bild der alten Filme, nur steht der BF2 darin"""
    quer,mm,flug,ta,basis,tempo,land,(X,Y,A,ri,na,ro,ks,kh)=BF2_BILD[art];k=dict(schleife=__import__('landschaft_s').Schleife(flug,tempo*ta,**land)) if land else {}
    s,r,w,kk,T,D,K,e=abend(mm=mm,hoch=20.25 if quer else 36.,wer='bf2',**k);v=Vector(r(flug+basis,0))*tempo;FE=bpy.data.objects.get('Ferne')
    def setz(i):
        bl=r(ks+math.sin(1)*.10,kh,1);re=bl.cross(Vector((0,0,1))).normalized();ob=re.cross(bl);c=v*(-ta*.5)
        FE and setattr(FE,'location',(c.x,c.y,0));w.location=c+bl*A+re*X+ob*Y;lage(w,r(ri,na),math.radians(ro));MO.stellung('bf2',T,.07,.07,0);K(c,c+bl*10)
    return s,setz,dict(schwelle=.03)
@einstellung
def bf2_quer():return bild_bf2('quer')
@einstellung
def bf2_hoch():return bild_bf2('hoch')
@einstellung
def bf2_schluss():return bild_bf2('schluss')

# ---------------------------------------------------------------- Drucken und Bauen, Querformat
HKF=88.        # so hoch ist der Flügel am Ende des Films gedruckt
@einstellung
def fluegel_waechst(N=348):
    """Der Außenflügel wächst bis zur halben Höhe. Die Kamera steigt mit und endet mit Blick in den Schnitt, die Düse hält an der Hinterkante"""
    s=leer();film(s,.62,'AgX - Medium High Contrast');c=s.cycles;c.transparent_max_bounces=40;c.max_bounces=5;c.diffuse_bounces=3;c.transmission_bounces=3;verlauf(s,(.0016,.0017,.0020),(.026,.029,.036));DT.KAPPE.clear()
    W=filament('pla',WEISS_,.22,tiefe=.035,schicht=.8,kappe=True);R=filament('rippe',WEISS_,.36,kappe=True,tiefe=0);H=filament('heiss',WEISS_,.3,True);I=filament('innen',WEISS_,.3);H.node_tree.nodes['SCHWEIF'].inputs[1].default_value=-1/30.;H.node_tree.nodes['GLUT'].inputs[1].default_value=9
    WR=Lage(188,46,0,0,0);P,F=DT.TT['Fluegel_rechts'];F=np.asarray(F);F=F[~(np.abs(P[F][:,:,1]-125.)<.02).all(1)];objekt('Fluegel_rechts',WR(P[:,[0,2]],P[:,1]-125.)/SK,F if WR.sp>0 else F[:,::-1],W,40);lattice('Fluegel_rechts',125.,1,HKF+14,WR,R,dh=2.,weit=(-12,20))
    PL.platte();bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.02));bpy.context.object.data.materials.append(stoff('tisch',(.014,.0145,.016),.42))
    for m in bpy.data.materials:
        if m.name.startswith('pei'):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.032,.032,.035,1)
    kopf=druckkopf();g=glimmen();g.data.energy=.5;bk=bpy.data.objects.new('Balken',None);s.collection.objects.link(bk)
    for c_,gr,m,z in (((0,27),(2400,11,20),stoff('schiene',(.016,.016,.018),.36),34),((0,20.6),(2400,3,7),stoff('fuehrung',(.5,.5,.52),.25,1),40)):o=kiste(c_,gr,m,1,0,z);o.parent=bk
    flaeche_licht((((-3.4,-2.9,4.4),(0,0,.7),(2.4,1.6),(.93,.96,1),330),((3.3,2.6,2.3),(0,0,.7),(1.2,2.4),(1,.66,.30),185),((-3.6,2.9,2.0),(0,0,.8),(1.,2.4),(.74,.86,1),80)))
    K=Kam(s,50,0,20.25);hs=list(range(1,int(HKF)+1));Q={h:[gleich(l,.8 if j==0 else .6,True,2 if j==0 else 0) for j,l in enumerate(ringe('Fluegel_rechts',125.+h))] for h in hs};DN=[H.node_tree.nodes['DUESE'].outputs[0],H.node_tree.nodes['LAENGE'].outputs[0]];alt=[]
    # Umlauf der Düse: gleichmäßig, am Ende sanft bis zur Hinterkante
    fps=60;v=[.52*(1-weich((i-(N-70))/70)) for i in range(N)];ph=np.cumsum([0]+v[:-1])/fps;ende=Bahn(Q[hs[-1]][0],WR);q=ende.q;j=int(np.argmax(q[:,0]));ziel=ende.s[j]/ende.L;ph=ph-ph[-1]+ziel-.004
    fest=[Vector(WR(np.array([p]),HKF)[0]) for p in ()]
    def hoehe(u):return 1.2+(HKF-1.2)*(.30*u+.70*weich(u/.97))
    def setz(i):
        i=min(max(i,0),N-1);u=i/(N-1);h=min(HKF-.001,hoehe(u));L=Q[min(hs,key=lambda k:abs(k-h))];B=Bahn(L[0],WR);d=(ph[i]%1)*B.L;x=B(d,h);kopf.location=x;bk.location=(0,x.y,x.z);y=B(d-3,h+1.6);g.location=y;g.data.energy=.5*(1-.75*weich((u-.92)/.08));DN[0].default_value=d;DN[1].default_value=B.L
        for k in DT.KAPPE:k.outputs[0].default_value=h*SK-.0030
        for o in alt:ohne(o)
        alt.clear();V,F_,A=wulst(L[0],h,True,WR,w=.62,lh=.42,M=8);alt.append(netz('ring',V,F_,H,A));alt.append(netz('ringe',*sammeln([wulst(l,h-k*.34,True,WR,w=.56,lh=.36,M=6) for k in range(0,4) for l in (L[1:] if k==0 else L)])[:2],I))
        e=weich5(u/.985);a=math.radians(mix(-131,-98,e));el=math.radians(mix(17,41,e));D=mix(3.0,3.95,weich(u*1.06));z=Vector((mix(-.18,.08,e),mix(-.10,.0,e),mix(.07,h*SK*.80,weich(u*3))));K(z+Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))*D,z)
    top=Q[hs[-1]][0]
    def P_(x,z,h=HKF):return Vector(WR(np.array([[x,z]]),h)[0])
    return s,setz,dict(n=N,schwelle=.06,format='exr',top=top,P=P_)
def kopf_druck_(quer,N=252):
    """Auftakt, zweite Szene: die Düse druckt den Flügel. Flügel rechts, links bleibt Platz für die Schrift; hochkant oben"""
    def kam(K,u,t,p):
        e=weich(u)
        if quer:o=Vector((mix(-1.62,-1.28,e),mix(-2.06,-2.28,e),mix(2.24,2.02,e)));z=Vector((mix(-1.02,-.92,e),.10,mix(.60,.62,e)))
        else:o=Vector((mix(-1.02,-.72,e),mix(-2.05,-2.12,e),mix(1.95,1.84,e)));z=Vector((mix(-.46,-.30,e),.02,mix(.26,.29,e)))
        K(o,z,fokus=(p-o).length)
    return duesenszene(kam,.90,.40,N,(50 if quer else 44),5.,hoch=20.25 if quer else 36.,fps=60,matt=.62,lage_=dict(tiefe=float(__import__('os').environ.get('TIEFE','.018')),schicht=float(__import__('os').environ.get('SCHICHT','.8'))))
@einstellung
def kopf_druck_q():return kopf_druck_(True)
@einstellung
def kopf_druck_h():return kopf_druck_(False)
@einstellung
def kopf_bau_q():return bau_(254,1.3,Vector((-4.55,.15,0)),42,20.25,1.20)
@einstellung
def kopf_bau_h():return bau_(254,1.3,Vector((.05,-2.6,0)),42,36.)
@einstellung
def bau_breit(N=330):return bau_(N)
def bau_(N=330,tempo=1.,schub=Vector((0,0,0)),mm=42,hoch=20.25,weit=1.):
    """Die Teile des BF1 finden über der Schneidematte zusammen, dann hebt er ab"""
    s=leer();studio(s,.05,.25,'AgX - Medium High Contrast');s.render.film_transparent=False;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,1,1);s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3
    M=dict(weiss=pla('w',(.86,.86,.84),.02,.38,None),gelb=pla('g',(.93,.52,.012),.02,.38,None),motor=stoff('motor',(.05,.05,.055),.3,.85),dunkel=stoff('dunkel',(.02,.02,.022),.32),servo=stoff('servo',(.015,.05,.2),.4));M['rumpf']=M['weiss'];M['innen']=M['weiss'];w,k,T=bf1(M);T['Prop'].rotation_mode='XYZ'
    m=matte();bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-1.0));bpy.context.object.data.materials.append(m)
    flaeche_licht((((-6,6,9),(0,0,0),(3,3),(1,.95,.88),1500),((9,-3,3.6),(0,0,0),(1,4),(1,.66,.28),560),((-8,-5,4),(0,0,0),(1.2,4),(.7,.82,1),240)))
    V={'Rumpf_vorne':((-120,0,0),0,0),'Motor_A2212':((-330,60,0),40,.30),'Haube':((-150,-210,60),-24,.34),'Rumpf_hinten_VLeitwerk':((230,0,0),0,.04),'Ruder_rechts':((400,130,20),18,.40),'Ruder_links':((400,-130,20),-18,.44),'Fluegel_Mitte':((40,-20,170),0,.16),'Holmverbinder_rechts':((-70,170,90),14,.22),'Holmverbinder_links':((-70,-170,90),-14,.22),'Raststift_rechts':((160,210,90),30,.26),'Raststift_links':((160,-210,90),-30,.26),'Fluegel_rechts':((0,390,120),16,.28),'Fluegel_links':((0,-390,120),-16,.28),'Querruder_rechts':((190,480,120),26,.46),'Querruder_links':((190,-480,120),-26,.46),'Prop':((-400,20,0),70,.5),'Spinner':((-440,-60,0),30,.54),'Servo1':((300,210,0),30,.36),'Servo-1':((300,-210,0),-30,.36)}
    Q={}
    for n,o in T.items():
        c=sum((Vector(q) for q in o.bound_box),Vector())/8;q=bpy.data.objects.new('H_'+n,None);s.collection.objects.link(q);q.parent=k;q.location=o.location+c;o.parent=q;o.location=o.location-q.location;Q[n]=(q,q.location.copy())
    K=Kam(s,mm,0,hoch)
    def setz(i):
        t=i/60*tempo
        for n,(q,o0) in Q.items():(dx,dy,dz),dr,a=V[n];e=1-weich5((t/3.5-a*.62)/(1-.62*.54));q.location=o0+Vector((dx,dy,dz))*SK*e;q.rotation_euler=(0,0,math.radians(dr)*e)
        h=weich5((t-3.45)/2.0);w.location=(0,0,1.9*h);w.rotation_mode='XYZ';w.rotation_euler=(math.radians(-7*h),math.radians(5*h),math.radians(118-4.2*t));T['Prop'].rotation_euler=(.4+max(0,t-3.3)**2*12,0,0)
        z=Vector((mix(.25,.0,weich(t/5.5)),mix(.42,.62,weich(t/5.5)),0))+schub;K(z+Vector((0,-8.4,mix(17.8,17.2,weich(t/5.5))))*weit,z)
    return s,setz,dict(n=N,format='exr',schwelle=.05)
def platte_(nr,N=150):
    """Eine Druckplatte, auf der die Teile von unten nach oben wachsen. Quadrat, durchsichtiger Grund"""
    s=leer();studio(s,.05,.25,'AgX - Medium High Contrast');s.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.85,1);s.cycles.transparent_max_bounces=24;DT.KAPPE.clear();M=stoffe2(.10)
    PL.platte();vor=set(bpy.data.objects);PL.teile(nr,M)
    for m in (M['weiss'],M['gelb']):kappen(m,1.6,2.2)
    O=list(set(bpy.data.objects)-vor);bpy.context.view_layer.update();HO=max((o.matrix_world@Vector(c)).z for o in O for c in o.bound_box)
    for m in bpy.data.materials:
        if m.name.startswith('pei'):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.014,.014,.015,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.62
    flaeche_licht((((-1.2,-7.2,6.2),(0,0,.8),(3.0,3.0),(1,.97,.92),900),((5.6,2.2,3.4),(0,0,1.),(1.6,3.4),(1,.70,.36),460),((-5.6,3.0,3.6),(0,0,1.),(1.4,3.4),(.72,.84,1),300)));K=Kam(s,60,0,36)
    a=math.radians(-62);z=Vector((0,0,.98));K(z+Vector((math.cos(a)*6.3,math.sin(a)*6.3,3.7)),z)
    def setz(i):
        h=HO*(i+.35)/(N-1)
        for k in DT.KAPPE:k.outputs[0].default_value=h if i<N-1 else 1e6
    return s,setz,dict(n=N,alpha=True,schwelle=.04)
for _n in (1,2,3,4,5):einstellung(type(platte_)(platte_.__code__,platte_.__globals__,'platte_%d'%_n,(_n,150)))
