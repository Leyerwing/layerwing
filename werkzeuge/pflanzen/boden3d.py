"""LayerWing Flugspiel: Böden von oben, aus echten Körpern gerechnet (Halme, Ähren, Blüten, Steine, Schollen, Nadeln). Kachelbar.
   blender -b --factory-startup --python boden3d.py -- zielordner [feld,feld,...]"""
import sys,os
HIER=os.path.dirname(os.path.abspath(__file__));_a=sys.argv
exec(open(os.path.join(HIER,'pflanzen.py'),encoding='utf-8').read().split('FELDER=dict(')[0])
GR=512
def kachel(n,M):return np.stack([rnd(0,M,n),rnd(0,M,n)],-1)-M/2
def rund(N0,M,reich):
    """alles, was über den Rand ragt, auf der anderen Seite noch einmal"""
    Z=Netz();V=np.concatenate(N0.V);F=np.concatenate(N0.F);C=np.concatenate(N0.C);B=np.concatenate(N0.B);fx=V[F][...,:2];lo=fx.min(1);hi=fx.max(1)
    for dx in (-M,0,M):
        for dy in (-M,0,M):
            k=(hi[:,0]+dx>-M/2-reich)&(lo[:,0]+dx<M/2+reich)&(hi[:,1]+dy>-M/2-reich)&(lo[:,1]+dy<M/2+reich)
            if not k.any():continue
            f=F[k];u,i=np.unique(f,return_inverse=True);Z.flaechen(V[u]+[dx,dy,0],i.reshape(-1,4),C[u],B[u])
    return Z
def hoehenstoff(z0,z1):
    m=bpy.data.materials.new('h');m.use_nodes=True;n,l=m.node_tree.nodes,m.node_tree.links;n.clear();out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');l.new(em.outputs[0],out.inputs['Surface']);g=n.new('ShaderNodeNewGeometry');s=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],s.inputs[0])
    r=n.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=z0;r.inputs['From Max'].default_value=z1;l.new(s.outputs[2],r.inputs['Value']);l.new(r.outputs[0],em.inputs['Strength']);return m
def rechnen(name,N,M,z0,z1,ao=.05,ao_k=.8,spp=96):
    rendern(name,N,GR,GR,M,ao=ao,ao_k=ao_k,spp=spp);s=bpy.context.scene;o=[o for o in s.objects if o.type=='MESH'][0];o.data.materials[0]=hoehenstoff(z0,z1);s.cycles.samples=32;s.render.filepath=os.path.join(ZIEL,name+'_h.exr');bpy.ops.render.render(write_still=True)
def fbm(n,f0,ok,g=.5,sd=0):
    """kachelbares Rauschen aus Wellen"""
    r=np.random.default_rng(sd);o=np.zeros((n,n));a=1;t=0
    for k in range(ok):
        f=f0*2**k
        if f>n//2:break
        q=r.random((f,f));y,x=np.mgrid[0:n,0:n]/n*f;i,j=np.floor(y).astype(int),np.floor(x).astype(int);u,v=y-i,x-j;u=u*u*(3-2*u);v=v*v*(3-2*v);z=(q[i%f,j%f]*(1-u)*(1-v)+q[(i+1)%f,j%f]*u*(1-v)+q[i%f,(j+1)%f]*(1-u)*v+q[(i+1)%f,(j+1)%f]*u*v);o+=a*z;t+=a;a*=g
    return o/t
