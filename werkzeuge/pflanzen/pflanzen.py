"""LayerWing Flugspiel: Bildtafel mit Zweigen, Laub, Gras und Feldfrüchten aus echten Körpern gerechnet (Blender, Cycles).
   blender -b --factory-startup --python pflanzen.py -- zielordner [feld,feld,...]
   Je Feld ein EXR mit Farbe mal Verschattung (und Deckung) und eines mit der Neigung. Maße in Metern."""
import bpy,sys,os,math,time
import numpy as np
arg=sys.argv[sys.argv.index('--')+1:];ZIEL=arg[0];os.makedirs(ZIEL,exist_ok=True)
R=np.random.default_rng(11)
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def rnd(a,b,n=None):return R.uniform(a,b,n)
class Netz:
    def __init__(s):s.V=[];s.F=[];s.C=[];s.B=[];s.n=0
    def flaechen(s,P,Q,C,B):
        """P (…,3) Punkte, Q Vierecke als Indizes darauf, C Farbe je Punkt, B (u,t,Art) je Punkt"""
        P=P.reshape(-1,3);s.V.append(P);s.F.append(Q.reshape(-1,4)+s.n);s.C.append(np.broadcast_to(C,P.shape).reshape(-1,3));s.B.append(np.broadcast_to(B,P.shape).reshape(-1,3));s.n+=len(P)
    def gitter(s,G,C,B):
        """G (n,a,b,3): n Flächenstücke aus a x b Punkten"""
        n,a,b,_=G.shape;i=np.arange(a*b).reshape(a,b);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);Q=(q[None]+np.arange(n)[:,None,None]*a*b);s.flaechen(G,Q,np.broadcast_to(C,G.shape).reshape(-1,3),np.broadcast_to(B,G.shape).reshape(-1,3))
    def blatt(s,p,d,n,L,W,farbe,spitz=1.35,falz=.25,krumm=.16,tm=.42,art=1.,seg=7):
        """Blätter: Ansatz p, Richtung d, Oberseite n (je (N,3)), Länge, Breite"""
        N=len(p);d=nz(d);q=nz(np.cross(d,n));n=np.cross(q,d);t=np.linspace(0,1,seg);u=np.array([-1,-.5,0,.5,1.])
        a=tm;w=np.where(t<a,np.sin(np.clip(t/a,0,1)*math.pi/2)**.75,np.cos(np.clip((t-a)/(1-a),0,1)*math.pi/2)**spitz)[None,:,None]
        L=np.broadcast_to(L,N)[:,None,None];W=np.broadcast_to(W,N)[:,None,None]/2;kr=(krumm*R.normal(1,.6,N))[:,None,None]
        hoch=W*w*np.abs(u)*falz-kr*L*(t**2)[None,:,None]*1.0+W*w*.12*np.sin(t*9+R.uniform(0,6,N)[:,None])[:,:,None]*u*u
        G=p[:,None,None]+d[:,None,None]*(L*t[None,:,None]*(1-.12*np.abs(kr)))[...,None]+q[:,None,None]*(W*w*u)[...,None]+n[:,None,None]*hoch[...,None]
        B=np.zeros(G.shape);B[...,0]=u;B[...,1]=t[None,:,None];B[...,2]=art;s.gitter(G,farbe[:,None,None],B)
    def halm(s,p,h,neig,azi,w,c0,c1,seg=7,falz=.3,art=0.,steif=1.6,dreh=None,rand=0):
        """gebogene Grashalme: Fuß p, Höhe, Neigung der Spitze (Anteil der Höhe), Richtung azi, Breite; Farbe unten c0, oben c1"""
        N=len(p);t=np.linspace(0,1,seg);u=np.array([-1,0,1.]);h=np.broadcast_to(h,N)
        if rand:sx=np.cos(azi);neig=np.minimum(neig,np.maximum(.02,(rand-p[:,0]*np.sign(sx))/np.maximum(np.abs(sx)*h,1e-4)))
        l=neig*h;dx=np.stack([np.cos(azi),np.sin(azi),0*azi],-1)
        x=(l[:,None]*t**steif)[...,None]*dx[:,None];z=(h[:,None]*(t-.25*np.minimum(1,np.abs(neig))[:,None]*t**3));M=p[:,None]+x;M[...,2]+=z
        dr=(azi+math.pi/2+R.normal(0,.7,N)) if dreh is None else dreh;sd=np.stack([np.cos(dr),np.sin(dr),0*dr],-1);wt=(np.broadcast_to(w,N)[:,None]*.5*(1-t**2.4*.94))
        G=M[:,:,None]+sd[:,None,None]*(wt[:,:,None]*u)[...,None];nn=np.cross(nz(np.gradient(M,axis=1)),sd[:,None]);G+=nn[:,:,None]*(wt[:,:,None]*np.abs(u)*falz)[...,None]
        C=c0[:,None,None]+(c1-c0)[:,None,None]*(t**.8)[None,:,None,None];B=np.zeros(G.shape);B[...,0]=u;B[...,1]=t[None,:,None];B[...,2]=art;s.gitter(G,np.broadcast_to(C,G.shape),B)
    def rohr(s,P,r,farbe,k=5):
        """Zweig entlang der Punkte P (m,3) mit Halbmessern r (m)"""
        m=len(P);T=nz(np.gradient(P,axis=0));a=np.where(np.abs(T[:,2:3])>.9,np.array([[1.,0,0]]),np.array([[0,0,1.]]));q=nz(np.cross(T,a));b=np.cross(T,q);w=np.linspace(0,2*math.pi,k+1)
        G=P[:,None]+np.asarray(r)[:,None,None]*(q[:,None]*np.cos(w)[None,:,None]+b[:,None]*np.sin(w)[None,:,None]);s.gitter(G[None],np.asarray(farbe)[None,None,None],np.zeros(3))
    def nadeln(s,p,d,L,w,farbe,kr=.1):
        """feine Nadeln als gekreuzte Streifen"""
        N=len(p);d=nz(d);z=nz(R.normal(0,1,(N,3)));q=nz(np.cross(d,z));L=np.broadcast_to(L,N);t=np.array([0,.5,1.]);u=np.array([-1.,1.]);b=nz(np.cross(d,q))
        for ax in (q,b):
            M=p[:,None]+d[:,None]*(L[:,None]*t)[...,None]+z[:,None]*(kr*L[:,None]*t*t)[...,None];G=M[:,:,None]+ax[:,None,None]*(w*.5*np.array([1,1,.35])[None,:,None]*u)[...,None];s.gitter(G,farbe[:,None,None],np.zeros(3))
    def objekt(s,name,mat):
        V=np.concatenate(s.V).astype('f');F=np.concatenate(s.F).astype('i');C=np.concatenate(s.C).astype('f');B=np.concatenate(s.B).astype('f');me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel())
        me.loops.add(len(F)*4);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i'));me.update(calc_edges=True)
        a=me.attributes.new('Farbe','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1),'f')],1).ravel());a=me.attributes.new('Blatt','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',B.ravel())
        me.shade_smooth();me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);print(name,len(V),'Punkte',flush=True);return o
