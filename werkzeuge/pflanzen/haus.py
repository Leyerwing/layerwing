"""LayerWing Flugspiel: Modellflughalle als echte Körper in Blender, daraus Ansichten für das Spiel: Farbe mal Verschattung, Neigung, Lampenlicht.
   blender -b --factory-startup --python haus.py -- zielordner [ansicht,...]     Einheiten wie im Spiel (6 = 1 m); x nach Osten, y nach Norden, z nach oben, Mitte des Hauses im Ursprung"""
import sys,os
HIER=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HIER,'pflanzen.py'),encoding='utf-8').read().split('FELDER=dict(')[0])
sys.path.insert(0,os.path.join(HIER,'..','startfilme','py'))      # szene.py
from mathutils import Vector,Matrix
import szene as SZ
PX=25.5;R=np.random.default_rng(5)
G={}
def N_(k):
    if k not in G:G[k]=Netz()
    return G[k]
def kiste(k,x0,x1,y0,y1,z0,z1,c):
    if x1<=x0 or y1<=y0 or z1<=z0:return
    P=np.array([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],float);Q=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];V=np.concatenate([P[list(q)] for q in Q]);N_(k).flaechen(V,np.arange(24).reshape(6,4),np.asarray(c,float),np.zeros(3))
def zyl(k,p,q,r,c,n=20,r1=None,deckel=True):
    p,q=np.array(p,float),np.array(q,float);d=nz(q-p);a=nz(np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]));b=np.cross(d,a);w=np.linspace(0,2*math.pi,n+1);K=a[None]*np.cos(w)[:,None]+b[None]*np.sin(w)[:,None];r1=r if r1 is None else r1
    N_(k).gitter(np.stack([p+K*r,q+K*r1])[None],np.asarray(c,float)[None,None,None],np.zeros(3))
    if deckel:
        for o,rr in ((p,r),(q,r1)):N_(k).gitter(np.stack([np.repeat(o[None],n+1,0),o+K*rr])[None],np.asarray(c,float)[None,None,None],np.zeros(3))
LAERCHE=np.array([.205,.140,.085]);GRAPHIT=np.array([.030,.031,.033]);SPERR=np.array([.50,.365,.215]);GELB=np.array([.88,.50,.018])
def dachh(x):return 20.5+(16-abs(x))*.54
def schalung(seite,oeff):
    """senkrechte Bretter, an Öffnungen (a0,a1,z0,z1) sauber abgelängt und aufgetrennt; dahinter eine dunkle Bahn, damit kein Licht durch die Fugen fällt. a läuft bei W/O entlang y, bei N/S entlang x"""
    L=24. if seite in 'WO' else 16.;br=1.06;n=int(round(2*L/br));br=2*L/n
    def setz(k,a0,a1,u,v,t0,t1,c):
        if seite=='W':kiste(k,-16-t1,-16-t0,a0,a1,u,v,c)
        elif seite=='O':kiste(k,16+t0,16+t1,a0,a1,u,v,c)
        elif seite=='S':kiste(k,a0,a1,-24-t1,-24-t0,u,v,c)
        else:kiste(k,a0,a1,24+t0,24+t1,u,v,c)
    for i in range(n):
        A0=-L+i*br;A1=A0+br;c=LAERCHE*R.uniform(.62,1.30)*(1+R.normal(0,.06,3)*np.array([1,.5,1]));gr=R.uniform(0,.55);c=c*(1-gr)+np.array([.165,.155,.14])*R.uniform(.7,1.2)*gr;t=R.uniform(0,.07);S=sorted({A0,A1,*[q for o in oeff for q in o[:2] if A0+.02<q<A1-.02]})
        for a0,a1 in zip(S[:-1],S[1:]):
            m=(a0+a1)/2;top=20.5 if seite in 'WO' else dachh(min(abs(A0),abs(A1)) if A0*A1>0 else 0)+.5;st=[(.9,top)]
            for o0,o1,z0,z1 in oeff:
                if not o0<m<o1:continue
                neu=[]
                for u,v in st:
                    if z0>u:neu.append((u,min(v,z0)))
                    if z1<v:neu.append((max(u,z1),v))
                st=[q for q in neu if q[1]-q[0]>.05]
            l_=.035 if a0==A0 else 0;r_=.035 if a1==A1 else 0
            for u,v in st:setz('holz',a0+l_,a1-r_,u,v,-.1,.22+t,c);setz('metall',a0,a1,u-.1,v+.1,-.4,-.1,(.012,.011,.010))
