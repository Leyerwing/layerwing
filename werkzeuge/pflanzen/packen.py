"""gerechnete Felder verkleinern und als npz packen: blender -b --factory-startup --python packen.py -- ordner ziel.npz"""
import bpy,sys,os,numpy as np
a=sys.argv[sys.argv.index('--')+1:];q=a[0];o={};teil=int(a[2]) if len(a)>2 else 2
def lade(f):
    im=bpy.data.images.load(os.path.join(q,f));im.colorspace_settings.name='Non-Color';b,h=im.size;p=np.empty(b*h*4,'f');im.pixels.foreach_get(p);bpy.data.images.remove(im);p=p.reshape(h,b,4)[::-1]
    if teil>1:p=p.reshape(h//teil,teil,b//teil,teil,4).mean((1,3))
    return p
for f in sorted(os.listdir(q)):
    if f.endswith('_f.exr'):
        n=f[:-6];p=lade(f);al=np.clip(p[...,3:],0,1);c=np.clip(p[...,:3]/np.maximum(al,1e-3),0,1);o[n+'_f']=np.round(np.concatenate([np.sqrt(c),al],-1)*255).astype('u1')
        if os.path.exists(os.path.join(q,n+'_n.exr')):p=lade(n+'_n.exr');al=np.clip(p[...,3:],0,1);o[n+'_n']=np.round(np.clip(p[...,:3]/np.maximum(al,1e-3),0,1)*255).astype('u1')
        if os.path.exists(os.path.join(q,n+'_h.exr')):p=lade(n+'_h.exr');o[n+'_h']=p[...,0].astype('f2')
np.savez_compressed(a[1],**o);print('GEPACKT',len(o),os.path.getsize(a[1])//1024,'KB',flush=True)
