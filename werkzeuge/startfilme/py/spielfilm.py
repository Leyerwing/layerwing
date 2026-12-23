"""Film und Kacheln aus dem Flugspiel in voller Schärfe, auf dem PC gerechnet: 60 Bilder je Sekunde, 2560 x 1440.
   spielfilm.py film|kacheln [szene,szene] [bilder zum Prüfen]"""
import sys,os,time,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from browser import *
HILF="""()=>{window.requestAnimationFrame=()=>0;const F=window.__flug,S=F.S,T=THREE;F.QL.off=true;F.QL.base=1;F.renderer.setPixelRatio(1);window.dispatchEvent(new Event('resize'));document.getElementById('b-go').click();F.snapCam();F.scene.userData.mark.material.visible=false;
 window.V=(x,y,z)=>new T.Vector3(x,y,z);window.mix=(a,b,t)=>a+(b-a)*t;window.weich=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
 window.STUMM=f=>{const a=F.POST.render,b=F.renderer.render,c=F.SHD.update;F.POST.render=()=>{};F.renderer.render=()=>{};F.SHD.update=()=>{};try{f()}finally{F.POST.render=a;F.renderer.render=b;F.SHD.update=c}};
 window.SETZ=(x,y,z,psi,v,o)=>{o=o||{};const e=new T.Euler(o.pitch||0,psi,-(o.roll||0),'YXZ');S.Q.setFromEuler(e);const f=V(0,0,-1).applyEuler(e);S.pos.set(x,y,z);S.vel.copy(f).multiplyScalar(v);S.w.set(0,0,0);S.st.fill(0);S.bh=undefined;Object.assign(S,{ground:false,air:20,crashed:0,thr:o.thr===undefined?.6:o.thr,pw:o.thr===undefined?.6:o.thr,stalled:0,bounces:0,px:x,pz:z,gr:o.gr===undefined?1:o.gr,grT:o.gr===undefined?1:o.gr});if(F.plane.setGear)F.plane.setGear(S.gr);F.snapCam()};
 window.LAUF=(t,dt)=>{for(let i=0;i<Math.round(t/dt);i++)F.run(dt)};
 window.KAM=fn=>{let t=0;F.CV.regie=dt=>{const [p,z,f]=fn(t);t+=dt;const c=F.cam;c.position.set(...p);c.up.set(0,1,0);c.lookAt(...z);if(Math.abs(c.fov-f)>.01){c.fov=f;c.updateProjectionMatrix()}}}}"""
# Für den Tiefflug über dem Raps: den längsten freien Anflug suchen
RAPS="""()=>{const F=__flug;let b=null;for(let x=-900;x<=900;x+=30)for(let z=-1100;z<=1100;z+=30)for(const psi of [.2,.6,1,1.4,-.3]){if(Math.abs(x)<300&&Math.abs(z)<760)continue;let s=0;for(let k=0;k<9;k++){const px=x-Math.sin(psi)*k*11,pz=z-Math.cos(psi)*k*11,l=F.landuse(px,pz);s+=l[0]===1&&l[1]>13?1:0;if(F.ground(px,pz)>40)s-=3;if(F.hit(px,F.ground(px,pz)+9,pz,5))s-=9}if(!b||s>b[0])b=[s,x,z,psi]}
 window.RAPS=[b[1]+Math.sin(b[3])*14,F.ground(b[1],b[2])+11,b[2]+Math.cos(b[3])*14,b[3]]}"""