def rahmen(seite,a0,a1,z0,z1,teil,quer=(),glas='glas'):
    """Fensterrahmen in dunklem Metall, Sprossen, Scheibe leicht zurückgesetzt"""
    def k(cls,u0,u1,w0,w1,t0,t1,c):
        if seite=='W':kiste(cls,-16-t1,-16-t0,u0,u1,w0,w1,c)
        elif seite=='O':kiste(cls,16+t0,16+t1,u0,u1,w0,w1,c)
        elif seite=='S':kiste(cls,u0,u1,-24-t1,-24-t0,w0,w1,c)
        else:kiste(cls,u0,u1,24+t0,24+t1,w0,w1,c)
    b=.42;k('metall',a0,a1,z0,z0+b,-.5,.30,GRAPHIT);k('metall',a0,a1,z1-b,z1,-.5,.30,GRAPHIT);k('metall',a0,a0+b,z0+b,z1-b,-.5,.30,GRAPHIT);k('metall',a1-b,a1,z0+b,z1-b,-.5,.30,GRAPHIT);k('metall',a0-.15,a1+.15,z0-.22,z0,-.2,.52,GRAPHIT*2.2)
    for i in range(1,teil):m=a0+(a1-a0)*i/teil;k('metall',m-.16,m+.16,z0+b,z1-b,-.45,.12,GRAPHIT)
    for z in quer:k('metall',a0+b,a1-b,z-.13,z+.13,-.45,.10,GRAPHIT)
    k(glas,a0+b,a1-b,z0+b,z1-b,-.30,-.24,(.012,.014,.017))
def leuchte(seite,a,z):
    p={'W':(-16.75,a),'O':(16.75,a),'S':(a,-24.75),'N':(a,24.75)}[seite];zyl('metall',(*p,z-.75),(*p,z+.75),.30,GRAPHIT*1.3,18);q={'W':(-16.2,a),'O':(16.2,a),'S':(a,-24.2),'N':(a,24.2)}[seite];zyl('metall',(*p,z),(*q,z),.12,GRAPHIT,10)
    for s in (-1,1):zyl('lampe',(*p,z+s*.70),(*p,z+s*.765),.235,(1.,.66,.36),16);LAMPEN.append((*p,z+s*.95,s))
LAMPEN=[]
def halle():
    kiste('beton',-16.15,16.15,-24.15,24.15,-.4,.92,(.30,.285,.265))
    schalung('W',[(5,19,4.2,15.2),(-5.6,-.2,.9,14.8),(-20,-9,4.2,15.2)]);rahmen('W',5,19,4.2,15.2,3);rahmen('W',-20,-9,4.2,15.2,2)
    kiste('metall',-16.35,-15.6,-5.6,-.2,.9,14.8,GRAPHIT);kiste('lack',-16.45,-16.3,-5.25,-.55,1.05,14.45,GELB);kiste('glas',-16.5,-16.42,-3.45,-2.35,5.,12.6,(.012,.014,.017));zyl('metall',(-16.75,-4.75,6.2),(-16.75,-4.75,9.6),.09,(.5,.5,.5),10)
    schalung('O',[(-17,17,8.6,14.8)]);rahmen('O',-17,17,8.6,14.8,6)
    schalung('N',[(-11,11,.9,15.6)]);rahmen('N',-11,11,.9,15.6,5,(12.6,))
    schalung('S',[(-10.4,10.4,.0,13.8)])
    for s in (-1,1):kiste('metall',s*10.4-.42*(s>0)-.0,s*10.4+.42*(s<0)+.0,-24.45,-23.2,0,13.8,GRAPHIT)
    kiste('metall',-10.4,10.4,-24.45,-23.2,13.38,13.8,GRAPHIT)
    for x in (-13.2,13.2):leuchte('S',x,13.6)
    for y in (2.4,-7.4,21.6):leuchte('W',y,13.6)
    for x in (-13.6,13.6):leuchte('N',x,13.6)
    for i in range(23):kiste('dielen',-14,16,24.36+i,24.36+i+.93,.5,.8,np.array([.150,.098,.060])*R.uniform(.68,1.25))
    # Dach nur als Schattenkante für die Wände
    for s in (-1,1):
        P=np.array([[0,-25.8,29.2],[0,25.8,29.2],[s*17.8,25.8,29.2-.54*17.8],[s*17.8,-25.8,29.2-.54*17.8]]);N_('dach').flaechen(P,np.array([[0,1,2,3]]),GRAPHIT,np.zeros(3))
