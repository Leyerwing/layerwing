"""Alle Filme der Startseite im echten Browser: welche Datei, wie groß, wie gleichmäßig.  seitenprobe.py browser breite hoehe dpr mobil [sekunden] [#film,#film-buehne,...]"""
import sys,os,time,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from browser import *
wer,b,h,d,m=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]=='1';sek=float(sys.argv[6]) if len(sys.argv)>6 else 6.
ec=os.path.exists
if wer=='chrome':os.path.exists=lambda p:False if 'msedge' in str(p) else ec(p)
br=Browser(b,h,d,m);os.path.exists=ec;br.geh('index.html',.3)
print(wer,b,h,d,'mobil' if m else '',br.js("navigator.userAgent").split(') ')[-1][:60])
br.js("(()=>{const s=document.createElement('style');s.textContent='html{scroll-behavior:auto!important}';document.head.appendChild(s)})()")
for w in (sys.argv[7].split(',') if len(sys.argv)>7 else ('#film','#film-buehne','#film-fluegel','#film-bauen','#film-spiel','#film-schluss')):
    br.js("(()=>{const r=document.querySelector('%s').getBoundingClientRect();scrollTo(0,Math.max(0,r.top+scrollY-Math.max(0,(innerHeight-r.height)/2)))})()"%w)
    for _ in range(80):
        if br.js("!!document.querySelector('%s video.oben')"%w):break
        time.sleep(.1)
    br.js("""(()=>{const k=document.querySelector('%s');window.__B=[];window.__R=[];window.__k=k;const an=v=>{if(v.__m)return;v.__m=1;const f=(n,m)=>{if(window.__k===k&&v.classList.contains('oben'))__B.push([+n.toFixed(2),+m.mediaTime.toFixed(4)]);if(window.__k===k)v.requestVideoFrameCallback(f)};v.requestVideoFrameCallback(f)};k.querySelectorAll('video').forEach(an);clearInterval(window.__i);window.__i=setInterval(()=>k.querySelectorAll('video').forEach(an),200);if(!window.__r){window.__r=1;let l=0;const r=t=>{if(l)__R.push(+(t-l).toFixed(2));l=t;requestAnimationFrame(r)};requestAnimationFrame(r)}})()"""%w)
    if w in('#film-fluegel','#film-bauen'):br.js("(()=>{const n=document.querySelector('%s~.nochmal');if(n)n.click()})()"%w)
    time.sleep(sek if w not in('#film-fluegel','#film-bauen') else 5.2)
    P=json.loads(br.js("JSON.stringify(__B)"));R=json.loads(br.js("JSON.stringify(__R)"));q=br.js("(()=>{const v=document.querySelector('%s video.oben');if(!v)return 'kein Film';const r=v.getBoundingClientRect(),s=Math.max(r.width/v.videoWidth,r.height/v.videoHeight)*devicePixelRatio,e=performance.getEntriesByType('resource').map(e=>e.name.split('/').pop()).filter(n=>n.endsWith('.mp4')&&n.startsWith('%s')).join(',');return v.videoWidth+'x'+v.videoHeight+' auf '+Math.round(r.width)+'x'+Math.round(r.height)+', Faktor '+s.toFixed(2)+', '+e+', Güte '+JSON.stringify([...document.querySelectorAll('%s video')].map(v=>{const q=v.getVideoPlaybackQuality();return [q.totalVideoFrames,q.droppedVideoFrames]}))})()"%(w,{'#film':'auftakt','#film-buehne':'buehne','#film-fluegel':'fluegel','#film-bauen':'bauen','#film-spiel':'spiel','#film-schluss':'schluss'}[w],w))
    D=sorted(round(y[0]-x[0],1) for x,y in zip(P,P[1:]) if y[0]-x[0]<900);n=len(D);S=sorted(R);k=len(S)
    print(w,q);print('    ',f"{n} Bilder, je Sekunde {n/max(.001,(P[-1][0]-P[0][0])/1000):.1f}, Abstand Mitte {D[n//2]}, 99 % {D[int(n*.99)]}, größter {D[-1]}, über 40 ms: {sum(x>40 for x in D)}" if n>10 else 'zu wenig Bilder',f"| Seite 99 % {S[int(k*.99)]}, größter {S[-1]}" if k>10 else '')
print('Fehler',br.fehler[:3]);br.zu()
