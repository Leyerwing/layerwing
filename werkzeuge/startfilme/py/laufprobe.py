"""Läuft der Film ruckelfrei? laufprobe.py browser breite hoehe dpr sekunden [auswahl] : misst im echten Browser mit Grafikkarte jedes gezeigte Bild"""
import sys,os,time,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import browser as B
from browser import *
wer,b,h,d,sek=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]);w=sys.argv[6] if len(sys.argv)>6 else '#film'
if wer=='chrome':
    ec=os.path.exists;C=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    os.path.exists=lambda p:False if 'msedge' in str(p) else ec(p)
br=Browser(b,h,d,False)
if wer=='chrome':os.path.exists=ec
br.geh('index.html',.3)
print(wer,br.js("navigator.userAgent").split(') ')[-1],'HEVC',repr(br.js("document.createElement('video').canPlayType('video/mp4; codecs=\"hvc1.2.4.L150.90\"')")),'AV1',repr(br.js("document.createElement('video').canPlayType('video/mp4; codecs=\"av01.0.12M.10\"')")))
br.js("""(()=>{const k=document.querySelector(%r);const y=k.getBoundingClientRect().top+scrollY;if(y>200)scrollTo(0,y-70);window.__B=[];window.__R=[];const an=v=>{if(v.__m)return;v.__m=1;const f=(n,m)=>{if(v.classList.contains('oben'))__B.push([+n.toFixed(2),+m.mediaTime.toFixed(4),m.presentedFrames]);v.requestVideoFrameCallback(f)};v.requestVideoFrameCallback(f)};setInterval(()=>k.querySelectorAll('video').forEach(an),200);let l=0;const r=t=>{if(l)__R.push(+(t-l).toFixed(2));l=t;requestAnimationFrame(r)};requestAnimationFrame(r)})()"""%w)
time.sleep(sek)
P=json.loads(br.js("JSON.stringify(__B)"));R=json.loads(br.js("JSON.stringify(__R)"))
print('Quelle',br.js("[...document.querySelectorAll('%s video')].map(v=>v.videoWidth+'x'+v.videoHeight).join(' ')"%w),'gezeigt',br.js("(()=>{const v=document.querySelector('%s video');if(!v)return null;const r=v.getBoundingClientRect();return [r.width,r.height]})()"%w))
if len(P)>10:
    D=[round(q[0]-p[0],1) for p,q in zip(P,P[1:])];S=sorted(D);n=len(D);print('Filmbilder',n,'in',round((P[-1][0]-P[0][0])/1000,1),'s = je Sekunde',round(n/((P[-1][0]-P[0][0])/1000),1));print('Abstand ms: Mitte',S[n//2],'95%',S[int(n*.95)],'99%',S[int(n*.99)],'größter',S[-1]);print('Abstände über 25 ms:',sum(x>25 for x in D),'über 40 ms:',sum(x>40 for x in D))
S=sorted(R);n=len(R);print('Seite: Bilder',n,'Mitte',S[n//2],'99%',S[int(n*.99)],'größter',S[-1])
print('ausgelassen',br.js("JSON.stringify([...document.querySelectorAll('%s video')].map(v=>{const q=v.getVideoPlaybackQuality();return [q.totalVideoFrames,q.droppedVideoFrames]}))"%w),'Fehler',br.fehler[:3]);br.zu()