# ---------- Werkstoff: leuchtet in der Eigenfarbe mal Verschattung; zweites Mal in der Neigung
def werkstoff(ao=.12,ao_k=.8,norm=False,rinde=False):
    m=bpy.data.materials.new('w');m.use_nodes=True;n,l=m.node_tree.nodes,m.node_tree.links;n.clear();out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');l.new(em.outputs[0],out.inputs['Surface'])
    def mt(op,a,b=None,c=None):
        k=n.new('ShaderNodeMath');k.operation=op
        for i,x in enumerate((a,b,c)):
            if x is None:continue
            if isinstance(x,(int,float)):k.inputs[i].default_value=x
            else:l.new(x,k.inputs[i])
        return k.outputs[0]
    if norm:
        g=n.new('ShaderNodeNewGeometry');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.5,)*3;v.inputs[2].default_value=(.5,)*3;l.new(g.outputs['Normal'],v.inputs[0]);l.new(v.outputs[0],em.inputs['Color']);return m
    f=n.new('ShaderNodeAttribute');f.attribute_name='Farbe';b=n.new('ShaderNodeAttribute');b.attribute_name='Blatt';sp=n.new('ShaderNodeSeparateXYZ');l.new(b.outputs['Vector'],sp.inputs[0]);u,t,art=sp.outputs
    au=mt('ABSOLUTE',u);rippe=mt('SUBTRACT',1,mt('SMOOTH_MIN',mt('MULTIPLY',au,9.),1,.2));rippe=mt('MULTIPLY',mt('MAXIMUM',rippe,0),art)
    seit=mt('SINE',mt('MULTIPLY',mt('SUBTRACT',mt('MULTIPLY',t,7.5),mt('MULTIPLY',au,2.1)),6.2832));seit=mt('MULTIPLY',mt('POWER',mt('MAXIMUM',seit,0),3.),art)
    fak=mt('ADD',mt('ADD',1,mt('MULTIPLY',rippe,.55)),mt('MULTIPLY',seit,-.13))
    tc=n.new('ShaderNodeTexCoord');no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=38;no.inputs['Detail'].default_value=3;l.new(tc.outputs['Object'],no.inputs['Vector']);fak=mt('MULTIPLY',fak,mt('ADD',.72,mt('MULTIPLY',no.outputs[0],.56)))
    a=n.new('ShaderNodeAmbientOcclusion');a.samples=16;a.inputs['Distance'].default_value=ao;o=mt('ADD',1-ao_k,mt('MULTIPLY',mt('POWER',a.outputs['AO'],1.25),ao_k))
    g=n.new('ShaderNodeNewGeometry');rs=n.new('ShaderNodeMix');rs.data_type='RGBA';l.new(mt('MULTIPLY',g.outputs['Backfacing'],mt('MULTIPLY',art,.45)),rs.inputs['Factor']);ein=[i for i in rs.inputs if i.type=='RGBA'];l.new(f.outputs['Color'],ein[0]);ein[1].default_value=(.13,.17,.09,1)
    v=n.new('ShaderNodeVectorMath');v.operation='SCALE';l.new([o_ for o_ in rs.outputs if o_.type=='RGBA'][0],v.inputs[0]);l.new(mt('MULTIPLY',fak,o),v.inputs['Scale']);l.new(v.outputs[0],em.inputs['Color']);return m
