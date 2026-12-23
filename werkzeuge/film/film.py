"""Film und Bilder aus dem Flugspiel. Jede Szene wird Bild für Bild gerechnet, die Uhr des Spiels läuft dabei von Hand weiter.
   film.py                    alle Szenen drehen und zu images/fliegen/flugspiel-film.mp4 zusammensetzen
   film.py traeger            nur diese Szene drehen
   film.py traeger 0,40,90    nur diese Bilder, als Vorschau
   Vorher im Hauptordner: python3 -m http.server 8803"""
import asyncio,sys,os,base64,subprocess
from playwright.async_api import async_playwright
HIER=os.path.dirname(os.path.abspath(__file__));BILD=os.path.join(HIER,'..','..','images');AUS=os.environ.get('AUS') or '/tmp/lw-film'
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
W,H,FPS=int(os.environ.get('W') or 1280),int(os.environ.get('H') or 720),30
# Hilfen im Spiel: STUMM rechnet ohne zu zeichnen, SETZ stellt das Flugzeug in die Luft, LAUF lässt Zeit vergehen, KAM führt die Kamera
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
async def dreh(b,name,nur=None,gr=None):
    """dreht eine Szene; mit nur=[...] kommen diese Bilder als {Nummer: jpg} zurück, sonst entsteht AUS/<name>.mp4"""
    q,n,aufbau,griffe=SZENEN[name];w,h=gr or (W,H);pg=await b.new_page(viewport={'width':w,'height':h});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    await pg.add_init_script("try{localStorage.setItem('lw-fliegen-name','Film')}catch(e){}")
    await pg.goto('http://localhost:8803/fliegen.html'+q);await pg.wait_for_function("window.__flug&&window.__flug.plane",timeout=180000);await asyncio.sleep(.5);await pg.evaluate(HILF)
    if name=='felder': await pg.evaluate(RAPS)
    await pg.evaluate(aufbau);ff=None;bilder={}
    if nur is None: ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf',os.environ.get('CRF') or '25','-g','60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{AUS}/{name}.tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(n if nur is None else max(nur)+1):
        if i in griffe: await pg.evaluate(griffe[i])
        if nur is not None and i not in nur and i+1 not in nur: await pg.evaluate("()=>STUMM(()=>__flug.run(1/30))");continue
        d=await pg.evaluate("()=>{__flug.run(1/30);return document.getElementById('view').toDataURL('image/jpeg',.92)}");raw=base64.b64decode(d.split(',')[1])
        if ff: ff.stdin.write(raw)
        elif i in nur: bilder[i]=raw
    if ff:
        ff.stdin.close()
        if ff.wait()==0: os.replace(f'{AUS}/{name}.tmp.mp4',f'{AUS}/{name}.mp4')
    print(name,'fertig',errs[:3]);await pg.close();return bilder
async def main():
    os.makedirs(AUS,exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome',args=ARGS)
        if len(sys.argv)>2:
            for i,raw in (await dreh(b,sys.argv[1],[int(v) for v in sys.argv[2].split(',')])).items(): open(f'{AUS}/{sys.argv[1]}-{i}.jpg','wb').write(raw)
        else:
            for name in sys.argv[1:] or REIHE: await dreh(b,name)
        await b.close()
    if len(sys.argv)==1:
        open(f'{AUS}/liste.txt','w').write(''.join(f"file '{AUS}/{n}.mp4'\n" for n in REIHE))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{AUS}/liste.txt','-c','copy','-movflags','+faststart',f'{BILD}/fliegen/flugspiel-film.mp4'],check=True)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{BILD}/fliegen/flugspiel-film.mp4','-frames:v','1','-c:v','libwebp','-quality','78',f'{BILD}/fliegen/flugspiel-film.webp'],check=True)
if __name__=='__main__': asyncio.run(main())
