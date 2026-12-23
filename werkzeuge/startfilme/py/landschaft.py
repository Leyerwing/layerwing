"""Abendlandschaft in voller Schärfe: Himmel, Wolken, Hügel, Felder, Hecken, Wälder, Wasser, Dunst.
Maßstab: 1 Einheit = 1 m in der Landschaft. Die Kamera steht im Ursprung, der Boden liegt gut 100 m tiefer, die Sonne steht über +Y."""
from szene import *
import numpy as np,bmesh,os,math
def flaeche_schnell(name,V,F,mat,glatt=True):
    me=bpy.data.meshes.new(name);V=np.asarray(V,np.float32);F=np.asarray(F,np.int32);k=F.shape[1];me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32));me.update(calc_edges=True)
    if glatt:me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
HOCH=118.      # Flughöhe über dem Talboden
# ------------------------------------------------------------------ Rauschen
def perlin(x,y,seed=0):
    x=np.asarray(x,np.float64);y=np.asarray(y,np.float64);xi=np.floor(x).astype(np.int64);yi=np.floor(y).astype(np.int64);xf=(x-xi).astype(np.float32);yf=(y-yi).astype(np.float32);u=xf*xf*xf*(xf*(xf*6-15)+10);v=yf*yf*yf*(yf*(yf*6-15)+10)
    def g(ix,iy,dx,dy):
        h=(ix*374761393+iy*668265263+seed*1442695041)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;h=h^(h>>16);a=((h&0xffff).astype(np.float32))*(2*np.pi/65536.);return np.cos(a)*dx+np.sin(a)*dy
    a=g(xi,yi,xf,yf);b=g(xi+1,yi,xf-1,yf);c=g(xi,yi+1,xf,yf-1);d=g(xi+1,yi+1,xf-1,yf-1);p=a+(b-a)*u;q=c+(d-c)*u;return (p+(q-p)*v)*1.5
def fbm(x,y,okt=5,seed=0,gain=.5):
    s=0;a=1;n=0
    for i in range(okt):s=s+a*perlin(x*2**i+i*17.3,y*2**i-i*9.1,seed+i*7);n+=a;a*=gain
    return s/n
def grat(x,y,okt=5,seed=0):
    s=0;a=1;n=0
    for i in range(okt):s=s+a*(1-np.abs(perlin(x*2**i+i*11.7,y*2**i+i*5.3,seed+i*5)))**2;n+=a;a*=.5
    return s/n
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def hoehe(x,y):
    """Gelände: sanfte Hügel, hinten Bergketten. Unter der Kamera ein Tal"""
    r=np.hypot(x,y);h=46*fbm(x/1250.,y/1250.,5,3)+13*fbm(x/330.,y/330.,4,9);h=h+sm(2600,6500,r)*(70+150*fbm(x/3100.+2.2,y/3100.,4,21));h=h+sm(6000,11000,r)*(150+820*(grat(x/5200.+.7,y/5200.,6,33)-.42)*sm(6500,13000,r));h=h-26*np.exp(-(r/1000.)**2);return h-HOCH