def szene():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU';s.render.film_transparent=True;s.cycles.max_bounces=0;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False;s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.3
    s.view_settings.view_transform='Raw';s.world=bpy.data.worlds.new('w');return s
def rendern(name,netz,breite,hoehe,mass,seite=False,mitte=(0,0,0),ao=.12,ao_k=.8,spp=96):
    """mass: Breite des Felds in Metern; seite: waagerecht von vorn statt von oben"""
    s=bpy.context.scene;o=netz.objekt(name,werkstoff(ao,ao_k));c=bpy.data.cameras.new('K');c.type='ORTHO';c.ortho_scale=mass if breite>=hoehe else mass*hoehe/breite;c.clip_start=.01;c.clip_end=100;k=bpy.data.objects.new('K',c);s.collection.objects.link(k);s.camera=k
    m=np.array(mitte,float)
    if seite:k.location=tuple(m+[0,-20,0]);k.rotation_euler=(math.pi/2,0,0)
    else:k.location=tuple(m+[0,0,20])
    s.render.resolution_x=breite*2;s.render.resolution_y=hoehe*2;s.render.resolution_percentage=100;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16'
    s.cycles.samples=spp;s.render.filepath=os.path.join(ZIEL,name+'_f.exr');t=time.time();bpy.ops.render.render(write_still=True)
    o.data.materials[0]=werkstoff(norm=True);s.cycles.samples=32;s.render.filepath=os.path.join(ZIEL,name+'_n.exr');bpy.ops.render.render(write_still=True);print('FERTIG',name,round(time.time()-t,1),'s',flush=True)
def bogen(p,w,L,kr,n=12,z0=0.,dz=0.):
    """Zweig in der Ebene: Anfang p (x,y), Winkel w, Länge, Krümmung"""
    a=w+np.linspace(0,1,n)*kr;d=np.stack([np.cos(a),np.sin(a)],-1)*L/(n-1);P=np.concatenate([[p],p+np.cumsum(d[:-1],0)]);t=np.linspace(0,1,n);return np.concatenate([P,(z0+dz*t)[:,None]],1)
auf=lambda P,t:np.stack([np.interp(t,np.linspace(0,1,len(P)),P[:,i]) for i in range(3)],-1)
def ri(P,t):T=np.gradient(P,axis=0);return nz(auf(T,t))
def farben(n,c,dunkel=.72,hell=1.28,gelb=.12,cg=(.15,.15,.03)):
    f=np.array(c)[None]*rnd(dunkel,hell,n)[:,None];f=f*(1+R.normal(0,.09,(n,3))*np.array([1,.35,.8]));k=(rnd(0,1,n)<gelb)*rnd(.25,.9,n);return np.clip(f*(1-k[:,None])+np.array(cg)[None]*k[:,None],.002,.9)
BRAUN=np.array([.085,.058,.038])
# ---------- Laubzweig: Ast von unten nach oben, Seitenzweige wechselnd, Blätter wechselständig
def laubzweig(mass,bl,bb,c,abst,huelle,wink,feder,haeng=0.,spitz=1.35,tm=.42,hell=1.28,unter=1,fuell=1.,start=.1,l2k=(.42,.7)):
    N=Netz();H=mass;ax=bogen(np.array([0,-H*.495]),math.pi/2+.05,H*.88,-.12,24,0,.02);N.rohr(ax,np.linspace(.011,.003,24)*(H/1.9),BRAUN);P=[];D=[];K=[]
    def besetze(Z,L,ab,t0=0.):
        m=max(2,int(L/ab));t=np.linspace(t0,1,m)+rnd(-.3,.3,m)/m;t=np.clip(t,0,1);sd=np.where(np.arange(m)%2==0,1,-1);T=ri(Z,t);q=np.stack([-T[:,1],T[:,0],0*t],-1);w=rnd(.55,1.15,m);w[-1]=0
        P.append(auf(Z,t)+R.normal(0,.008,(m,3))*np.array([1,1,2.2]));D.append(T*np.cos(w)[:,None]+q*(sd*np.sin(w))[:,None]);K.append(np.full(m,1.))
    n=int(H*.86/feder);i=0
    for t in np.linspace(start,.97,n):
        sd=1 if i%2 else -1;i+=1;L=H*.5*huelle(t)*rnd(.82,1.12);w=math.pi/2-sd*(wink-.35*t+R.normal(0,.09));p=auf(ax,np.array([t]))[0];z=R.normal(0,.05)*H/1.9
        Z=bogen(p[:2],w,L,sd*rnd(.05,.55)*(-1 if R.random()<.8 else 1),14,p[2],z);Z[:,2]-=haeng*np.linspace(0,1,14)**2*L;N.rohr(Z,np.linspace(.0055,.0016,14)*(H/1.9),BRAUN);besetze(Z,L,abst,.12)
        for q in np.arange(.2,.9,.17/max(.35,L)*unter):
            s2=1 if R.random()<.5 else -1;l2=L*(1-q)*rnd(*l2k)+.05;pz=auf(Z,np.array([q]))[0];Tz=ri(Z,np.array([q]))[0];wz=math.atan2(Tz[1],Tz[0])+s2*rnd(.6,1.);Z2=bogen(pz[:2],wz,l2,-s2*rnd(0,.5),8,pz[2],R.normal(0,.06)*H/1.9);N.rohr(Z2,np.linspace(.003,.0012,8),BRAUN,4);besetze(Z2,l2,abst,.1)
    besetze(ax,H*.88,abst*1.3,.3);P=np.concatenate(P);D=np.concatenate(D)
    k=(np.abs(P[:,0]+D[:,0]*bl)<H*.488)&(P[:,1]+np.maximum(D[:,1],0)*bl*1.3<H*.485);P=P[k];D=D[k]
    if fuell<1:k=rnd(0,1,len(P))<fuell;P=P[k];D=D[k]
    m=len(P);st=bl*rnd(.25,.5,m);D=D+R.normal(0,.16,(m,3));D[:,2]-=rnd(.0,.45,m)+haeng*.5;D=nz(D);A=P+D*st[:,None]*.6;A[:,2]+=R.normal(0,.03,m)*H/1.9+.012
    for a,b in zip(P[::3],A[::3]):N.rohr(np.stack([a,(a+b)/2,b]),[.0014]*3,BRAUN*1.5,3)
    n_=nz(np.stack([R.normal(0,.42,m),R.normal(0,.42,m),np.ones(m)],-1));N.blatt(A,D,n_,bl*rnd(.72,1.18,m),bb*rnd(.8,1.15,m),farben(m,c,.7,hell),spitz,tm=tm);print('Blätter',m);return N
