"""Rundumbilder für den Schauraum: Anzeige (AgX, weich) und kleines Lichtbild"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from szene import *
for name,bel in (('felder',-.22),('alpen',-.3),('traeger',-.3),('wueste',-.35),('kueste',-.3)):
    s=leer();himmel2(s,name,.8,.75);film(s,bel);s.cycles.use_denoising=False;c=bpy.data.cameras.new('K');c.type='PANO'
    try:c.panorama_type='EQUIRECTANGULAR'
    except Exception:c.cycles.panorama_type='EQUIRECTANGULAR'
    o=bpy.data.objects.new('K',c);s.collection.objects.link(o);s.camera=o;o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((1,0,0)).to_track_quat('-Z','Y')
    bild(f'pano/{name}-anzeige.png',2048,1024,4)
