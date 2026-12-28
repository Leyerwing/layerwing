"""auslage.py ziel breite spp gedruckt|gekauft : alle Teile des BF1 nebeneinander auf dem Tisch, von oben"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from tisch import *
ziel,B,SPP,was=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
s=leer();studio(s,.20,.08);M=stoffe2(.08);W=M['weiss'];grund()
YC=42      # Bildmitte in mm
if was=='gedruckt':
    MB,MH=890,500
    leg('Fluegel_links',W,LIEGT,(-350,152),0,(5,'X'));leg('Fluegel_Mitte',W,LIEGT,(-184,152));leg('Fluegel_rechts',W,LIEGT,(-18,152),0,(-5,'X'))
    leg('Rumpf_hinten_VLeitwerk',W,LIEGT,(205,152));leg('Rumpf_vorne',W,LIEGT,(385,152),90)
    # Einzelteile in Druckform (Ruder ohne Gelenke, Hörner, Gelenke) aus dem privaten Netz der Druckplatten, siehe startfilme/py/platten.py
    PL=laden('bf1-platten');such=lambda *w:[n for n in PL if any(q in n for q in w)]
    def gruppe(name,teile,ort,dreh=0):
        P,F,z=[],[],0
        for p,f in teile:P.append(p);F.append(f+z);z+=len(p)
        NETZ[name]=(np.vstack(P),np.vstack(F));return leg(name,W,LIEGT,ort,dreh)
    for i,n in enumerate(('Querruder_links','Querruder_rechts')):gruppe(n+'_ganz',[NETZ[n],NETZ[n+'_Leiste']],(-346,-65-i*77),90)
    for i,n in enumerate(('Ruder links','Ruder rechts')):gruppe(n,[PL[q] for q in such(n)],(-192,-66-i*78),90)
    for i,n in enumerate(('Ruderhorn links','Ruderhorn rechts')):gruppe(n,[PL[q] for q in such(n)],(-214+i*44,-105))
    leg('Holmverbinder_rechts',W,SEITE,(-4,-76),0);leg('Holmverbinder_links',W,SEITE,(-4,-130),0)
    leg('Raststift_rechts',W,SEITE,(137,-76),0);leg('Raststift_links',W,SEITE,(137,-130),0);leg('Haube',W,LIEGT,(222,-84));leg('Haubenschieber',W,LIEGT,(222,-141))
    leg('Akkuplatte',W,LIEGT,(320,-103));gruppe('Gelenke',[PL[q] for q in such('Gelenke')],(400,-103),0)
else:
    MB,MH=520,500
    blau=stoff('servo',(.012,.045,.19),.38);alu=stoff('alu',(.62,.62,.64),.26,1);draht=stoff('draht',(.50,.50,.50),.24,1);sw=stoff('schwarz',(.012,.012,.013),.45);gelb=stoff('akku',(.90,.53,.012),.36);rot=stoff('rot',(.45,.012,.008),.35);gold=stoff('gold',(.78,.52,.16),.25,1);weiss=stoff('weissp',(.8,.8,.78),.4);klett=stoff('klett',(.010,.010,.011),.92);gruen=stoff('gruen',(.02,.20,.06),.4);braun=stoff('braun',(.18,.06,.012),.5)
    # Motor A2212
    x,y=-214,216;zyl((x,y),14,8,alu,0);zyl((x,y),13.8,12,stoff('glocke',(.03,.03,.034),.28,.85),8.6);zyl((x,y),12.4,3.4,alu,20.6);zyl((x,y),1.6,12,alu,24)
    for i,c in enumerate((sw,rot,gelb)):rohr([(x+13,y-6+i*6,4),(x+30,y-9+i*9,3),(x+44,y-10+i*10,3)],1.3,c);zyl((x+50,y-10+i*10),1.9,12,gold,1.2,24,0)
    # Regler
    x,y=-48,216;kiste((x,y),(52,26,9),stoff('schrumpf',(.022,.024,.030),.22),2.4)
    for i in (-8,0,8):rohr([(x-25,y+i,5),(x-40,y+i*1.2,3),(x-52,y+i*1.2,3)],1.3,sw)
    rohr([(x+25,y+7,5),(x+40,y+9,3.4),(x+54,y+6,3.4)],1.9,rot);rohr([(x+25,y-7,5),(x+40,y-9,3.4),(x+54,y-6,3.4)],1.9,sw);kiste((x+62,y),(16,16,8),gelb,1.4)
    # Akku 3S
    x,y=138,204;kiste((x,y),(74,36,24),sw,3.2);kiste((x,y),(50,36.5,24.4),gelb,3)
    rohr([(x+36,y+7,16),(x+52,y+8,8),(x+58,y+16,4),(x+52,y+34,4)],1.9,rot);rohr([(x+36,y+1,16),(x+56,y+0,8),(x+64,y+16,4),(x+60,y+34,4)],1.9,sw);kiste((x+56,y+44),(16,16,8),gelb,1.4)
    # Vier Servos
    for i in range(4):
        x,y=-212+i*54,104;kiste((x,y),(22.8,12.2,22.5),blau,.9);kiste((x,y),(32.4,12,2.4),blau,.6,0,15.6);zyl((x+5.4,y),5.8,4,blau,22.5,32);zyl((x+5.4,y),2.4,3,weiss,26,20);kiste((x+5.4,y+8),(4.4,22,1.8),weiss,.6,14,28.6)
        for q,c in enumerate((braun,rot,gelb)):rohr([(x-11,y-2+q*1.3,5),(x-15,y-8+q*1.3,3),(x-14+q*1.3,y-24,2),(x-12+q*1.3,y-42,2)],.6,c)
        kiste((x-11,y-48),(7.6,12,2.6),sw,.5)
    # Empfänger
    x,y=160,78;kiste((x,y),(47,26,15),sw,2);kiste((x-4,y),(26,18,.4),weiss,0,0,15)
    for q in range(4):kiste((x+18.5,y-8+q*5.4),(8,2.6,3),stoff('stifte%d'%q,(.6,.45,.12),.3,1),0,0,15)
    rohr([(x-23,y+8,8),(x-44,y+20,2),(x-62,y+18,1.2)],.6,weiss);rohr([(x-23,y-8,8),(x-42,y-18,2),(x-62,y-22,1.2)],.6,weiss)
    # Luftschraube 6 x 4
    p=propeller(76,stoff('prop',(.018,.018,.02),.3));p.location=(-158*SK,-34*SK,5*SK);p.rotation_mode='XYZ';p.rotation_euler=(math.radians(90),math.radians(90),0)
    # Schrauben M3 x 10
    for i in range(4):
        x,y=-22+i*20,-34;zyl((x,y+4),2.9,3,alu,.2,28,90);zyl((x,y-4),1.5,10,alu,1.4,20,90)
    # Drähte
    for i in range(2):rohr([(96,-18-i*10,1),(236,-18-i*10,1)],.6,draht)
    for i in range(2):rohr([(96,-42-i*10,1),(176,-42-i*10,1)],.5,draht)
    # Klettband, Kleber
    kiste((-158,-114),(100,20,2.6),klett,.6);kiste((-158,-140),(100,20,2.6),klett,.6);kiste((-196,-114),(12,20.4,3.4),stoff('schnalle',(.03,.03,.03),.3),.6)
    x,y=128,-114;zyl((x,y),13,46,weiss,0,40,0);zyl((x+31,y),6,18,stoff('kappe',(.75,.02,.012),.35),7,32,0);zyl((x+44,y),2.2,12,stoff('kappe2',(.75,.02,.012),.35),10.8,24,0)
    x,y=144,-150;zyl((x,y),9,86,stoff('epoxid',(.80,.56,.22),.18),0,40,0);zyl((x+50,y),4,16,sw,5,24,0);zyl((x,y-24),9,86,stoff('haerter',(.78,.78,.74),.18),0,40,0);zyl((x+50,y-24),4,16,sw,5,24,0)
H=int(B*MH/MB);lampe((-4.2,4.6,8.5),(0,0,0),(3.6,3.6),(1,.98,.95),1050);lampe((6,-2,5.5),(0,0,0),(1.6,3.2),(1,.86,.66),260);lampe((-6,-3,4),(0,0,0),(1.4,3),(.78,.87,1),130)
cam=kamera((0,-.0001,26),(0,0,0),50);cam.data.lens=36*26/(MB*SK);cam.rotation_mode='XYZ';cam.rotation_euler=(0,0,0);cam.location=(0,YC*SK,26)
s.cycles.adaptive_threshold=.025;bild(f'{ziel}/{was}.png',B,H,SPP)
