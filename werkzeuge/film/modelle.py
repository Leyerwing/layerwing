"""Kleine Endlosbilder der Flugzeuge für die Startkarte: images/modelle-spiel/<modell>.webp und ein Standbild dazu. modelle.py [modell ...]"""
import asyncio,sys,os,io,base64
from PIL import Image
from playwright.async_api import async_playwright
import film
N=24
# Das Flugzeug steht startklar auf der Bahn, die Kamera schwenkt vor ihm langsam hin und her. Der Scheinwerfer bleibt aus, sonst überstrahlt er alles
AUFBAU="""()=>{const F=__flug,S=F.S,P=F.plane,x=2,z=236,g=F.ground(x,z);window.STEH=()=>{SETZ(x,g+P.gear,z,0,0,{thr:.13,gr:0});Object.assign(S,{ground:true,gs:0,psi:0,air:0});S.vel.set(0,0,0);P.lamps.land=0};
 const D=Math.max(P.span*.94,P.len*1.12);window.DREH=a=>{const w=.72+.13*Math.sin(a),r=D*1.06+1.2;F.CV.regie=()=>{const c=F.cam;c.position.set(x-Math.sin(w)*r,g+D*.33+.5,z-Math.cos(w)*r);c.up.set(0,1,0);c.lookAt(x,g+D*.1+P.gear*.5,z);if(c.fov!==38){c.fov=38;c.updateProjectionMatrix()}}};STEH();DREH(0);STUMM(()=>{for(let i=0;i<20;i++){F.run(1/30);STEH()}})}"""
async def main():
    ziel=os.environ.get('ZIEL') or os.path.join(film.BILD,'modelle-spiel')
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome',args=film.ARGS)
        for mid in sys.argv[1:] or ['bf1','busch','f2','c160','vl3','loescher']:
            pg=await b.new_page(viewport={'width':960,'height':540});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
            await pg.add_init_script("try{localStorage.setItem('lw-fliegen-name','Film')}catch(e){}");await pg.goto('http://localhost:8803/fliegen.html?platz=felder&modell='+mid)
            await pg.wait_for_function("window.__flug&&window.__flug.plane",timeout=180000);await asyncio.sleep(.5);await pg.evaluate(film.HILF);await pg.evaluate(AUFBAU);L=[]
            for i in range(N if not os.environ.get('PROBE') else 1):
                d=await pg.evaluate("a=>{const F=__flug;DREH(a);F.S.thr=F.S.pw=.13;F.POST.has=false;F.run(.08);STEH();return document.getElementById('view').toDataURL('image/jpeg',.93)}",i/N*6.28318);L.append(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').resize((320,180),Image.LANCZOS))
            f=os.path.join(ziel,mid)
            if len(L)>1: L[0].save(f+'.webp',save_all=True,append_images=L[1:],duration=80,loop=0,quality=34,method=6);print(mid,os.path.getsize(f+'.webp')//1024,'KB',errs[:2])
            L[0].save(f+'-still.webp',quality=74,method=6);await pg.close()
        await b.close()
asyncio.run(main())