def f_l1():return laubzweig(1.9,.092,.072,(.058,.104,.027),.027,lambda t:(math.sin(math.pi*min(1,.20+.80*t)**.70)**.75*1.02+.04)*rnd(.62,1.08),.88,.128,unter=.80,l2k=(.34,.66)),dict(breite=512,hoehe=512,mass=1.9,ao=.15)
def f_l2():return laubzweig(1.5,.056,.040,(.066,.112,.030),.0150,lambda t:(math.sin(math.pi*min(1,.14+.86*t)**.66)**.85*.92+.06)*rnd(.65,1.08),.78,.084,.10,1.5,.36,1.35,.62,l2k=(.36,.68)),dict(breite=512,hoehe=512,mass=1.5,ao=.10)
# ---------- Hecke: dichte aufrechte Triebe, links und rechts nahtlos, oben ausgefranst
def f_hk():
    B,H=2.3,2.3;N=Netz();P=[];D=[];G=[]
    for i in range(330):
        x=rnd(-B/2,B/2);y=rnd(-1.16,.55)+.12*math.sin(x*5.5);w=math.pi/2+R.normal(0,.55);L=rnd(.28,.62);z=rnd(-.22,.22)+.1*(y<0);Z=bogen(np.array([x,y]),w,L,R.normal(0,.6),10,z,rnd(-.05,.16));top=.86+.09*math.sin(x*2*math.pi/B*2+1)+.05*math.sin(x*2*math.pi/B*5);Z[:,1]=np.minimum(Z[:,1],top+rnd(0,.14))
        N.rohr(Z,np.linspace(.004,.0014,10),BRAUN,4);m=int(L/.026);t=np.clip(np.linspace(.05,1,m)+rnd(-.02,.02,m),0,1);T=ri(Z,t);q=np.stack([-T[:,1],T[:,0],0*t],-1);sd=np.where(np.arange(m)%2==0,1,-1);w=rnd(.5,1.2,m);P.append(auf(Z,t));D.append(T*np.cos(w)[:,None]+q*(sd*np.sin(w))[:,None])
    P=np.concatenate(P);D=np.concatenate(D);m=len(P);D=nz(D+R.normal(0,.25,(m,3)));n_=nz(np.stack([R.normal(0,.5,m),R.normal(.25,.5,m),np.ones(m)],-1));L=rnd(.045,.075,m);c=farben(m,(.052,.094,.024),.62,1.4,.14)
    for dx in (-B,0,B):
        k=np.abs(P[:,0]+dx)<B/2+.1;N.blatt(P[k]+[dx,0,0],D[k],n_[k],L[k],L[k]*.62,c[k],1.3)
    return N,dict(breite=512,hoehe=512,mass=B,ao=.14,ao_k=.88)
# ---------- Fichte: liegender Ast von oben, hängender Vorhang von der Seite
def fichtenzweige(N,Z,L,nl,nb,dichte,c0,c1,quer=1.):
    """Nadeln rings um einen Zweig, nach vorn geneigt"""
    m=max(6,int(L*dichte));t=np.sort(rnd(0,1,m));p=auf(Z,t);T=ri(Z,t);a=rnd(0,2*math.pi,m);h=nz(np.cross(T,np.array([[.13,.21,.97]])));b=np.cross(T,h);Q=h*np.cos(a)[:,None]+b*np.sin(a)[:,None];d=nz(T*rnd(.55,1.05,m)[:,None]+Q*quer);k=(np.clip(t*1.25-.25+R.normal(0,.18,m),0,1)**1.6)[:,None]
    N.nadeln(p,d,nl*rnd(.75,1.15,m)*(1-.25*t),nb,(np.array(c0)*(1-k)+np.array(c1)*k)*rnd(.75,1.3,m)[:,None])