WASSER=-HOCH-17.
# ------------------------------------------------------------------ Karte: Felder, Wege, Hecken, Wald
KX,KY,KR=(-3600.,3600.),(60.,5200.),1.6      # Ausschnitt in m, Auflösung m je Bildpunkt
PAL=np.array([(.050,.115,.018),(.075,.150,.022),(.040,.095,.018),(.330,.235,.060),(.400,.300,.090),(.105,.066,.036),(.110,.170,.020),(.060,.130,.022),(.030,.080,.016),(.055,.125,.030),(.090,.160,.028),(.250,.200,.050)],np.float32)
def waldwert(x,y):return fbm(x/640+3.1,y/640,4,71)+.16*fbm(x/70,y/70,3,72)-.115
def felder(x,y,fein=True):
    """Farbe, Abstand zum Feldrand, Zufallszahl des Feldes, Wald ja/nein"""
    w=math.radians(17);G=255.;wx=x+38*fbm(x/420,y/420,2,51)+6*fbm(x/60,y/60,2,52);wy=y+38*fbm(x/420+5,y/420,2,53)+6*fbm(x/60,y/60+3,2,54);a=(wx*math.cos(w)+wy*math.sin(w))/G;b=(-wx*math.sin(w)+wy*math.cos(w))/(G*.72);ai=np.floor(a).astype(np.int64);bi=np.floor(b).astype(np.int64);d1=np.full(x.shape,9e9,np.float32);d2=d1.copy();idx=np.zeros(x.shape,np.int64)
    for du in (-1,0,1):
        for dv in (-1,0,1):
            p,q=ai+du,bi+dv;h=(p*73856093+q*19349663)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;h1=(h&0xffff)/65536.;h2=((h>>16)&0xffff)/65536.;d=np.maximum(np.abs(a-(p+.5+.62*(h1-.5))),np.abs(b-(q+.5+.62*(h2-.5)))).astype(np.float32);n=d<d1;d2=np.where(n,d1,np.minimum(d2,d));idx=np.where(n,h,idx);d1=np.where(n,d,d1)
    ed=(d2-d1)*G*.5;c=PAL[(idx>>5)%len(PAL)];c=c*(.82+.36*((idx>>9)%97)/97.)[...,None]
    if fein:      # Fahrgassen und Furchen in Richtung des Feldes, Wege, Säume
        wi=((idx>>7)%2)*1.571+w+(((idx>>11)%64)/64.-.5)*.25;t=x*np.cos(wi)+y*np.sin(wi);st_=.5+.5*np.sin(t*2*np.pi/3.4);tr=np.abs((t/21.)%1-.5)<.055;c=c*(1-.13*st_*(((idx>>3)%3)>0))[...,None];c=np.where((tr&(((idx>>5)%len(PAL))>2))[...,None],c*.62,c)
    c=c*(1+.34*fbm(x/90,y/90,4,61)+(.22*fbm(x/11,y/11,3,62) if fein else 0))[...,None]
    if fein:
        weg=ed<2.1;c=np.where((weg&((idx%5)<2))[...,None],np.array([.30,.25,.17],np.float32),c);c=np.where(((ed<5.)&~weg)[...,None],np.array([.050,.085,.018],np.float32)*(1+.3*fbm(x/7,y/7,2,63))[...,None],c)
    wa=waldwert(x,y)>0;c=np.where(wa[...,None],np.array([.026,.044,.012],np.float32)*(1+.5*fbm(x/26,y/26,3,64))[...,None],c);return np.clip(c,.004,1),ed,idx,wa
NAH_WALD,NAH_HECKE=2500.,2100.
def karte():
    """Farbkarte der Felder und Punkte für Bäume. Läuft einmal und wird im Arbeitsordner abgelegt"""
    b_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','');f=b_+'landschaft7'
    if os.path.exists(f+'.npz') and os.path.exists(f+'.png'):return f+'.png',np.load(f+'.npz')['baum']
    R=np.random.default_rng(12);nx=int((KX[1]-KX[0])/KR);ny=int((KY[1]-KY[0])/KR);farbe=np.zeros((ny,nx,3),np.float32);X0=(KX[0]+(np.arange(nx)+.5)*KR).astype(np.float32)
    for j0 in range(0,ny,200):
        yy=(KY[0]+(np.arange(j0,min(ny,j0+200))+.5)*KR).astype(np.float32);x,y=np.meshgrid(X0,yy);farbe[j0:j0+200]=felder(x,y)[0]
    im=bpy.data.images.new('karte_',nx,ny);px=np.ones((ny,nx,4),np.float32);px[...,:3]=farbe**(1/2.2);im.pixels.foreach_set(px.ravel());im.update();im.filepath_raw=f+'.png';im.file_format='PNG';im.save();bpy.data.images.remove(im)
    P=[];win=math.radians(45)
    def raster(st,zit,rmax):
        gx,gy=np.meshgrid(np.arange(-rmax,rmax,st),np.arange(40,rmax,st));gx=gx+R.uniform(-zit,zit,gx.shape);gy=gy+R.uniform(-zit,zit,gy.shape);m=(np.hypot(gx,gy)<rmax)&(np.arctan2(np.abs(gx),gy)<win);return gx[m],gy[m]
    x,y=raster(6.4,2.7,NAH_WALD);m=waldwert(x,y)>0;x,y=x[m],y[m];P.append(np.stack([x,y,R.uniform(.72,1.24,len(x)),np.zeros(len(x))],1))
    x,y=raster(3.,1.4,NAH_HECKE);_,ed,idx,wa=felder(x,y,False);m=(ed>1.6)&(ed<5.)&~wa&(((idx>>4)%7)<6)&(fbm(x/160,y/160,3,81)>-.24);x,y=x[m],y[m];z=R.random(len(x));gr=np.where(z<.62,R.uniform(.20,.42,len(x)),R.uniform(.55,1.12,len(x)));m=(z<.62)|(z>.84);P.append(np.stack([x[m],y[m],gr[m],np.ones(m.sum())],1))
    x,y=raster(9.,4.,3600);_,ed,idx,wa=felder(x,y,False);m=(np.hypot(x,y)>NAH_HECKE)&(ed>1.6)&(ed<8.)&~wa&(((idx>>4)%7)<5)&(fbm(x/160,y/160,3,81)>-.05);x,y=x[m],y[m];P.append(np.stack([x,y,R.uniform(.6,1.25,len(x)),np.ones(len(x))],1))
    x,y=raster(60.,28.,2600);m=(waldwert(x,y)<0)&(R.random(len(x))<.30);x,y=x[m],y[m];P.append(np.stack([x,y,R.uniform(.7,1.3,len(x)),np.ones(len(x))],1))
    B=np.vstack(P);z=hoehe(B[:,0],B[:,1]);m=z>WASSER+1.2;B=np.c_[B[m,:2],z[m],B[m,2:]].astype(np.float32);np.savez_compressed(f+'.npz',baum=B);print('Bäume',len(B),flush=True);return f+'.png',B
