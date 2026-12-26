"""Film, Kacheln und Vorschaubild aus dem Flugspiel in voller Schärfe, auf dem PC gerechnet: 60 Bilder je Sekunde, 2560 x 1440.
   spielfilm.py film|kacheln|teilen [szene,szene] [bilder zum Prüfen]"""
import sys,os,time,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from browser import *
HILF="""()=>{window.requestAnimationFrame=()=>0;const F=window.__flug,S=F.S,T=THREE;F.QL.off=true;F.QL.floor=0;F.QL.base=1;F.QL.set(0);F.renderer.setPixelRatio(1);window.dispatchEvent(new Event('resize'));document.getElementById('b-go').click();F.HI.an=false;F.snapCam();F.scene.userData.mark.material.visible=false;
 window.V=(x,y,z)=>new T.Vector3(x,y,z);window.mix=(a,b,t)=>a+(b-a)*t;window.weich=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
 window.STUMM=f=>{const a=F.POST.render,b=F.renderer.render,c=F.SHD.update;F.POST.render=()=>{};F.renderer.render=()=>{};F.SHD.update=()=>{};try{f()}finally{F.POST.render=a;F.renderer.render=b;F.SHD.update=c}};
 window.SETZ=(x,y,z,psi,v,o)=>{o=o||{};const e=new T.Euler(o.pitch||0,psi,-(o.roll||0),'YXZ');S.Q.setFromEuler(e);const f=V(0,0,-1).applyEuler(e);S.pos.set(x,y,z);S.vel.copy(f).multiplyScalar(v);S.w.set(0,0,0);S.st.fill(0);S.bh=undefined;Object.assign(S,{ground:false,air:20,crashed:0,thr:o.thr===undefined?.6:o.thr,pw:o.thr===undefined?.6:o.thr,stalled:0,bounces:0,px:x,pz:z,gr:o.gr===undefined?1:o.gr,grT:o.gr===undefined?1:o.gr});if(F.plane.setGear)F.plane.setGear(S.gr);F.snapCam()};
 window.LAUF=(t,dt)=>{for(let i=0;i<Math.round(t/dt);i++)F.run(dt)};
 window.KAM=fn=>{let t=0;F.CV.regie=dt=>{const [p,z,f]=fn(t);t+=dt;const c=F.cam;c.position.set(...p);c.up.set(0,1,0);c.lookAt(...z);if(Math.abs(c.fov-f)>.01){c.fov=f;c.updateProjectionMatrix()}}}}"""
# Für den Tiefflug über dem Raps: den längsten freien Anflug suchen
RAPS="""()=>{const F=__flug,L=F.LAKE;let b=null;for(let x=-1500;x<=1500;x+=30)for(let z=-1500;z<=1500;z+=30)for(const psi of [.45,.6,.75,1.2]){if(Math.abs(x)<300&&Math.abs(z)<760)continue;let s=0;for(let k=-1;k<9;k++){const px=x-Math.sin(psi)*k*11,pz=z-Math.cos(psi)*k*11,l=F.landuse(px,pz);s+=l[0]===1&&l[1]>13?1:0;if(F.ground(px,pz)>40||Math.hypot((px-L.x)/L.rx,(pz-L.z)/L.rz)<2.2)s-=3;if(F.hit(px,F.ground(px,pz)+9,pz,7))s-=9}s-=Math.abs(psi-.6)*.8;if(!b||s>b[0])b=[s,x,z,psi]}
 window.RAPS=[b[1]+Math.sin(b[3])*6,F.ground(b[1],b[2])+11,b[2]+Math.cos(b[3])*6,b[3]]}"""
