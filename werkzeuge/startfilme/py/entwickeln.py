"""Szenenlineare EXR-Bilder entwickeln: Glühen im Linearen, Farbabstimmung, AgX, 16-Bit-PNG oder JPEG.
   blender -b --factory-startup --python entwickeln.py -- quellordner zielordner bilder [stufe] [form]
   bilder: 0-599 oder 0,5,9.  Schleife: UEBER=72 LAENGE=600 blendet Bild 600+i in Bild i über."""
import sys,os,time
HIER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HIER)
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
import bpy
STUFEN={
 'roh':dict(exp=.15,look='AgX - Medium High Contrast',gluehen=0),
 'a':dict(exp=.32,look='AgX - Medium High Contrast',gluehen=.45,schwelle=.9,gr=.8),
 'd':dict(exp=.34,look='AgX - Medium High Contrast',gluehen=.6,schwelle=.7,gr=.88,warm=(1.05,1.,.93)),
 'flug2':dict(exp=.38,look='AgX - High Contrast',gluehen=.32,schwelle=1.0,gr=.8,warm=(1.03,1.,.955),scharf=.08),
 'flug3':dict(exp=.34,look='AgX - Medium High Contrast',gluehen=.32,schwelle=1.0,gr=.8,warm=(1.03,1.,.955),scharf=.14),
 'flug':dict(exp=.30,look='AgX - Medium High Contrast',gluehen=.34,schwelle=1.0,gr=.8,warm=(1.035,1.,.95)),
 'foto':dict(exp=-.06,look='AgX - Medium High Contrast',gluehen=.12,schwelle=1.4,gr=.6,warm=(1.03,1.,.96)),
 'werk':dict(exp=.62,look='AgX - Medium High Contrast',gluehen=.22,schwelle=1.6,gr=.6),
 'duese':dict(exp=.22,look='AgX - High Contrast',gluehen=.42,schwelle=1.1,gr=.7,warm=(1.02,1.,.97)),
 'duese2':dict(exp=.40,look='AgX - Very High Contrast',gluehen=.42,schwelle=1.1,gr=.7,warm=(1.02,1.,.97)),
 'tisch':dict(exp=.25,look='AgX - Medium High Contrast',gluehen=0),
 'b':dict(exp=.45,look='AgX - Punchy',gluehen=.5,schwelle=.9,gr=.85,saett=1.0),
 'c':dict(exp=.35,look='AgX - Medium High Contrast',gluehen=.6,schwelle=.7,gr=.9,saett=1.16),
}
def liste(w):
    o=[]
    for t in w.split(','):
        t,_,s=t.partition(':');a,_,b=t.partition('-');o+=list(range(int(a),int(b or a)+1,int(s or 1)))
    return o
def baum(S,misch=False):
    s=bpy.context.scene;t=bpy.data.node_groups.new('Nach','CompositorNodeTree');s.compositing_node_group=t;N,L=t.nodes,t.links
    t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    A=N.new('CompositorNodeImage');aus=A.outputs['Image'];B=M=None
    if misch:
        B=N.new('CompositorNodeImage');M=N.new('ShaderNodeMix');M.data_type='RGBA';M.clamp_factor=True
        F=[i for i in M.inputs if i.enabled];M.inputs['Factor'].default_value=0
        ein=[i for i in M.inputs if i.type=='RGBA'];L.new(A.outputs['Image'],ein[0]);L.new(B.outputs['Image'],ein[1]);aus=[o for o in M.outputs if o.type=='RGBA'][0]
    if S.get('saett',1)!=1:h=N.new('CompositorNodeHueSat');h.inputs['Saturation'].default_value=S['saett'];L.new(aus,h.inputs['Image']);aus=h.outputs['Image']
    if S.get('warm'):c=N.new('CompositorNodeColorBalance');c.inputs['Type'].default_value='Lift/Gamma/Gain';g_=[i for i in c.inputs if i.name=='Gain' and i.type=='RGBA'][0];g_.default_value=(*S['warm'],1);L.new(aus,c.inputs['Image']);aus=c.outputs['Image']
    if S.get('scharf'):f=N.new('CompositorNodeFilter');f.inputs['Type'].default_value='Diamond Sharpen';f.inputs['Factor'].default_value=S['scharf'];L.new(aus,f.inputs['Image']);aus=f.outputs['Image']
    if S.get('gluehen'):
        g=N.new('CompositorNodeGlare');I=g.inputs;I['Type'].default_value='Bloom';I['Quality'].default_value='High';I['Threshold'].default_value=S['schwelle'];I['Smoothness'].default_value=.5;I['Clamp'].default_value=True;I['Maximum'].default_value=S.get('max',14.);I['Strength'].default_value=S['gluehen'];I['Size'].default_value=S['gr'];I['Tint'].default_value=(1,.86,.68,1);L.new(aus,I['Image']);aus=g.outputs['Image']
    o=N.new('NodeGroupOutput');L.new(aus,o.inputs[0]);return A,B,M
def einrichten(b,h,S,form):
    s=bpy.context.scene;r=s.render
    for o in list(bpy.data.objects):
        if o.type!='CAMERA':bpy.data.objects.remove(o)
    r.resolution_x=b;r.resolution_y=h;r.resolution_percentage=100;r.use_compositing=True;r.use_sequencer=False
    try:r.compositor_device='GPU' if not os.environ.get('CPU') else 'CPU'
    except Exception:pass
    r.engine='BLENDER_WORKBENCH' if os.environ.get('WB') else 'CYCLES';s.cycles.samples=1;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look=S['look'];s.view_settings.exposure=S['exp']
    i=r.image_settings
    if form=='jpg':i.file_format='JPEG';i.quality=96
    else:i.file_format='PNG';i.color_mode='RGB';i.color_depth='16';i.compression=10
    return s
def main():
    q,z,w=arg[0],arg[1],liste(arg[2]);S=STUFEN[arg[3] if len(arg)>3 else 'a'];form=arg[4] if len(arg)>4 else 'png16';os.makedirs(z,exist_ok=True)
    U=int(os.environ.get('UEBER','0'));T=int(os.environ.get('LAENGE','600'));e=bpy.data.images.load(os.path.join(q,f'{w[0]:04d}.exr'));b,h=e.size[:];s=einrichten(b,h,S,form);A,B,M=baum(S,U>0);t0=time.time();n=0
    def bild(i):
        f=os.path.join(q,f'{i:04d}.exr');im=bpy.data.images.load(f);im.colorspace_settings.name='Linear Rec.709';return im
    bpy.data.images.remove(e)
    for i in w:
        f=os.path.join(z,f'{i:04d}.{"jpg" if form=="jpg" else "png"}')
        if os.path.exists(f) and os.path.getsize(f)>4000:continue
        alt={x.image.name for x in (A,B) if x and x.image};A.image=bild(i)
        if B:
            fak=0.
            if i<U:x=(i+.5)/U;fak=1-x*x*(3-2*x);B.image=bild(T+i)
            else:B.image=A.image
            M.inputs['Factor'].default_value=fak
        for a in alt:
            a=bpy.data.images.get(a)
            if a and a not in (A.image,B and B.image):bpy.data.images.remove(a)
        t=os.path.join(z,'t'+os.path.basename(f));s.render.filepath=t;bpy.ops.render.render(write_still=True);os.replace(t,f);n+=1
        if n%25==0 or n<4:print('BILD',i,round((time.time()-t0)/n,2),flush=True)
    print('FERTIG',n,round(time.time()-t0,1),flush=True)
main()