NAHFELD=[(-420.,420.),(40.,720.),.2]        # Ausschnitt vor der Kamera, 20 cm je Bildpunkt: Reihen, Halme, scharfe Ränder. Eine Einstellung kann ihn vor dem Aufbau verlegen
def karte_nah():
    """Dieselben Felder noch einmal fein, für Bilder, in denen der Boden nah ist"""
    NX,NY,NR=NAHFELD;f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','landschaft7nah'+('' if (NX[0],NY[0],NR)==(-420.,40.,.2) else '_%d_%d_%d'%(NX[0],NY[0],NR*1000))+'.png')
    if os.path.exists(f):return f
    nx=int((NX[1]-NX[0])/NR);ny=int((NY[1]-NY[0])/NR);F=np.zeros((ny,nx,4),np.float32);X0=(NX[0]+(np.arange(nx)+.5)*NR).astype(np.float32);w=math.radians(17)
    for j0 in range(0,ny,200):
        yy=(NY[0]+(np.arange(j0,min(ny,j0+200))+.5)*NR).astype(np.float32);x,y=np.meshgrid(X0,yy);c,ed,idx,wa=felder(x,y);wi=((idx>>7)%2)*1.571+w+(((idx>>11)%64)/64.-.5)*.25;art=(idx>>5)%len(PAL);q=x*np.cos(wi)+y*np.sin(wi);la=-x*np.sin(wi)+y*np.cos(wi);acker=(art>2)&(art!=8)&~wa&(ed>5.)
        g=fbm(x/2.3,y/2.3,4,91);h=fbm(x/.62,y/.62,3,92);reihe=np.sin((q+.10*fbm(la/2.,q/9.,2,93))*2*np.pi/.92)      # Saatreihen, leicht unruhig
        k=1+.30*g+.26*h+np.where(acker,.20*reihe*(1+.7*g),0);c=c*np.clip(k,.35,1.9)[...,None]
        ho=hoehe(x,y)-WASSER;u=(.85*sm(.95,.12,ho+.45*g))[...,None];c=c*(1-u)+np.array([.075,.062,.036],np.float32)*(1+.5*h)[...,None]*u      # Ufer: feuchte Erde
        a=np.minimum(sm(0,min(60,.12*(NX[1]-NX[0])),x-NX[0])*sm(0,min(60,.12*(NX[1]-NX[0])),NX[1]-x),sm(0,min(60,.12*(NY[1]-NY[0])),NY[1]-y)*(1 if NY[0]<=60 else sm(0,min(60,.12*(NY[1]-NY[0])),y-NY[0])));F[j0:j0+200,:,:3]=np.clip(c,.003,1)**(1/2.2);F[j0:j0+200,:,3]=a
    im=bpy.data.images.new('nah_',nx,ny,alpha=True);im.alpha_mode='CHANNEL_PACKED';im.pixels.foreach_set(F.ravel());im.update();im.filepath_raw=f;im.file_format='PNG';im.save();bpy.data.images.remove(im);return f
