"""ende.py ziel breite höhe spp : der BF1 fliegt in den Sonnenuntergang"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from modell import *
ziel,B,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);s=leer();sun=spiel((-.9447,.2083,-.2533));himmel2(s,'kueste',.8,.8);sonne(sun,(1,.56,.26),24,.6);film(s,-.2);w,k,T=modell('bf1',.46);r=rund(sun)
lage(w,r(-46,8),math.radians(-38));ruder(T,-.12,.10);p=r(183,-7,20);kamera(p,p+r(10.5,8.6,10),40)
s.render.image_settings.file_format='PNG';bild(f'{ziel}/ende.png',B,H,SPP)
