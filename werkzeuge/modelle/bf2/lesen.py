import sys,os;HIER=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HIER,os.path.join(HIER,'..')];O=os.path.join(os.environ['BF2'],'')      # BF2 = privater Arbeitsordner außerhalb des Projekts
import re,numpy as np,trimesh,pickle,xml.etree.ElementTree as ET
R=O+'3mf/';ns='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
def tr(s):
    M=np.eye(4)
    if s:
        a=np.array(s.split(),float).reshape(4,3);M[:3,:3]=a[:3].T;M[:3,3]=a[3]
    return M
root=ET.parse(R+'3D/3dmodel.model').getroot()
cfg=ET.parse(R+'Metadata/model_settings.config').getroot()
names={}
for o in cfg.findall('object'):
    nm=[m.get('value') for m in o.findall('metadata') if m.get('key')=='name'][0]
    parts={}
    for p in o.findall('part'):
        parts[p.get('id')]=(p.get('subtype'),[m.get('value') for m in p.findall('metadata') if m.get('key')=='name'][0])
    names[o.get('id')]=(nm,parts)
cache={}
def load(path):
    if path not in cache:
        d={}
        for o in ET.parse(R+path.lstrip('/')).getroot().iter(ns+'object'):
            me=o.find(ns+'mesh')
            if me is None: continue
            v=np.array([[float(x.get(k)) for k in 'xyz'] for x in me.iter(ns+'vertex')]);f=np.array([[int(t.get(k)) for k in('v1','v2','v3')] for t in me.iter(ns+'triangle')])
            d[o.get('id')]=(v,f)
        cache[path]=d
    return cache[path]
items={i.get('objectid'):tr(i.get('transform')) for i in root.iter(ns+'item')}
OUT={}
for o in root.iter(ns+'object'):
    oid=o.get('id')
    if o.find(ns+'components') is None: continue
    nm,parts=names.get(oid,('?',{}))
    for c in o.find(ns+'components'):
        v,f=load(c.get(P+'path'))[c.get('objectid')]
        M=items.get(oid,np.eye(4))@tr(c.get('transform'))
        st=parts.get(c.get('objectid'),('?','?'))
        if st[0]!='normal_part': continue
        if nm in OUT: nm=nm+' #'+c.get('objectid')
        w=v@M[:3,:3].T+M[:3,3]
        OUT[nm]=(v,f,M,w)
        e=v.max(0)-v.min(0)
        print(f'{nm[:44]:44} F={len(f):7d} v0={np.round(v.min(0),1)} v1={np.round(v.max(0),1)} Größe={np.round(e,1)}')
pickle.dump(OUT,open(O+'teile.pkl','wb'))
