import sys,os;HIER=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HIER,os.path.join(HIER,'..')];O=os.path.join(os.environ['BF2'],'')      # BF2 = privater Arbeitsordner außerhalb des Projekts
import sys,json,base64,zlib,numpy as np
sys.dont_write_bytecode=True
import grob
grob.TOL=float(sys.argv[1]) if len(sys.argv)>1 else .25
q0,T=grob.lies(O+'fein/bf2.json');E={}
for n,v,t,e in T:
    if n.endswith('_links') and n not in('Flosse_links','Leitwerksholm_links'):continue
    r=grob.teil(('bf2',n,v,t,e,q0));E[n]=r[1:4]
    if r[4]:print(r[4][:150],flush=True)
H=[];B=[];s=0
for n,*_ in T:
    if n in E:v,f,e=E[n]
    else:
        v,f,e=E[n[:-5]+'rechts'];v=v*[1,-1,1];f=f[:,::-1];f=np.array([list(t[(int(np.argmax(t))+1)%3:])+list(t[:(int(np.argmax(t))+1)%3]) for t in f])
    H.append([n,len(v),len(f),len(e)]);B+=[np.asarray(v).astype('<i2').tobytes(),np.asarray(f).astype('<u2').tobytes(),np.asarray(e).astype('<u2').tobytes()];s+=len(f)
j=json.dumps({'r':1,'h':H,'q':grob.Q,'d':base64.b64encode(zlib.compress(b''.join(B),9)).decode()},ensure_ascii=False,separators=(',',':'));open(O+'grob/bf2.json','w').write(j);print(len(H),s,len(j)//1000,'KB')