# ------------------------------------------------------------------ Dunst
SUN_=[Vector((0,1,.13))]
def dunst(m,weite=5200.,skala=95.,staerke=1.):
    """hängt den Abenddunst an ein Material: je weiter und je tiefer, desto mehr Licht in der Luft"""
    n,l=m.node_tree.nodes,m.node_tree.links;out=n['Material Output'];alt=out.inputs['Surface'].links[0].from_socket
    M=lambda op,a,b=None,c=None:_mat(n,l,op,a,b,c)
    cd=n.new('ShaderNodeCameraData');ge=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(ge.outputs['Position'],sp.inputs[0]);z=sp.outputs[2]
    # mittlere Dichte auf dem Strahl von 0 (Kamera) bis z: (e^{-z/H}-1)/(-z/H), Boden unten dichter
    q=M('DIVIDE',M('MAXIMUM',M('ABSOLUTE',z),1.),skala);di=M('DIVIDE',M('SUBTRACT',M('EXPONENT',q),1.),q);di2=M('DIVIDE',M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',q,-1.))),q);di=_wahl(n,l,M('LESS_THAN',z,0.),di2,di)
    tau=M('DIVIDE',M('MULTIPLY',cd.outputs['View Distance'],M('MULTIPLY',di,.34*staerke)),weite);a=M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',tau,-1.)))
    # Farbe: zur Sonne hin golden und hell, sonst kühl
    v=n.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';l.new(ge.outputs['Incoming'],v.inputs[0]);v.inputs[1].default_value=-SUN_[0].normalized();c=M('MAXIMUM',v.outputs['Value'],0.);w1=M('POWER',c,5.);w2=M('POWER',c,60.)
    mi=n.new('ShaderNodeMix');mi.data_type='RGBA';l.new(w1,mi.inputs[0]);mi.inputs[6].default_value=(.200,.205,.285,1);mi.inputs[7].default_value=(.98,.50,.235,1);em=n.new('ShaderNodeEmission');l.new(mi.outputs[2],em.inputs[0]);l.new(M('ADD',.62,M('ADD',M('MULTIPLY',w1,.42),M('MULTIPLY',w2,.95))),em.inputs[1])
    mx=n.new('ShaderNodeMixShader');l.new(a,mx.inputs[0]);l.new(alt,mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs['Surface'])
    m.cycles.emission_sampling='NONE'      # der Dunst ist kein Licht: sonst zählt Cycles jedes Blatt als Lampe
    return m
def _mat(n,l,op,a,b=None,c=None):
    x=n.new('ShaderNodeMath');x.operation=op
    for i,v in enumerate((a,b,c)):
        if v is None:continue
        if isinstance(v,(int,float)):x.inputs[i].default_value=v
        else:l.new(v,x.inputs[i])
    return x.outputs[0]
def _wahl(n,l,f,a,b):
    x=n.new('ShaderNodeMix');l.new(f,x.inputs[0]);l.new(a,x.inputs[2]);l.new(b,x.inputs[3]);return x.outputs[0]
# ------------------------------------------------------------------ Himmel
def abendhimmel(s,hoch_=7.2,staerke=.30,wolken=1.,sichtbar=1.,dreh_=0.):
    """Streuung an Luft und Dunst (mehrfach gerechnet), dazu dünne Wolkenfelder, die der Sonne entgegen leuchten"""
    a_=math.radians(dreh_);SUN_[0]=Vector((math.sin(a_)*math.cos(math.radians(hoch_)),math.cos(a_)*math.cos(math.radians(hoch_)),math.sin(math.radians(hoch_))));w=s.world.node_tree;n,l=w.nodes,w.links;n.clear();out=n.new('ShaderNodeOutputWorld');bg=n.new('ShaderNodeBackground');l.new(bg.outputs[0],out.inputs[0]);M=lambda op,a,b=None,c=None:_mat(n,l,op,a,b,c)
    sk=n.new('ShaderNodeTexSky');sk.sky_type='MULTIPLE_SCATTERING';sk.sun_elevation=math.radians(hoch_);sk.sun_rotation=a_;sk.sun_disc=False;sk.altitude=300;sk.air_density=1.15;sk.aerosol_density=2.4;sk.ozone_density=2.2
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0]);z=sp.outputs[2];dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(tc.outputs['Generated'],dot.inputs[0]);dot.inputs[1].default_value=SUN_[0];co=M('MAXIMUM',dot.outputs['Value'],0.)
    # Wolkenschicht als Ebene über uns: Blickrichtung auf die Ebene geworfen
    def schicht(tief,mass,lo,hi,strecke,dreh,seed,det=11.,versatz=.0,rau=.56):
        d=M('ADD',M('MAXIMUM',z,.0),tief);cx=n.new('ShaderNodeCombineXYZ');l.new(M('DIVIDE',sp.outputs[0],d),cx.inputs[0]);l.new(M('ADD',M('DIVIDE',sp.outputs[1],d),versatz),cx.inputs[1]);cx.inputs[2].default_value=seed;mp=n.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,dreh);mp.inputs['Scale'].default_value=(mass*strecke,mass,1);l.new(cx.outputs[0],mp.inputs[0])
        no=n.new('ShaderNodeTexNoise');no.noise_dimensions='3D';no.inputs['Scale'].default_value=1.;no.inputs['Detail'].default_value=det;no.inputs['Roughness'].default_value=rau;no.inputs['Distortion'].default_value=.35;l.new(mp.outputs[0],no.inputs['Vector']);r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs['From Min'].default_value=lo;r.inputs['From Max'].default_value=hi;l.new(no.outputs[0],r.inputs['Value']);return r.outputs[0],mp
    farbe=sk.outputs[0]
    if wolken:
        ks=n.new('ShaderNodeVectorMath');ks.operation='SCALE';l.new(farbe,ks.inputs[0]);ks.inputs[3].default_value=staerke;himm=ks.outputs[0]
        gl=M('ADD',M('MULTIPLY',M('POWER',co,9.),.9),M('ADD',M('MULTIPLY',M('POWER',co,70.),2.1),.20))
        def auflegen(unter,dichte,schatten,hell,dunkel,deck):
            li=n.new('ShaderNodeMix');li.data_type='RGBA';l.new(schatten,li.inputs[0]);li.inputs[6].default_value=(*hell,1);li.inputs[7].default_value=(*dunkel,1);st=n.new('ShaderNodeVectorMath');st.operation='SCALE';l.new(li.outputs[2],st.inputs[0]);l.new(gl,st.inputs[3]);mi=n.new('ShaderNodeMix');mi.data_type='RGBA';l.new(M('MULTIPLY',dichte,deck),mi.inputs[0]);l.new(unter,mi.inputs[6]);l.new(st.outputs[0],mi.inputs[7]);return mi.outputs[2]
        # hohe Federwolken, dann Schäfchen
        a,_=schicht(.10,.62,.46,.74,.34,.5,3.1,13.,0,.60);f1=auflegen(himm,a,M('MULTIPLY',a,.35),(1.55,.86,.55),(.60,.42,.50),.72*wolken)
        b,_=schicht(.055,1.35,.455,.60,.62,-.35,8.4,13.,0,.60);b2,_=schicht(.055,1.35,.455,.66,.62,-.35,8.4,7.,.10,.5);gro,_=schicht(.055,.20,.40,.54,1.,.2,21.,3.);b=M('MULTIPLY',b,gro);f2=auflegen(f1,b,M('MULTIPLY',b2,.92),(1.55,.90,.55),(.33,.28,.37),.94*wolken)
        l.new(f2,bg.inputs[0]);bg.inputs[1].default_value=1.
    else:l.new(farbe,bg.inputs[0]);bg.inputs[1].default_value=staerke
    try:s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=1024
    except Exception:pass
    # Sonnenscheibe, sichtbar für die Kamera
    lp=n.new('ShaderNodeLightPath');sc=M('GREATER_THAN',dot.outputs['Value'],math.cos(math.radians(.42)));sb=n.new('ShaderNodeBackground');sb.inputs[0].default_value=(1,.80,.50,1);l.new(M('MULTIPLY',M('MULTIPLY',sc,lp.outputs['Is Camera Ray']),60.*sichtbar),sb.inputs[1]);ad=n.new('ShaderNodeAddShader');l.new(bg.outputs[0],ad.inputs[0]);l.new(sb.outputs[0],ad.inputs[1]);l.new(ad.outputs[0],out.inputs[0]);return SUN_[0]