def zellen(n,k,sd,wx=0,wy=0):
    """Voronoi, kachelbar: Abstand zum nächsten und übernächsten Punkt, Nummer, Versatz zum Punkt"""
    r=np.random.default_rng(sd);g,gq=k if isinstance(k,tuple) else (int(math.sqrt(k)),)*2;y,x=np.mgrid[0:n,0:n]/n;x=(x+wx)%1;y=(y+wy)%1;ci,cj=np.floor(y*g).astype(int),np.floor(x*gq).astype(int);px=r.random((g,gq));py=r.random((g,gq));d1=np.full((n,n),9.);d2=d1.copy();nr=np.zeros((n,n),int);ox=d1.copy();oy=d1.copy()
    for di in (-1,0,1):
        for dj in (-1,0,1):
            i,j=ci+di,cj+dj;qx=(j+px[i%g,j%gq])/gq-x;qy=(i+py[i%g,j%gq])/g-y;d=np.hypot(qx*gq,qy*g);a=d<d1;d2=np.where(a,d1,np.minimum(d2,d));ox=np.where(a,-qx*gq,ox);oy=np.where(a,-qy*g,oy);nr=np.where(a,(i%g)*gq+j%gq,nr);d1=np.where(a,d,d1)
    return d1,d2,nr,ox,oy
def feld(N,H,M,C):
    """Höhenfeld als Netz, über den Rand hinaus fortgesetzt; H und C laufen von oben nach unten (y nach unten)"""
    n=len(H);e=n//12;i=np.arange(-e,n+e+1);HH=H[np.ix_(i%n,i%n)];CC=C[np.ix_(i%n,i%n)];x=(i/n-.5)*M;X,Y=np.meshgrid(x,-x);N.gitter(np.stack([X,Y,HH],-1)[None],CC[None],np.zeros(3))
def steine(N,P,r,farbe,platt=.6,rau=.34,a=9,b=13):
    n=len(P);th=np.linspace(0,math.pi,a);ph=np.linspace(0,2*math.pi,b);D=np.stack([np.sin(th)[:,None]*np.cos(ph)[None],np.sin(th)[:,None]*np.sin(ph)[None],np.cos(th)[:,None]*np.ones(b)[None]],-1);f=np.ones((n,a,b))
    for k in range(7):
        v=nz(R.normal(0,1,(n,3)))*rnd(1.2,4.2,n)[:,None];f+=rau/(1+.35*k)*np.cos(np.einsum('nk,abk->nab',v,D)+rnd(0,6.28,n)[:,None,None])
    S=np.stack([rnd(.75,1.35,n),rnd(.75,1.35,n),platt*rnd(.7,1.2,n)],-1);G=D[None]*f[...,None]*np.asarray(r)[:,None,None,None]*S[:,None,None];w=rnd(0,6.28,n);c,s_=np.cos(w)[:,None,None],np.sin(w)[:,None,None];G=np.stack([G[...,0]*c-G[...,1]*s_,G[...,0]*s_+G[...,1]*c,G[...,2]],-1);N.gitter(P[:,None,None]+G,farbe[:,None,None],np.zeros(3))
def grund(N,M,c0,c1,amp,sd):
    n=256;H=(fbm(n,8,5,.55,sd)-.5)*amp;k=fbm(n,6,5,.6,sd+1)[...,None];feld(N,H,M,np.array(c0)*(1-k)+np.array(c1)*k)
def b_wiese():
    M=1.03;N=Netz();n=30000;p=kachel(n,M);g=(fbm(256,5,3,.5,3));gi=((p/M+.5)*256).astype(int)%256;di=g[gi[:,1],gi[:,0]];h=rnd(.028,.085,n)*(.6+.9*di);c0,c1=grasfarben(n,.10);N.halm(np.concatenate([p,np.zeros((n,1))],1),h,rnd(.35,1.5,n),rnd(0,6.28,n),rnd(.0030,.0052,n),c0,c1,seg=6,falz=.35)
    k=170;q=kachel(k,M);gr=nz(np.stack([R.normal(0,.3,k),R.normal(0,.3,k),np.ones(k)],-1));w0=rnd(0,6.28,k)      # Klee
    for j in range(3):a=w0+j*2.094;N.blatt(np.concatenate([q,rnd(.03,.055,k)[:,None]],1),np.stack([np.cos(a),np.sin(a),.1+0*a],-1),gr,.014,.0135,farben(k,(.05,.115,.036),.8,1.2,.0),.5,.25,.2,.6,1.,6)
    N=rund(N,M,.05);grund(N,M,(.030,.032,.014),(.075,.060,.032),.006,5);rechnen('wiese',N,M,0,.09,.05,.9)