FD,FH=(.017,.036,.019),(.058,.098,.034)
def f_ast():
    B=1.9;N=Netz();ax=bogen(np.array([-B*.49,0]),.02,B*.965,-.03,30);N.rohr(ax,np.linspace(.0105,.0025,30),BRAUN);fichtenzweige(N,ax,B*.96,.021,.0021,1500,FD,FH)
    for i,t in enumerate(np.linspace(.02,.965,42)):
        for sd in (-1,1):
            if R.random()<.10:continue
            L=(.43*(1-t)**.74*min(1,.5+t*3.2)+.055)*rnd(.72,1.08);p=auf(ax,np.array([np.clip(t+rnd(-.01,.01),0,1)]))[0];w=sd*(rnd(.80,1.08)-.28*t);Z=bogen(p[:2],w,L,-sd*rnd(.1,.5),12,p[2]+rnd(-.015,.03),-rnd(-.02,.10)*L);N.rohr(Z,np.linspace(.0036,.0014,12),BRAUN,4);fichtenzweige(N,Z,L,.020,.0020,1500,FD,FH)
            for q in np.arange(.16,.92,.052/max(L,.09)):
                for s2 in (-1,1):
                    if R.random()<.26:continue
                    l2=L*(1-q)*rnd(.32,.55)+.022;pz=auf(Z,np.array([q]))[0];T=ri(Z,np.array([q]))[0];Z2=bogen(pz[:2],math.atan2(T[1],T[0])+s2*rnd(.6,.95),l2,-s2*rnd(0,.35),6,pz[2],rnd(-.03,.02));N.rohr(Z2,np.linspace(.0018,.001,6),BRAUN,3);fichtenzweige(N,Z2,l2,.0185,.0019,1500,FD,FH)
    return N,dict(breite=1024,hoehe=512,mass=B,ao=.055,ao_k=.8)
def f_hang():
    """Blick von der Seite; die Bildebene ist x (nach außen) und y (nach oben)"""
    B=1.9;N=Netz();x=np.linspace(-B*.49,B*.475,30);t=np.linspace(0,1,30);ax=np.stack([x,.295-.25*t*t*.55,0*x],-1);N.rohr(ax,np.linspace(.0105,.0025,30),BRAUN);fichtenzweige(N,ax,B*.96,.021,.0021,1500,FD,FH)
    for i,t in enumerate(np.linspace(.015,.985,74)):
        L=(.60*(1-t)**.62*min(1,.5+t*3.4)+.07)*rnd(.5,1.05);p=auf(ax,np.array([t]))[0];w=-math.pi/2+rnd(.05,.55);Z=bogen(p[:2],w,L,rnd(-.35,.2),12,rnd(-.09,.09),rnd(-.05,.05));N.rohr(Z,np.linspace(.003,.0012,12),BRAUN,4);fichtenzweige(N,Z,L,.019,.0020,1500,FD,FH)
        for q in np.arange(.14,.92,.05/max(L,.09)):
            s2=-1 if R.random()<.5 else 1;l2=L*(1-q)*rnd(.25,.5)+.03;pz=auf(Z,np.array([q]))[0];T=ri(Z,np.array([q]))[0];Z2=bogen(pz[:2],math.atan2(T[1],T[0])+s2*rnd(.45,.8),l2,-s2*rnd(0,.4),6,pz[2],rnd(-.04,.04));fichtenzweige(N,Z2,l2,.018,.0019,1500,FD,FH)
    for t in rnd(.02,.95,40):
        L=rnd(.05,.15)*(1-.5*t);p=auf(ax,np.array([t]))[0];Z=bogen(p[:2],rnd(.3,1.),L,.2,6,rnd(-.05,.05),0);fichtenzweige(N,Z,L,.019,.0020,1500,FD,FH)
    return N,dict(breite=1024,hoehe=512,mass=B,ao=.055,ao_k=.8)