T=lambda k,an:"()=>{__flug.keys."+k+"="+("true" if an else "false")+"}"
# Name: (Adresse, Zahl der Bilder, Aufbau, Handgriffe je Bild)
SZENEN={
 # BF1 tief über dem Raps, die Sonne schräg voraus
 'felder':('?platz=felder&modell=bf1',72,"""()=>{const S=__flug.S,L=window.RAPS;SETZ(L[0],L[1]-1,L[2],L[3],25,{thr:.7});STUMM(()=>LAUF(.5,1/30));const f=V(-Math.sin(L[3]),0,-Math.cos(L[3])),r=V(Math.cos(L[3]),0,-Math.sin(L[3]));let y=S.pos.y;
   KAM(t=>{y+=(S.pos.y-y)*.06;const k=weich(t/2.6),a=mix(-13.5,-10.5,k),q=mix(8.5,3.2,k);return [[S.pos.x+f.x*a+r.x*q,y+mix(1.7,3.1,k),S.pos.z+f.z*a+r.z*q],[S.pos.x+f.x*9-r.x*mix(2,0,k),y+.7,S.pos.z+f.z*9-r.z*mix(2,0,k)],mix(44,50,k)]})}""",{6:T('ArrowDown',1),9:T('ArrowDown',0),26:T('ArrowLeft',1),33:T('ArrowLeft',0),40:T('ArrowRight',1),47:T('ArrowRight',0),56:T('ArrowLeft',1),62:T('ArrowLeft',0)}),
 # Buschflugzeug über dem Bergsee
 'alpen':('?platz=alpen&modell=busch',72,"""()=>{const F=__flug,S=F.S,L=F.LAKE;SETZ(L.x+330,L.y+11,L.z-10,1.62,21,{thr:.62});STUMM(()=>LAUF(.5,1/30));let y=S.pos.y;
   KAM(t=>{y+=(S.pos.y-y)*.05;const k=weich(t/2.6);return [[S.pos.x+mix(17,14,k),y+mix(1.2,3.4,k),S.pos.z+mix(-6.5,3.5,k)],[S.pos.x-14,y+mix(2.6,2.2,k),S.pos.z],mix(46,52,k)]})}""",{22:T('ArrowRight',1),30:T('ArrowRight',0)}),
 # VL3 zwischen den Felsen vor der Küste
 'kueste':('?platz=kueste&modell=vl3',99,"""()=>{SETZ(-1096,24,-752,.93,30,{thr:.8,roll:.1});STUMM(()=>LAUF(.7,1/30))}""",{10:T('ArrowLeft',1),24:"()=>{__flug.keys.ArrowLeft=false;__flug.keys.ArrowDown=true}",50:"()=>{__flug.keys.ArrowDown=false;__flug.keys.ArrowRight=true}",72:T('ArrowRight',0)}),
 # C-160 zwischen den Tafelbergen
 'wueste':('?platz=wueste&modell=c160',72,"""()=>{const F=__flug,S=F.S;SETZ(-300,F.ground(-300,-420)+34,-420,.62,25,{thr:.7});STUMM(()=>LAUF(.5,1/30));let y=S.pos.y;const f=V(-Math.sin(.62),0,-Math.cos(.62)),r=V(Math.cos(.62),0,-Math.sin(.62));
   KAM(t=>{y+=(S.pos.y-y)*.05;const k=weich(t/2.6),a=mix(-19,-16,k),q=mix(-9,-3,k);return [[S.pos.x+f.x*a+r.x*q,y+mix(-1.5,3,k),S.pos.z+f.z*a+r.z*q],[S.pos.x+f.x*12,y+1.6,S.pos.z+f.z*12],mix(46,51,k)]})}""",{20:T('ArrowRight',1),30:T('ArrowRight',0)}),
 # F2 startet vom Träger
 'traeger':('?platz=traeger&modell=f2',102,"""()=>{const S=__flug.S;SETZ(1,6.4,279,0,33,{thr:.86,gr:0});STUMM(()=>LAUF(.4,1/30));KAM(t=>[[-15.5,2.7,206-t*2.5],[S.pos.x,S.pos.y+.5,S.pos.z],mix(40,50,weich((t-1.2)/2))])}""",{64:T('ArrowDown',1),78:T('ArrowDown',0),84:T('ArrowLeft',1),90:T('ArrowLeft',0)}),
 # nur für die Kacheln
 'k-traeger':('?platz=traeger&modell=f2',8,"""()=>{const S=__flug.S;SETZ(-96,63,322,-.3,33,{thr:.9,pitch:.12,roll:-.25});STUMM(()=>LAUF(.3,1/30));KAM(()=>[[-128,58,352],[4,16,90],44])}""",{}),
 'k-felder':('?platz=felder&modell=bf1',8,"""()=>{const S=__flug.S;SETZ(-24,34,482,-.35,24,{thr:.6,roll:.3,pitch:.06});STUMM(()=>LAUF(.2,1/30));KAM(()=>[[-39,30.5,508],[26,15,400],46])}""",{}),
 'k-alpen':('?platz=alpen&modell=busch',8,"""()=>{const S=__flug.S;SETZ(-150,96,120,.12,24,{thr:.6,roll:-.28});STUMM(()=>LAUF(.3,1/30));KAM(()=>[[S.pos.x+7,S.pos.y+6.5,S.pos.z+20],[S.pos.x-7,S.pos.y+2.5,S.pos.z-20],50])}""",{}),
 'k-wueste':('?platz=wueste&modell=c160',8,"""()=>{const S=__flug.S;SETZ(-330,64,-250,.55,26,{thr:.6,roll:.26});STUMM(()=>LAUF(.3,1/30));KAM(()=>[[S.pos.x+15,S.pos.y+6,S.pos.z+16],[S.pos.x-10,S.pos.y+2,S.pos.z-18],50])}""",{}),
}
FILM=os.environ.get('FOLGE','felder,alpen,kueste,wueste,traeger').split(',')
KACHEL={'traeger':('k-traeger',6),'felder':('k-felder',6),'alpen':('k-alpen',6),'kueste':('kueste',32),'wueste':('k-wueste',6)}
# Zeichen und Schriftzug für das Vorschaubild geteilter Links
MARKE="""()=>{window.MARKE=(x,c)=>{const g=x.createLinearGradient(0,430,0,630);g.addColorStop(0,'rgba(12,9,6,0)');g.addColorStop(1,'rgba(12,9,6,.62)');x.fillStyle=g;x.fillRect(0,430,1200,200);
 x.fillStyle=x.strokeStyle='#F4F1EA';x.lineJoin=x.lineCap='round';x.save();x.translate(56,533);x.scale(2.5,2.5);x.lineWidth=2;x.stroke(new Path2D('M2 12 C 8 4, 20 3, 34 10 C 20 12, 10 14, 2 12 Z'));x.lineWidth=1.6;x.stroke(new Path2D('M6 16.5h22M11 19h12'));x.restore();
 x.textBaseline='alphabetic';x.font='700 58px "DM Sans",sans-serif';x.fillText('LayerWing',166,580);const w=x.measureText('LayerWing').width;x.font='500 30px "DM Sans",sans-serif';x.fillStyle='#F4C61F';x.fillText('Flugspiel im Browser',166+w+26,579)};return document.fonts.load('700 58px "DM Sans"').then(()=>true)}"""