def b_getreide():
    M=1.25;N=Netz();n=760;row=R.integers(0,8,n);p=np.stack([(row+.5)*M/8-M/2+R.normal(0,.021,n),rnd(-M/2,M/2,n)],-1);h=rnd(.22,.34,n);az=R.normal(.9,1.0,n);ne=np.abs(R.normal(.12,.1,n));P0=np.concatenate([p,np.zeros((n,1))],1);c1=np.array([.30,.255,.105])*rnd(.8,1.15,n)[:,None];c0=np.array([.085,.105,.032])*rnd(.7,1.2,n)[:,None]
    N.halm(P0,h,ne,az,.004,c0,c1,falz=1.);m=2600;i=R.integers(0,n,m);q=rnd(.1,.8,m);N.halm(P0[i]+np.stack([np.cos(az[i])*ne[i]*h[i]*q**1.6,np.sin(az[i])*ne[i]*h[i]*q**1.6,h[i]*q],-1),rnd(.03,.09,m),rnd(1.,2.8,m),rnd(0,6.28,m),rnd(.007,.012,m),np.array([.12,.15,.05])*rnd(.7,1.2,m)[:,None],np.array([.25,.23,.09])*rnd(.7,1.2,m)[:,None],steif=1.2)
    for j in range(n):
        d=nz(np.array([math.cos(az[j])*(.35+2.6*ne[j]),math.sin(az[j])*(.35+2.6*ne[j]),1.]));top=P0[j]+[math.cos(az[j])*ne[j]*h[j],math.sin(az[j])*ne[j]*h[j],h[j]*(1-.25*ne[j])];L=rnd(.065,.09);k=18;t=np.linspace(0,1,k);s_=np.where(np.arange(k)%2==0,1,-1);e1=nz(np.cross(d,[.2,1.,0]));e2=np.cross(d,e1);w=rnd(0,3.14);sd=e1*math.cos(w)+e2*math.sin(w);o=np.cross(d,sd)
        dd=nz(d+sd*(s_*.55)[:,None]+o*R.normal(0,.35,k)[:,None]);pp=top+d*(t*L)[:,None];N.blatt(pp,dd,nz(np.cross(dd,o[None])+R.normal(0,.2,(k,3))),.0175,.0095,np.array([.40,.31,.125])*rnd(.78,1.16,k)[:,None],1.2,.6,.0,.5,0.,5);N.nadeln(pp+dd*.012,nz(d*1.6+sd*(s_*.45)[:,None]+R.normal(0,.12,(k,3))),rnd(.04,.065,k),.0016,np.array([.46,.37,.17])*rnd(.8,1.15,k)[:,None],.05)
    N=rund(N,M,.14);grund(N,M,(.05,.038,.022),(.09,.07,.042),.012,7);rechnen('getreide',N,M,0,.38,.12,.9)
