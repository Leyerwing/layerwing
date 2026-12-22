"""Vorschaubild für geteilte Links auf das Spiel: images/fliegen/teilen.jpg (1200 x 630) mit Schriftzug"""
import asyncio,os,base64
from playwright.async_api import async_playwright
import film
MARKE="""()=>{const v=document.getElementById('view'),c=document.createElement('canvas');c.width=1200;c.height=630;const x=c.getContext('2d');x.drawImage(v,0,0,1200,630);const g=x.createLinearGradient(0,430,0,630);g.addColorStop(0,'rgba(12,9,6,0)');g.addColorStop(1,'rgba(12,9,6,.62)');x.fillStyle=g;x.fillRect(0,430,1200,200);
 x.fillStyle=x.strokeStyle='#F4F1EA';x.lineJoin=x.lineCap='round';x.save();x.translate(56,533);x.scale(2.5,2.5);x.lineWidth=2;x.stroke(new Path2D('M2 12 C 8 4, 20 3, 34 10 C 20 12, 10 14, 2 12 Z'));x.lineWidth=1.6;x.stroke(new Path2D('M6 16.5h22M11 19h12'));x.restore();
 x.textBaseline='alphabetic';x.font='700 58px "DM Sans",sans-serif';x.fillText('LayerWing',166,580);const w=x.measureText('LayerWing').width;x.font='500 30px "DM Sans",sans-serif';x.fillStyle='#F4C61F';x.fillText('Flugspiel im Browser',166+w+26,579);return c.toDataURL('image/jpeg',.86)}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome',args=film.ARGS);q,n,aufbau,griffe=film.SZENEN['kueste'];pg=await b.new_page(viewport={'width':1200,'height':630})
        await pg.add_init_script("try{localStorage.setItem('lw-fliegen-name','Film')}catch(e){}");await pg.goto('http://localhost:8803/fliegen.html'+q);await pg.wait_for_function("window.__flug&&window.__flug.plane",timeout=180000);await asyncio.sleep(.5)
        await pg.evaluate(film.HILF);await pg.evaluate(aufbau)
        for i in range(32):
            if i in griffe: await pg.evaluate(griffe[i])
            await pg.evaluate("i=>{if(i<30)STUMM(()=>__flug.run(1/30));else __flug.run(1/30)}",i)
        await pg.evaluate("document.fonts.load('700 58px \"DM Sans\"')")
        d=await pg.evaluate("()=>{__flug.run(1/30);return ("+MARKE+")()}");open(os.path.join(film.BILD,'fliegen','teilen.jpg'),'wb').write(base64.b64decode(d.split(',')[1]));await b.close()
asyncio.run(main())
