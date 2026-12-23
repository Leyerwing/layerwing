"""Kacheln der Plätze für Startkarte und Homepage: images/plaetze/<platz>.webp. kacheln.py [platz ...]"""
import asyncio,sys,os,io
from PIL import Image
from playwright.async_api import async_playwright
import film
KACHEL={'traeger':('k-traeger',6),'felder':('k-felder',6),'alpen':('k-alpen',6),'waldbrand':('feuer',50),'fracht':('alm',62),'kueste':('kueste',32),'wueste':('k-wueste',6),'abwurf':('abwurf',78),'landung':('k-landung',4),'ziele':('ziel',58)}
async def main():
    ziel=os.environ.get('ZIEL') or os.path.join(film.BILD,'plaetze')
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome',args=film.ARGS)
        for sid in sys.argv[1:] or KACHEL:
            name,i=KACHEL[sid];im=Image.open(io.BytesIO((await film.dreh(b,name,[i],(1440,810)))[i])).convert('RGB').resize((480,270),Image.LANCZOS)
            f=os.path.join(ziel,sid+'.webp');im.save(f,quality=76,method=6);print(sid,os.path.getsize(f)//1024,'KB')
        await b.close()
asyncio.run(main())