def b_raps():
    M=2.2;N=Netz();q0=21;n=q0*q0;y,x=np.mgrid[0:q0,0:q0];p=(np.stack([x.ravel(),y.ravel()],-1)+.5+R.uniform(-.46,.46,(n,2)))/q0*M-M/2;g=fbm(256,5,3,.55,31);gi=((p/M+.5)*256).astype(int)%256;gr=g[gi[:,1],gi[:,0]]
    for j in range(n):
        h=rnd(.33,.43)*(.80+.42*gr[j]);k=rnd(.8,1.1);m=7;q=rnd(.1,.75,m);a=rnd(0,6.28,m);d=np.stack([np.cos(a),np.sin(a),rnd(-.2,.4,m)],-1);b=np.array([*p[j],0.]);N.blatt(b+np.stack([0*q,0*q,q*h],-1),d,np.broadcast_to([0,0,1.],(m,3)),rnd(.08,.17,m)*(1.2-q),rnd(.03,.06,m),np.array([.050,.098,.036])*rnd(.75,1.2,m)[:,None],1.1,.3,.35)
        tr=[(b+[0,0,h],rnd(.07,.1))]
        for i in range(R.integers(6,9)):q=rnd(.62,.95);a=rnd(0,6.28);l=rnd(.08,.18);e=b+[math.cos(a)*l*.62,math.sin(a)*l*.62,h*q+l*.8];N.rohr(np.stack([b+[0,0,h*q],e-[0,0,.004]]),[.0022]*2,np.array([.10,.155,.05])*k,4);tr.append((e,rnd(.05,.08)))
        for e,l in tr:
            m=R.integers(16,24);t=np.sort(rnd(0,1,m));a=np.arange(m)*2.4;r=(.024*(1-t)**.7+.005);c=e+np.stack([np.cos(a)*r,np.sin(a)*r,t*l-l*.25],-1);bl=np.array([.78,.52,.012])*rnd(.78,1.15,m)[:,None]
            for w in range(4):b_=a+w*math.pi/2;d=np.stack([np.cos(b_),np.sin(b_),rnd(-.1,.4,m)],-1);N.blatt(c+d*.0015,d,nz(np.stack([np.cos(a)*.7,np.sin(a)*.7,np.ones(m)],-1)+R.normal(0,.2,(m,3))),.0112,.0100,bl,.6,.2,.15,.6,0.,5)
    N=rund(N,M,.14);grund(N,M,(.035,.045,.018),(.06,.06,.03),.01,9);rechnen('raps',N,M,0,.5,.12,.9)
def b_acker():
    M=1.17;n=900;y,x=np.mgrid[0:n,0:n]/n;w=(fbm(n,4,4,.5,11)-.5)*.12;fu=.5+.5*np.cos((x+w)*2*math.pi*6);d1,d2,nr,ox,oy=zellen(n,900,12,(fbm(n,20,3,.5,13)-.5)*.03,(fbm(n,20,3,.5,14)-.5)*.03);r=np.random.default_rng(3).random(1000);sch=np.sqrt(np.clip(d2-d1,0,1))*(.4+.8*r[nr])
    H=.036*fu+.020*sch*(.5+.7*fu)+.016*(fbm(n,14,6,.62,15)-.5)*2;k=fbm(n,5,6,.6,16)[...,None];C=(np.array([.085,.052,.031])*(1-k)+np.array([.165,.112,.072])*k)*(.72+.45*(H/.06))[...,None];N=Netz();m=2400;p=kachel(m,M);gi=((p/M+.5)*n).astype(int)%n;hh=H[(n-1-gi[:,1])%n,gi[:,0]];rr=rnd(.004,.019,m)**1.;steine(N,np.concatenate([p,(hh+rr*.15)[:,None]],1),rr,np.array([.125,.082,.052])*rnd(.7,1.35,m)[:,None],.8,.4);N=rund(N,M,.05);feld(N,H,M,C);rechnen('acker',N,M,-.01,.075,.05,.85)
def b_schotter():
    M=.6;N=Netz();m=5200;p=kachel(m,M);r=.004+.016*rnd(0,1,m)**2.6;t=rnd(0,1,m);c=np.array([.25,.235,.21])*rnd(.55,1.5,m)[:,None]*(1+(t[:,None]-.5)*np.array([.22,.02,-.22]));steine(N,np.concatenate([p,(rnd(-.006,.009,m)+r*.1)[:,None]],1),r,c,.72,.36);N=rund(N,M,.03);grund(N,M,(.15,.14,.12),(.24,.22,.19),.004,21);rechnen('schotter',N,M,-.006,.026,.02,.85)