def ruf(f):
    """Funktion als Text aufrufen"""
    return '('+f.strip()+')()'
def dreh(name,b,h,fps,aus,nur=None,q=.95,dpr=1.5,zb=2560,zh=1440,marke=False):
    """eine Szene Bild für Bild; fps 30 oder 60. aus(i,bytes)"""
    ad,n,aufbau,griffe=SZENEN[name];k=fps//30;br=Browser(b,h,dpr,False);br.vorher("try{localStorage.setItem('lw-fliegen-name','Film')}catch(e){}");br.geh('fliegen.html'+ad,1)
    for _ in range(400):
        if br.js("!!(window.__flug&&window.__flug.plane)"):break
        time.sleep(.1)
    time.sleep(1.2);br.js(ruf(HILF))
    # keine Bewegungsunschärfe, mit Überabtastung gerechnet und auf die Zielgröße verkleinert
    br.js("(()=>{const F=__flug;F.POST.shut=0;F.QL.base=%g;window.dispatchEvent(new Event('resize'));const c=document.createElement('canvas');c.width=%d;c.height=%d;const x=c.getContext('2d',{alpha:false});x.imageSmoothingQuality='high';window.BILD=q=>{x.drawImage(document.getElementById('view'),0,0,c.width,c.height);if(window.MARKE)MARKE(x,c);return c.toDataURL('image/jpeg',q)}})()"%(dpr,zb,zh))
    if name=='felder':br.js(ruf(RAPS))
    if marke:br.js(ruf(MARKE))
    br.js(ruf(aufbau));br.js('for(let i=0;i<24;i++)__flug.run(1e-4)')
    for i in range((max(nur) if nur else n*k-1)+1):
        if i%k==0 and i//k in griffe:br.js(ruf(griffe[i//k]))
        if nur and i not in nur:br.js("STUMM(()=>__flug.run(%r))"%(1/fps));continue
        d=br.js("(()=>{__flug.run(%r);return BILD(%g)})()"%(1/fps,q));aus(i,base64.b64decode(d.split(',')[1]))
    g=br.js("[document.getElementById('view').width,document.getElementById('view').height]");print(name,n*k,'Bilder',g,br.fehler[:3],flush=True);br.zu()
if __name__=='__main__':
    was=sys.argv[1];nur=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None;t0=time.time()
    if was=='film':
        L=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2]!='-' else FILM;z=os.path.join(W,'out','spiel');os.makedirs(z,exist_ok=True)
        for name in L:
            d=os.path.join(z,('v-' if nur else '')+name);os.makedirs(d,exist_ok=True);n=SZENEN[name][1]*2
            if not nur and all(os.path.exists(os.path.join(d,f'{i:04d}.jpg')) for i in range(n)):continue
            def aus(i,b):
                t=os.path.join(d,f'{i:04d}.t');open(t,'wb').write(b);os.replace(t,os.path.join(d,f'{i:04d}.jpg'))
            dreh(name,2560,1440,60,aus,nur)
        if not nur:open(os.path.join(z,'fertig.txt'),'w').write('ok')
    elif was=='teilen':
        z=os.path.join(W,'out','kacheln');os.makedirs(z,exist_ok=True);dreh('kueste',1200,630,30,lambda j,b:open(os.path.join(z,'teilen.jpg'),'wb').write(b),[32],.88,1.5,1200,630,True)
    else:
        z=os.path.join(W,'out','kacheln');os.makedirs(z,exist_ok=True)
        for sid,(name,i) in KACHEL.items():
            if len(sys.argv)>2 and sid not in sys.argv[2].split(','):continue
            dreh(name,1440,810,30,lambda j,b:open(os.path.join(z,sid+'.jpg'),'wb').write(b),[i],.95,1.5,1440,810)
        open(os.path.join(z,'fertig.txt'),'w').write('ok')
    print('FERTIG',round(time.time()-t0,1),'s',flush=True)