T=lambda k,an:"()=>{__flug.keys."+k+"="+("true" if an else "false")+"}"
# Name: (Adresse, Zahl der Bilder, Aufbau, Handgriffe je Bild)
SZENEN={
 'abend':('?platz=felder&modell=bf1',90,"""()=>{const F=__flug,S=F.S;STUMM(()=>LAUF(.4,1/30));S.thr=0;KAM(t=>{const a=mix(-.62,.12,weich(t/3.2)),r=mix(15,12.5,weich(t/3.2));return [[S.pos.x-Math.sin(a)*r,S.pos.y+mix(3.4,1.5,weich(t/3)),S.pos.z+Math.cos(a)*r],[S.pos.x+mix(3.6,1.5,weich(t/3)),S.pos.y+1.2,S.pos.z],42]})}""",{50:"()=>{__flug.S.thr=1;__flug.keys.w=true}"}),
 'traeger':('?platz=traeger&modell=f2',102,"""()=>{const S=__flug.S;SETZ(1,6.4,279,0,33,{thr:.86,gr:0});STUMM(()=>LAUF(.4,1/30));KAM(t=>[[-15.5,2.7,206-t*2.5],[S.pos.x,S.pos.y+.5,S.pos.z],mix(40,50,weich((t-1.2)/2))])}""",{64:T('ArrowDown',1),78:T('ArrowDown',0),84:T('ArrowLeft',1),90:T('ArrowLeft',0)}),
 'felder':('?platz=felder&modell=bf1',96,"""()=>{const S=__flug.S,L=window.RAPS;SETZ(L[0],L[1],L[2],L[3],25,{thr:.72});STUMM(()=>LAUF(.6,1/30))}""",{30:T('ArrowLeft',1),39:"()=>{__flug.keys.ArrowLeft=false;__flug.keys.ArrowDown=true}",84:T('ArrowDown',0)}),
 'kueste':('?platz=kueste&modell=vl3',99,"""()=>{SETZ(-1096,24,-752,.93,30,{thr:.8,roll:.1});STUMM(()=>LAUF(.7,1/30))}""",{10:T('ArrowLeft',1),24:"()=>{__flug.keys.ArrowLeft=false;__flug.keys.ArrowDown=true}",50:"()=>{__flug.keys.ArrowDown=false;__flug.keys.ArrowRight=true}",72:T('ArrowRight',0)}),
 'alm':('?platz=fracht&modell=busch',99,"""()=>{const F=__flug,S=F.S,g=F.ground(-1250,-1360);SETZ(-1266,g+12.5,-1361,-Math.PI/2,19,{thr:.3,pitch:-.06});F.WIND.base=1.5;KAM(t=>[[-1234+t*1.5,g+4.6,-1321],[mix(S.pos.x,-1178,.42),mix(S.pos.y,g+10,.42),mix(S.pos.z,-1398,.42)],mix(46,41,weich(t/3.3))])}""",{}),
 'feuer':('?platz=waldbrand&modell=loescher',96,"""()=>{const F=__flug,S=F.S,z=F.FIRE.zones[0];SETZ(z.x+5,z.y+31,z.z+112,0,26,{thr:.62});S.tank=1;STUMM(()=>LAUF(.5,1/30));KAM(t=>[[S.pos.x-13+t*2,S.pos.y+5.5,S.pos.z+mix(23,30,weich(t/3))],[mix(S.pos.x,z.x,.3),S.pos.y-mix(1,7,weich((t-1.2)/1.4)),S.pos.z-14],52])}""",{40:"()=>{__flug.dropWater()}"}),
 'abwurf':('?platz=abwurf&modell=c160',105,"""()=>{const F=__flug,S=F.S,A=F.AB,g=F.ground(1300,650);SETZ(1290,g+116,560,-1.75,25,{thr:.62});A.drop();STUMM(()=>LAUF(2.6,1/30));SETZ(1318,g+96,590,-2.2,25,{thr:.62});
   KAM(t=>[[1275+t*8,g+106-t*2.5,591+t*5.6],[mix(1420,1410,t/3),g+mix(66,50,weich(t/3)),mix(652,640,t/3)],mix(50,54,t/3)])}""",{3:"()=>{__flug.AB.drop()}",24:"()=>{__flug.AB.drop()}",45:"()=>{__flug.AB.drop()}"}),
 'ziel':('?platz=ziele&modell=f2',84,"""()=>{const F=__flug,S=F.S,t=F.ZS.list[0],px=t.x-4,pz=t.z+190,py=t.cy+25,d=V(t.x-px,t.cy-py,t.z-pz).normalize();SETZ(px,py,pz,Math.atan2(-d.x,-d.z),42,{pitch:Math.asin(d.y)+.02,thr:.6});STUMM(()=>LAUF(.4,1/30));KAM(q=>[[t.x-19+q*2,t.cy-3.5,t.z-31],[mix(t.x,S.pos.x,.55),mix(t.cy,Math.max(S.pos.y,t.cy),.5)+1.5,mix(t.z,S.pos.z,.3)],mix(50,58,weich(q/2.6))])}""",{8:"()=>{__flug.fire()}",30:T('ArrowDown',1),52:T('ArrowDown',0)}),
 # nur für die Kacheln
 'k-traeger':('?platz=traeger&modell=f2',8,"""()=>{const S=__flug.S;SETZ(-96,63,322,-.3,33,{thr:.9,pitch:.12,roll:-.25});STUMM(()=>LAUF(.3,1/30));KAM(()=>[[-128,58,352],[4,16,90],44])}""",{}),
 'k-felder':('?platz=felder&modell=bf1',8,"""()=>{const S=__flug.S;SETZ(-24,34,482,-.35,24,{thr:.6,roll:.3,pitch:.06});STUMM(()=>LAUF(.2,1/30));KAM(()=>[[-39,30.5,508],[26,15,400],46])}""",{}),
 'k-alpen':('?platz=alpen&modell=busch',8,"""()=>{const S=__flug.S;SETZ(-150,96,120,.12,24,{thr:.6,roll:-.28});STUMM(()=>LAUF(.3,1/30));KAM(()=>[[S.pos.x+7,S.pos.y+6.5,S.pos.z+20],[S.pos.x-1,S.pos.y+1.5,S.pos.z-20],50])}""",{}),
 'k-wueste':('?platz=wueste&modell=c160',8,"""()=>{const S=__flug.S;SETZ(-330,64,-250,.55,26,{thr:.6,roll:.26});STUMM(()=>LAUF(.3,1/30));KAM(()=>[[S.pos.x+15,S.pos.y+6,S.pos.z+16],[S.pos.x-10,S.pos.y+2,S.pos.z-18],50])}""",{}),
 'k-landung':('?platz=landung&modell=bf1',8,"""()=>{const S=__flug.S;SETZ(1,6.2,30,0,17,{thr:.15,pitch:.07});STUMM(()=>LAUF(.06,1/30));KAM(()=>[[-6.5,8.6,48],[2.2,2.2,6],42])}""",{}),
}
REIHE=['abend','traeger','felder','kueste','alm','feuer','abwurf','ziel']

