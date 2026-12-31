import sys,os;HIER=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HIER,os.path.join(HIER,'..')];O=os.path.join(os.environ['BF2'],'')      # BF2 = privater Arbeitsordner außerhalb des Projekts

sys.argv=['x','/tmp']
import re,time,druckteile as dt,trimesh
from bau import P,gegen
dt.OHNE=('Motor',);dt.FEST=re.compile(r'^(Rumpf_|Haube$|Fluegel|Flosse|Servodeckel)')
G={'Rumpf':.02,'Haube':.03}
T={}
for n,m in P.items():
    if n.endswith('_links') and n!='Flosse_links' and 'Leitwerksholm' not in n:continue
    if n=='Motor':T[n]=m;continue
    t=time.time();m=trimesh.Trimesh(m.vertices,m.faces,process=False);m.merge_vertices();m.update_faces(m.nondegenerate_faces(height=1e-6));m=trimesh.Trimesh(m.vertices,m.faces[:,::-1],process=False) if m.volume<0 else m;F=len(m.faces)
    if F>1000 and n.startswith(('Rumpf','Fluegel','Flosse','Querruder')):m=dt.glatt(m)[0]
    if F<300:T[n]=m
    else:T[n]=dt.genug(dt.huelle(m,.02 if n.startswith(('Rumpf','Haube')) else .06,200),.06)
    print(n,F,'->',len(T[n].faces),round(time.time()-t,1),flush=True)
for n in list(T):
    if n.endswith('_rechts') and n[:-6]+'links' not in T:T[n[:-6]+'links']=gegen(T[n])
import pickle;pickle.dump(T,open(O+'T.pkl','wb'))
T=dt.einruecken(dt.fugen_zu(dt.stoesse(T)))
import os;os.makedirs(O+'fein',exist_ok=True)
dt.schreibe(T,O+'fein/bf2.json',dt.OHNE)