def b_fels():
    """Gestein: gekippte Flächen in mehreren Größen, quer liegende Bänke, wenige tiefe Klüfte, Körnung, Flechten"""
    M=2.;n=1400;H=np.zeros((n,n));K=np.ones((n,n));wx=(fbm(n,4,6,.55,31)-.5)*.17;wy=(fbm(n,4,6,.55,32)-.5)*.15
    for i,(gy,gx,am,tief,ant) in enumerate(((5,3,.34,.10,.55),(9,6,.21,.07,.40),(17,12,.125,.05,.30),(34,25,.070,.03,.22),(70,56,.034,.02,.15),(150,130,.016,.0,0.))):
        d1,d2,nr,ox,oy=zellen(n,(gy,gx),40+i,wx+(fbm(n,gx*3,4,.55,60+i)-.5)*.42/gx,wy+(fbm(n,gy*3,4,.55,70+i)-.5)*.42/gy);k=gy*gx;r=np.random.default_rng(80+i);sx,sy,h0=r.normal(0,1,k),r.normal(.35,1,k),r.random(k);w=np.clip((d2-d1)/.30,0,1);w=w*w*(3-2*w);f=.50*(sx[nr]*ox+sy[nr]*oy)+.75*(h0[nr]-.5);H+=am*(f*(.35+.65*w))
        if tief:kl=np.clip((d2-d1)/(.07+.03*i),0,1);z=(r.random(k)[nr]<ant)*(1-kl)**1.5;H-=tief*am*z*1.6;K*=1-.20*z
    y,x=np.mgrid[0:n,0:n]/n;s1=y*1+.20*fbm(n,2,5,.5,33);H+=.030*(np.abs(((s1*7)%1)-.5)*2)**2+.014*(np.sin(s1*2*math.pi*26)*.5+.5)*fbm(n,5,4,.5,30)+.050*(fbm(n,18,7,.66,34)-.5)*2;H*=.62
    k=fbm(n,3,7,.62,35)[...,None];C=np.array([.165,.150,.132])*(1-k)+np.array([.265,.250,.225])*k;C=C*(.72+.56*fbm(n,48,5,.65,36))[...,None]*K[...,None];q=np.random.default_rng(9).random((n,n))[...,None];C=C*(.90+.20*q);fl=(np.clip((fbm(n,8,6,.62,37)-.57)/.10,0,1)*.42)[...,None];C=C*(1-fl)+np.array([.185,.190,.120])*fl;ro=(np.clip((fbm(n,4,6,.62,38)-.58)/.12,0,1)*.34)[...,None];C=C*(1-ro)+np.array([.235,.165,.105])*ro;we=(np.clip((fbm(n,6,6,.62,39)-.62)/.08,0,1)*.35)[...,None];C=C*(1-we)+np.array([.36,.35,.33])*we
    N=Netz();feld(N,H,M,C);rechnen('fels',N,M,float(H.min()),float(H.max()),.13,.9)
def b_sand():
    M=1.3;n=900;y,x=np.mgrid[0:n,0:n]/n;ph=(y+(fbm(n,3,4,.5,51)-.5)*.17)*2*math.pi*11;rp=(.5+.5*np.sin(ph+.55*np.sin(ph)));H=.0125*rp**1.3+.005*(fbm(n,20,6,.65,52)-.5)*2;k=np.random.default_rng(4).random((n,n))[...,None];C=np.array([.40,.31,.205])*(.80+.40*k)*(.94+.12*fbm(n,4,4,.5,53)[...,None]);N=Netz();m=420;p=kachel(m,M);r=.0015+.006*rnd(0,1,m)**4;steine(N,np.concatenate([p,(.006+r*.2)[:,None]],1),r,np.array([.30,.25,.19])*rnd(.5,1.4,m)[:,None],.7);N=rund(N,M,.02);feld(N,H,M,C);rechnen('sand',N,M,0,.016,.025,.7)
