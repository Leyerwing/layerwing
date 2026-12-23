"""Landschaft für Filmschleifen. In Flugrichtung wiederholt sich alles nach genau einer Schleifenlänge: Hügel, Felder, Reihen, Bäume, sogar das Korn.
Dadurch ist das letzte Bild gleich dem ersten, ohne Übergang. Die Berge dahinter stehen auf einem eigenen Netz (Objekt Ferne), das mit der Kamera mitwandert."""
from landschaft import *
from landschaft import _mat,_wahl
import landschaft as LS
def perlinp(x,y,k,seed=0):
    """wie perlin, wiederholt sich in x nach k Zellen"""
    x=np.asarray(x,np.float64);y=np.asarray(y,np.float64);xi=np.floor(x).astype(np.int64);yi=np.floor(y).astype(np.int64);xf=(x-xi).astype(np.float32);yf=(y-yi).astype(np.float32);u=xf*xf*xf*(xf*(xf*6-15)+10);v=yf*yf*yf*(yf*(yf*6-15)+10)
    def g(ix,iy,dx,dy):
        ix=ix%k;h=(ix*374761393+iy*668265263+seed*1442695041)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;h=h^(h>>16);a=((h&0xffff).astype(np.float32))*(2*np.pi/65536.);return np.cos(a)*dx+np.sin(a)*dy
    a=g(xi,yi,xf,yf);b=g(xi+1,yi,xf-1,yf);c=g(xi,yi+1,xf,yf-1);d=g(xi+1,yi+1,xf-1,yf-1);p=a+(b-a)*u;q=c+(d-c)*u;return (p+(q-p)*v)*1.5
