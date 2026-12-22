"""LayerWing Flugspiel: Bildtafel mit Zweigen, Laub, Gras und Feldfrüchten (Farbe und Deckung getrennt gespeichert)."""
import cairocffi as C, numpy as np, math, random, sys, cv2, os
from PIL import Image
S=2048; R=random.Random(7)
sf=C.ImageSurface(C.FORMAT_ARGB32,S,S); c=C.Context(sf); c.set_line_cap(C.LINE_CAP_ROUND)
def col(rgb,k=1,a=1): c.set_source_rgba(min(1,rgb[0]/255*k),min(1,rgb[1]/255*k),min(1,rgb[2]/255*k),a)
def mix(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def cell(x,y,w,h): c.save(); c.rectangle(x,y,w,h); c.clip(); c.translate(x,y)
def end(): c.restore()
D,M,L=(25,40,31),(54,77,50),(108,128,78)
def needles(pts,ln,wd,lo,hi,step=3.2,spread=(32,62)):
    """Nadeln entlang eines Zweigs (Liste von Punkten)"""
    n=len(pts)
    for i in range(n-1):
        x0,y0=pts[i];x1,y1=pts[i+1];d=math.hypot(x1-x0,y1-y0);k=max(1,int(d/step));an=math.atan2(y1-y0,x1-x0)
        for j in range(k):
            t=(i+j/k)/(n-1);x=x0+(x1-x0)*j/k;y=y0+(y1-y0)*j/k
            for sd in (-1,1):
                if R.random()<.06: continue
                a=an+sd*math.radians(R.uniform(*spread));l=ln*(1-.45*t)*R.uniform(.7,1.15);col(mix(lo,hi,min(1,max(0,t*.55+R.uniform(-.1,.55)))));c.set_line_width(wd*R.uniform(.8,1.2));c.move_to(x,y);c.line_to(x+math.cos(a)*l,y+math.sin(a)*l);c.stroke()
def curve(x,y,a,l,bend,n=9):
    p=[(x,y)]
    for i in range(n): a+=bend/n; x+=math.cos(a)*l/n; y+=math.sin(a)*l/n; p.append((x,y))
    return p
def twig(p,w,colr):
    for i in range(len(p)-1): col(colr); c.set_line_width(max(1,w*(1-i/len(p)))); c.move_to(*p[i]); c.line_to(*p[i+1]); c.stroke()
# --- Fichtenast von oben
cell(0,0,1024,512)
for lay in range(2):
    k=(.72,1.05)[lay]
    for i in range(27):
        t=(i+R.uniform(-.3,.3))/27; x=26+t*930; y=256+math.sin(t*2.2)*10
        for sd in (-1,1):
            if R.random()<.18: continue
            l=(235*(1-t)**.72*min(1,.55+t*3)+34)*R.uniform(.72,1.05)*(1-.12*lay); a=sd*math.radians(R.uniform(44,62)-t*16)
            p=curve(x,y,a,l,-sd*R.uniform(.1,.45)); twig(p,3.4,(58,42,30))
            needles(p,21,2.5,tuple(v*k for v in D),tuple(v*k for v in mix(M,L,.25+.35*lay)))
            for q in range(2,len(p)-2,2):
                if R.random()<.55:
                    a2=math.atan2(p[q+1][1]-p[q][1],p[q+1][0]-p[q][0])+R.choice((-1,1))*.75; p2=curve(*p[q],a2,l*.26*R.uniform(.6,1.1),0,4); needles(p2,18,2.4,tuple(v*k for v in D),tuple(v*k for v in mix(M,L,.3+.35*lay)))
p=curve(10,254,.02,985,.03,16); twig(p,9,(66,48,34)); needles(p,22,2.6,D,mix(M,L,.6))
end()
# --- Fichtenast von der Seite: Vorhang aus hängenden Zweigen
cell(1024,0,1024,512)
for lay in range(2):
    k=(.66,1.0)[lay]
    for i in range(40):
        t=(i+R.uniform(-.4,.4))/40; x=22+t*960; y=96+t*t*70
        l=(330*(1-t)**.62*min(1,.45+t*4)+46)*R.uniform(.55,1.05)*(1-.1*lay); a=math.radians(90-R.uniform(4,30)); p=curve(x,y,a,l,R.uniform(-.25,.3)); twig(p,2.6,(54,40,28))
        needles(p,17,2.4,tuple(v*k for v in D),tuple(v*k for v in mix(M,L,.15+.35*lay)))
    for i in range(26):
        t=R.random(); x=22+t*960; y=96+t*t*70; p=curve(x,y,-R.uniform(.2,.9),R.uniform(26,60)*(1-t*.5),.3,4); needles(p,16,2.4,tuple(v*k for v in D),tuple(v*k for v in L))
p=[(12+i*61,96+(i/16)**2*70) for i in range(17)]; twig(p,10,(66,48,34)); needles(p,20,2.6,D,mix(M,L,.7))
end()
def leaf(x,y,a,l,w,colr,rib=.35):
    c.save();c.translate(x,y);c.rotate(a)
    col(colr);c.move_to(0,0);c.curve_to(l*.25,-w*.62,l*.72,-w*.55,l,0);c.curve_to(l*.72,w*.55,l*.25,w*.62,0,0);c.fill()
    col(tuple(v*1.18 for v in colr));c.move_to(0,0);c.curve_to(l*.25,-w*.62,l*.72,-w*.55,l,0);c.line_to(0,0);c.fill()
    col(tuple(v*1.4 for v in colr),1,rib);c.set_line_width(max(.8,w*.07));c.move_to(l*.05,0);c.line_to(l*.92,0);c.stroke();c.restore()
def cluster(x0,y0,n,rad,ll,lw,dk,li,hue,edge=1.0,twigs=9,sq=1.0):
    cell(x0,y0,512,512)
    for i in range(twigs):
        a=R.uniform(0,6.28);p=curve(256,256,a,rad*R.uniform(.6,.95),R.uniform(-.6,.6));twig(p,4.5,(60,46,34))
    items=[]
    for i in range(n):
        a=R.uniform(0,6.283);d=(R.random()**.56)*rad*(1+.16*math.sin(a*5+1.3)+.10*math.sin(a*9+4))*edge;items.append((R.random()+.25*(1-d/rad),a,d))
    items.sort()
    for z,a,d in items:
        x=256+math.cos(a)*d;y=256+math.sin(a)*d*sq;t=min(1,max(0,z*.8));cc=mix(dk,li,t*t*.9+R.uniform(-.08,.1));h=R.uniform(-1,1);cc=(cc[0]*(1+hue*h),cc[1],cc[2]*(1-hue*h))
        leaf(x,y,a+R.uniform(-1.1,1.1),ll*R.uniform(.75,1.2),lw*R.uniform(.8,1.15),cc)
    end()
cluster(0,512,1500,192,27,16,(22,35,18),(100,120,54),.14,twigs=16)
cluster(512,512,1900,198,20,13,(33,47,24),(124,138,66),.13,twigs=18)
# --- Kiefer: Büschel langer Nadeln
cell(1024,512,512,512)
for i in range(16):
    a=R.uniform(0,6.28);p=curve(256,300,a,R.uniform(90,190),R.uniform(-.5,.5));twig(p,6,(92,62,44))
bs=[(256+math.cos(a)*d,262+math.sin(a)*d*.86) for a,d in [(R.uniform(0,6.283),R.random()**.6*165) for _ in range(74)]]
for lay in range(3):
    for x,y in bs[lay*22:lay*22+30]:
        k=(.6,.85,1.12)[lay]
        for j in range(64):
            a=R.uniform(0,6.283);l=R.uniform(34,62);t=R.random();col(mix((26,48,34),(104,132,70),t*.55+.15*lay),k);c.set_line_width(2.3);c.move_to(x+math.cos(a)*4,y+math.sin(a)*4);c.line_to(x+math.cos(a)*l,y+math.sin(a)*l*.9);c.stroke()
end()
# --- Hecke, Busch: dichtes kleines Laub, oben und seitlich ausgefranst
cell(1536,512,512,512)
its=[]
for i in range(2300):
    x=R.uniform(-10,522);y=R.uniform(70+36*math.sin(x*.031)+26*math.sin(x*.083+1)+22*R.random(),540);its.append((R.random()+.18*(1-(y-60)/460),x,y))
its.sort()
for z,x,y in its:
    if min(x,512-x)<34+22*math.sin(y*.05): 
        if R.random()<.8: continue
    t=min(1,z*.85);cc=mix((18,34,15),(98,124,46),t*t);leaf(x,y,R.uniform(-3.14,3.14),R.uniform(20,30),R.uniform(13,18),cc)
end()
def blade(x,y,h,lean,w,c0,c1,tipk=1.0):
    """gebogener Halm als gefüllte Fläche mit Verlauf"""
    x2=x+lean;g=C.LinearGradient(x,y,x2,y-h);g.add_color_stop_rgba(0,*[v/255 for v in c0],1);g.add_color_stop_rgba(1,*[min(1,v/255*tipk) for v in c1],1);c.set_source(g)
    c.move_to(x-w/2,y);c.curve_to(x-w/2+lean*.08,y-h*.4,x2-lean*.25-w*.2,y-h*.85,x2,y-h);c.curve_to(x2-lean*.25+w*.35,y-h*.82,x+w/2+lean*.1,y-h*.4,x+w/2,y);c.fill()
def tuft(x0,y0,n,hmin,hmax,w,c0,c1,c2,leanm=120,env=1.0):
    cell(x0,y0,512,512);b=[]
    for i in range(n):
        x=R.gauss(256,112);
        if x<14 or x>498: continue
        e=1-abs(x-256)/256;b.append((R.random(),x,(hmin+(hmax-hmin)*R.random())*(.45+.55*e**.6)))
    b.sort()
    for z,x,h in b:
        cc=mix(c1,c2,R.random()**1.6);blade(x,514,h,(x-256)*.30+R.gauss(0,leanm*.42),w*R.uniform(.7,1.2),mix(c0,cc,.15+.2*z),mix(cc,tuple(v*.6 for v in cc),.4*(1-z)))
# --- Wiese, Wiese mit Blumen, Getreide, Raps
tuft(0,1024,330,150,470,9,(22,40,14),(66,100,34),(140,150,70));end()
tuft(512,1024,260,130,400,8.5,(24,42,15),(72,106,38),(146,152,78))
for i in range(30):
    x=R.uniform(60,452);h=R.uniform(220,430)*(1-.35*abs(x-256)/256);col((70,100,40));c.set_line_width(3);c.move_to(x,512);c.curve_to(x,512-h*.5,x+R.uniform(-20,20),512-h*.8,x,512-h);c.stroke()
    q=R.random()
    if q<.42:
        for j in range(9): a=j*.698;col((240,238,226));c.arc(x+math.cos(a)*9,512-h+math.sin(a)*8,6,0,6.3);c.fill()
        col((236,190,40));c.arc(x,512-h,6.5,0,6.3);c.fill()
    elif q<.72:
        col((206,44,26));c.arc(x,512-h,14,0,6.3);c.fill();col((150,24,16));c.arc(x+2,512-h+3,7,0,6.3);c.fill()
    else:
        for j in range(12): col((98,88,176) if q<.86 else (232,196,52));c.arc(x+R.gauss(0,6),512-h+j*5,5,0,6.3);c.fill()
end()
cell(1024,1024,512,512)                                            # Getreide: Halme mit Ähren und Grannen
b=sorted((R.random(),R.uniform(20,492)) for _ in range(150))
for z,x in b:
    h=R.uniform(290,400);ln=R.gauss(0,26);k=.62+.45*z;blade(x,514,h,ln,5.5,mix((34,48,20),(70,84,34),z),(126*k,134*k,64*k))
    if R.random()<.6: blade(x,514-h*R.uniform(.2,.6),R.uniform(80,150),R.choice((-1,1))*R.uniform(40,90),8,(56*k,80*k,30*k),(108*k,126*k,54*k))
    a=math.atan2(-40,ln*.25+R.gauss(0,5));tx,ty=x+ln,514-h
    for j in range(13):
        q=j/13;px=tx+math.cos(a)*q*62;py=ty+math.sin(a)*q*62;cc=mix((132,132,62),(196,184,104),R.random()*.7+.3*z)
        for sd in (-1,1): c.save();c.translate(px+sd*4.4*(1-q*.4),py);c.rotate(a+sd*.35);col(cc,k+.12);c.scale(1,.5);c.arc(0,0,7.5*(1-q*.35),0,6.3);c.fill();c.restore()
        if j%2==0:
            for sd in (-1,1): col((200,190,120),k+.1,.85);c.set_line_width(1.5);c.move_to(px,py);c.line_to(px+math.cos(a+sd*.28)*48,py+math.sin(a+sd*.28)*48);c.stroke()
end()
cell(1536,1024,512,512)                                            # Raps: grüne Stängel, oben gelbe Trauben
b=sorted((R.random(),R.uniform(24,488)) for _ in range(74))
for z,x in b:
    h=R.uniform(300,440);ln=R.gauss(0,22);k=.6+.45*z;blade(x,514,h,ln,8,mix((26,42,18),(60,84,36),z),(96*k,122*k,48*k))
    for j in range(4): leaf(x+ln*.4,514-h*R.uniform(.15,.62),R.choice((-.5,3.6))+R.uniform(-.4,.4),R.uniform(50,86),R.uniform(20,30),(52*k,84*k,42*k),.2)
    for br in range(R.randint(4,6)):
        a=-math.pi/2+R.gauss(0,.5);l=R.uniform(26,86);bx,by=x+ln+math.cos(a)*l*.55,514-h+38+math.sin(a)*l;col((104,128,52),k);c.set_line_width(2.6);c.move_to(x+ln*.95,514-h+46);c.line_to(bx,by);c.stroke()
        for j in range(24):
            px=bx+R.gauss(0,9.5);py=by+R.uniform(-15,22);s=R.uniform(3.6,6.2);cc=mix((214,164,10),(255,226,42),R.random());col(cc,.72+.34*z)
            for q in range(4): c.arc(px+math.cos(q*1.57+.6)*s*.8,py+math.sin(q*1.57+.6)*s*.8,s*.72,0,6.3);c.fill()
end()
# --- trockenes Gras, Schilf, Almwiese, Rinde
tuft(0,1536,250,120,430,6.5,(74,58,32),(150,122,66),(214,186,118),150);end()
cell(512,1536,512,512)
for z,x in sorted((R.random(),R.uniform(20,492)) for _ in range(92)):
    h=R.uniform(330,488);ln=R.gauss(0,36);k=.6+.45*z;blade(x,514,h,ln,8.5,(44*k,58*k,26*k),(132*k,138*k,70*k))
    for j in range(2): blade(x,514-h*R.uniform(.05,.5),R.uniform(130,230),R.choice((-1,1))*R.uniform(40,110),10,(52*k,76*k,32*k),(128*k,142*k,72*k))
    if R.random()<.5:
        for j in range(46): col(mix((104,78,52),(176,144,104),R.random()),k);c.set_line_width(2);px=x+ln*(1+.02*j/46)+R.gauss(0,5+j*.12);py=514-h+j*1.6;c.move_to(px,py);c.line_to(px+R.uniform(-9,9),py-R.uniform(8,18));c.stroke()
end()
tuft(1024,1536,420,90,330,7.5,(26,46,18),(70,108,40),(128,146,64),90)
for i in range(38):
    x=R.uniform(40,472);h=R.uniform(120,330)*(1-.3*abs(x-256)/256);q=R.random();col((74,104,42));c.set_line_width(2.6);c.move_to(x,512);c.line_to(x+R.uniform(-8,8),512-h);c.stroke()
    cc=(240,206,58) if q<.45 else (238,236,228) if q<.7 else (150,96,170) if q<.88 else (214,92,120)
    for j in range(8): a=j*.785;col(cc,.9+.1*(j%2));c.arc(x+math.cos(a)*7,512-h+math.sin(a)*6,5,0,6.3);c.fill()
end()
sf.flush();a=np.frombuffer(sf.get_data(),np.uint8).reshape(S,S,4).astype(np.float32)/255;al=a[...,3];rgb=a[...,2::-1]/np.maximum(al,1e-3)[...,None]
# Rinde rechnen
def vn(h,w,py,px,sd):
    r=np.random.RandomState(sd).rand(py,px).astype(np.float32);r=np.pad(r,((0,1),(0,1)),mode='wrap');return cv2.resize(r,(w+w//px,h+h//py),interpolation=cv2.INTER_CUBIC)[:h,:w]
h,w=512,512;b=vn(h,w,10,40,1)*.45+vn(h,w,24,90,2)*.3+vn(h,w,64,128,3)*.25;b=np.clip((b-.3)/.42,0,1)[...,None]
rgb[1536:2048,1536:2048]=np.array([34,27,22])/255*(1-b)+np.array([128,106,86])/255*b;al=al.copy();al[1536:2048,1536:2048]=1
def fill(cc,a):
    ww=(a>.35).astype(np.float32)[...,None]*a[...,None];lv=[(cc*ww,ww)]
    for i in range(10): p2=cv2.resize(lv[-1][0],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);w2=cv2.resize(lv[-1][1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None];lv.append((p2,w2))
    cur=lv[-1][0]/np.maximum(lv[-1][1],1e-5)
    for p,ww in lv[-2::-1]: up=cv2.resize(cur,(p.shape[1],p.shape[0]),interpolation=cv2.INTER_LINEAR);k=np.clip(ww*3,0,1);cur=up*(1-k)+p/np.maximum(ww,1e-5)*k
    return cur
rgb=np.clip(fill(rgb.astype(np.float32),al.astype(np.float32)),0,1)
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','images','spiel');im=Image.fromarray((rgb*255+.5).astype(np.uint8));am=Image.fromarray((al*255+.5).astype(np.uint8))
im.save(O+'/laub.webp',quality=78,method=6);am.save(O+'/laub-t.webp',quality=70,method=6);im.resize((1024,1024),Image.LANCZOS).save(O+'/laub-k.webp',quality=78,method=6);am.resize((1024,1024),Image.LANCZOS).save(O+'/laub-k-t.webp',quality=74,method=6)
bg=np.array([.72,.76,.82]);Image.fromarray(((rgb*al[...,None]+bg*(1-al[...,None]))*255).astype(np.uint8)).resize((1400,1400),Image.LANCZOS).save('tafel.jpg',quality=88)
for f in ('laub','laub-t','laub-k','laub-k-t'): print(f,os.path.getsize(f'{O}/{f}.webp')//1024,'KB')