# ------------------------------------------------------------------ Bäume
def baum_netz(seed,art='laub'):
    """Ein Baum aus Stamm und Blattflächen. Rund 12 m hoch"""
    R=np.random.default_rng(seed);V=[];F=[];M_=[];H=R.uniform(10.5,13.5)
    def rohr(p,q,r0,r1,k=6):
        p,q=np.array(p,float),np.array(q,float);d=q-p;d/=np.linalg.norm(d);a=np.cross(d,[0,0,1.]) if abs(d[2])<.95 else np.cross(d,[1.,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a);o=len(V)
        for c,r in ((p,r0),(q,r1)):
            for i in range(k):w=2*np.pi*i/k;V.append(c+r*(np.cos(w)*a+np.sin(w)*b))
        for i in range(k):j=(i+1)%k;F.append((o+i,o+j,o+k+j,o+k+i));M_.append(1)
    if art=='laub':
        rohr((0,0,-.6),(0,0,H*.42),.26,.17);K=[]
        for i in range(int(R.integers(9,14))):
            w=R.uniform(0,2*np.pi);e=R.uniform(.25,1.25);l=H*R.uniform(.22,.40);a=np.array([0,0,H*R.uniform(.24,.46)]);q=a+l*np.array([np.cos(w)*np.cos(e),np.sin(w)*np.cos(e),np.sin(e)]);rohr(a,q,.10,.03,4);K.append((q,H*R.uniform(.11,.185)))
        K.append((np.array([0,0,H*.80]),H*.17));K.append((np.array([0,0,H*.60]),H*.22));n=7200;gr=.40
    else:
        rohr((0,0,-.6),(0,0,H*1.15),.20,.03);K=[];n=7200;gr=.36
    C=[];N=[]
    if art=='laub':
        g=np.array([k[1]**2 for k in K]);g/=g.sum();wahl=R.choice(len(K),n,p=g)
        for c in range(len(K)):
            m=(wahl==c).sum();d=R.standard_normal((m,3));d/=np.linalg.norm(d,axis=1)[:,None];rr=K[c][1]*(.62+.42*R.random(m)**.6)[:,None]*(1+.22*np.sin(d[:,:1]*7+c)*np.cos(d[:,1:2]*6));C.append(K[c][0]+d*rr*[1,1,.80]);N.append(d)
    else:
        t=R.random(n)**.72;w=R.uniform(0,2*np.pi,n);la=np.floor(t*15)/15+.03*R.random(n);r=H*.21*(1-la)**.82*(.35+.65*R.random(n)**.5);z=H*(.14+1.02*la)-r*.32;C.append(np.stack([np.cos(w)*r,np.sin(w)*r,z],1));N.append(np.stack([np.cos(w)*.4,np.sin(w)*.4,np.full(n,.9)],1))
    C=np.vstack(C);N=np.vstack(N)+R.standard_normal((len(C),3))*.55;N/=np.linalg.norm(N,axis=1)[:,None];A=np.cross(N,R.standard_normal((len(C),3)));A/=np.linalg.norm(A,axis=1)[:,None];B=np.cross(N,A);s=gr*R.uniform(.55,1.15,len(C))[:,None];q=np.stack([C-A*s-B*s*.6,C+A*s-B*s*.6,C+A*s+B*s*.6,C-A*s+B*s*.6],1).reshape(-1,3);o=len(V);V=np.vstack([np.array(V),q]);f=np.arange(len(q)).reshape(-1,4)+o;F=F+f.tolist();M_=M_+[0]*len(f);return V,F,M_
def klumpen_netz(seed):
    """Baum für die Ferne: ein paar unregelmäßige Kugeln"""
    R=np.random.default_rng(seed);bm=bmesh.new();H=12.
    for i in range(5):
        c=Vector((R.uniform(-1.8,1.8),R.uniform(-1.8,1.8),H*R.uniform(.38,.80)));r=H*R.uniform(.15,.24);vor=set(bm.verts);bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r)
        for v in set(bm.verts)-vor:d=v.co.normalized();k=1+.22*math.sin(d.x*5.1+i+seed)*math.cos(d.y*4.3+i)+.10*math.sin(d.z*11+i);v.co=Vector((d.x*r*k,d.y*r*k,d.z*r*k*.86))+c
    me=bpy.data.meshes.new('klumpen');bm.to_mesh(me);bm.free();return me
