"""Unsichtbarer Browser auf dem PC: Webseite und Flugspiel Bild für Bild aufnehmen. Nur Bordmittel (CDP über WebSocket), eigenes Profil im Arbeitsordner"""
import socket,base64,os,struct,json,subprocess,time,threading,http.server,urllib.request,urllib.parse,shutil,sys
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SEITE=os.environ.get('SEITE') or os.path.join(W,'seite')
class Lager(http.server.SimpleHTTPRequestHandler):
    """Dateien der Webseite, mit Teilabruf (für Videos nötig)"""
    protocol_version='HTTP/1.1'
    wurzel=SEITE
    def __init__(k,*a,**b):super().__init__(*a,directory=k.wurzel,**b)
    def log_message(k,*a):pass
    def do_GET(k):
        p=k.translate_path(k.path);b=k.headers.get('Range')
        if not b or not os.path.isfile(p):return super().do_GET()
        n=os.path.getsize(p);a,_,e=b.split('=')[1].partition('-');a=int(a or 0);e=min(int(e or n-1),n-1);k.send_response(206);k.send_header('Content-Type',k.guess_type(p));k.send_header('Accept-Ranges','bytes');k.send_header('Content-Range',f'bytes {a}-{e}/{n}');k.send_header('Content-Length',str(e-a+1));k.end_headers()
        with open(p,'rb') as f:
            f.seek(a)
            try:k.wfile.write(f.read(e-a+1))
            except OSError:pass
def server(wurzel=None):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),type('L',(Lager,),dict(wurzel=wurzel or SEITE)));threading.Thread(target=s.serve_forever,daemon=True).start();return s,s.server_address[1]
class WS:
    def __init__(k,url):
        u=urllib.parse.urlparse(url);k.s=socket.create_connection((u.hostname,u.port),timeout=120);key=base64.b64encode(os.urandom(16)).decode();k.s.sendall(f'GET {u.path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode());k.b=b''
        while b'\r\n\r\n' not in k.b:k.b+=k.s.recv(4096)
        k.b=k.b.split(b'\r\n\r\n',1)[1]
    def _n(k,n):
        while len(k.b)<n:
            d=k.s.recv(1<<20)
            if not d:raise OSError('zu')
            k.b+=d
        r,k.b=k.b[:n],k.b[n:];return r
    def sende(k,t):
        d=t.encode();n=len(d);m=os.urandom(4);h=b'\x81'+(struct.pack('!B',128|n) if n<126 else struct.pack('!BH',254,n) if n<65536 else struct.pack('!BQ',255,n));q=bytes(b^m[i&3] for i,b in enumerate(d)) if n<4096 else (int.from_bytes(d,'big')^int.from_bytes((m*(n//4+1))[:n],'big')).to_bytes(n,'big');k.s.sendall(h+m+q)
    def lies(k):
        o=b''
        while True:
            a,b=k._n(2);n=b&127
            if n==126:n=struct.unpack('!H',k._n(2))[0]
            elif n==127:n=struct.unpack('!Q',k._n(8))[0]
            d=k._n(n);op=a&15
            if op==9 or op==10:continue
            if op==8:raise OSError('zu')
            o+=d
            if a&128:return o.decode('utf-8','replace')
class Browser:
    def __init__(k,b,h,dpr=2,mobil=True,wurzel=None):
        exe=next(p for p in (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Google\Chrome\Application\chrome.exe','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/opt/google/chrome/chrome') if os.path.exists(p));k.srv,k.port=server(wurzel);k.prof=os.path.join(W,'browserprofil',str(os.getpid()));os.makedirs(k.prof,exist_ok=True)
        k.p=subprocess.Popen([exe,'--headless=new','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-sync','--mute-audio','--hide-scrollbars','--autoplay-policy=no-user-gesture-required','--user-data-dir='+k.prof,'--remote-debugging-port=0','--remote-allow-origins=*',*(['--no-sandbox'] if sys.platform=='linux' else []),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        f=os.path.join(k.prof,'DevToolsActivePort')
        for _ in range(200):
            if os.path.exists(f) and open(f).read().strip():break
            time.sleep(.1)
        pt=open(f).read().split()[0]
        for _ in range(50):
            try:L=json.load(urllib.request.urlopen(f'http://127.0.0.1:{pt}/json'));T=[t for t in L if t['type']=='page'];break
            except Exception:time.sleep(.2)
        k.w=WS(T[0]['webSocketDebuggerUrl']);k.n=0;k.fehler=[];k.ruf('Page.enable');k.ruf('Runtime.enable');k.groesse(b,h,dpr,mobil)
    def ruf(k,m,**p):
        k.n+=1;n=k.n;k.w.sende(json.dumps(dict(id=n,method=m,params=p)))
        while True:
            r=json.loads(k.w.lies())
            if r.get('method')=='Runtime.exceptionThrown':k.fehler.append(r['params']['exceptionDetails'].get('exception',{}).get('description','')[:300])
            if r.get('id')==n:
                if 'error' in r:raise RuntimeError(m+' '+str(r['error']))
                return r['result']
    def groesse(k,b,h,dpr,mobil):k.b,k.h,k.dpr=b,h,dpr;k.ruf('Emulation.setDeviceMetricsOverride',width=b,height=h,deviceScaleFactor=dpr,mobile=mobil);k.ruf('Emulation.setTouchEmulationEnabled',enabled=mobil,maxTouchPoints=5)
    def js(k,c):
        r=k.ruf('Runtime.evaluate',expression=c,awaitPromise=True,returnByValue=True)
        if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'].get('exception',{}).get('description',str(r))[:600])
        return r['result'].get('value')
    def vorher(k,c):k.ruf('Page.addScriptToEvaluateOnNewDocument',source=c)
    def geh(k,u,warte=1.):
        k.ruf('Page.navigate',url=f'http://127.0.0.1:{k.port}/{u}')
        for _ in range(300):
            time.sleep(.1)
            try:
                if k.js('document.readyState')=='complete':break
            except RuntimeError:pass
        time.sleep(warte)
    def foto(k,f,q=93):
        d=k.ruf('Page.captureScreenshot',format='png',optimizeForSpeed=True) if f.endswith('.png') else k.ruf('Page.captureScreenshot',format='jpeg',quality=q,captureBeyondViewport=False);t=f+'.t';open(t,'wb').write(base64.b64decode(d['data']));os.replace(t,f)
    def finger(k,art,P):k.ruf('Input.dispatchTouchEvent',type=art,touchPoints=[dict(x=x,y=y,id=i,radiusX=8,radiusY=8,force=1) for i,(x,y) in enumerate(P)])
    def zu(k):
        try:k.ruf('Browser.close')
        except Exception:pass
        try:k.p.wait(8)
        except Exception:k.p.kill()
        shutil.rmtree(k.prof,ignore_errors=True);k.srv.shutdown()
