"""BF2 aus der Konstruktion übernehmen (nur privat). Web-Achsen in mm: x nach hinten, y nach rechts, z nach oben; x=0 Motorspant, z=0 Motorachse
   Gebraucht werden im privaten Ordner BF2: bau.pkl (alle Druckteile an ihrem Platz, z=15 ist die Motorachse) und horn.npz (Ruderhorn am Leitwerk, rechts und links)"""
import sys,os;HIER=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HIER,os.path.join(HIER,'..')];O=os.path.join(os.environ['BF2'],'')      # BF2 = privater Arbeitsordner außerhalb des Projekts
import pickle,json,base64,zlib,numpy as np,trimesh
B=pickle.load(open(O+'bau.pkl','rb'));Z=np.load(O+'horn.npz')
NAME={'Rumpf_vorne':'Rumpf_vorne','Rumpf_mitte':'Rumpf_Mitte','Rumpf_hinten':'Rumpf_hinten','Fluegel_innen':'Fluegel_innen','Fluegel_aussen':'Fluegel_aussen','Fluegelende':'Fluegelende','Flosse':'Flosse','Ruder':'Ruder','Ruderhorn':'Ruderhorn','Ruderleiste':'Scharnier_heck','Querruder':'Querruder','Leiste':'Scharnier_quer',
      'Haube':'Haube','Haubenschieber':'Haubenschieber','Akkuplatte':'Akkuplatte','Verbinder_mitte':'Holmverbinder_Mitte','Verbinder_aussen':'Holmverbinder','Stift_mitte':'Passstift_Mitte','Stift_aussen':'Passstift_innen','Stift_Ende1':'Passstift_aussen_v','Stift_Ende2':'Passstift_aussen_h','Servodeckel':'Servodeckel','Holm':'Leitwerksholm'}
for q in 'RL':B['Ruderhorn_'+q]=(Z['v'+q],Z['f'+q])
netz=lambda v,f:trimesh.Trimesh(np.asarray(v,float)-[0,0,15.],np.asarray(f,int),process=False)
gegen=lambda m:trimesh.Trimesh(m.vertices*[1,-1,1],m.faces[:,::-1],process=False)
P={}
for a,b in NAME.items():
    if a in B:P[b]=netz(*B[a][:2]);continue
    for q,s in(('R','_rechts'),('L','_links')):P[b+s]=netz(*B[a+'_'+q][:2])
# der Motor ist derselbe wie beim BF1 und liegt direkt am Rumpf an
X=json.load(open(os.path.join(HIER,'..','..','..','data','bf1.json')));b_=zlib.decompress(base64.b64decode(X['d']));at=0
for n,nv,nt,ne in X['h']:
    v_=np.frombuffer(b_,'<i2',nv*3,at).reshape(-1,3)*X['q'];at+=nv*6;t_=np.frombuffer(b_,'<u2',nt*3,at).reshape(-1,3).astype(int);at+=nt*6+ne*4
    if n=='Motor_A2212':P['Motor']=trimesh.Trimesh(v_,t_,process=False)
if __name__=='__main__':
    for n,m in P.items():print(n,len(m.faces),np.round(m.bounds,1).tolist())
