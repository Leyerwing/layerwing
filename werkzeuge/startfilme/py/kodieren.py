"""Bildfolge zu Video ohne Ton: blender -b --factory-startup --python kodieren.py -- ordner liste.txt ziel.mp4 codec breite hoehe crf [stufe] [bittiefe] [gop] [fps]
   liste.txt: ein Dateiname je Zeile. codec H264|H265|AV1, stufe BEST|GOOD"""
import bpy,sys,os,time
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
D,LI,Z,CO,B,H,CRF=A[0],A[1],A[2],A[3],int(A[4]),int(A[5]),int(A[6]);ST=A[7] if len(A)>7 else 'BEST';BT=A[8] if len(A)>8 else '10';GOP=int(A[9]) if len(A)>9 else 120;FPS=int(A[10]) if len(A)>10 else 60;t0=time.time()
s=bpy.context.scene;r=s.render;F=[l.strip() for l in open(LI) if l.strip()];n=len(F);r.resolution_x,r.resolution_y,r.resolution_percentage=B,H,100;r.fps=FPS;r.fps_base=1;s.frame_start=1;s.frame_end=n;r.use_sequencer=True;r.use_compositing=False;r.dither_intensity=0 if BT=='10' else .6
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1;s.sequencer_colorspace_settings.name='sRGB'
fehlt=[f for f in F if not os.path.exists(os.path.join(D,f))]
if fehlt:print('FEHLT',fehlt[:5],len(fehlt));sys.exit(3)
se=s.sequence_editor_create();S=se.strips if hasattr(se,'strips') else se.sequences
st=S.new_image(name='b',filepath=os.path.join(D,F[0]),channel=1,frame_start=1,fit_method='STRETCH')
for f in F[1:]:st.elements.append(f)
try:st.colorspace_settings.name='sRGB'
except Exception as e:print('Farbraum',e)
try:st.transform.filter='BOX' if B<st.elements[0].orig_width else 'NEAREST'
except Exception as e:print('Filter',e)
print('Quelle',st.elements[0].orig_width,st.elements[0].orig_height,'Skala',st.transform.scale_x,st.transform.scale_y,st.transform.filter)
im=r.image_settings
if hasattr(im,'media_type'):im.media_type='VIDEO'
im.file_format='FFMPEG';f=r.ffmpeg;f.format='MPEG4';f.codec=CO;im.color_mode='RGB';im.color_depth=BT if CO!='H264' else '8';f.constant_rate_factor='CUSTOM';f.custom_constant_rate_factor=CRF;f.ffmpeg_preset=ST;f.gopsize=GOP;f.use_max_b_frames=True;f.max_b_frames=3;f.audio_codec='NONE'
t=Z[:-4]+'.teil.mp4';r.filepath=t;r.use_file_extension=False;bpy.ops.render.render(animation=True);os.replace(t,Z);print('FERTIG',os.path.basename(Z),n,'Bilder',round(os.path.getsize(Z)/1e6,2),'MB',round(time.time()-t0,1),'s',flush=True)