def raeume():
    """was man durch Fenster und Tor sieht"""
    # Werkstatt
    yb=-6.3
    for i in range(5):kiste('sperr',-13+i*5.2+.03,-13+(i+1)*5.2-.03,yb,yb+.2,0,14,SPERR*R.uniform(.86,1.1))
    for s in (-1,1):
        for i in range(3):kiste('wand_l' if s<0 else 'wand_r',s*13.0-.1,s*13.0+.1,-23.9+i*5.9+.03,-23.9+(i+1)*5.9-.03,0,14,SPERR*R.uniform(.86,1.1))
    kiste('beton',-13,13,-23.95,yb,-.2,.0,(.36,.35,.33));kiste('sperr',-13,13,-23.95,yb,14,14.2,SPERR*.9)
    for x in np.arange(-10.5,11,5.25):kiste('sperr',x-.35,x+.35,-23.9,yb,13.2,14,SPERR*.62)
    for x in (-6.4,6.4):kiste('metall',x-.32,x+.32,-22.5,-8,12.75,13.05,(.6,.6,.6));kiste('roehre',x-.25,x+.25,-22.4,-8.1,12.70,12.76,(1.,.86,.68))
    # Werkbank mit Schubladen
    kiste('sperr',-12.8,12.8,-10.6,yb,5.35,5.75,SPERR*.72)
    for i in range(8):
        x=-12.6+i*3.15
        for z0,z1 in ((.5,1.95),(2.05,3.5),(3.6,5.2)) if i%4!=2 else ((.5,5.2),):kiste('lack',x+.05,x+3.05,-10.35,-9.9,z0,z1,(.62,.61,.58));kiste('metall',x+1.1,x+2.,-10.5,-10.35,z1-.42,z1-.3,GRAPHIT*2)
    # drei geschlossene Drucker
    for i,x in enumerate((-10.4,-5.6,-.8)):
        y0,y1=-10.2,-6.6;w=2.0;z0,z1=5.75,10.3
        for a in (-w,w-.22):kiste('metall',x+a,x+a+.22,y0,y1,z0,z1,GRAPHIT*1.4)
        kiste('metall',x-w,x+w,y0,y1,z1-.5,z1,GRAPHIT*1.6);kiste('metall',x-w,x+w,y0,y1,z0,z0+.55,GRAPHIT*1.6);kiste('metall',x-w,x+w,y1-.1,y1,z0,z1,GRAPHIT*.8);kiste('roehre',x-w+.4,x+w-.4,y0+.3,y0+.4,z1-.62,z1-.52,(.9,.95,1.));kiste('metall',x-1.5,x+1.5,y0+.4,y1-.5,z0+.75,z0+.87,(.10,.10,.105))
        kiste('metall',x-w+.2,x+w-.2,-8.4,-8.2,z1-1.55,z1-1.35,(.4,.4,.4));kiste('metall',x-.35+i*.5-.5,x+.35+i*.5-.5,-8.7,-8.0,z1-2.2,z1-1.2,GRAPHIT);h=(1.7,1.1,.6)[i];c=((.80,.80,.76),GELB,(.80,.80,.76))[i];zyl('lack',(x-.1,-8.4,z0+.87),(x-.1,-8.4,z0+.87+h),.72,c,28,.62);kiste('bild',x+.75,x+1.65,y0-.04,y0,z1-.4,z1-.1,(.25,.5,.9))
    # Bildschirm mit Druckvorschau
    kiste('metall',3.4,8.6,-7.4,-7.2,6.5,9.6,GRAPHIT);kiste('bild',3.55,8.45,-7.46,-7.4,6.65,9.45,(.055,.060,.068));kiste('bild',4.6,7.9,-7.5,-7.46,6.95,9.2,(.11,.115,.125))
    for a,b,c,d_,k in ((4.9,5.3,7.15,9.0,0),(5.5,5.9,7.15,9.0,0),(6.1,6.4,7.15,8.6,1),(6.7,7.0,7.15,8.6,1),(7.2,7.6,7.15,8.1,0)):kiste('bild',a,b,-7.55,-7.5,c,d_,(.75,.75,.70) if k==0 else (.95,.62,.03))
    zyl('metall',(6,-7.3,5.75),(6,-7.3,6.6),.16,GRAPHIT);kiste('metall',4.6,7.4,-9.6,-8.6,5.75,5.85,(.05,.05,.055));kiste('metall',8.0,8.5,-9.4,-8.7,5.75,5.9,(.05,.05,.055))
    # Bord mit Filament
    kiste('sperr',-12.6,2.2,-8.2,yb,10.95,11.15,SPERR*.72);F=[(.82,.82,.78),(.82,.82,.78),GELB,(.035,.035,.038),(.33,.34,.35),(.82,.82,.78),GELB,(.82,.82,.78),(.56,.09,.05),(.035,.035,.038),(.82,.82,.78),(.06,.17,.36),(.33,.34,.35)]
    for i,c in enumerate(F):x=-12.+i*1.08;zyl('lack',(x,-7.4,11.98),(x+.40,-7.4,11.98),.80,c,28);[zyl('metall',(x+q,-7.4,11.98),(x+q+.05,-7.4,11.98),.86,GRAPHIT*1.5,28) for q in (-.06,.41)]
    # Lochwand mit Werkzeug
    kiste('lack',9.4,12.7,-6.6,yb,6.4,9.6,(.70,.69,.65))
    for i in range(7):x=9.6+i*.45;h=R.uniform(.6,1.3);kiste('metall',x,x+.13,-6.75,-6.6,9.3-h,9.3,(.42,.42,.43));kiste('lack',x-.07,x+.20,-6.85,-6.6,9.3-h-.8,9.3-h,GELB if i%3==0 else (.05,.05,.055))
    pass
    # rechts ein Regal mit Kisten, links hängen Flächen
    for z in (3.2,6.4,9.6):kiste('metall',11.0,12.9,-21.5,-12.5,z,z+.14,GRAPHIT*2)
    for y in (-21.5,-17,-12.6):kiste('metall',10.95,11.1,y,y+.14,0,11.6,GRAPHIT*2);
    for z in (0.,3.34,6.54,9.74):
        y=-21.2
        while y<-13.4:
            b=R.uniform(1.3,2.4);h=R.uniform(1.2,2.5)
            if R.random()<.86:kiste('lack',11.15,12.7,y,min(y+b,-12.8),z,z+h,[(.42,.29,.17),(.42,.29,.17),(.60,.59,.55),(.10,.11,.12)][R.integers(4)])
            y+=b+.18
    zyl('lack',(12.55,-11.3,2.6),(12.55,-11.3,5.),.38,(.52,.03,.02),20);zyl('metall',(12.55,-11.3,5.),(12.55,-11.3,5.4),.13,GRAPHIT)
    # Vereinsraum hinter den Fenstern
    kiste('lack',-15.4,15.4,23.4,23.5,99,100,(1,1,1));kiste('lack',-3.2,-3.0,-6,23.6,0,20,(.58,.54,.47));kiste('sperr',3.0,3.2,-6,23.6,0,20,SPERR*.8);kiste('sperr',-15.6,15.6,-6.,23.6,.6,.9,(.30,.19,.10));kiste('lack',-15.6,15.6,-6,23.6,18.5,18.7,(.52,.48,.42));kiste('lack',-15.6,15.6,9.2,9.4,0,18.5,(.56,.52,.45))
    kiste('sperr',-4.2,-3.2,6.,18.,6.6,6.8,SPERR*.55);kiste('sperr',-4.2,-3.2,6.,18.,10.4,10.6,SPERR*.55)
    for z in (6.8,10.6):
        y=6.4
        while y<17.4:
            b=R.uniform(.35,.6);h=R.uniform(1.,2.)
            if R.random()<.8:kiste('lack',-4.1,-3.4,y,y+b,z,z+h,np.array([.42,.40,.36])*R.uniform(.25,1.2,3))
            y+=b+.05+(R.random()<.2)*1.2
    for y in (8.6,15.6):zyl('metall',(-9,y,18.5),(-9,y,13.6),.05,GRAPHIT,8);zyl('lack',(-9,y,12.5),(-9,y,13.6),1.15,GRAPHIT*1.5,26,.35,False);zyl('lampe2',(-9,y,12.7),(-9,y,12.95),.55,(1.,.72,.42),20)
    kiste('sperr',-11.4,-6.6,6.2,17.8,5.4,5.7,SPERR*.7)
    for x in (-7.2,7.2):zyl('metall',(x,14.6,18.5),(x,14.6,14.2),.05,GRAPHIT,8);zyl('lack',(x,14.6,13.1),(x,14.6,14.2),1.15,GRAPHIT*1.5,26,.35,False);zyl('lampe2',(x,14.6,13.3),(x,14.6,13.55),.55,(1.,.72,.42),20)
    kiste('sperr',-9.6,9.6,13.,16.2,5.4,5.7,SPERR*.7)
    for x in np.arange(-8.4,9,2.8):
        for s in (-1,1):kiste('metall',x-.7,x+.7,14.6+s*2.4-.08,14.6+s*2.4+.08,3.4,6.8,GRAPHIT*1.5);kiste('metall',x-.7,x+.7,14.6+s*1.4-.9,14.6+s*1.4+.9,3.2,3.4,GRAPHIT*1.5)
    for y in (-19,-12.5,-3.,4.,11.,18.):zyl('metall',(12.4,y,20.),(12.4,y,15.2),.05,GRAPHIT,8);zyl('lampe2',(12.4,y,14.9),(12.4,y,15.2),.6,(1.,.74,.45),20)
    for y in np.arange(-1,22,7.):kiste('lack',8.6,9.0,y-2.2,y+2.2,9.4,13.4,GRAPHIT);kiste('lack',9.0,9.05,y-2.,y+2.,9.6,13.2,np.array([.35,.42,.50])*R.uniform(.5,1.2))
    kiste('sperr',8.4,8.6,-6,23.6,0,20,(.55,.51,.44))