FILM=os.environ.get('FOLGE','abend,kueste,feuer,traeger,abwurf,felder').split(',')
KACHEL={'traeger':('k-traeger',6),'felder':('k-felder',6),'alpen':('k-alpen',6),'waldbrand':('feuer',50),'fracht':('alm',62),'kueste':('kueste',32),'wueste':('k-wueste',6),'abwurf':('abwurf',78),'landung':('k-landung',4),'ziele':('ziel',58)}
def ruf(f):
    """Funktion als Text aufrufen"""
    return '('+f.strip()+')()'
def dreh(name,b,h,fps,aus,nur=None,q=.95,dpr=1.5,zb=2560,zh=1440):
    """eine Szene Bild für Bild; fps 30 oder 60. aus(i,bytes)"""
    ad,n,aufbau,griffe=SZENEN[name];k=fps//30;br=Browser(b,h,dpr,False);br.vorher("try{localStorage.setItem('lw-fliegen-name','Film')}catch(e){}");br.geh('fliegen.html'+ad,1)
    for _ in range(400):
        if br.js("!!(window.__flug&&window.__flug.plane)"):break
        time.sleep(.1)
    time.sleep(1.2);br.js(ruf(HILF))
    # keine Bewegungsunschärfe, mit Überabtastung gerechnet und auf die Zielgröße verkleinert
    br.js("(()=>{const F=__flug;F.POST.shut=0;F.QL.base=%g;window.dispatchEvent(new Event('resize'));const c=document.createElement('canvas');c.width=%d;c.height=%d;const x=c.getContext('2d',{alpha:false});x.imageSmoothingQuality='high';window.BILD=q=>{x.drawImage(document.getElementById('view'),0,0,c.width,c.height);return c.toDataURL('image/jpeg',q)}})()"%(dpr,zb,zh))
    if name=='felder':br.js(ruf(RAPS))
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
    else:
        z=os.path.join(W,'out','kacheln');os.makedirs(z,exist_ok=True)
        for sid,(name,i) in KACHEL.items():
            if len(sys.argv)>2 and sid not in sys.argv[2].split(','):continue
            dreh(name,1440,810,30,lambda j,b:open(os.path.join(z,sid+'.jpg'),'wb').write(b),[i],.95,1.5,1440,810)
        open(os.path.join(z,'fertig.txt'),'w').write('ok')
    print('FERTIG',round(time.time()-t0,1),'s',flush=True)
