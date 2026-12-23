"""Warteschlange für die Startseite: arbeitet py/schlange.json von oben nach unten ab und macht Platz, sobald ein Spiel läuft.
   Einträge: {"n":Szene,"b":Breite,"h":Höhe,"s":Strahlen,"von":0,"bis":671,"aus":"aq","f":"exr"}  oder  {"cmd":[...],"fertig":"datei"}
   Die Liste wird vor jedem Schritt neu gelesen. Dateien: W/jetzt = Spiele nicht beachten, W/schluss2 = aufhören. Stand: log/schlange.stand"""
import os,sys,time,json,subprocess,ctypes
from ctypes import wintypes
HIER=os.path.dirname(os.path.abspath(__file__));W=os.path.dirname(HIER);LOG=os.path.join(W,'log');BL=r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe';FLAG=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS
k32=ctypes.WinDLL('kernel32',use_last_error=True);ps=ctypes.WinDLL('psapi');HALT=os.path.join(W,'halt');JETZT=os.path.join(W,'jetzt');STOP=os.path.join(W,'schluss2')
def spiele():
    A=(wintypes.DWORD*8192)();n=wintypes.DWORD();ps.EnumProcesses(A,ctypes.sizeof(A),ctypes.byref(n));o=[]
    for p in A[:n.value//4]:
        h=k32.OpenProcess(0x1000,False,p)
        if not h:continue
        b=ctypes.create_unicode_buffer(1024);z=wintypes.DWORD(1024)
        if k32.QueryFullProcessImageNameW(h,0,b,ctypes.byref(z)):
            q=b.value.lower()
            if any(k in q for k in ('\\steamapps\\common\\','\\epic games\\','\\riot games\\','\\ea games\\','\\ubisoft game launcher\\games','\\gog galaxy\\games')) and not any(k in q for k in ('wallpaper_engine','steamworks shared','steamvr','launcher\\portal','\\epic games\\launcher','crash','redist')):o.append(os.path.basename(b.value))
        k32.CloseHandle(h)
    return o
def frei():return os.path.exists(JETZT) or not spiele()
def melde(**k):
    t=os.path.join(LOG,'schlange.t');json.dump(dict(k,zeit=time.strftime('%H:%M:%S')),open(t,'w'),indent=1);os.replace(t,os.path.join(LOG,'schlange.stand'))
def endung(a):return {'exr':'exr','png16':'png','alpha':'png'}.get(a.get('f'),'jpg')
def ordner(a):return os.path.join(W,'out',a.get('aus') or a['n'])
def fehlt(a):
    if 'cmd' in a:return 0 if os.path.exists(os.path.join(W,a['fertig'])) else 1
    d,e=ordner(a),endung(a);return sum(not os.path.exists(os.path.join(d,f'{i:04d}.{e}')) for i in range(a['von'],a['bis']+1,a.get('schritt',1)))
V={}
while True:
    try:L=json.load(open(os.path.join(HIER,'schlange.json')))
    except Exception:time.sleep(2);continue
    offen=[a for a in L if fehlt(a) and V.get(json.dumps(a),0)<4]
    if os.path.exists(STOP) or not offen:break
    if not frei():melde(was='wartet, Spiel läuft: '+', '.join(spiele()));time.sleep(12);continue
    if os.path.exists(HALT):os.remove(HALT)
    a=offen[0];k=json.dumps(a);t=time.time()
    if 'cmd' in a:
        C=[c.replace('$W',W).replace('$PY',sys.executable).replace('$BL',BL) for c in a['cmd']];env=dict(os.environ,**a.get('env',{}));nm=a.get('name','cmd')
    else:
        C=[BL,'-b','--factory-startup','--python',os.path.join(HIER,'lauf.py'),'--',a['n'],str(a['b']),str(a['h']),str(a['s']),f"{a['von']}-{a['bis']}:{a.get('schritt',1)}"];env=dict(os.environ,AUS=ordner(a),FORMAT=a.get('f','jpg'));nm=a.get('aus') or a['n']
    p=subprocess.Popen(C,stdout=open(os.path.join(LOG,nm+'.log'),'a'),stderr=subprocess.STDOUT,cwd=W,env=env,creationflags=FLAG)
    while p.poll() is None:
        melde(was=nm,fehlt=fehlt(a),offen=[x.get('aus') or x.get('n') or x.get('name') for x in offen]);time.sleep(4)
        if not frei() or os.path.exists(STOP):
            open(HALT,'w').close()
            if 'cmd' in a and a.get('hart'):p.terminate()
    if p.returncode!=9 and fehlt(a):V[k]=V.get(k,0)+1
melde(was='fertig' if not os.path.exists(STOP) else 'angehalten',offen=[x.get('aus') or x.get('n') or x.get('name') for x in L if fehlt(x)],versuche=V)
