"""Vom gerechneten Bild zum fertigen Film der Startseite, unter Windows und am Mac: python seitenfilm.py name[,name]   (LW_BLENDER = Pfad zu Blender)
   filme.json: name -> {"q":Ordner in out,"art":"exr|png|jpg","n":Bilder,"ueber":Überblendung,"ueberhang":Bilder,"stufe":Entwicklung,"aus":[[Kürzel,Codec,Breite,Höhe,CRF,Stufe,Bittiefe],...]}"""
import os,sys,json,subprocess,time,shutil
HIER=os.path.dirname(os.path.abspath(__file__));W=os.path.dirname(HIER);LOG=os.path.join(W,'log');BL=os.environ.get('LW_BLENDER') or (r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' if os.name=='nt' else '/Applications/Blender.app/Contents/MacOS/Blender');FLAG=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0
Z=os.path.join(W,'film','seite');os.makedirs(Z,exist_ok=True);F=json.load(open(os.path.join(HIER,'filme.json')))
def los(sk,arg,log,env=None):return subprocess.Popen([BL,'-b','--factory-startup','--python',os.path.join(HIER,sk),'--',*map(str,arg)],stdout=open(os.path.join(LOG,log),'a'),stderr=subprocess.STDOUT,cwd=W,env=dict(os.environ,**(env or {})),creationflags=FLAG)
def frei():return shutil.disk_usage(W).free/1e9
for name in sys.argv[1].split(','):
    f=F[name];t0=time.time();q=os.path.join(W,'out',f.get('q',''));n=f['n'];lg='sf-'+name+'.log'
    if f.get('szenen'):      # mehrere Szenen hintereinander: [[Ordner, Entwicklung, von, bis, 1 = feine Linien glätten], ...], "blende": Bilder je Überblendung
        d=os.path.join(W,'out','e_'+name);e='png';arg=[d,f['blende']]
        for o,st,a,b,*gl in f['szenen']:
            z_=os.path.join(W,'out','e_'+o);T=f.get('teile',3);k=(b-a+T)//T;os.makedirs(z_,exist_ok=True)
            for vers in range(3):
                P=[los('entwickeln.py',[os.path.join(W,'out',o),z_,f'{c}-{min(b,c+k-1)}',st],lg) for c in range(a,b+1,k)];[p.wait() for p in P]
                if all(os.path.exists(os.path.join(z_,f'{i:04d}.png')) for i in range(a,b+1)):break
            if gl:P=[los('glaetten.py',[z_,f'{c}-{min(b,c+k-1)}'],lg) for c in range(a,b+1,k)];[p.wait() for p in P]
            arg+=[z_,a,b]
        print('Schnitt',los('blenden.py',arg,lg).wait(),flush=True)
    elif f.get('art','exr')=='exr':
        d=os.path.join(W,'out','e_'+name);os.makedirs(d,exist_ok=True);T=f.get('teile',3);env={'UEBER':str(f.get('ueber',0)),'LAENGE':str(n)};k=(n+T-1)//T
        if frei()<25:print('zu wenig Platz');sys.exit(5)
        for vers in range(3):
            P=[los('entwickeln.py',[q,d,f'{a}-{min(n,a+k)-1}',f['stufe']],lg,env) for a in range(0,n,k)];[p.wait() for p in P]
            if all(os.path.exists(os.path.join(d,f'{i:04d}.png')) for i in range(n)):break
        e='png'
    else:
        d=q;e=f['art']
        if f.get('flach'):      # Auswahl aus mehreren Ordnern fortlaufend benennen (feste Verweise, kostet keinen Platz)
            os.makedirs(d,exist_ok=True)
            for i,x in enumerate(f['flach']):
                z_=os.path.join(d,f'{i:04d}.{e}')
                if not os.path.exists(z_):os.link(os.path.join(W,'out','spiel',*x.split('/')),z_)
    L=f.get('liste') or [f'{i:04d}.{e}' for i in range(n)]+[f'{i:04d}.{e}' for i in range(f.get('ueberhang',0))];li=os.path.join(LOG,'liste-'+name+'.txt');open(li,'w').write('\n'.join(L));print(name,'entwickelt',round(time.time()-t0,1),'s',flush=True)
    for v in f['aus']:
        k,co,b,h,crf=v[:5];z=os.path.join(Z,f'{name}-{k}.mp4')
        if os.path.exists(z) and '-neu' not in sys.argv:continue
        t=time.time();r=los('kodieren.py',[d,li,z,co,b,h,crf,*(v[5:7] if len(v)>5 else ['BEST','10']),f.get('gop',120),f.get('fps',60)],lg).wait();print(name,k,'Rückgabe',r,round(os.path.getsize(z)/1e6,2) if os.path.exists(z) else '-','MB',round(time.time()-t,1),'s',flush=True)
    if f.get('leeren') and all(os.path.exists(os.path.join(Z,f"{name}-{v[0]}.mp4")) for v in f['aus']):
        for x in os.listdir(d):
            if x[:4] not in f.get('behalten',['0000']):os.remove(os.path.join(d,x))
print('ALLES',flush=True)