def bf1_dazu(ort,vor,roll=0,g=.6,ohne=()):
    w,k,T=SZ.bf1(SZ.stoffe(.10));SZ.lage(w,vor,roll);w.scale=(g,g,g);w.location=ort
    for n in ohne:
        if n in T:T[n].hide_render=True
    return w,k,T
def flaechen_an_wand():
    M=SZ.stoffe(.08);X=SZ.laden('bf1');k=0
    for i,z in enumerate((10.9,8.2,5.5)):
        for n,(P,F) in X.items():
            if not n.startswith(('Fluegel_rechts','Querruder_rechts','Fluegel_r','Querruder_r')) :continue
            o=SZ.objekt(n+str(i),P,F,M['gelb'] if n.startswith('Q') else M['weiss']);o.scale=(.6,.6,.6);o.rotation_mode='XYZ'
            # Modell: x nach hinten, y nach rechts außen, z oben -> an der Westwand: y entlang der Wand, x nach unten, Oberseite zum Raum
            o.matrix_world=Matrix.Translation((-12.75,-21.6,z))@Matrix(((0,0,1),(0,1,0),(-1,0,0))).to_4x4()@Matrix.Scale(.6,4);k+=1
    print('Flächen an der Wand',k,[n for n in X][:40],flush=True)
