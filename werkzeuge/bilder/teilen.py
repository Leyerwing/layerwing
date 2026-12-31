import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome');pg=await b.new_page(viewport={'width':1200,'height':630});await pg.goto('http://localhost:8803/robots.txt');await pg.set_content(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'teilen.html'),encoding='utf-8').read(),wait_until='load');await pg.evaluate("document.fonts.ready");await asyncio.sleep(.5);await pg.screenshot(path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','')+'og-bf2.jpg',type='jpeg',quality=86);await b.close()
asyncio.run(main())