def baum_stoff(name,rgb,licht):
    m=bpy.data.materials.new(name);n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.6;b.inputs['Specular IOR Level'].default_value=.25;oi=n.new('ShaderNodeObjectInfo');mi=n.new('ShaderNodeMix');mi.data_type='RGBA';l.new(oi.outputs['Random'],mi.inputs[0]);mi.inputs[6].default_value=(*rgb,1);mi.inputs[7].default_value=(rgb[0]*1.75,rgb[1]*1.22,rgb[2]*.8,1);l.new(mi.outputs[2],b.inputs['Base Color']);t=n.new('ShaderNodeBsdfTranslucent');hs=n.new('ShaderNodeVectorMath');hs.operation='MULTIPLY';l.new(mi.outputs[2],hs.inputs[0]);hs.inputs[1].default_value=licht;l.new(hs.outputs[0],t.inputs[0]);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.46;l.new(b.outputs[0],mx.inputs[1]);l.new(t.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs['Surface']);return dunst(m)
def _soll(n,name,v):
    for i in n.inputs:
        if i.name==name and i.enabled:i.default_value=v;return
def streuen(s,name,P,netze,stoffe_,eltern):
    """Punkte (x,y,z,größe) mit zufällig gewählten Netzen bestücken, über Geometrieknoten"""
    C=bpy.data.collections.new(name+'-vorlagen')
    for i,me in enumerate(netze):
        o=bpy.data.objects.new(f'{name}{i}',me);C.objects.link(o)
        if not me.materials:
            for x in stoffe_:me.materials.append(x)
    me=bpy.data.meshes.new(name);me.from_pydata(P[:,:3].tolist(),[],[]);a=me.attributes.new('gr','FLOAT','POINT');a.data.foreach_set('value',P[:,3].astype(np.float32));ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);ob.parent=eltern
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');n,l=g.nodes,g.links;ein=n.new('NodeGroupInput');aus=n.new('NodeGroupOutput');ip=n.new('GeometryNodeInstanceOnPoints');ci=n.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=C;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True;ip.inputs['Pick Instance'].default_value=True
    ri=n.new('FunctionNodeRandomValue');ri.data_type='INT';_soll(ri,'Min',0);_soll(ri,'Max',len(netze)-1);rr=n.new('FunctionNodeRandomValue');rr.data_type='FLOAT_VECTOR';_soll(rr,'Min',(-.05,-.05,0));_soll(rr,'Max',(.05,.05,6.283));na=n.new('GeometryNodeInputNamedAttribute');na.data_type='FLOAT';na.inputs[0].default_value='gr';mp=n.new('GeometryNodeMeshToPoints');l.new(ein.outputs[0],mp.inputs[0]);l.new(mp.outputs[0],ip.inputs['Points']);l.new(ci.outputs[0],ip.inputs['Instance']);l.new([o for o in ri.outputs if o.enabled][0],ip.inputs['Instance Index']);l.new([o for o in rr.outputs if o.enabled][0],ip.inputs['Rotation']);l.new([o for o in na.outputs if o.enabled][0],ip.inputs['Scale']);l.new(ip.outputs[0],aus.inputs[0]);md=ob.modifiers.new('streuen','NODES');md.node_group=g;return ob
