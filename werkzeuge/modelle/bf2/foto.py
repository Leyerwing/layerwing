import sys,os;HIER=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HIER,os.path.join(HIER,'..')];O=os.path.join(os.environ['BF2'],'')      # BF2 = privater Arbeitsordner außerhalb des Projekts
import sys;sys.dont_write_bytecode=True
sys.argv=['x','/tmp']
import pickle,druckteile as dt,trimesh,numpy as np
from bau import P,gegen
T=pickle.load(open(O+'T.pkl','rb'))
for n in('Fluegel_innen_rechts','Fluegel_aussen_rechts','Fluegelende_rechts','Flosse_rechts','Flosse_links','Rumpf_vorne','Rumpf_Mitte','Rumpf_hinten','Haube'):
    m=P[n];m=trimesh.Trimesh(m.vertices,m.faces,process=False);m.merge_vertices();m.update_faces(m.nondegenerate_faces(height=1e-6))
    if n!='Haube':m=dt.glatt(m)[0]
    m=dt.huelle(m,.02 if n.startswith(('Rumpf','Haube')) else .06,300);T[n]=m;print(n,len(m.faces))
    if n.startswith('Fluegel'):T[n[:-6]+'links']=gegen(m)
for s,k in((1,'rechts'),(-1,'links')):
    b=dt.kasten((580.15,s*12,-3.25),(22.8,22.7,12.2));c=dt.kasten((580.15,s*18.4,-3.25),(32,2.4,12.2));T['Servo_'+k]=trimesh.util.concatenate([b,c])
dt.schreibe(T,O+'foto/bf2.json',dt.OHNE)