# ---------- Werkstoffe je Durchgang
def werk(k,art):
    m=bpy.data.materials.new(k);m.use_nodes=True;n,l=m.node_tree.nodes,m.node_tree.links;n.clear();out=n.new('ShaderNodeOutputMaterial')
    def mt(op,*a):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate(a):
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:l.new(x,q.inputs[i])
        return q.outputs[0]
    f=n.new('ShaderNodeAttribute');f.attribute_name='Farbe';farbe=f.outputs['Color'];tc=n.new('ShaderNodeTexCoord');hoehe=None
    if k in ('lampe','lampe2','roehre','bild'):
        e=n.new('ShaderNodeEmission');l.new(farbe,e.inputs['Color']);e.inputs['Strength'].default_value=dict(lampe=26.,lampe2=150.,roehre=24.,bild=1.1)[k] if art=='licht' else 0;l.new(e.outputs[0],out.inputs['Surface']);return m
    k0=k;k=dict(wand_l='sperr',wand_r='sperr',dielen='holz').get(k,k)
    if k in ('holz','sperr','beton','metall','dach'):
        mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.16,3.2,3.2) if k0=='dielen' else dict(holz=(3.2,3.2,.16),sperr=(1.4,1.4,.22),beton=(.6,.6,.6),metall=(1,1,1),dach=(1,1,1))[k];gi=n.new('ShaderNodeNewGeometry');vm=n.new('ShaderNodeVectorMath');vm.operation='ADD';sk=n.new('ShaderNodeVectorMath');sk.operation='SCALE';cb=n.new('ShaderNodeCombineXYZ');l.new(gi.outputs['Random Per Island'],cb.inputs[0]);l.new(gi.outputs['Random Per Island'],cb.inputs[2]);l.new(cb.outputs[0],sk.inputs[0]);sk.inputs['Scale'].default_value=97. if k in ('holz','sperr') else 0
        l.new(tc.outputs['Object'],vm.inputs[0]);l.new(sk.outputs[0],vm.inputs[1]);l.new(vm.outputs[0],mp.inputs[0]);no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.9;no.inputs['Detail'].default_value=7;no.inputs['Roughness'].default_value=.62;no.inputs['Distortion'].default_value=.6 if k in ('holz','sperr') else 0;l.new(mp.outputs[0],no.inputs['Vector']);w=no.outputs[0]
        st=dict(holz=1.5,sperr=.7,beton=.8,metall=.12,dach=.2)[k];fk=mt('ADD',1-st*.5,mt('MULTIPLY',w,st));v=n.new('ShaderNodeVectorMath');v.operation='SCALE';l.new(farbe,v.inputs[0]);l.new(fk,v.inputs['Scale']);farbe=v.outputs[0];hoehe=w if k in ('holz','beton') else None
    bu=None
    if hoehe is not None:bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.55;bu.inputs['Distance'].default_value=.05;l.new(hoehe,bu.inputs['Height'])
    if art=='norm':
        e=n.new('ShaderNodeEmission');g=n.new('ShaderNodeNewGeometry');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.5,)*3;v.inputs[2].default_value=(.5,)*3;l.new(bu.outputs[0] if bu else g.outputs['Normal'],v.inputs[0]);l.new(v.outputs[0],e.inputs['Color']);l.new(e.outputs[0],out.inputs['Surface']);return m
    if art=='farbe':
        a=n.new('ShaderNodeAmbientOcclusion');a.samples=16;a.inputs['Distance'].default_value=2.2;v=n.new('ShaderNodeVectorMath');v.operation='SCALE';l.new(farbe,v.inputs[0]);l.new(mt('ADD',.18,mt('MULTIPLY',mt('POWER',a.outputs['AO'],1.2),.82)),v.inputs['Scale']);e=n.new('ShaderNodeEmission');l.new(v.outputs[0],e.inputs['Color']);l.new(e.outputs[0],out.inputs['Surface']);return m
    if k=='glas':
        t=n.new('ShaderNodeBsdfTransparent');t.inputs['Color'].default_value=(.86,.90,.90,1);l.new(t.outputs[0],out.inputs['Surface']);return m
    b=n.new('ShaderNodeBsdfPrincipled');l.new(farbe,b.inputs['Base Color']);b.inputs['Roughness'].default_value=dict(holz=.75,sperr=.55,beton=.7,metall=.42,lack=.45,dach=.5)[k];b.inputs['Metallic'].default_value=0
    if bu:l.new(bu.outputs[0],b.inputs['Normal'])
    l.new(b.outputs[0],out.inputs['Surface']);return m