# ---------- Kiefer: Triebe mit langen Nadeln
def f_ki():
    B=1.5;N=Netz();ax=bogen(np.array([0,-B*.49]),math.pi/2,B*.62,.1,16);N.rohr(ax,np.linspace(.013,.006,16),(.16,.085,.05));T=[]
    for i in range(40):
        t=rnd(.22,1.);p=auf(ax,np.array([t]))[0];w=math.pi/2+(R.random()-.5)*3.1*(1.12-.45*t);L=rnd(.26,.70)*(1.05-.3*t);Z=bogen(p[:2],w,L,(math.pi/2-w)*rnd(.1,.4),12,0,rnd(-.16,.2));N.rohr(Z,np.linspace(.0062,.003,12),(.15,.09,.055));T.append((Z,L))
        for q in rnd(.35,.9,3):pz=auf(Z,np.array([q]))[0];d=ri(Z,np.array([q]))[0];Z2=bogen(pz[:2],math.atan2(d[1],d[0])+R.choice((-1,1))*rnd(.5,.9),L*rnd(.28,.5),0,8,pz[2],rnd(-.04,.1));N.rohr(Z2,np.linspace(.004,.0025,8),(.15,.09,.055),4);T.append((Z2,L*.4))
    T=[(Z,L) for Z,L in T if np.abs(Z[:,0]).max()<B*.445 and Z[:,1].max()<B*.44]
    for Z,L in T:
        m=int(760);t=1-rnd(0,1,m)**1.5*min(1,.17/L);p=auf(Z,t);D=ri(Z,t);a=rnd(0,2*math.pi,m);h=nz(np.cross(D,np.array([[.13,.21,.97]])));b=np.cross(D,h);d=nz(D*rnd(.15,1.2,m)[:,None]+h*np.cos(a)[:,None]+b*np.sin(a)[:,None]);k=rnd(0,1,m)[:,None]**2
        N.nadeln(p,d,rnd(.05,.085,m),.0030,np.array((.028,.052,.024))*(1-k)+np.array((.092,.128,.042))*k,.18)
    return N,dict(breite=512,hoehe=512,mass=B,ao=.06,ao_k=.75)
# ---------- Gras und Feldfrüchte von der Seite, Fuß am unteren Rand
def grasfarben(n,trocken=.07,c=(.074,.124,.030)):
    c1=farben(n,c,.72,1.30,.16,(.115,.120,.036));k=rnd(0,1,n)<trocken;c1[k]=(np.array([.30,.24,.115]) if trocken>.5 else np.array([.165,.140,.066]))*rnd(.7,1.15,k.sum())[:,None];c0=c1*np.array([.62,.55,.75])+np.array([.012,.008,.004]);return c0,c1
def buschel(N,n,B,hmin,hmax,w,neig,tief=.35,trocken=.06,c=(.074,.128,.030),env=.6,steif=1.8):
    x=np.clip(R.normal(0,.23,n),-.45,.45)*B;y=rnd(-tief,tief,n)*B*.5;e=1-np.abs(x)/(B*.5);h=(hmin+(hmax-hmin)*rnd(0,1,n)**.8)*(.42+.58*e**env);a=np.where(x+R.normal(0,.22,n)*B>0,0,math.pi)+R.normal(0,.7,n);c0,c1=grasfarben(n,trocken,c)
    N.halm(np.stack([x,y,np.full(n,-B*.5-.004)],-1),h,np.abs(R.normal(neig,neig*.6,n))*(.5+np.abs(x)/(B*.5)),a,w*rnd(.7,1.25,n),c0,c1,steif=steif,rand=B*.485)
SEITE=dict(breite=512,hoehe=512,seite=True)
def f_gras():N=Netz();buschel(N,620,.26,.07,.245,.0042,.34);return N,dict(SEITE,mass=.26,ao=.035,ao_k=.85)
def f_rasen():
    """Streifen Wiese ohne Kuppe: die Halme stehen gleichmäßig verteilt und laufen nur an den Enden aus. Aus ein paar Metern wird daraus eine Fläche, aus lauter Büscheln würden Kugeln"""
    N=Netz();B=.52;n=1300;x=rnd(-.5,.5,n)*B;e=np.clip((1-np.abs(x)/(B*.5))/.20,0,1);e=e*e*(3-2*e);w=.5+.5*np.sin(x*37+1.3)*np.sin(x*15.1+.4)
    h=(.070+.140*rnd(0,1,n)**.9)*(.28+.72*e)*(.80+.34*w);a=np.where(rnd(0,1,n)<.5,0,math.pi)+R.normal(0,.7,n);c0,c1=grasfarben(n,.06,(.074,.128,.030))
    N.halm(np.stack([x*.985,rnd(-.05,.05,n),np.full(n,-.134)],-1),h,np.abs(R.normal(.36,.2,n)),a,.0042*rnd(.7,1.25,n),c0,c1,steif=1.8,rand=B*.49)
    return N,dict(breite=512,hoehe=256,seite=True,mass=B,ao=.035,ao_k=.85)
def bluete(N,p,r,c,mitte,n=9,kipp=.5):
    for q in p:
        a=np.arange(n)*2*math.pi/n;ach=nz(np.array([R.normal(0,kipp),-abs(R.normal(.6,.3)),1.]));e1=nz(np.cross(ach,[1.,0,.01]));e2=np.cross(ach,e1);d=e1[None]*np.cos(a)[:,None]+e2[None]*np.sin(a)[:,None]
        N.blatt(q+d*r*.18,d,np.broadcast_to(ach,(n,3)),r,r*.55,np.broadcast_to(np.array(c),(n,3))*rnd(.85,1.1,n)[:,None],.7,.1,.1,.6,0.,5)
        w=np.linspace(0,2*math.pi,7);G=np.stack([q+ach*r*.12+(e1[None]*np.cos(w)[:,None]+e2[None]*np.sin(w)[:,None])*r*.26,np.broadcast_to(q+ach*r*.2,(7,3))]);N.gitter(G[None],np.array(mitte)[None,None,None],np.zeros(3))