def b_wald():
    M=1.03;N=Netz();m=15000;p=kachel(m,M);a=rnd(0,6.28,m);N.nadeln(np.concatenate([p,rnd(.001,.014,m)[:,None]],1),np.stack([np.cos(a),np.sin(a),R.normal(0,.18,m)],-1),rnd(.014,.026,m),.0017,np.array([.135,.072,.036])*rnd(.55,1.7,m)[:,None],.15)
    k=210;q=kachel(k,M);a=rnd(0,6.28,k);N.blatt(np.concatenate([q,rnd(.006,.018,k)[:,None]],1),np.stack([np.cos(a),np.sin(a),R.normal(0,.2,k)],-1),nz(np.stack([R.normal(0,.35,k),R.normal(0,.35,k),np.ones(k)],-1)),rnd(.04,.075,k),rnd(.026,.045,k),np.array([.165,.092,.045])*rnd(.55,1.4,k)[:,None],1.2,.5,.5)
    for i in range(46):c=kachel(1,M)[0];Z=bogen(c,rnd(0,6.28),rnd(.08,.30),R.normal(0,.5),8,.012,R.normal(0,.004));N.rohr(Z,np.linspace(rnd(.002,.005),.0012,8),np.array([.10,.07,.048])*rnd(.7,1.4),5)
    for i in range(34):
        c=kachel(1,M)[0];m=320;r=rnd(.03,.085);d=np.stack([R.normal(0,r,m),R.normal(0,r,m)],-1);c0,c1=grasfarben(m,.02,(.062,.105,.022));N.halm(np.concatenate([c+d,np.zeros((m,1))],1),rnd(.012,.030,m),rnd(.2,1.2,m),rnd(0,6.28,m),.0032,c0,c1,seg=4)
    N=rund(N,M,.10);grund(N,M,(.040,.026,.016),(.085,.056,.034),.010,55);rechnen('wald',N,M,0,.034,.035,.85)
def b_asphalt():
    """Asphalt: Splitt in Bitumen, oben abgefahren und heller"""
    M=1.2;N=Netz();m=30000;p=kachel(m,M);rr=.0013+.0052*rnd(0,1,m)**2.1;k=rnd(0,1,m);c=np.array([.115,.108,.098])*(.55+1.05*k**1.7)[:,None]*(1+(rnd(0,1,m)[:,None]-.5)*np.array([.22,.04,-.20]));w=rnd(0,1,m)<.035;c[w]=np.array([.36,.345,.32])*rnd(.7,1.1,w.sum())[:,None]
    steine(N,np.concatenate([p,(rnd(-.0012,.0010,m)-rr*.28)[:,None]],1),rr,c,.62,.30,6,8);N=rund(N,M,.012);n=700;H=(fbm(n,40,4,.7,71)-.5)*.0026+(fbm(n,7,3,.5,72)-.5)*.0012;q=fbm(n,9,5,.6,73)[...,None];feld(N,H,M,np.array([.030,.029,.028])*(1-q)+np.array([.058,.056,.053])*q);rechnen('asphalt',N,M,-.002,.0032,.009,.85)
