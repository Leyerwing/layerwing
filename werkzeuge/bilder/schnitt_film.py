"""Film für den Auftakt zusammensetzen: Zwischenbilder rechnen, Farbe geben, an ffmpeg reichen.  schnitt_film.py breit|hoch"""
import sys,os,subprocess,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from zwischen import bei
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','images','film','');os.makedirs(R,exist_ok=True);rng=np.random.default_rng(3)
def grad(a,kon=.30,sat=1.12,schein=.30,schwelle=205,hub=-.01):
    f=a.astype(np.float32);h,w=f.shape[:2]
    if schein:
        k=np.clip((f.max(-1)-schwelle)/(255-schwelle),0,1)[...,None]**1.5*f;q=cv2.resize(k,(w//4,h//4),interpolation=cv2.INTER_AREA);b=sum(cv2.GaussianBlur(q,(0,0),w*r/4*4*.25)*g for r,g in ((.006*4,.5),(.02*4,.35),(.05*4,.25)));b=cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR);f=255-(255-f)*(255-np.clip(b*schein*2,0,255))/255
    f=f+(255-f)*np.clip((f.min(-1)-206)/26,0,1)[...,None]
    x=np.clip(f/255+hub,0,1);x=x+(x*x*(3-2*x)-x)*kon;l=(x@np.array([.0722,.7152,.2126],np.float32))[...,None];x=l+(x-l)*sat
    return np.clip(x*255+(rng.random((h,w),dtype=np.float32)[...,None]-.5)*2.4,0,255).astype(np.uint8)
def lesen(d,i):return cv2.imread(f'film/{d}/{i:04d}.jpg')
def folge(d,n):
    """gerechnet ist jedes zweite oder dritte Bild, die dazwischen kommen aus der Bewegung"""
    S=[i for i in range(n) if os.path.exists(f'film/{d}/{i:04d}.jpg')];a=lesen(d,S[0])
    for i,j in zip(S[:-1],S[1:]):
        b=lesen(d,j);yield a
        for q in range(i+1,j):yield bei(a,b,(q-i)/(j-i))
        a=b
    yield a
def makro():
    g=cv2.imread('film/b/grund.jpg');K={int(z.split()[0]):[int(v) for v in z.split()[1:3]]+[float(v) for v in z.split()[3:5]] for z in open('film/b/kasten.txt')}
    def legen(i):
        o=g.copy();t=cv2.imread(f'film/b/{i:04d}.jpg');x0,y1=K[i][0],K[i][1];h,w=t.shape[:2];x1=min(o.shape[1],x0+w);t=t[:min(h,o.shape[0]),:x1-x0];h,w=t.shape[:2];m=np.ones((h,w),np.float32);r=26;ram=np.linspace(0,1,r,dtype=np.float32);ram=ram*ram*(3-2*ram)
        if x0>0:m[:,:r]*=ram
        if x1<o.shape[1]:m[:,-r:]*=ram[::-1]
        rb=min(150,h//3);u=np.linspace(1,0,rb,dtype=np.float32);m[-rb:,:]*=(u*u*(3-2*u))[:,None];o[:h,x0:x1]=(t*m[...,None]+o[:h,x0:x1]*(1-m[...,None])).astype(np.uint8);return o
    S=[i for i in range(96) if os.path.exists(f'film/b/{i:04d}.jpg') and i in K];a=legen(S[0])
    for i,j in zip(S[:-1],S[1:]):
        b=legen(j);yield i,a,K[i]
        for q in range(i+1,j):yield q,bei(a,b,(q-i)/(j-i)),K[i]
        a=b
    yield S[-1],a,K[S[-1]]
def zoom(a,z,cx,cy,W,H):
    """Ausschnitt: z = Vergrößerung, cx,cy = Mitte (0..1)"""
    h,w=a.shape[:2];bw=min(w,h*W/H)/z;bh=bw*H/W;x=min(max(cx*w-bw/2,0),w-bw);y=min(max(cy*h-bh/2,0),h-bh);M=np.float32([[W/bw,0,-x*W/bw],[0,H/bh,-y*H/bh]]);return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if W<bw else cv2.INTER_CUBIC)
def strom(aus,W,H,crf):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf',str(crf),'-x264-params','aq-mode=3:aq-strength=1.1:deblock=1,1','-g','60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',aus],stdin=subprocess.PIPE)
def fertig_b(x,breit):
    # links steht im breiten Bild die Überschrift: dort fällt das Licht ab
    if breit:u=np.clip((np.linspace(0,1,x.shape[1],dtype=np.float32)-.16)/.46,0,1);x=(x*(.42+.58*u*u*(3-2*u))[None,:,None]).astype(np.uint8)
    return grad(x,kon=.30,sat=1.06,schein=.24,schwelle=215,hub=.005)
def fertig_c(x):return grad(x,kon=.34,sat=1.08,schein=.12,schwelle=225)
def geben(ff,x):ff.stdin.write(cv2.cvtColor(x,cv2.COLOR_BGR2RGB).tobytes())
def film(art):
    breit=art=='breit';W,H=(1600,900) if breit else (720,1280);tmp=f'film/{art}.tmp.mp4';ff=strom(tmp,W,H,os.environ.get('CRF') or 25);erste=None;n=0
    for a in folge('a' if breit else 'h',144):
        x=grad(zoom(a,1.1,0,.489,W,H) if breit else a,schein=.34) # breit: Flugzeug etwas größer und weiter rechts, weg von der Überschrift
        if erste is None:erste=x;cv2.imwrite(f'film/{art}-erste.png',x)
        geben(ff,x);n+=1
    for i,o,k in makro():
        u=i/95;e=u*u*(3-2*u)
        x=zoom(o,1.0+.05*u,.52,.45,W,H) if breit else zoom(o,1.02,.30+.36*u,.5,W,H)
        geben(ff,fertig_b(x,breit));n+=1
    if os.path.exists('film/c/0095.jpg'):
        for a in folge('c',96):
            x=zoom(a,1.04,0,.5,W,H) if breit else cv2.rotate(a,cv2.ROTATE_90_COUNTERCLOCKWISE) # von oben gesehen darf das Bild fürs Handy einfach gedreht werden
            geben(ff,fertig_c(x));n+=1
    ff.stdin.close()
    if ff.wait()==0:
        z=R+('auftakt.mp4' if breit else 'auftakt-hoch.mp4');os.replace(tmp,z);print(art,n,'Bilder',round(n/30,1),'s',os.path.getsize(z)//1024,'KB')
    from PIL import Image
    Image.fromarray(erste[...,::-1]).save(R+('auftakt.webp' if breit else 'auftakt-hoch.webp'),quality=84,method=6)
if __name__=='__main__':
    for a in sys.argv[1:]:film(a)