# ------------------------------------------------------------------ alles zusammen
def landschaft(s,baeume=True,dicht=1.):
    """baut Gelände, Wasser und Bäume. Gibt das Elternobjekt zurück: verschieben = darüber hinweg fliegen"""
    e=bpy.data.objects.new('Land',None);s.collection.objects.link(e);K,B=karte();im=bpy.data.images.load(K)
    nw,nr=1200,980;w=np.radians(np.linspace(-52,52,nw));r=np.geomspace(70,17000,nr);W_,R_=np.meshgrid(w,r);x=(R_*np.sin(W_)).ravel();y=(R_*np.cos(W_)).ravel();z=hoehe(x,y);rr=np.hypot(x,y);wa_=waldwert(x,y);z=z+sm(NAH_WALD-90,NAH_WALD+40,rr)*sm(0,.035,wa_)*(z>WASSER+1)*(8.5+5.2*perlin(x/8.,y/8.,95)+1.4*perlin(x/31,y/31,96));ff=felder(x,y,False)[0];V=np.stack([x,y,z],1);i=np.arange(nw*nr).reshape(nr,nw);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    m=bpy.data.materials.new('boden');n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.9;b.inputs['Specular IOR Level'].default_value=.12;tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.vector_type='POINT';mp.inputs['Location'].default_value=(-KX[0]/(KX[1]-KX[0]),-KY[0]/(KY[1]-KY[0]),0);mp.inputs['Scale'].default_value=(1/(KX[1]-KX[0]),1/(KY[1]-KY[0]),1);l.new(tc.outputs['Object'],mp.inputs[0]);ti=n.new('ShaderNodeTexImage');ti.image=im;ti.extension='CLIP';ti.interpolation='Cubic';l.new(mp.outputs[0],ti.inputs[0])
    # weiter weg übernimmt die Farbe aus den Eckpunkten
    at=n.new('ShaderNodeAttribute');at.attribute_name='feld';mi=n.new('ShaderNodeMix');mi.data_type='RGBA';l.new(at.outputs['Alpha'],mi.inputs[0]);
    # nah: die feine Karte, dazu Körnung, die mit der Entfernung ausläuft
    NX,NY,NR=NAHFELD;i2=bpy.data.images.load(karte_nah());i2.alpha_mode='CHANNEL_PACKED';m2=n.new('ShaderNodeMapping');m2.vector_type='POINT';m2.inputs['Location'].default_value=(-NX[0]/(NX[1]-NX[0]),-NY[0]/(NY[1]-NY[0]),0);m2.inputs['Scale'].default_value=(1/(NX[1]-NX[0]),1/(NY[1]-NY[0]),1);l.new(tc.outputs['Object'],m2.inputs[0]);t2=n.new('ShaderNodeTexImage');t2.image=i2;t2.extension='CLIP';t2.interpolation='Cubic';l.new(m2.outputs[0],t2.inputs[0])
    mn=n.new('ShaderNodeMix');mn.data_type='RGBA';l.new(t2.outputs['Alpha'],mn.inputs[0]);l.new(ti.outputs[0],mn.inputs[6]);l.new(t2.outputs['Color'],mn.inputs[7])
    kn=n.new('ShaderNodeTexNoise');kn.inputs['Scale'].default_value=3.1;kn.inputs['Detail'].default_value=3.;kn.inputs['Roughness'].default_value=.62;l.new(tc.outputs['Object'],kn.inputs['Vector']);kc=n.new('ShaderNodeCameraData');kr=n.new('ShaderNodeMapRange');kr.inputs['From Min'].default_value=60;kr.inputs['From Max'].default_value=330;kr.inputs['To Min'].default_value=1.5;kr.inputs['To Max'].default_value=0;l.new(kc.outputs['View Distance'],kr.inputs['Value']);ks=n.new('ShaderNodeMath');ks.operation='SUBTRACT';ks.inputs[1].default_value=.5;l.new(kn.outputs[0],ks.inputs[0]);km=n.new('ShaderNodeMath');km.operation='MULTIPLY_ADD';l.new(ks.outputs[0],km.inputs[0]);l.new(kr.outputs[0],km.inputs[1]);km.inputs[2].default_value=1.;kv=n.new('ShaderNodeVectorMath');kv.operation='SCALE';l.new(mn.outputs[2],kv.inputs[0]);l.new(km.outputs[0],kv.inputs['Scale']);l.new(kv.outputs[0],mi.inputs[6])
    l.new(at.outputs['Color'],mi.inputs[7]);l.new(mi.outputs[2],b.inputs['Base Color'])
    bn=n.new('ShaderNodeTexNoise');bn.inputs['Scale'].default_value=.30;bn.inputs['Detail'].default_value=1.6;bn.inputs['Roughness'].default_value=.45;l.new(tc.outputs['Object'],bn.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.62
    # feine Buckel mit der Entfernung ausblenden: sonst sind sie kleiner als ein Bildpunkt und flimmern
    cd=n.new('ShaderNodeCameraData');mr=n.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=170;mr.inputs['From Max'].default_value=950;mr.inputs['To Min'].default_value=.36;mr.inputs['To Max'].default_value=0;l.new(cd.outputs['View Distance'],mr.inputs['Value']);l.new(mr.outputs[0],bu.inputs['Strength']);l.new(bn.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);t=n.new('ShaderNodeBsdfTranslucent');l.new(mi.outputs[2],t.inputs[0]);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.12;l.new(b.outputs[0],mx.inputs[1]);l.new(t.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs['Surface']);dunst(m);o=flaeche_schnell('gelaende',V,F,m);o.parent=e;at=o.data.attributes.new('feld','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[ff,sm(2600,4200,rr)].astype(np.float32).ravel())
    # Wasser
    wa=bpy.data.materials.new('wasser');n,l=knoten(wa);b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(.010,.016,.018,1);b.inputs['Roughness'].default_value=.05;b.inputs['IOR'].default_value=1.33;tc=n.new('ShaderNodeTexCoord');bn=n.new('ShaderNodeTexNoise');bn.inputs['Scale'].default_value=.12;bn.inputs['Detail'].default_value=4;l.new(tc.outputs['Object'],bn.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.06;l.new(bn.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);dunst(wa);bpy.ops.mesh.primitive_plane_add(size=1,location=(0,5000,WASSER));o=bpy.context.object;o.scale=(12000,10000,1);o.data.materials.append(wa);o.parent=e
    if baeume:
        lb=baum_stoff('laub',(.060,.095,.018),(2.4,2.4,.9));nd=baum_stoff('nadel',(.020,.038,.014),(1.3,1.4,.8));ri=dunst(stoff('rinde',(.05,.036,.026),.9));fe=baum_stoff('fern',(.034,.050,.014),(1.5,1.5,.9))
        def me_(V,F,M_,st):
            q=bpy.data.meshes.new('b');q.from_pydata(np.asarray(V).tolist(),[],[tuple(f) for f in F]);[q.materials.append(x) for x in st];q.polygons.foreach_set('material_index',np.array(M_,np.int32));return q
        A=[me_(*baum_netz(11+i),(lb,ri)) for i in range(5)]+[me_(*baum_netz(40+i,'nadel'),(nd,ri)) for i in range(1)];Z=[]
        for i in range(5):q=klumpen_netz(70+i);q.materials.append(fe);Z.append(q)
        d=np.hypot(B[:,0],B[:,1]);nah=d<1300;P=B[:,[0,1,2,3]];streuen(s,'nah',P[nah],A,(),e);streuen(s,'fern',P[~nah],Z,(),e)
    return e