class Schleife:
    """flug: Flugrichtung in Grad zur Blickrichtung (+Y), L: Weg einer Schleife in m, m: Felder je Schleife, fluss: (Abstand der Mitte zur Flugbahn, halbe Breite, Tiefe)"""
    def __init__(k,flug,L,saat=0,m=2,fluss=None,wald=-.06,huegel=22.,grund=-4.,Q=(-60.,900.),QG=(-6200.,6200.),kamm=None):
        fluss=[tuple(v) for v in fluss] if fluss else [];a=math.radians(flug);k.u=(-math.sin(a),math.cos(a));k.n=(math.cos(a),math.sin(a));k.L=float(L);k.saat=saat;k.fluss=fluss;k.wald=wald;k.huegel=huegel;k.grund=grund;k.kamm=kamm;k.Q=Q;k.QG=QG;k.m=m;k.th=math.atan(.72/m);k.g=k.L/(m*math.cos(k.th)+.72*math.sin(k.th));k.name='s%d_%d_%d_%d_%d_%s_%d_%d_%d'%(round(flug),round(L),saat,m,round(wald*1000),'-'.join(str(round(v)) for w in fluss for v in w) or '0',round(huegel),round(grund),round(Q[0]))+('k%d-%d'%tuple(kamm) if kamm else '')
    def pq(k,x,y):return x*k.u[0]+y*k.u[1],x*k.n[0]+y*k.n[1]
    def xy(k,p,q):return p*k.u[0]+q*k.n[0],p*k.u[1]+q*k.n[1]
    def fbm(k,p,q,s,okt=4,seed=0,gain=.5,sq=None):
        n0=max(1,int(round(k.L/s)));sq=sq or s;o=0;a=1;n=0
        for i in range(okt):o=o+a*perlinp(p/k.L*n0*2**i+.37*i,q/sq*2**i-i*9.1,n0*2**i,seed+k.saat+i*7);n+=a;a*=gain
        return o/n
    def lang(k,q,s,okt=3,seed=0):return LS.fbm(np.full(np.shape(q),.37+k.saat),q/s,okt,seed)
    def hoehe(k,p,q):
        """Höhe über dem Talgrund, 0 = Talgrund, Wasser steht bei -17"""
        h=k.grund+k.huegel*k.lang(q,520.,3,3+k.saat)+7.*k.fbm(p,q,240.,4,9)
        for i,(m,b,t) in enumerate(k.fluss):
            d=k.ufer(p,q,i);ufer=sm(b*3.4,b*1.15,d);bett=sm(b*1.12,b*.72,d);h=h*(1-ufer*.85)+(-13.2)*ufer*.85;h=h-t*bett
        if k.kamm:m,o=k.kamm;h=h*(1-.7*sm(m-700,m-250,q))+o*np.exp(-((q-m+60*k.fbm(p,q,240.,2,45,sq=500.))/300.)**2)*(1+.45*k.fbm(p,q,240.,3,47,sq=600.))
        return h
    def ufer(k,p,q,i=0):
        """Abstand zur Flussmitte, so verzerrt, dass jedes Ufer seinen eigenen Lauf hat"""
        m,b,_=k.fluss[i];o=np.zeros_like(q)+i*3111.;d=q-m+b*.62*k.fbm(p,o,240.,2,41);return np.abs(d)-b*.75*k.fbm(p,o+np.where(d>0,1.7,4.9)*240,150.,3,43)
    def waldwert(k,p,q):
        w=.52*k.lang(q,300.,2,71)+.62*k.fbm(p,q,240.,3,73,sq=290.)+.12*k.fbm(p,q,60.,3,72)+k.wald
        for m,b,_ in k.fluss:w=w-.5*sm(b*2.6,b*1.3,np.abs(q-m))
        if k.kamm:w=w+.30*np.exp(-((q-k.kamm[0]+40)/230.)**2)
        return w
    def felder(k,p,q,fein=True):
        """Farbe, Abstand zum Feldrand, Kennzahl, Wald, Abstand quer und längs zu den Reihen (vom Feld aus gemessen)"""
        c_,s_=math.cos(k.th),math.sin(k.th);G=k.g;wp=p+11*k.fbm(p,q,240.,2,51)+3*k.fbm(p,q,60.,2,52);wq=q+11*k.fbm(p,q,240.,2,53)+3*k.fbm(p,q,60.,2,54);a=(wp*c_+wq*s_)/G;b=(-wp*s_+wq*c_)/(G*.72);ai=np.floor(a).astype(np.int64);bi=np.floor(b).astype(np.int64);d1=np.full(p.shape,9e9,np.float32);d2=d1.copy();idx=np.zeros(p.shape,np.int64);ca=np.zeros(p.shape);cb=np.zeros(p.shape)
        for du in (-1,0,1):
            for dv in (-1,0,1):
                i,j=ai+du,bi+dv;h=((i+k.m*j)*73856093+k.saat*19349663)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;h=h^(h>>16);h1=(h&0xffff)/65536.;h2=(((h*2654435761)&0xffffffff)>>16)/65536.;x0=i+.5+.56*(h1-.5);y0=j+.5+.56*(h2-.5);d=np.maximum(np.abs(a-x0),np.abs(b-y0)).astype(np.float32);n=d<d1;d2=np.where(n,d1,np.minimum(d2,d));idx=np.where(n,h,idx);ca=np.where(n,x0,ca);cb=np.where(n,y0,cb);d1=np.where(n,d,d1)
        ed=(d2-d1)*G*.5;c=PAL[(idx>>5)%len(PAL)];c=c*(.82+.36*((idx>>9)%97)/97.)[...,None]
        # eigene Mitte des Feldes: alle Muster hängen daran, so gleichen sich die Wiederholungen
        mp=(ca*c_*G-cb*s_*G*.72);mq=(ca*s_*G+cb*c_*G*.72);wi=((idx>>7)%2)*1.571+k.th+(((idx>>11)%64)/64.-.5)*.25;dp,dq=p-mp,q-mq;t=dp*np.cos(wi)+dq*np.sin(wi);la=-dp*np.sin(wi)+dq*np.cos(wi)
        if fein:st_=.5+.5*np.sin(t*2*np.pi/3.4);tr=np.abs((t/21.)%1-.5)<.055;c=c*(1-.13*st_*(((idx>>3)%3)>0))[...,None];c=np.where((tr&(((idx>>5)%len(PAL))>2))[...,None],c*.62,c)
        c=c*(1+.34*k.fbm(p,q,80.,4,61)+(.22*k.fbm(p,q,11.,3,62) if fein else 0))[...,None]
        if fein:weg=ed<1.7;c=np.where((weg&((idx%5)<2))[...,None],np.array([.30,.25,.17],np.float32),c);c=np.where(((ed<4.2)&~weg)[...,None],np.array([.050,.085,.018],np.float32)*(1+.3*k.fbm(p,q,7.,2,63))[...,None],c)
        wa=k.waldwert(p,q)>0;c=np.where(wa[...,None],np.array([.026,.044,.012],np.float32)*(1+.5*k.fbm(p,q,26.,3,64))[...,None],c);return np.clip(c,.004,1),ed,idx,wa,t,la
    def kachel(k,fein):
        """Farbkarte einer Schleifenlänge, wiederholt sich in Flugrichtung. fein: 20 cm je Bildpunkt nah an der Kamera, sonst 80 cm"""
        Q=k.Q if fein else k.QG;f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data',k.name+('-f' if fein else '-g')+'.png')
        if os.path.exists(f):return f,Q
        nx=int(round(k.L/(.2 if fein else .8)));NR=k.L/nx;ny=int(round((Q[1]-Q[0])/NR));F=np.ones((ny,nx,4),np.float32);X0=(np.arange(nx)+.5)*NR
        for j0 in range(0,ny,400):
            p,q=np.meshgrid(X0,Q[0]+(np.arange(j0,min(ny,j0+400))+.5)*NR);c,ed,idx,wa,t,la=k.felder(p,q);art=(idx>>5)%len(PAL);acker=(art>2)&(art!=8)&~wa&(ed>4.2)
            if fein:g=k.fbm(p,q,2.3,4,91);h=k.fbm(p,q,.62,3,92);reihe=np.sin((t+.10*k.fbm(p,q,3.,2,93))*2*np.pi/.92);c=c*np.clip(1+.30*g+.26*h+np.where(acker,.20*reihe*(1+.7*g),0),.35,1.9)[...,None]
            else:g=k.fbm(p,q,2.4,2,91);h=g*0
            ho=k.hoehe(p,q)+17.;u=(.85*sm(.95,.12,ho+.45*g))[...,None];c=c*(1-u)+np.array([.075,.062,.036],np.float32)*(1+.5*h)[...,None]*u;F[j0:j0+400,:,:3]=np.clip(c,.003,1)**(1/2.2)
        im=bpy.data.images.new('kachel_',nx,ny);im.pixels.foreach_set(F.ravel());im.update();im.filepath_raw=f;im.file_format='PNG';im.save();bpy.data.images.remove(im);return f,Q
    def baeume(k):
        """Bäume einer Schleifenlänge: p, q, Größe, Art, Drehung, Zufallszahl"""
        R=np.random.default_rng(100+k.saat);P=[]
        def raster(st,zit):
            nx=int(round(k.L/st));ny=int((k.QG[1]-k.QG[0])/st);gx,gy=np.meshgrid((np.arange(nx)+.5)*k.L/nx,k.QG[0]+(np.arange(ny)+.5)*st);return ((gx+R.uniform(-zit,zit,gx.shape))%k.L).ravel(),(gy+R.uniform(-zit,zit,gy.shape)).ravel()
        x,y=raster(6.4,2.7);m=k.waldwert(x,y)>0;x,y=x[m],y[m];P.append(np.stack([x,y,R.uniform(.72,1.24,len(x))],1))
        x,y=raster(3.,1.4);_,ed,idx,wa,_,_=k.felder(x,y,False);m=(ed>1.4)&(ed<4.4)&~wa&(((idx>>4)%7)<5)&(k.fbm(x,y,120.,3,81)>-.20);x,y=x[m],y[m];z=R.random(len(x));gr=np.where(z<.62,R.uniform(.20,.42,len(x)),R.uniform(.55,1.12,len(x)));m=(z<.62)|(z>.84);P.append(np.stack([x[m],y[m],gr[m]],1))
        x,y=raster(48.,20.);m=(k.waldwert(x,y)<0)&(R.random(len(x))<.24);x,y=x[m],y[m];P.append(np.stack([x,y,R.uniform(.7,1.3,len(x))],1))
        for i,(mi,b,_) in enumerate(k.fluss):      # Ufergehölz
            x,y=raster(5.,2.3);n=np.abs(y-mi)<b*1.9;x,y=x[n],y[n];h=k.hoehe(x,y);m=(h>-15.6)&(h<-13.2)&(k.fbm(x,y,60.,3,83)>.04);x,y=x[m],y[m];P.append(np.stack([x,y,R.uniform(.45,1.15,len(x))],1))
        B=np.vstack(P);m=k.hoehe(B[:,0],B[:,1])>-15.9;B=B[m];n=len(B);art=R.integers(0,6,n);offen=k.waldwert(B[:,0],B[:,1])<.05;art=np.where(offen&(art==5),0,art);return np.c_[B,art,R.uniform(0,2*np.pi,n),R.random(n)]      # Nadelbäume nur im Wald: einzeln am Ufer verraten sie die Wiederholung
