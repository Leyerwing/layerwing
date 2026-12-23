"""foto.py ziel breite höhe spp modell[,modell] : Flugfotos der fünf Modelle"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from modell import *
SUN={'felder':(-.8106,.2001,-.5504),'kueste':(-.9447,.2083,-.2533),'traeger':(-.9391,.1998,-.2797),'alpen':(.0846,.2334,.9687),'wueste':(.3303,.2588,.9077)}
# ort, Sonnenkraft, Belichtung, Nase (Azimut zur Sonne, Steigen, Roll), Kamera (Azimut, Höhe, Abstand), Blickversatz (Azimut, Höhe), mm, Ruder (a,e,r,k)
F={
 'bf1':('felder',15,-.05,(188,4,20),(143,20,15.5),(0,-.6),58,(.08,.08,.02,0)),
 'busch':('alpen',15,.0,(-40,7,16),(-92,9,23.5),(0,-.5),60,(.08,.10,.02,0)),
 'f2':('traeger',14,-.1,(84,5,30),(34,13,20.5),(0,-.4),58,(.10,.08,0,0)),
 'c160':('wueste',15,-.05,(150,4,15),(104,9,27),(0,-.4),60,(.07,.06,.03,.55)),
 'vl3':('kueste',16,.15,(222,5,16),(163,6,23.5),(0,.6),60,(.08,.08,.02,0)),
}
if __name__=='__main__':
    ziel,B,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
    for mid in sys.argv[5].split(','):
        o,kr,bel,(na,ns,nr),(ka,kh,kd),(ba,bh),mm,ru=F[mid];s=leer();sun=spiel(SUN[o]);himmel2(s,o,.85,.8);sonne(sun,(1,.62,.34),kr,.6);film(s,bel);w,k,T=modell(mid);r=rund(sun)
        lage(w,r(na,ns),math.radians(nr));stellung(mid,T,*ru);p=r(ka,kh,kd);kamera(p,p+r(ka-180+ba,-kh+bh,10),mm)
        s.render.image_settings.file_format='PNG';bild(f'{ziel}/{mid}.png',B,H,SPP)