def stiele(N,n,B,h0,h1,w=.0018,c=(.07,.12,.03)):
    x=rnd(-.37,.37,n)*B;y=rnd(-.2,.2,n)*B;h=rnd(h0,h1,n)*(1-.35*np.abs(x)/(B*.5));P=[]
    for i in range(n):b=x[i]*.14+R.normal(0,.02)*B;t=np.linspace(0,1,8);Z=np.stack([x[i]+b*t**2,0*t+y[i],-B*.5+h[i]*t],-1);N.rohr(Z,[w]*8,c,4);P.append(Z[-1])
    return np.array(P)
def f_gras2():
    B=.40;N=Netz();buschel(N,560,B,.09,.33,.0050,.30);p=stiele(N,26,B,.17,.35);bluete(N,p[:10],.0145,(.70,.68,.62),(.55,.33,.03));bluete(N,p[10:17],.018,(.42,.035,.02),(.03,.02,.02),5,.3);bluete(N,p[17:],.0115,(.62,.43,.03),(.5,.30,.02),6);return N,dict(SEITE,mass=B,ao=.045,ao_k=.85)
def f_alm():
    B=.34;N=Netz();buschel(N,680,B,.05,.24,.0044,.36,c=(.068,.122,.030));p=stiele(N,34,B,.08,.25);bluete(N,p[:13],.0115,(.60,.42,.03),(.5,.3,.02),6);bluete(N,p[13:21],.0120,(.66,.64,.60),(.5,.32,.03));bluete(N,p[21:28],.0105,(.26,.10,.34),(.4,.3,.05),7);bluete(N,p[28:],.0105,(.46,.13,.22),(.4,.3,.05),6);return N,dict(SEITE,mass=B,ao=.04,ao_k=.85)
def f_tro():N=Netz();buschel(N,520,.42,.10,.395,.0040,.42,trocken=1.,steif=2.1);return N,dict(SEITE,mass=.42,ao=.045,ao_k=.8)
def f_korn():
    """Weizen, fast reif: Halme, Blätter, Ähren mit Grannen"""
    B=.62;N=Netz();n=150;x=rnd(-.37,.37,n)*B;y=rnd(-.3,.3,n)*B;h=rnd(.27,.475,n)**.8*.475**.2;az=np.where(rnd(0,1,n)<.5,0,math.pi)+R.normal(0,.5,n);ne=np.abs(R.normal(.06,.05,n));c1=np.array([.30,.255,.105])*rnd(.8,1.15,n)[:,None];c0=np.array([.085,.105,.032])*rnd(.7,1.2,n)[:,None]
    N.halm(np.stack([x,y,np.full(n,-B*.5)],-1),h,ne,az,.0036,c0,c1,falz=1.,rand=B*.44);m=260;i=R.integers(0,n,m);q=rnd(.15,.7,m);dx=np.cos(az[i])*ne[i]*h[i]*q**1.6;N.halm(np.stack([x[i]+dx,y[i],-B*.5+h[i]*q],-1),rnd(.03,.10,m),rnd(.8,2.2,m),rnd(0,6.28,m),rnd(.006,.010,m),np.array([.13,.15,.05])*rnd(.7,1.2,m)[:,None],np.array([.26,.235,.095])*rnd(.7,1.2,m)[:,None],steif=1.2,rand=B*.48)
    for j in range(n):
        top=np.array([x[j]+math.cos(az[j])*ne[j]*h[j],y[j]+math.sin(az[j])*ne[j]*h[j],-B*.5+h[j]*(1-.25*ne[j])]);d=nz(np.array([math.cos(az[j])*(.15+2.2*ne[j]),math.sin(az[j])*(.15+2.2*ne[j]),1.]));L=rnd(.062,.085);k=22;t=np.linspace(0,1,k);s_=np.where(np.arange(k)%2==0,1,-1);e1=nz(np.cross(d,[.2,1.,0]));e2=np.cross(d,e1);w=rnd(0,3.14);sd=e1*math.cos(w)+e2*math.sin(w);o=np.cross(d,sd)
        p=top+d*(t*L)[:,None];dd=nz(d+sd*(s_*.55)[:,None]+o*R.normal(0,.35,k)[:,None]);N.blatt(p,dd,nz(np.cross(dd,o[None])+R.normal(0,.2,(k,3))),.0165,.0085,np.array([.40,.31,.125])*rnd(.78,1.16,k)[:,None],1.2,.6,.0,.5,0.,5)
        N.nadeln(p+dd*.012,nz(d*1.6+sd*(s_*.45)[:,None]+R.normal(0,.12,(k,3))),rnd(.04,.065,k),.0013,np.array([.46,.37,.17])*rnd(.8,1.15,k)[:,None],.05)
    return N,dict(SEITE,mass=B,ao=.05,ao_k=.85)
