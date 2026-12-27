"""Standbilder der Startseite aus den gerechneten Bildern: bilder.py name[,name]
   LW_ARBEIT = Arbeitsordner mit out/ und den gepackten Druckplatten p1.zip … p5.zip, LW_BILDER = images/ der Webseite, LW_PYTHON = Python mit bpy"""
import cv2,numpy as np,os,subprocess,sys,glob
from PIL import Image
HIER=os.path.dirname(os.path.abspath(__file__))+'/';E=os.environ.get
Q=E('LW_ARBEIT','.').rstrip('/')+'/';B=E('LW_BILDER',HIER+'../../../images').rstrip('/')+'/';BP=E('LW_PYTHON','python3');TMP=E('LW_TMP','/tmp').rstrip('/')+'/'
def lade(p):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED);assert a is not None,p
    return a
def acht(a):
    """16 auf 8 Bit mit Streurauschen, damit im Himmel keine Stufen entstehen"""
    if a.dtype==np.uint16:a=np.clip(a.astype(np.float32)/257+np.random.default_rng(1).uniform(-.5,.5,a.shape[:2]+(1,)).astype(np.float32),0,255).round().astype(np.uint8)
    return a
def klein(a,b,h):return a if a.shape[1]==b and a.shape[0]==h else cv2.resize(a,(b,h),interpolation=cv2.INTER_AREA)
def webp(a,z,q=84):
    Image.fromarray(acht(a)[...,::-1]).save(B+z,'WEBP',quality=q,method=6,use_sharp_yuv=True);print(z,os.path.getsize(B+z)//1024,'KB')
def avif(a,z,crf=24):
    cv2.imwrite(TMP+'x.png',a,[cv2.IMWRITE_PNG_COMPRESSION,1]);subprocess.run(['ffmpeg','-v','error','-y','-i',TMP+'x.png','-vf','scale=out_color_matrix=bt709:out_range=pc,format=yuv420p10le','-c:v','libaom-av1','-still-picture','1','-crf',str(crf),'-cpu-used','4','-color_range','pc','-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1',B+z],check=True);print(z,os.path.getsize(B+z)//1024,'KB')
def auftakt():
    a=lade(Q+'out/e_auftakt/0000.png');avif(a,'film/auftakt-2560.avif');avif(klein(a,1600,900),'film/auftakt-1600.avif');webp(klein(a,1920,1080),'film/auftakt-1920.webp')
def hoch():
    a=lade(Q+'out/e_auftakt-hoch/0000.png');avif(a,'film/auftakt-hoch-1296.avif');webp(klein(a,1080,1920),'film/auftakt-hoch-1080.webp')
def paar(quelle,name,breiten,h=9/16,q=84):
    a=lade(Q+quelle)
    for b in breiten:webp(klein(a,b,round(b*h)),f'film/{name}-{b}.webp',q)
def fluegel():paar('out/e_fluegel/0347.png','fluegel',(1280,2560))
def bauen():paar('out/e_bauen/0329.png','bauen',(1280,2560))
def spiel():paar('out/spiel/felder/0004.jpg','spiel',(960,1920,2560),q=75)
def schluss():paar('out/e_schluss/0000.png','schluss',(1280,1920,2560))
def bf1():
    """Standbild unter dem Bühnenfilm: genau sein erstes Bild"""
    a=lade(Q+'out/e_buehne/0000.png');webp(klein(a,1200,750),'foto/bf1-1200.webp');webp(a,'foto/bf1.webp',86)
def foto():
    for m in ('busch','f2','c160','vl3','vektor64'):
        d=TMP+'foto_'+m;subprocess.run([BP,(E('LW_PY') or HIER)+'entwickeln.py',Q+'out/fs_'+m,d,'0','foto','png16'],env=dict(os.environ,CPU='1'),check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);a=lade(d+'/0000.png');webp(a,f'foto/{m}.webp');webp(klein(a,1200,750),f'foto/{m}-1200.webp')
def kacheln():
    for p in sorted(glob.glob(Q+'out/kacheln/*.jpg')):
        n=os.path.basename(p)[:-4];a=lade(p);webp(klein(a,960,540),f'plaetze/{n}-960.webp',80);webp(klein(a,480,270),f'plaetze/{n}.webp',80)
DATEI={'bf1_gesamt':'bf1/bf1-gesamtansicht','bf1_hinten':'bf1/bf1-hinten','bf1_explosion':'bf1/bf1-explosionszeichnung','busch_gesamt':'buschflugzeug/buschflugzeug-gesamtansicht','busch_explosion':'buschflugzeug/buschflugzeug-explosionszeichnung','f2_gesamt':'f2/f2-gesamtansicht','f2_heck':'f2/f2-heckansicht','f2_explosion':'f2/f2-explosionszeichnung','c160_gesamt':'c160/c160-gesamtansicht','c160_explosion':'c160/c160-explosionszeichnung','c160_haube':'c160/c160-haube','c160_klappe':'c160/c160-heckklappe','vl3_gesamt':'vl3/vl3-gesamtansicht','vl3_explosion':'vl3/vl3-explosionszeichnung','vl3_haube':'vl3/vl3-haube','vektor64_gesamt':'vektor64/vektor64-gesamtansicht','vektor64_explosion':'vektor64/vektor64-explosionszeichnung','vektor64_haube':'vektor64/vektor64-haube','vektor64_heck':'vektor64/vektor64-heck'}
def blaetter():
    """Ansichten der Datenblätter: durchsichtig gerechnet, auf den dunklen Grund der Galerie gesetzt"""
    from blattbild import mischen
    for n,z in DATEI.items():webp(mischen(lade(Q+f'out/blatt_{n}/0000.png')),z+'.webp',84)
def platten():
    """Standbild mit durchsichtigem Grund und ein kleiner Film auf der Grundfarbe der Seite (dort liegt er mit 'lighten', damit er die Nachbarplatte nicht verdeckt)"""
    DUNKEL=np.array([0x13,0x14,0x12],np.uint16)
    import zipfile
    for n in range(1,6):
        d=TMP+f'platte{n}';os.makedirs(d,exist_ok=True)
        z=zipfile.ZipFile(Q+f'p{n}.zip');z.extractall(d);N=len(glob.glob(d+'/0*.png'));a=lade(f'{d}/{N-1:04d}.png');Image.fromarray(a[...,[2,1,0,3]]).save(B+f'platten/platte-{n}.webp','WEBP',quality=86,alpha_quality=92,method=6)
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','640x640','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-profile:v','high','-preset','veryslow','-crf','21','-g','10','-keyint_min','10','-sc_threshold','0','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',B+f'platten/platte-{n}.mp4'],stdin=subprocess.PIPE)
        for i in range(N):
            a=lade(f'{d}/{i:04d}.png');al=a[...,3:].astype(np.uint16);p.stdin.write(((a[...,2::-1]*al+DUNKEL*(255-al)+127)//255).astype(np.uint8).tobytes())
        p.stdin.close();assert p.wait()==0;print('Platte',n,N,'Bilder',os.path.getsize(B+f'platten/platte-{n}.webp')//1024,'KB',os.path.getsize(B+f'platten/platte-{n}.mp4')//1024,'KB')
if __name__=='__main__':
    for n in sys.argv[1].split(','):globals()[n]()