RAND=5600.      # so weit reicht die sich wiederholende Landschaft
def netz_(x,y,z,nw,nr):i=np.arange(nw*nr).reshape(nr,nw);return np.stack([x,y,z],1),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
def landschaft_s(s,K,baeume=True):
    """baut Gelände, Wasser und Bäume für die Schleife K"""
    e=bpy.data.objects.new('Land',None);s.collection.objects.link(e);MY=min(0,-abs(K.u[1])*K.L*.5)-120.      # Mitte des Fächers liegt hinter dem hintersten Kamerastand
    def boden_(x,y):return K.hoehe(*K.pq(x,y))-HOCH
    nw,nr=1200,900;W_,R_=np.meshgrid(np.radians(np.linspace(-54,54,nw)),np.geomspace(110,RAND,nr));x=(R_*np.sin(W_)).ravel();y=(R_*np.cos(W_)).ravel()+MY;p,q=K.pq(x,y);z=boden_(x,y);rr=np.hypot(x,y);z=z+sm(NAH_WALD-90,NAH_WALD+40,rr)*sm(0,.035,K.waldwert(p,q))*(z>WASSER+1)*(8.5+5.2*K.fbm(p,q,8.,1,95)+1.4*K.fbm(p,q,31.,1,96));z=z-(400*sm(K.kamm[0]+330,K.kamm[0]+560,q) if K.kamm else 0);ff=K.felder(p,q,False)[0];V,F=netz_(x,y,z,nw,nr)
    m=bpy.data.materials.new('boden');n,l=knoten(m);b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.9;b.inputs['Specular IOR Level'].default_value=.12;tc=n.new('ShaderNodeTexCoord');M=lambda op,a,b_=None,c=None:_mat(n,l,op,a,b_,c)
    def mix_(f,a,b_,art='RGBA'):
        q=n.new('ShaderNodeMix');q.data_type=art;l.new(f,q.inputs[0]);l.new(a,q.inputs[6]);l.new(b_,q.inputs[7]);return q.outputs[2]
    def koord(n,l,M,tc):
        """Weg in Flugrichtung und Abstand quer dazu, dazu eine geschlossene vierdimensionale Bahn fürs Korn"""
        o=[]
        for v in (K.u,K.n):d=n.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';l.new(tc.outputs['Object'],d.inputs[0]);d.inputs[1].default_value=(*v,0);o.append(d.outputs['Value'])
        p,q=o;r_=K.L/(2*math.pi);w=M('DIVIDE',p,r_);k3=n.new('ShaderNodeCombineXYZ');l.new(M('MULTIPLY',M('COSINE',w),r_),k3.inputs[0]);l.new(M('MULTIPLY',M('SINE',w),r_),k3.inputs[1]);l.new(q,k3.inputs[2]);return p,q,k3.outputs[0]
    p,q,KO=koord(n,l,M,tc)
    def kach(fein):
        f,Q=K.kachel(fein);ib=bpy.data.images.load(f);cx=n.new('ShaderNodeCombineXYZ');l.new(M('DIVIDE',p,K.L),cx.inputs[0]);l.new(M('DIVIDE',M('SUBTRACT',q,Q[0]),Q[1]-Q[0]),cx.inputs[1]);t=n.new('ShaderNodeTexImage');t.image=ib;t.extension='REPEAT';t.interpolation='Cubic';l.new(cx.outputs[0],t.inputs[0]);return t.outputs[0]
    cd=n.new('ShaderNodeCameraData');en=cd.outputs['View Distance']
    def rampe(v,a,b_,c,d):r_=n.new('ShaderNodeMapRange');[r_.inputs[k_].__setattr__('default_value',v_) for k_,v_ in (('From Min',a),('From Max',b_),('To Min',c),('To Max',d))];l.new(v,r_.inputs['Value']);return r_.outputs[0]
    nah=mix_(rampe(en,620,860,0,1),kach(True),kach(False))
    kn=n.new('ShaderNodeTexNoise');kn.noise_dimensions='4D';kn.inputs['Scale'].default_value=3.1;kn.inputs['Detail'].default_value=3.;kn.inputs['Roughness'].default_value=.62;l.new(KO,kn.inputs['Vector']);kf=M('MULTIPLY_ADD',M('SUBTRACT',kn.outputs[0],.5),rampe(en,60,330,1.5,0),1.);kv=n.new('ShaderNodeVectorMath');kv.operation='SCALE';l.new(nah,kv.inputs[0]);l.new(kf,kv.inputs['Scale'])
    at=n.new('ShaderNodeAttribute');at.attribute_name='feld';fa=mix_(at.outputs['Alpha'],kv.outputs[0],at.outputs['Color']);l.new(fa,b.inputs['Base Color'])
    bn=n.new('ShaderNodeTexNoise');bn.noise_dimensions='4D';bn.inputs['Scale'].default_value=.30;bn.inputs['Detail'].default_value=1.6;bn.inputs['Roughness'].default_value=.45;l.new(KO,bn.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.62;l.new(rampe(en,170,950,.36,0),bu.inputs['Strength']);l.new(bn.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal'])
    t=n.new('ShaderNodeBsdfTranslucent');l.new(fa,t.inputs[0]);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.12;l.new(b.outputs[0],mx.inputs[1]);l.new(t.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs['Surface']);dunst(m);o=flaeche_schnell('gelaende',V,F,m);o.parent=e;at=o.data.attributes.new('feld','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[ff,sm(2600,4200,rr)].astype(np.float32).ravel())
    # Ferne: freie Landschaft und Berge, wandern mit der Kamera mit
    nw,nr=1100,(760 if K.kamm else 420);W_,R_=np.meshgrid(np.radians(np.linspace(-54,54,nw)),np.geomspace(1700 if K.kamm else RAND*.80,17000,nr));x=(R_*np.sin(W_)).ravel();y=(R_*np.cos(W_)).ravel();rr=np.hypot(x,y);q=K.pq(x,y)[1]
    unter=1-sm(RAND*.84,RAND*1.10,rr)
    if K.kamm:unter=np.minimum(unter,1-sm(K.kamm[0]+150,K.kamm[0]+420,q))
    z=hoehe(x,y)-90*unter;z=z+sm(0,.035,waldwert(x,y))*(z>WASSER+1)*(8.5+5.2*perlin(x/8.,y/8.,95));V,F=netz_(x,y,z,nw,nr);m2=bpy.data.materials.new('ferne');n,l=knoten(m2);b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.9;b.inputs['Specular IOR Level'].default_value=.12;at=n.new('ShaderNodeAttribute');at.attribute_name='feld';l.new(at.outputs['Color'],b.inputs['Base Color']);dunst(m2);o=flaeche_schnell('ferne',V,F,m2);o.name='Ferne';o.parent=e;at=o.data.attributes.new('feld','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[felder(x,y,False)[0],np.ones(len(x))].astype(np.float32).ravel())
    wa=bpy.data.materials.new('wasser');n,l=knoten(wa);M=lambda op,a,b_=None,c=None:_mat(n,l,op,a,b_,c);b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(.010,.016,.018,1);b.inputs['Roughness'].default_value=.05;b.inputs['IOR'].default_value=1.33;tc=n.new('ShaderNodeTexCoord');_,_,KO=koord(n,l,M,tc);bn=n.new('ShaderNodeTexNoise');bn.noise_dimensions='4D';bn.inputs['Scale'].default_value=.12;bn.inputs['Detail'].default_value=4;l.new(KO,bn.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.06;l.new(bn.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);dunst(wa)
    me=bpy.data.meshes.new('wasser');me.from_pydata([(-9000,MY-300,WASSER),(9000,MY-300,WASSER),(9000,12000,WASSER),(-9000,12000,WASSER)],[],[(0,1,2,3)]);me.materials.append(wa);o=bpy.data.objects.new('wasser',me);s.collection.objects.link(o);o.parent=e
    if baeume:
        def farbig(m):      # Laubfarbe aus einer eigenen Zahl je Baum statt aus der laufenden Nummer
            n,l=m.node_tree.nodes,m.node_tree.links;oi=[q for q in n if q.bl_idname=='ShaderNodeObjectInfo'][0];a=n.new('ShaderNodeAttribute');a.attribute_type='INSTANCER';a.attribute_name='zuf';z=[k_.to_socket for k_ in oi.outputs['Random'].links]
            for q in z:l.new(a.outputs['Fac'],q)
            return m
        lb=farbig(baum_stoff('laub',(.060,.095,.018),(2.4,2.4,.9)));nd=farbig(baum_stoff('nadel',(.020,.038,.014),(1.3,1.4,.8)));ri=dunst(stoff('rinde',(.05,.036,.026),.9));fe=farbig(baum_stoff('fern',(.034,.050,.014),(1.5,1.5,.9)))
        def me_(V,F,M_,st):
            q=bpy.data.meshes.new('b');q.from_pydata(np.asarray(V).tolist(),[],[tuple(f) for f in F]);[q.materials.append(x) for x in st];q.polygons.foreach_set('material_index',np.array(M_,np.int32));return q
        A=[me_(*baum_netz(11+i),(lb,ri)) for i in range(5)]+[me_(*baum_netz(40+i,'nadel'),(nd,ri)) for i in range(1)];Z=[]
        for i in range(6):q=klumpen_netz(70+i);q.materials.append(fe);Z.append(q)
        E=K.baeume();N=int(RAND/K.L)+2;T=np.vstack([np.c_[E[:,0]+j*K.L,E[:,1:]] for j in range(-N,N+1)]);x,y=K.xy(T[:,0],T[:,1]);d=np.hypot(x,y);m=(d<NAH_WALD+30)&((T[:,1]<K.kamm[0]+330) if K.kamm else True)&(np.arctan2(np.abs(x),y-MY)<math.radians(51))&(y>MY+90);T=T[m];x,y=x[m],y[m];d=d[m];P=np.c_[x,y,boden_(x,y),T[:,2:]];nah=d<1500;print('Bäume',len(P),'je Schleife',len(E),flush=True);streuen_s(s,'nah',P[nah],A,e);streuen_s(s,'fern',P[~nah],Z,e)
        if K.kamm:B=karte()[1];q=K.pq(B[:,0],B[:,1])[1];B=B[(q>K.kamm[0]+300)&(np.hypot(B[:,0],B[:,1])>2200)];R=np.random.default_rng(4);n=len(B);streuen_s(s,'weit',np.c_[B[:,:4],R.integers(0,6,n),R.uniform(0,2*np.pi,n),R.random(n)],Z,bpy.data.objects['Ferne']);print('Bäume in der Ferne',n,flush=True)
    return e
def streuen_s(s,name,P,netze,eltern):
    """wie streuen, aber Art, Drehung und Farbe stehen fest am Punkt"""
    C=bpy.data.collections.new(name+'-vorlagen')
    for i,me in enumerate(netze):o=bpy.data.objects.new(f'{name}{i}',me);C.objects.link(o)
    me=bpy.data.meshes.new(name);me.from_pydata(P[:,:3].tolist(),[],[])
    for k_,t_,v in (('gr','FLOAT',P[:,3]),('zuf','FLOAT',P[:,6])):me.attributes.new(k_,t_,'POINT').data.foreach_set('value',v.astype(np.float32))
    me.attributes.new('art','INT','POINT').data.foreach_set('value',P[:,4].astype(np.int32));w=np.zeros((len(P),3),np.float32);w[:,0]=.10*(P[:,6]-.5);w[:,1]=.10*((P[:,6]*7.3)%1-.5);w[:,2]=P[:,5];me.attributes.new('dreh','FLOAT_VECTOR','POINT').data.foreach_set('vector',w.ravel());ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);ob.parent=eltern
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');n,l=g.nodes,g.links;ein=n.new('NodeGroupInput');aus=n.new('NodeGroupOutput');ip=n.new('GeometryNodeInstanceOnPoints');ci=n.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=C;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True;ip.inputs['Pick Instance'].default_value=True;mp=n.new('GeometryNodeMeshToPoints');l.new(ein.outputs[0],mp.inputs[0]);l.new(mp.outputs[0],ip.inputs['Points']);l.new(ci.outputs[0],ip.inputs['Instance'])
    for k_,t_,z in (('art','INT','Instance Index'),('dreh','FLOAT_VECTOR','Rotation'),('gr','FLOAT','Scale')):a=n.new('GeometryNodeInputNamedAttribute');a.data_type=t_;a.inputs[0].default_value=k_;l.new([o for o in a.outputs if o.enabled][0],ip.inputs[z])
    l.new(ip.outputs[0],aus.inputs[0]);md=ob.modifiers.new('streuen','NODES');md.node_group=g;return ob