def f_raps():
    B=.86;N=Netz();n=46
    for j in range(n):
        x=rnd(-.35,.35)*B;y=rnd(-.28,.28)*B;h=rnd(.42,.66);k=rnd(.8,1.1);t=np.linspace(0,1,10);b=R.normal(0,.04);Z=np.stack([x+b*t**2,y+0*t,-B*.5+h*t],-1);N.rohr(Z,np.linspace(.0055,.0025,10),np.array([.09,.145,.05])*k,5)
        m=9;q=rnd(.12,.72,m);a=rnd(0,6.28,m);d=np.stack([np.cos(a),np.sin(a),rnd(-.2,.5,m)],-1);N.blatt(auf(Z,q),d,np.broadcast_to([0,0,1.],(m,3)),rnd(.06,.13,m)*(1.15-q),rnd(.022,.042,m),np.array([.060,.115,.045])*rnd(.75,1.2,m)[:,None],1.1,.3,.35)
        tr=[(Z[-1],0.,rnd(.07,.11))]
        for i in range(R.integers(4,7)):q=rnd(.70,.97);a=rnd(0,6.28);l=rnd(.08,.16);p0=auf(Z,np.array([q]))[0];e=p0+np.array([math.cos(a)*l*.5,math.sin(a)*l*.5,l*.95]);N.rohr(np.stack([p0,(p0+e)/2+[0,0,-.008],e]),[.0022]*3,np.array([.10,.155,.05])*k,4);tr.append((e,0,rnd(.05,.09)))
        for e,_,l in tr:
            m=R.integers(15,24);t=np.sort(rnd(0,1,m));a=np.arange(m)*2.4;r=(.022*(1-t)**.7+.006);c=e+np.stack([np.cos(a)*r,np.sin(a)*r,t*l-l*.25],-1);bl=np.array([.78,.52,.012])*rnd(.78,1.15,m)[:,None]
            for w in range(4):
                b_=a+w*math.pi/2;d=np.stack([np.cos(b_),np.sin(b_),rnd(-.1,.5,m)],-1);N.blatt(c+d*.0015,d,nz(np.stack([np.cos(a)*1.3,np.sin(a)*1.3-.35,np.ones(m)*.8],-1)+R.normal(0,.3,(m,3))),.0112,.0100,bl,.6,.2,.15,.6,0.,5)
            N.nadeln(c,np.stack([-np.cos(a),-np.sin(a),-.8+0*a],-1),.016,.0014,np.broadcast_to(np.array([.12,.17,.05]),(m,3)),0)
    return N,dict(SEITE,mass=B,ao=.06,ao_k=.85)
def f_schilf():
    B=1.5;N=Netz();n=88;x=rnd(-.37,.37,n)*B;y=rnd(-.25,.25,n)*B;h=rnd(.90,1.34,n);az=np.where(rnd(0,1,n)<.6,0,math.pi)+R.normal(0,.5,n);ne=np.abs(R.normal(.10,.07,n));c0=np.array([.085,.095,.035])*rnd(.7,1.2,n)[:,None];c1=np.array([.165,.170,.062])*rnd(.7,1.25,n)[:,None];N.halm(np.stack([x,y,np.full(n,-B*.5)],-1),h,ne,az,.009,c0,c1,falz=1.,steif=2.,rand=B*.45)
    m=430;i=R.integers(0,n,m);q=rnd(.06,.86,m);dx=ne[i]*h[i]*q**2;N.halm(np.stack([x[i]+np.cos(az[i])*dx,y[i]+np.sin(az[i])*dx,-B*.5+h[i]*q],-1),rnd(.12,.32,m),rnd(.5,1.5,m),rnd(0,6.28,m),rnd(.012,.021,m),np.array([.075,.105,.034])*rnd(.7,1.2,m)[:,None],np.array([.155,.165,.055])*rnd(.7,1.25,m)[:,None],steif=1.5,rand=B*.485)
    for j in np.nonzero(rnd(0,1,n)<.6)[0]:
        k=230;t=rnd(0,1,k);top=np.array([x[j]+math.cos(az[j])*ne[j]*h[j],y[j]+math.sin(az[j])*ne[j]*h[j],-B*.5+h[j]*(1-.25*ne[j])]);p=top+np.stack([math.cos(az[j])*t*.05,math.sin(az[j])*t*.05,t*.20-.09],-1);d=np.stack([R.normal(math.cos(az[j])*.5,.5,k),R.normal(0,.5,k),rnd(.3,1.3,k)],-1);N.nadeln(p,d,rnd(.03,.06,k)*(1.1-.6*t),.004,np.array([.17,.115,.075])*rnd(.7,1.4,k)[:,None],.2)
    return N,dict(SEITE,mass=B,ao=.09,ao_k=.8)
FELDER=dict(l1=f_l1,l2=f_l2,hk=f_hk,ast=f_ast,hang=f_hang,ki=f_ki,gras=f_gras,gras2=f_gras2,alm=f_alm,tro=f_tro,korn=f_korn,raps=f_raps,schilf=f_schilf,rasen=f_rasen)
for i,f in enumerate((arg[1].split(',') if len(arg)>1 and arg[1]!='alle' else FELDER)):
    szene();R=np.random.default_rng(100+list(FELDER).index(f));N,k=FELDER[f]();b,h,m=k.pop('breite'),k.pop('hoehe'),k.pop('mass');rendern(f,N,b,h,m,**k)
print('ALLES',flush=True)