def kam(blick,mitte,breite,hoehe,ab):
    """rechtwinklige Kamera: blick 'N' schaut nach Norden usw., 'U' von oben, 'D' nach oben"""
    s=bpy.context.scene;c=bpy.data.cameras.new('K');c.type='ORTHO';c.ortho_scale=max(breite,hoehe);c.clip_start=.02;c.clip_end=400;o=bpy.data.objects.new('K',c);s.collection.objects.link(o);s.camera=o
    d,h=dict(N=((0,1,0),(0,0,1)),S=((0,-1,0),(0,0,1)),O=((1,0,0),(0,0,1)),W=((-1,0,0),(0,0,1)),U=((0,0,-1),(0,1,0)),D=((0,0,1),(0,-1,0)))[blick];d,h=Vector(d),Vector(h);r=d.cross(h);o.matrix_world=Matrix.Translation(Vector(mitte)-d*ab)@Matrix((r,h,-d)).transposed().to_4x4();return o
# Ansicht: Blickrichtung, Mitte, Breite, Höhe, Abstand der Kamera von der Mitte, Durchgänge, Punkte je Einheit
SICHT=dict(w=('O',(-16,0,10.25),48,20.5,60,'fnl',PX),o=('W',(16,0,10.25),48,20.5,60,'fnl',PX),s=('N',(0,-24,15),32,30,60,'fnl',PX),n=('S',(0,24,15),32,30,60,'fnl',PX),
 i=('N',(0,-22.6,7.05),26,13.9,0,'l',PX),l=('W',(-8.2,-15.1,7.05),17.6,13.9,0,'l',PX),r=('O',(8.8,-15.1,7.05),17.6,13.9,0,'l',PX),f=('U',(0,-15.1,12.6),26,17.65,0,'l',18.),h=('U',(1,35.8,8),30,23,0,'fn',20.))
