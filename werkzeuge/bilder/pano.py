"""Rundumbild (Würfel, HDR) aus dem Spiel: pano.py name platz x y z [größe]   -> pano/name-<face>.npy (float32, linear) + Vorschau"""
import asyncio,sys,base64,numpy as np,cv2
from playwright.async_api import async_playwright
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
name,platz=sys.argv[1],sys.argv[2];x,y,z=map(float,sys.argv[3:6]);N=int(sys.argv[6]) if len(sys.argv)>6 else 1024
FACES={'px':((1,0,0),(0,1,0)),'nx':((-1,0,0),(0,1,0)),'py':((0,1,0),(0,0,1)),'ny':((0,-1,0),(0,0,-1)),'pz':((0,0,1),(0,1,0)),'nz':((0,0,-1),(0,1,0))}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome',args=ARGS);pg=await b.new_page(viewport={'width':N,'height':N});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        await pg.add_init_script("try{localStorage.setItem('lw-fliegen-name','Film')}catch(e){}")
        await pg.goto(f'http://localhost:8803/fliegen.html?platz={platz}&modell=bf1');await pg.wait_for_function("window.__flug&&window.__flug.plane",timeout=180000);await asyncio.sleep(.5)
        await pg.evaluate("""()=>{window.requestAnimationFrame=()=>0;const F=__flug,S=F.S,T=THREE;F.QL.off=true;F.QL.base=1;F.renderer.setPixelRatio(1);window.dispatchEvent(new Event('resize'));document.getElementById('b-go').click();F.snapCam();F.scene.userData.mark.material.visible=false;
          for(let i=0;i<20;i++){const a=F.POST.render,b=F.renderer.render,c=F.SHD.update;F.POST.render=()=>{};F.renderer.render=()=>{};F.SHD.update=()=>{};try{F.run(1/30)}finally{F.POST.render=a;F.renderer.render=b;F.SHD.update=c}}
          S.pos.set(0,-900,0);F.plane.fit.parent.visible=false;F.plane.fit.visible=false;
          const W=F.renderer.domElement.width,H=F.renderer.domElement.height;window.OUT=new T.WebGLRenderTarget(W,H,{minFilter:T.NearestFilter,magFilter:T.NearestFilter,type:T.UnsignedByteType,format:T.RGBAFormat,depthBuffer:false});
          window.QM=new T.ShaderMaterial({uniforms:{t:{value:null}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.0,1.0);}',fragmentShader:'uniform sampler2D t;varying vec2 v;void main(){vec3 c=max(texture2D(t,v).rgb,vec3(0.0));float m=max(c.r,max(c.g,c.b));if(m<1e-6){gl_FragColor=vec4(0.0);return;}float e=ceil(log2(m)*1.0+0.0001);gl_FragColor=vec4(c/exp2(e),(e+128.0)/255.0);}',depthTest:false,depthWrite:false});
          window.QS=new T.Scene();QS.add(new T.Mesh(new T.PlaneGeometry(2,2),QM));window.QC=new T.OrthographicCamera(-1,1,1,-1,0,1)}""")
        print('sonne',await pg.evaluate("[__flug.SUN.x,__flug.SUN.y,__flug.SUN.z]"),'boden',await pg.evaluate(f"__flug.ground({x},{z})"),'gr',await pg.evaluate("[__flug.renderer.domElement.width,__flug.renderer.domElement.height]"))
        for f,(d,u) in FACES.items():
            s=await pg.evaluate("""([p,d,u])=>{const F=__flug,T=THREE,c=F.cam;
              const la=c.lookAt;c.lookAt=function(){c.up.set(...u);la.call(c,p[0]+d[0],p[1]+d[1],p[2]+d[2])};
              F.view(p,[p[0]+d[0],p[1]+d[1],p[2]+d[2]],90);c.lookAt=la;
              const R=F.renderer;QM.uniforms.t.value=F.POST.rt.texture;R.setRenderTarget(OUT);R.render(QS,QC);const w=OUT.width,h=OUT.height,a=new Uint8Array(w*h*4);R.readRenderTargetPixels(OUT,0,0,w,h,a);R.setRenderTarget(null);
              let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode.apply(null,a.subarray(i,i+32768));return btoa(s)}""",[[x,y,z],d,u])
            a=np.frombuffer(base64.b64decode(s),np.uint8).reshape(N,N,4)[::-1].astype(np.float32);e=a[...,3]-128
            c=a[...,:3]/255*np.exp2(e)[...,None];c[a[...,3]==0]=0;np.save(f'pano/{name}-{f}.npy',c.astype(np.float16));print(f,c.max(),c.mean())
        print('errs',errs[:3]);await b.close()
    # Rundumbild zusammensetzen
    W=2048;H=1024;F={f:np.load(f'pano/{name}-{f}.npy').astype(np.float32) for f in FACES}
    lon=(np.arange(W)+.5)/W*2*np.pi-np.pi;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;lo,la=np.meshgrid(lon,lat)
    D=np.stack([np.cos(la)*np.sin(lo),np.sin(la),-np.cos(la)*np.cos(lo)],-1).astype(np.float32)   # Mitte = -z
    out=np.zeros((H,W,3),np.float32);best=np.full((H,W),-1.,np.float32)
    for f,(d,u) in FACES.items():
        d=np.array(d,np.float32);u=np.array(u,np.float32);r=np.cross(d,u);dz=D@d;m=dz>.57
        px=(D@r)/np.maximum(dz,1e-6);py=(D@u)/np.maximum(dz,1e-6);ok=(dz>0)&(np.abs(px)<=1.0005)&(np.abs(py)<=1.0005)
        mx=((px+1)/2*N-.5).astype(np.float32);my=((1-py)/2*N-.5).astype(np.float32)
        s=cv2.remap(F[f],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);out[ok]=s[ok]
    np.save(f'pano/{name}.npy',out.astype(np.float16));cv2.imwrite(f'pano/{name}.hdr',out[...,::-1])
    t=out*np.array([1.05,1,.9],np.float32);t=np.where(t>.6,.6+.4*((t-.6)/.4)/(1+(t-.6)/.4),t);t=np.clip(t,0,1);t=np.where(t<=.0031308,t*12.92,1.055*t**.41667-.055);t=t+(t*t*(3-2*t)-t)*.34
    cv2.imwrite(f'pano/{name}.jpg',(t[...,::-1]*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
asyncio.run(main())