def b_deck():
    """Decksbelag eines Trägers: rauer Anstrich in Rollenstrichen, abgewetzt"""
    M=1.4;N=Netz();n=1100;y,x=np.mgrid[0:n,0:n]/n;ri=.5+.5*np.sin((y+.012*fbm(n,5,4,.5,81))*2*math.pi*46);H=.0016*ri**2*(.5+.9*fbm(n,30,4,.6,82))+.0016*(fbm(n,90,3,.7,83)-.5);k=fbm(n,5,6,.62,84)[...,None];C=np.array([.052,.056,.062])*(1-k)+np.array([.105,.110,.116])*k;C=C*(.78+.44*ri[...,None]);ab=(np.clip((fbm(n,7,6,.62,85)-.60)/.07,0,1)*.14)[...,None];C=C*(1-ab)+np.array([.165,.160,.150])*ab;ro=(np.clip((fbm(n,11,5,.62,86)-.66)/.06,0,1)*.10)[...,None];C=C*(1-ro)+np.array([.125,.070,.042])*ro
    m=9000;p=kachel(m,M);steine(N,np.concatenate([p,np.full((m,1),.0005)],1),rnd(.0009,.0021,m),np.array([.085,.088,.094])*rnd(.5,1.7,m)[:,None],.8,.3,5,7);N=rund(N,M,.01);feld(N,H,M,C);rechnen('deck',N,M,-.0008,.0030,.007,.8)
def b_kies():
    """festgefahrener Kiesweg: Feinanteil mit eingedrückten Steinen"""
    M=.9;N=Netz();m=5200;p=kachel(m,M);rr=.0022+.011*rnd(0,1,m)**3.2;t=rnd(0,1,m);steine(N,np.concatenate([p,(rnd(-.002,.0016,m)-rr*.30)[:,None]],1),rr,np.array([.235,.215,.185])*rnd(.55,1.45,m)[:,None]*(1+(t[:,None]-.5)*np.array([.2,.02,-.2])),.7,.34,7,10);N=rund(N,M,.02);n=700;H=(fbm(n,24,5,.65,91)-.5)*.006+(fbm(n,4,3,.5,92)-.5)*.006;q=fbm(n,6,6,.62,93)[...,None];feld(N,H,M,np.array([.150,.130,.104])*(1-q)+np.array([.235,.210,.172])*q);rechnen('kies',N,M,-.005,.010,.014,.85)
def b_karg():
    """Wüstenboden: verbackener Lehm mit feinen Trockenrissen, Sand und einzelne Steine"""
    M=1.6;N=Netz();n=1100;wx=(fbm(n,5,5,.55,101)-.5)*.10;wy=(fbm(n,5,5,.55,102)-.5)*.10;d1,d2,nr,ox,oy=zellen(n,(11,11),103,wx,wy);mk=np.clip((fbm(n,3,4,.5,104)-.44)/.12,0,1);ri=(1-np.clip((d2-d1)/.05,0,1))*mk;H=-.007*ri**1.4+.005*(fbm(n,6,6,.6,105)-.5)*2+.0022*(fbm(n,60,4,.7,106)-.5)*2+.003*np.clip(d1,0,1)*mk;k=fbm(n,4,6,.62,107)[...,None];C=(np.array([.33,.235,.150])*(1-k)+np.array([.44,.335,.225])*k)*(1-.45*ri[...,None])*(.86+.28*np.random.default_rng(8).random((n,n))[...,None])
    m=1500;p=kachel(m,M);rr=.002+.016*rnd(0,1,m)**4.5;gi=((p/M+.5)*n).astype(int)%n;hh=H[(n-1-gi[:,1])%n,gi[:,0]];steine(N,np.concatenate([p,(hh+rr*.12)[:,None]],1),rr,np.array([.30,.205,.135])*rnd(.5,1.5,m)[:,None],.72,.36,8,11);N=rund(N,M,.03);feld(N,H,M,C);rechnen('karg',N,M,-.009,.014,.03,.85)
BOEDEN=dict(wiese=b_wiese,getreide=b_getreide,raps=b_raps,acker=b_acker,schotter=b_schotter,fels=b_fels,sand=b_sand,wald=b_wald,asphalt=b_asphalt,deck=b_deck,kies=b_kies,karg=b_karg)
if __name__=='__main__':
    for f in (arg[1].split(',') if len(arg)>1 and arg[1]!='alle' else BOEDEN):szene();R=np.random.default_rng(300+list(BOEDEN).index(f));BOEDEN[f]()
    print('ALLES',flush=True)