def lauf(wahl):
    szene();s=bpy.context.scene;halle();raeume();O={}
    for k,nn in G.items():O[k]=nn.objekt(k,None)
    w,k,T=SZ.bf1(SZ.stoffe(.10));w.scale=(.66,.66,.66);w.rotation_mode='QUATERNION';w.rotation_quaternion=Matrix(((0,1,0),(0,0,-1),(-1,0,0))).to_quaternion();w.location=(5.6,-7.6,11.7);bf1_dazu((-10.4,12.4,11.3),(-.35,-.93,-.10),.20);bf1_dazu((0.5,18.4,11.4),(.93,-.30,-.08),-.22);flaechen_an_wand()
    fremd=[o for o in s.objects if o.type=='MESH' and o.name not in [q.name for q in O.values()]]
    lichter=[]
    for x,y,z,sg in LAMPEN:
        L=bpy.data.lights.new('Spot','SPOT');L.energy=1500;L.color=(1,.62,.32);L.spot_size=math.radians(118);L.spot_blend=.9;L.shadow_soft_size=.25;o=bpy.data.objects.new('Spot',L);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi if sg>0 else 0,0,0);lichter.append(o)
    aussen=[k for k in O if k in ('holz','metall','beton','lack','glas','dach')]
    for v in wahl:
        b,m,B,H,ab,D,px=SICHT[v];kam(b,m,B,H,ab);s.render.resolution_x=int(round(B*px));s.render.resolution_y=int(round(H*px));s.render.resolution_percentage=100;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16'
        for d in D:
            art=dict(f='farbe',n='norm',l='licht')[d]
            for k,o in O.items():
                o.data.materials.clear();o.data.materials.append(werk(k,art));o.hide_render=(k=='dach' and v in 'fq') or (k=='wand_l' and v=='w') or (k=='wand_r' and v=='o') or (k=='dielen' and v!='h')
            for o in fremd:o.hide_render=art!='licht'
            for o in lichter:o.hide_render=art!='licht'
            c=s.cycles;c.max_bounces=8 if art=='licht' else 0;c.diffuse_bounces=5;c.glossy_bounces=2;c.transparent_max_bounces=8;c.samples=512 if art=='licht' else 96;c.use_denoising=art=='licht'
            if art=='licht':c.denoiser='OPENIMAGEDENOISE';c.sample_clamp_indirect=6
            s.render.film_transparent=art!='licht';s.render.filepath=os.path.join(ZIEL,f'haus_{v}_{d}.exr');t=time.time();bpy.ops.render.render(write_still=True);print('FERTIG',v,art,round(time.time()-t,1),'s',flush=True)
lauf(arg[1].split(',') if len(arg)>1 and arg[1]!='alle' else list(SICHT))
o_={}
for f in sorted(os.listdir(ZIEL)):
    if f.startswith('haus_') and f.endswith('.exr'):
        im=bpy.data.images.load(os.path.join(ZIEL,f));im.colorspace_settings.name='Non-Color';b,h=im.size;p=np.empty(b*h*4,'f');im.pixels.foreach_get(p);p=p.reshape(h,b,4)[::-1];a=np.clip(p[...,3:],1e-3,1);d=f[-5];q=p[...,:3]
        o_[f[:-4]]=np.round(np.clip(q/a if d!='l' else np.sqrt(np.clip(q,0,16)/16),0,1)*(255 if d!='l' else 65535)).astype('u1' if d!='l' else 'u2') if d!='f' else np.round(np.sqrt(np.clip(q/a,0,1))*255).astype('u1')
np.savez_compressed(os.path.join(HIER,'..','holen','haus.npz'),**o_);print('ALLES',len(o_),flush=True)
