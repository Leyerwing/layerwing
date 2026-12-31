/* LayerWing Schauraum: die sieben Modelle in Echtzeit, aus den Netzen der Konstruktion.
   Die Seite lädt diese Datei erst, wenn jemand „In 3D“ antippt. Das Licht stammt aus den Rundumbildern des Flugspiels, der Hintergrund wird gezeichnet und ist deshalb immer scharf.
   Die Sonne steht fest, das Flugzeug fliegt eine weite Kurve. Steht sie hinter den Flügeln, scheint sie durch die dünne Wand und zeigt das Gitter.
   Benutzung: const S=LWSchau(canvas,{an,teil,fehler}); await S.zeige('bf1'); S.zerlege(0..1); S.farbe('#hex','#hex'); S.an(true|false) */
(function(){
'use strict';
const T=window.THREE;
window.LWSchau=function(canvas,opt){
  opt=opt||{};
  const coarse=!!(window.matchMedia&&matchMedia('(pointer:coarse)').matches),reduce=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
  const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance'});
  renderer.outputEncoding=T.sRGBEncoding;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
  /* Belichtung wie in den Fotos: AgX-Kurve mit kräftigem Kontrast */
  T.ShaderChunk.tonemapping_pars_fragment=T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',`
vec3 CustomToneMapping(vec3 c){
  c*=toneMappingExposure;
  c=mat3(0.6274,0.0691,0.0164,0.3293,0.9195,0.0880,0.0433,0.0113,0.8956)*c;
  c=mat3(0.856627153315983,0.137318972929847,0.11189821299995,0.0951212405381588,0.761241990602591,0.0767994186031903,0.0482516061458583,0.101439036467562,0.811302368396859)*c;
  c=clamp((log2(max(c,1e-10))+12.47393)/16.500009,0.0,1.0);vec3 x2=c*c,x4=x2*x2;
  c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+0.4298*x2+0.1191*c-0.00232;
  c=pow(max(c,0.0),vec3(1.32));float l=dot(c,vec3(0.2126,0.7152,0.0722));c=l+1.36*(c-l);
  c=mat3(1.1271005818144368,-0.1413297634984383,-0.14132976349843826,-0.11060664309660323,1.157823702216272,-0.11060664309660294,-0.016493938717834573,-0.016493938717834257,1.2519364065950405)*c;
  c=pow(max(c,0.0),vec3(2.2));
  return clamp(mat3(1.6605,-0.1246,-0.0182,-0.5876,1.1329,-0.1006,-0.0728,-0.0083,1.1187)*c,0.0,1.0);
}`);
  renderer.toneMapping=T.CustomToneMapping;renderer.toneMappingExposure=1;
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(30,1,.1,80);
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;

  /* ---- Licht und Himmel ---- */
  const ORTE={ felder:{sun:[-.8106,.2001,-.5504],farbe:[1,.6,.31],kraft:5.6,bel:1.02},alpen:{sun:[.0846,.2334,.9687],farbe:[1,.62,.34],kraft:5.2,bel:1.05},
    traeger:{sun:[-.9391,.1998,-.2797],farbe:[1,.62,.34],kraft:5.0,bel:1},wueste:{sun:[.3303,.2588,.9077],farbe:[1,.62,.34],kraft:5.0,bel:1},kueste:{sun:[-.9447,.2083,-.2533],farbe:[1,.6,.32],kraft:5.4,bel:1.04} };
  const sun=new T.DirectionalLight(0xffffff,1);scene.add(sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;
  {const c=sun.shadow.camera;c.left=c.bottom=-5.5;c.right=c.top=5.5;c.near=1;c.far=30}
  const U={uS:{value:new T.Vector3(0,1,0)},uL:{value:new T.Color()},uD:{value:.17}};
  /* Hintergrund ohne Bilddatei, deshalb in jeder Größe scharf: Abendhimmel als Verlauf, darunter eine Fläche mit Linien. Ein Kästchen ist eine Druckplatte, 256 mm */
  const sky=new T.Mesh(new T.SphereGeometry(50,32,20),new T.ShaderMaterial({uniforms:{uK:{value:new T.Vector3()},uSo:{value:new T.Vector3(0,.2,-1)},uG:{value:2.5},uH:{value:3},uO:{value:0}},side:T.BackSide,depthWrite:false,depthTest:false,extensions:{derivatives:true},
    vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.0);}',
    fragmentShader:`uniform vec3 uK,uSo;uniform float uG,uH,uO;varying vec3 d;
     float linie(vec2 p,float b){vec2 q=p/uG,w=fwidth(q),a=abs(fract(q-0.5)-0.5);vec2 l=1.0-smoothstep(w*b*0.5,w*(b*0.5+1.0),a);l*=1.0-smoothstep(vec2(0.10),vec2(0.42),w);return max(l.x,l.y);}
     void main(){vec3 n=normalize(d),so=normalize(uSo);float az=max(dot(normalize(n.xz),normalize(so.xz)),0.0),g=pow(az,3.0),h=max(n.y,0.0);
      vec3 rand=mix(vec3(0.545,0.520,0.505),vec3(0.900,0.735,0.560),g),oben=mix(vec3(0.330,0.375,0.440),vec3(0.420,0.430,0.460),g);
      vec3 c=mix(rand,oben,1.0-exp(-h*3.1));c+=vec3(1.0,0.86,0.62)*(0.20*pow(max(dot(n,so),0.0),22.0)+0.42*pow(max(dot(n,so),0.0),380.0));
      if(n.y<0.0){float t=(uK.y+uH)/-n.y;vec2 p=uK.xz+n.xz*t;float e=length(p),f=1.0-exp(-e*0.030);
       vec3 bo=mix(vec3(0.150,0.152,0.138),vec3(0.300,0.250,0.190),g*0.55*smoothstep(0.0,40.0,e));bo*=1.0-0.42*exp(-e*e/(uH*uH*1.6))*(0.35+0.65*uO);
       bo+=linie(p,1.0)*mix(vec3(0.105,0.104,0.092),vec3(0.20,0.16,0.11),g*0.5);c=mix(bo,c,f*smoothstep(0.0,1.0,f));}
      c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-0.5)/255.0;gl_FragColor=vec4(c,1.0);}`}));
  const auf=new T.HemisphereLight(0xDCE6F5,0xB9A98C,0);scene.add(auf);
  sky.frustumCulled=false;sky.renderOrder=-9;scene.add(sky);
  const bild=u=>new Promise((ok,no)=>{const i=new Image();i.decoding='async';i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u});
  const pm=new T.PMREMGenerator(renderer);
  /* kleines Lichtbild (Wurzelkodierung, bis Helligkeit 8) für die Spiegelungen */
  async function ort(n){
    const O=ORTE[n];if(O.env)return O;
    const b=await bild('/images/rundum/'+n+'-licht.webp');
    const c=document.createElement('canvas');c.width=b.width;c.height=b.height;const g=c.getContext('2d');g.drawImage(b,0,0);const p=g.getImageData(0,0,c.width,c.height).data,N=c.width*c.height,h=!!T.DataUtils,f=h?new Uint16Array(N*4):new Float32Array(N*4);
    for(let i=0;i<N*4;i++){const v=(i&3)===3?1:Math.pow(p[i]/255,2)*8;f[i]=h?T.DataUtils.toHalfFloat(v):v}
    const d=new T.DataTexture(f,c.width,c.height,T.RGBAFormat,h?T.HalfFloatType:T.FloatType);d.mapping=T.EquirectangularReflectionMapping;d.minFilter=d.magFilter=h?T.LinearFilter:T.NearestFilter;d.flipY=true;d.needsUpdate=true;
    O.env=pm.fromEquirectangular(d).texture;d.dispose();return O;
  }

  /* ---- Werkstoffe ---- */
  const std=(o,duenn)=>{const m=new T.MeshStandardMaterial(Object.assign({roughness:.42,metalness:0,envMapIntensity:.8,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1},o));
    const heck=duenn<0;if(duenn){m.extensions={derivatives:true};m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,{uG:{value:Math.abs(duenn)}});
      s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vMod;').replace('#include <begin_vertex>','#include <begin_vertex>\nvMod=position;');
      /* Licht von hinten: Farbe des Filaments, warm gefärbt, unterbrochen von den Linien des Gitters */
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vMod;uniform vec3 uS,uL;uniform float uD,uG;')
       .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
        {float qs=vMod.y+vMod.z;vec2 q=vec2(vMod.x+qs,vMod.x-qs)/uG,d=abs(fract(q)-0.5)*uG,w=fwidth(q)*uG;d=uG*0.5-d;vec2 l=1.0-smoothstep(vec2(0.7),vec2(1.5)+w,d);
         float g=1.0-0.74*max(l.x,l.y)*(1.0-smoothstep(6.0,18.0,max(w.x,w.y)));vec3 S=normalize((viewMatrix*vec4(uS,0.0)).xyz);float b=max(dot(-normal,S),0.0);
         ${heck?'g*=smoothstep(14.0,24.0,abs(vMod.y))*step(372.0,vMod.x);':''}reflectedLight.directDiffuse+=sqrt(diffuseColor.rgb)*diffuseColor.rgb*vec3(1.0,0.84,0.6)*uL*(b*uD*g+0.004*g);reflectedLight.directSpecular*=0.1;}`)};m.customProgramCacheKey=()=>heck?'heck':'duenn'}
    /* gedrucktes PLA glänzt durch die Schichtlinien nur schwach, sonst wäscht die tiefe Sonne kräftige Farben aus */
    else if(!m.metalness){m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.directSpecular*=0.1;')};m.customProgramCacheKey=()=>'matt'}
    return m};
  const M_={rumpf:std({color:0xD6D6CF}),haut:std({color:0xD6D6CF},42),heck:std({color:0xD6D6CF},-28),ruder:std({color:0xF08F04},28),motor:std({color:0x1b1b1d,roughness:.34,metalness:.8}),dunkel:std({color:0x101012,roughness:.4}),servo:std({color:0x0a1a3c,roughness:.42}),arm:std({color:0xd8d8d8,roughness:.5}),draht:std({color:0x9a9da2,roughness:.3,metalness:.9}),
    kante:new T.LineBasicMaterial({color:0x000000,transparent:true,opacity:.17})};
  const lin=h=>new T.Color(h).convertSRGBToLinear();
  const HELLE=[M_.rumpf,M_.haut,M_.ruder,M_.heck],hell=HELLE.map(m=>{const c=m.clone();c.onBeforeCompile=m.onBeforeCompile;c.customProgramCacheKey=m.customProgramCacheKey;c.extensions=m.extensions;c.emissive=lin('#F4C61F');c.emissiveIntensity=.34;return c});

  /* ---- Luftschrauben ---- */
  function makeProp(r,x,withSpinner,blades){
    const f=r/80,prop=new T.Group();prop.position.set(x,0,0);
    if(withSpinner){const spin=new T.ConeGeometry(14,30,32);spin.rotateZ(Math.PI/2);const m=new T.Mesh(spin,M_.dunkel);m.position.x=-15;prop.add(m)}
    const N=blades||2;
    for(let i=0;i<N;i++){
      const sh=new T.Shape();sh.moveTo(6*f,-8*f);sh.bezierCurveTo(26*f,-11*f,58*f,-9*f,76*f,-3.5*f);sh.quadraticCurveTo(80*f,0,76*f,3.5*f);sh.bezierCurveTo(56*f,6*f,26*f,8*f,6*f,8*f);sh.closePath();
      const g=new T.ExtrudeGeometry(sh,{depth:2.4*Math.sqrt(f),bevelEnabled:false,curveSegments:10});g.translate(0,0,-1.2*Math.sqrt(f));g.applyMatrix4(new T.Matrix4().set(0,0,1,0, 1,0,0,0, 0,1,0,0, 0,0,0,1));
      const b=new T.Mesh(g,M_.dunkel);b.rotation.y=.32;const h=new T.Group();h.rotation.x=i*2*Math.PI/N;h.add(b);prop.add(h)}
    const disc=new T.Mesh(new T.CircleGeometry(r-2*f,48),new T.MeshBasicMaterial({color:0x2a2622,transparent:true,opacity:.16,depthWrite:false,side:T.DoubleSide}));disc.rotation.y=Math.PI/2;disc.position.x=x;
    const g=new T.Group();g.add(prop);g.add(disc);return {group:g,prop,disc};
  }
  function makeTwin(r,x,y,z,blades){
    const a=makeProp(r,x,false,blades),b=makeProp(r,x,false,blades);a.group.position.set(0,y,z);b.group.position.set(0,-y,z);b.disc.material=a.disc.material;
    return {group:a.group,prop:{rotation:{get x(){return a.prop.rotation.x},set x(v){a.prop.rotation.x=v;b.prop.rotation.x=-v}},set visible(v){a.prop.visible=b.prop.visible=v}},disc:a.disc,more:[['Prop_L',b.group]]};
  }
  const C5=Math.cos(5*Math.PI/180),S5=Math.sin(5*Math.PI/180);
  const ORT_VON={bf2:'felder',bf1:'felder',vektor64:'alpen',busch:'alpen',f2:'traeger',c160:'wueste',vl3:'kueste'};
  const MODELS=[
    {id:'bf2',name:'BF2',     S:.0058,pivot:[323,10],
     OFF:{Rumpf_vorne:[-70,0,0,.05],Keilscheibe:[-115,0,0,.1],Motor:[-165,0,0,.08],Prop:[-250,0,0,0],Haube:[-70,0,115,.05],Haubenschieber:[10,0,115,.1],Akkuplatte:[-70,0,62,.1],
      Rumpf_Mitte:[0,0,0,0],Rumpf_hinten:[80,0,0,.05],Leitwerksholm_rechts:[80,57,44,.12],Leitwerksholm_links:[80,-57,44,.12],
      Flosse_rechts:[80,120,94,.1],Flosse_links:[80,-120,94,.1],Ruder_rechts:[155,120,94,.18],Ruder_links:[155,-120,94,.18],
      Scharnier_heck_rechts:[118,120,94,.2],Scharnier_heck_links:[118,-120,94,.2],Ruderhorn_rechts:[155,137,60,.24],Ruderhorn_links:[155,-137,60,.24],
      Holmverbinder_Mitte:[0,0,150,.12],Passstift_Mitte:[0,0,150,.16],Fluegel_innen_rechts:[0,100,150,.06],Fluegel_innen_links:[0,-100,150,.06],
      Holmverbinder_rechts:[0,160,150,.14],Holmverbinder_links:[0,-160,150,.14],Passstift_innen_rechts:[0,160,150,.18],Passstift_innen_links:[0,-160,150,.18],
      Fluegel_aussen_rechts:[0,220,150,.1],Fluegel_aussen_links:[0,-220,150,.1],Servodeckel_rechts:[0,220,95,.2],Servodeckel_links:[0,-220,95,.2],
      Passstift_aussen_v_rechts:[0,245,150,.2],Passstift_aussen_h_rechts:[0,245,150,.2],Passstift_aussen_v_links:[0,-245,150,.2],Passstift_aussen_h_links:[0,-245,150,.2],
      Fluegelende_rechts:[0,270,150,.14],Fluegelende_links:[0,-270,150,.14],
      Querruder_rechts:[85,220,150,.18],Querruder_links:[85,-220,150,.18],Scharnier_quer_rechts:[45,220,150,.2],Scharnier_quer_links:[45,-220,150,.2]},
     /* Ruderachsen wie beim BF1: Mitte der gedruckten Scharniere */
     HINGE:{Querruder_rechts:[[403.35,392.9,52.21],[.0003,.9966,.0823]],Querruder_links:[[403.35,-392.9,52.21],[.0003,-.9966,.0823]],
      Ruder_rechts:[[710.75,98.21,73.78],[0,.7877,.6161]],Ruder_links:[[710.75,-98.21,73.78],[0,-.7877,.6161]],
      /* die Ruderhörner am Leitwerk sind eigene Teile und gehen mit dem Ruder mit */
      Ruderhorn_rechts:[[710.75,98.21,73.78],[0,.7877,.6161]],Ruderhorn_links:[[710.75,-98.21,73.78],[0,-.7877,.6161]]},
     CTL:/^(Querruder|Ruder|Ruderhorn)_/, MAT:{Motor:'motor',Scharnier_quer_rechts:'ruder',Scharnier_quer_links:'ruder',Scharnier_heck_rechts:'ruder',Scharnier_heck_links:'ruder',Keilscheibe:'dark'},
     prop:()=>makeProp(80,-39,true), propCenter:[-47,0,0],
     controls:(set,r)=>{set('Querruder_rechts',-r.da);set('Querruder_links',-r.da);for(const n of ['Ruder','Ruderhorn']){set(n+'_rechts',-(r.de+r.dr));set(n+'_links',r.de-r.dr)}},
     SERVOS:[
      {host:'Fluegel_aussen_rechts',ctl:'Querruder_rechts',c:[342.25,367.3,50.81],s:[22.8,28.5,12.2],a:[0,1,0],S:[347.75,381.6,50.81],d:[0,0,-1],r:14,H:[407.85,387.46,36.64]},
      {host:'Fluegel_aussen_links',ctl:'Querruder_links',c:[342.25,-367.3,50.81],s:[22.8,28.5,12.2],a:[0,-1,0],S:[347.75,-381.6,50.81],d:[0,0,-1],r:14,H:[407.85,-387.46,36.64]},
      {host:'Rumpf_hinten',ctl:'Ruder_rechts',c:[580.15,12,-3.25],s:[22.8,22.7,12.2],a:[0,1,0],S:[585.55,23.35,-3.25],d:[0,0,1],r:12,g:4,H:[711.1,32.17,9.45]},
      {host:'Rumpf_hinten',ctl:'Ruder_links',c:[580.15,-12,-3.25],s:[22.8,22.7,12.2],a:[0,-1,0],S:[585.55,-23.35,-3.25],d:[0,0,1],r:12,g:4,H:[711.1,-32.17,9.45]}]},
    {id:'bf1',name:'BF1',     S:.0082,pivot:[173,35],
     OFF:{Rumpf_vorne:[0,0,0,0],Motor_A2212:[-75,0,0,.04],Prop:[-150,0,0,0],Haube:[0,0,104,0],Haubenschieber:[42,0,104,.05],Akkuplatte:[0,0,66,.03],
      Rumpf_hinten_VLeitwerk:[105,0,0,.08],Ruder_rechts:[165,38,32,.16],Ruder_links:[165,-38,32,.16],
      Fluegel_Mitte:[0,0,135,.06],Holmverbinder_rechts:[-80,0,140,.12],Holmverbinder_links:[-80,0,140,.12],Raststift_rechts:[-150,0,140,.14],Raststift_links:[-150,0,140,.14],
      Fluegel_rechts:[0,135,135,.1],Fluegel_links:[0,-135,135,.1],Querruder_rechts:[58,135,135,.18],Querruder_links:[58,-135,135,.18],
      /* die Scharniere hängen fertig gedruckt an den Rudern, im Flug sitzt ihre vordere Hälfte fest im Flügel und im Leitwerk */
      Scharnier_quer_rechts:[58,135,135,.18],Scharnier_quer_links:[58,-135,135,.18],Scharnier_heck_rechts:[165,38,32,.16],Scharnier_heck_links:[165,-38,32,.16]},
     /* Ruderachsen: Mitte der gedruckten Scharniere an der Hinterkante von Außenflügel und V-Leitwerk */
     HINGE:{Querruder_rechts:[[231,125-7*S5,30+7*C5],[0,C5,S5]],Querruder_links:[[231,-(125-7*S5),30+7*C5],[0,-C5,S5]],
      Ruder_rechts:[[479.2,10.95,20.66],[0,.8192,.5736]],Ruder_links:[[479.2,-10.95,20.66],[0,-.8192,.5736]]},
     CTL:/^(Querruder|Ruder)_/, MAT:{Motor_A2212:'motor',Scharnier_quer_rechts:'ruder',Scharnier_quer_links:'ruder',Scharnier_heck_rechts:'ruder',Scharnier_heck_links:'ruder'},
     prop:()=>makeProp(80,-37,true), propCenter:[-45,0,0],
     /* Achse rechts (0,.82,.57): + = Hinterkante runter. Achse links (0,-.82,.57): + = Hinterkante hoch.
        Höhe: beide Hinterkanten hoch. Seite links: beide Hinterkanten nach links. */
     controls:(set,r)=>{set('Querruder_rechts',-r.da);set('Querruder_links',-r.da);set('Ruder_rechts',-(r.de+r.dr));set('Ruder_links',r.de-r.dr)},
     /* Servos aus der Konstruktion (mm): Gehäusemitte, Größe, Abtriebsachse, Wellenpunkt, Hebelrichtung, Hebellänge, Ruderhornloch */
     SERVOS:[
      {host:'Fluegel_rechts',ctl:'Querruder_rechts',c:[175,279.5,48.2],s:[12.2,22.8,22.5],a:[0,0,-1],S:[175,276.3,36],d:[0,1,0],r:13,H:[235.2,287.6,36.2]},
      {host:'Fluegel_links',ctl:'Querruder_links',c:[175,-279.5,48.2],s:[12.2,22.8,22.5],a:[0,0,-1],S:[175,-276.3,36],d:[0,-1,0],r:13,H:[235.2,-287.6,36.2]},
      /* Leitwerksservos seit Heck v7: seitlich im hinteren Rumpf, die Laschen liegen bündig in ihrer Vertiefung, Abtrieb nach außen, Hebel senkrecht nach oben, 125 mm Gestänge außen unter der Flosse zum Ruderhorn.
         g = Höhe des Getriebedoms über dem Gehäuse; S liegt dann auf der Gehäusefläche. */
      {host:'Rumpf_hinten_VLeitwerk',ctl:'Ruder_rechts',c:[347,13.25,11.8],s:[22.8,22.7,12.2],a:[0,1,0],S:[352.4,24.6,11.8],d:[0,0,1],r:10,g:4,H:[477.3,35.72,21.51]},
      {host:'Rumpf_hinten_VLeitwerk',ctl:'Ruder_links',c:[347,-13.25,11.8],s:[22.8,22.7,12.2],a:[0,-1,0],S:[352.4,-24.6,11.8],d:[0,0,1],r:10,g:4,H:[477.3,-35.72,21.51]}]},
    {id:'vektor64',name:'Vektor 64',     S:.0060,pivot:[410,-5],
     OFF:{"Rumpf_2":[0,0,0,0],"Rumpf_1":[-75,0,0,.05],"Nasenkappe":[-115,0,0,.12],"Haube":[-60,0,205,.1],"Haubenzunge":[-60,0,165,.12],"Riegel":[0,0,190,.14],"Akku":[-60,0,95,.16],"Empfaenger":[-45,0,120,.18],"Regler":[0,0,130,.18],"Servo_Hoehe":[-15,-10,135,.18],"Servo_Seite":[-15,10,135,.18],"Rotor":[48,0,0,.14],"Impeller":[82,0,0,.12],"Rumpf_3":[200,0,0,.05],"Impellerklappe":[200,0,-85,.14],"Raststift_Rumpf_R":[100,0,62,.16],"Raststift_Rumpf_L":[100,0,62,.16],"Rumpf_4":[270,0,0,.08],"SLW":[270,0,80,.14],"Seitenruder":[335,0,80,.2],"CFK_Rohr":[-10,0,160,.14],"Fluegel_innen_R":[0,85,0,.08],"Fluegel_aussen_R":[0,180,0,.12],"Querruder_R":[65,140,0,.2],"Holmverbinder_R":[0,85,66,.14],"Holmverbinder_aussen_R":[0,132,0,.16],"Raststift_innen_R":[0,42,0,.16],"Raststift_aussen_R":[0,132,0,.16],"Servodeckel_Quer_R":[0,85,75,.22],"HLW_R":[270,62,0,.14],"Hoehenruder_innen_R":[335,32,0,.2],"Hoehenruder_aussen_R":[335,80,0,.22],"Fluegel_innen_L":[0,-85,0,.08],"Fluegel_aussen_L":[0,-180,0,.12],"Querruder_L":[65,-140,0,.2],"Holmverbinder_L":[0,-85,66,.14],"Holmverbinder_aussen_L":[0,-132,0,.16],"Raststift_innen_L":[0,-42,0,.16],"Raststift_aussen_L":[0,-132,0,.16],"Servodeckel_Quer_L":[0,-85,75,.22],"HLW_L":[270,-62,0,.14],"Hoehenruder_innen_L":[335,-32,0,.2],"Hoehenruder_aussen_L":[335,-80,0,.22]},
     /* Scharnierlinien aus der Konstruktion (mm), Quer- und Höhenruder in +y, Seitenruder in +z: + = Hinterkante runter bzw. nach rechts. Das Höhenruder läuft durch, seine vier Teile drehen um dieselbe Achse */
     HINGE:{"Querruder_R":[[470.78,244.5,-29.76],[.15924,.98724,.00036]],"Querruder_L":[[470.78,-244.5,-29.76],[-.15924,.98724,-.00036]],"Hoehenruder_innen_R":[[818.5,0,31.28],[0,1,0]],"Hoehenruder_innen_L":[[818.5,0,31.28],[0,1,0]],"Hoehenruder_aussen_R":[[818.5,0,31.28],[0,1,0]],"Hoehenruder_aussen_L":[[818.5,0,31.28],[0,1,0]],"Seitenruder":[[771.57,0,56],[.36597,0,.93063]]},
     CTL:/^(Querruder|Hoehenruder|Seitenruder|Riegel)/, MAT:{Haube:'dark',Haubenzunge:'dark',Impeller:'dark',Rotor:'motor',CFK_Rohr:'dark',Akku:'dark',Regler:'dark',Empfaenger:'dark',Servo_Hoehe:'dark',Servo_Seite:'dark'},
     /* keine Luftschraube: der Impeller gehört zu den Teilen */
     prop:()=>({group:new T.Group(),prop:new T.Group(),disc:{material:{}}}),
     controls:(set,r)=>{set('Querruder_R',-r.da);set('Querruder_L',r.da);for(const n of ['innen_R','innen_L','aussen_R','aussen_L'])set('Hoehenruder_'+n,-r.de);set('Seitenruder',-r.dr)},
     /* die Servos der Querruder sitzen unter dem Deckel in der Flügeloberseite, Hebel und Gestänge schauen oben heraus */
     SERVOS:[
      {host:'Fluegel_innen_R',ctl:'Querruder_R',c:[412.5,202.4,-29.1],s:[22.8,22.5,12.2],a:[0,1,0],S:[406.9,213.7,-29.1],d:[0,0,1],r:13,H:[467.3,224.4,-13.1]},
      {host:'Fluegel_innen_L',ctl:'Querruder_L',c:[412.5,-202.4,-29.1],s:[22.8,22.5,12.2],a:[0,-1,0],S:[406.9,-213.7,-29.1],d:[0,0,1],r:13,H:[467.3,-224.4,-13.1]}]},
    {id:'c160',name:'C-160',     S:.00508,pivot:[461,35],
     OFF:{"Rumpf_3":[0,0,0,0],"Rumpf_2":[-110,0,0,0.04],"Rumpf_1":[-220,0,0,0.08],"Akkuklappe":[-220,0,150,0.14],"Riegel":[-220,0,128,0.18],"Akku":[-220,0,80,0.16],"Rumpf_4":[110,0,0,0.04],"Rumpf_5":[220,0,0,0.08],"Heckklappe":[130,0,-140,0.14],"Servo_Heckklappe":[110,-80,0,0.16],"Empfaenger":[0,0,120,0.12],"SLW":[240,0,130,0.16],"Seitenruder":[330,0,130,0.22],"Servo_Hoehe":[220,70,-70,0.18],"Servo_Seite":[220,-70,-70,0.18],"Fluegelverbinder":[20,0,330,0.14],"Prop":[-290,60,120,0.2],"Prop_L":[-290,-60,120,0.2],"HLW_R":[260,110,20,0.16],"Hoehenruder_R":[340,110,20,0.22],"Fluegel_M_R":[20,60,250,0.08],"Fluegel_A_R":[20,170,250,0.1],"Fluegel_B_R":[20,280,250,0.12],"Querruder_R":[100,280,250,0.2],"Servodeckel_Quer_R":[20,280,150,0.22],"Servo_Quer_R":[20,280,195,0.2],"Gondel_R":[-90,60,120,0.14],"Motorspant_R":[-160,60,120,0.18],"Motor_R":[-220,60,120,0.2],"Regler_R":[-90,60,60,0.18],"Gondeldeckel_R":[-90,60,10,0.2],"HLW_L":[260,-110,20,0.16],"Hoehenruder_L":[340,-110,20,0.22],"Fluegel_M_L":[20,-60,250,0.08],"Fluegel_A_L":[20,-170,250,0.1],"Fluegel_B_L":[20,-280,250,0.12],"Querruder_L":[100,-280,250,0.2],"Servodeckel_Quer_L":[20,-280,150,0.22],"Servo_Quer_L":[20,-280,195,0.2],"Gondel_L":[-90,-60,120,0.14],"Motorspant_L":[-160,-60,120,0.18],"Motor_L":[-220,-60,120,0.2],"Regler_L":[-90,-60,60,0.18],"Gondeldeckel_L":[-90,-60,10,0.2]},
     /* Scharnierlinien aus der Konstruktion (mm), Quer- und Höhenruder in +y, Seitenruder in +z: + = Hinterkante runter bzw. nach rechts */
     HINGE:{"Heckklappe":[[706.67,0,-35.33],[0,1,0]],"Hoehenruder_L":[[981.33,-60,42.67],[0,1,0]],"Hoehenruder_R":[[981.33,60,42.67],[0,1,0]],"Querruder_L":[[535.0,-488.0,81.3],[0.0022,0.99954,-0.0303]],"Querruder_R":[[535.0,488.0,81.3],[0.0022,0.99954,0.0303]],"Seitenruder":[[985.07,0,56.67],[0.3098,0,0.9508]]},
     CTL:/^(Querruder|Hoehenruder|Seitenruder|Riegel)/, MAT:{Motor_R:'motor',Motor_L:'motor',Regler_R:'dark',Servo_Quer_R:'dark',Regler_L:'dark',Servo_Quer_L:'dark',Servo_Hoehe:'dark',Servo_Seite:'dark',Servo_Heckklappe:'dark',Empfaenger:'dark',Akku:'dark'},
     prop:()=>makeTwin(101.6,299.5,180,45,2), propCenter:[299.5,0,45],
     controls:(set,r,M,k)=>{set('Querruder_R',-r.da);set('Querruder_L',r.da);set('Hoehenruder_R',-r.de);set('Hoehenruder_L',-r.de);set('Seitenruder',-r.dr);
       /* Heckklappe: 12-s-Zyklus, langsam auf, offen halten, langsam zu, geschlossen halten; beim Zerlegen zu */
       const u=((M.ft%12)+12)%12/12, sm=x=>x*x*(3-2*x), o=u<.25?sm(u/.25):u<.5?1:u<.75?1-sm((u-.5)/.25):0;
       set('Heckklappe',1.05*o*(1-k))},
     SERVOS:[]},
    {id:'busch',name:'Buschflugzeug',     S:.0052,pivot:[275,30],
     OFF:{Rumpf_2_Kabine:[0,0,0,0],Rumpf_1_Nase:[-50,0,0,.02],Motor:[-105,0,0,.04],Prop:[-175,0,0,0],
      Rumpf_3_Mitte:[60,0,0,.06],Rumpf_4_Heck:[120,0,0,.1],Akkuklappe:[0,0,75,.1],Revisionsklappe:[60,0,80,.14],
      Flaechenauflage:[0,0,62,.08],Fluegel_M:[0,0,175,.08],Fluegel_R1:[0,95,175,.1],Fluegel_L1:[0,-95,175,.1],Fluegel_R2:[0,190,175,.14],Fluegel_L2:[0,-190,175,.14],
      Querruder_R:[75,190,175,.2],Querruder_L:[75,-190,175,.2],Strebe_R:[0,45,10,.16],Strebe_L:[0,-45,10,.16],
      Fahrwerksschuh:[0,0,-45,.06],Fahrwerksbuegel:[0,0,-95,.1],Rad_R:[0,75,-115,.16],Rad_L:[0,-75,-115,.16],Felge_R:[0,75,-115,.16],Felge_L:[0,-75,-115,.16],
      HLW_R:[135,60,-12,.14],HLW_L:[135,-60,-12,.14],Hoehenruder_R:[205,60,-12,.2],Hoehenruder_L:[205,-60,-12,.2],
      SLW:[135,0,65,.14],Seitenruder:[205,0,65,.2],Sporn:[160,0,-70,.18]},
     /* Scharnierlinien aus den Scharnieraugen der Konstruktion (mm) */
     HINGE:{Querruder_R:[[373.5,0,108],[0,1,0]],Querruder_L:[[373.5,0,108],[0,1,0]],
      Hoehenruder_R:[[815,0,40],[0,1,0]],Hoehenruder_L:[[815,0,40],[0,1,0]],Seitenruder:[[815,0,0],[0,0,1]]},
     CTL:/^(Querruder|Hoehenruder|Seitenruder)/, MAT:{Motor:'motor',Rad_R:'dark',Rad_L:'dark'},
     prop:()=>makeProp(152,-17,false), propCenter:[-40,0,0],
     /* alle Achsen in +y bzw. +z: + = Hinterkante runter bzw. nach rechts */
     controls:(set,r)=>{set('Querruder_R',-r.da);set('Querruder_L',r.da);set('Hoehenruder_R',-r.de);set('Hoehenruder_L',-r.de);set('Seitenruder',-r.dr)},
     SERVOS:[
      {host:'Fluegel_R2',ctl:'Querruder_R',c:[312,520.75,105.7],s:[22.8,28.5,12.2],a:[0,1,0],S:[317.5,535,105.7],d:[0,0,-1],r:10,H:[373.5,538,92]},
      {host:'Fluegel_L2',ctl:'Querruder_L',c:[312,-520.75,105.7],s:[22.8,28.5,12.2],a:[0,-1,0],S:[317.5,-535,105.7],d:[0,0,-1],r:10,H:[373.5,-538,92]},
      {host:'Rumpf_3_Mitte',ctl:'Hoehenruder_R',c:[467,6.7,-5.75],s:[22.8,12.2,28.5],a:[0,0,1],S:[472.4,6.7,8.5],d:[0,1,0],r:10,H:[815,22,52.5]},
      {host:'Rumpf_3_Mitte',ctl:'Seitenruder',c:[467,-6.7,-5.75],s:[22.8,12.2,28.5],a:[0,0,1],S:[472.4,-6.7,8.5],d:[0,-1,0],r:10,H:[815,-12.5,63.9]}]},
    {id:'f2',name:'F2',     S:.0055,pivot:[610,0],
     OFF:{"R3_Einlauf":[0,0,0,0],"R2_Akku":[-45,0,0,0.02],"R1_Nase":[-90,0,0,0.04],"R4_Mitte":[45,0,0,0.04],"R5_Leitwerk":[90,0,0,0.08],"R6_Motortraeger":[135,0,0,0.1],"Motorhalter":[175,0,0,0.11],"Motor":[215,0,0,0.12],"Spinner":[255,0,0,0.14],"Prop":[255,0,0,0],"Haube_Druck":[-45,0,85,0.08],"Haube_Heck":[-10,0,85,0.09],"Haube_Glas_Druck":[-45,0,160,0.12],"W1_R":[0,70,0,0.1],"W2_R":[0,115,0,0.14],"QR_R":[45,115,0,0.18],"Schiene_R":[0,160,0,0.2],"HLW_R":[90,65,0,0.14],"HR_R":[135,65,0,0.2],"W1_L":[0,-70,0,0.1],"W2_L":[0,-115,0,0.14],"QR_L":[45,-115,0,0.18],"Schiene_L":[0,-160,0,0.2],"HLW_L":[90,-65,0,0.14],"HR_L":[135,-65,0,0.2]},
     /* Scharnierlinien aus der Konstruktion (mm), alle Achsen nach außen in +y gedreht: + = Hinterkante runter */
     HINGE:{"QR_R":[[765.13,160,-0.83],[0.1574,0.9875,-0.009]],"QR_L":[[765.13,-160,-0.83],[-0.1574,0.9875,0.009]],"HR_R":[[993.74,52,-6],[0.4838,0.8752,0.0]],"HR_L":[[993.74,-52,-6],[-0.4838,0.8752,0.0]]},
     CTL:/^(QR|HR)_/, MAT:{Motor:'motor',Spinner:'dark',Schiene_R:'dark',Schiene_L:'dark',Haube_Glas_Druck:'dark'},
     prop:()=>makeProp(101.6,1124,false), propCenter:[1124,0,0],
     controls:(set,r)=>{set('QR_R',-r.da);set('QR_L',r.da);set('HR_R',-r.de);set('HR_L',-r.de)},
     SERVOS:[]},
    {id:'vl3',name:'VL3',     S:.0056,pivot:[324,-18],
     OFF:{"Rumpf_2":[0,0,0,0],"Rumpf_1":[-95,0,0,0.04],"Motor":[-165,0,0,0.1],"Spinner":[-235,0,0,0.14],"Prop":[-235,0,0,0.14],"Rumpf_3":[95,0,0,0.04],"Rumpf_4":[190,0,0,0.08],"Haube":[0,0,175,0.1],"Akku":[-95,0,105,0.16],"Regler":[-95,95,70,0.18],"Empfaenger":[0,0,110,0.14],"Servo_Hoehe":[60,0,105,0.18],"Servo_Seite":[60,0,105,0.18],"SLW":[205,0,120,0.14],"Seitenruder":[290,0,120,0.2],"HLW_R":[215,95,0,0.14],"Hoehenruder_R":[290,95,0,0.2],"HLW_L":[215,-95,0,0.14],"Hoehenruder_L":[290,-95,0,0.2],"Fluegelverbinder":[0,0,-190,0.14],"Fluegel_1_R":[0,35,-125,0.08],"Fluegel_2_R":[0,105,-125,0.1],"Fluegel_3_R":[0,175,-125,0.12],"Querruder_R":[70,175,-125,0.2],"Servo_Quer_R":[0,175,-180,0.2],"Fluegel_1_L":[0,-35,-125,0.08],"Fluegel_2_L":[0,-105,-125,0.1],"Fluegel_3_L":[0,-175,-125,0.12],"Querruder_L":[70,-175,-125,0.2],"Servo_Quer_L":[0,-175,-180,0.2]},
     /* Scharnierlinien aus der Konstruktion (mm), Quer- und Höhenruder in +y, Seitenruder in +z: + = Hinterkante runter bzw. nach rechts */
     HINGE:{"Querruder_R":[[393.35,484.07,-18.05],[-0.0563,0.9967,0.058]],"Querruder_L":[[393.35,-484.07,-18.05],[0.0563,0.9967,-0.058]],"Hoehenruder_R":[[836.0,105.0,5.41],[0.0,1.0,-0.0047]],"Hoehenruder_L":[[836.0,-105.0,5.41],[-0.0,1.0,0.0047]],"Seitenruder":[[831.67,-4.43,100.75],[0.3465,0.0183,0.9379]]},
     CTL:/^(Querruder|Hoehenruder|Seitenruder)/, MAT:{Motor:'motor',Spinner:'dark',Haube:'dark',Akku:'dark',Regler:'dark',Empfaenger:'dark',Servo_Hoehe:'dark',Servo_Seite:'dark',Servo_Quer_R:'dark',Servo_Quer_L:'dark'},
     prop:()=>makeProp(114.3,30,false,2), propCenter:[30,0,0],
     controls:(set,r)=>{set('Querruder_R',-r.da);set('Querruder_L',r.da);set('Hoehenruder_R',-r.de);set('Hoehenruder_L',-r.de);set('Seitenruder',-r.dr)},
     SERVOS:[]}
  ];
  /* dünne, durchscheinende Teile: Flügel, Leitwerke und Ruder */
  const DUENN=/^(Fluegel|Flosse|HLW|SLW|W1|W2)(?!verbinder)/;
  const NAME={Rumpf_vorne:'Rumpf vorne',Rumpf_hinten_VLeitwerk:'Rumpf hinten mit V-Leitwerk',Fluegel_Mitte:'Flügel Mitte',Fluegel_rechts:'Außenflügel rechts',Fluegel_links:'Außenflügel links',Holmverbinder_rechts:'Holmverbinder rechts',Holmverbinder_links:'Holmverbinder links',Raststift_rechts:'Raststift rechts',Raststift_links:'Raststift links',
    Ruder_rechts:'Ruder rechts',Ruder_links:'Ruder links',Querruder_rechts:'Querruder rechts',Querruder_links:'Querruder links',Haubenschieber:'Schieber der Haube',Akkuplatte:'Akkuplatte',Scharnier_quer_rechts:'Scharnier am Querruder rechts',Scharnier_quer_links:'Scharnier am Querruder links',Scharnier_heck_rechts:'Scharniere am Leitwerk rechts',Scharnier_heck_links:'Scharniere am Leitwerk links',Motor_A2212:'Motor A2212',Prop:'Luftschraube',Prop_L:'Luftschraube links',HLW_R:'Höhenleitwerk rechts',HLW_L:'Höhenleitwerk links',SLW:'Seitenleitwerk',Seitenruder:'Seitenruder',Fluegel_M:'Flügel Mitte',R1_Nase:'Rumpf 1, Nase',R2_Akku:'Rumpf 2, Akkufach',R3_Einlauf:'Rumpf 3, Lufteinlauf',R4_Mitte:'Rumpf 4, Mitte',R5_Leitwerk:'Rumpf 5 mit Seitenleitwerk',R6_Motortraeger:'Rumpf 6, Motorträger',Haube_Druck:'Haube vorne',Haube_Heck:'Haube hinten',Haube_Glas_Druck:'Haubenglas',W1:'Flügel innen',W2:'Flügel außen',QR:'Querruder',HR:'Höhenruder',Schiene:'Startschiene',Rumpf_1_Nase:'Rumpf 1, Nase',Rumpf_2_Kabine:'Rumpf 2, Kabine',Rumpf_3_Mitte:'Rumpf 3, Mitte',Rumpf_4_Heck:'Rumpf 4, Heck',Servo_Quer:'Servo fürs Querruder',Servo_Hoehe:'Servo fürs Höhenruder',Servo_Seite:'Servo fürs Seitenruder',Servo_Heckklappe:'Servo für die Heckklappe',Servodeckel_Quer:'Servodeckel',
    Fluegel_innen:'Flügel innen',Fluegel_aussen:'Flügel außen',Hoehenruder_innen:'Höhenruder innen',Hoehenruder_aussen:'Höhenruder außen',Holmverbinder:'Holmverbinder',Holmverbinder_aussen:'Holmverbinder außen',Raststift_Rumpf:'Raststift',Raststift_innen:'Raststift',Raststift_aussen:'Raststift',Haubenzunge:'Rastzunge der Haube',Riegel:'Hebel für die Haube',CFK_Rohr:'Kohlerohr',Impeller:'Impeller, Gehäuse mit Motor',Rotor:'Impeller, Laufrad mit elf Blättern'};
  const PL={bf1:{Rumpf_vorne:1,Rumpf_hinten_VLeitwerk:2,Fluegel_Mitte:3,Fluegel_rechts:3,Fluegel_links:3,Holmverbinder_rechts:4,Holmverbinder_links:4,Raststift_rechts:4,Raststift_links:4,Haube:4,Haubenschieber:4,Akkuplatte:1,Ruder_rechts:5,Ruder_links:5,Querruder_rechts:5,Querruder_links:5,Scharnier_quer_rechts:5,Scharnier_quer_links:5,Scharnier_heck_rechts:5,Scharnier_heck_links:5}};
  /* bei der Vektor 64 heißen die Teile wie in der Konstruktion */
  const EIGEN={bf2:{Rumpf_Mitte:'Rumpf Mitte',Rumpf_hinten:'Rumpf hinten',Fluegel_innen_rechts:'Flügel innen rechts',Fluegel_innen_links:'Flügel innen links',Fluegel_aussen_rechts:'Flügel außen rechts',Fluegel_aussen_links:'Flügel außen links',Fluegelende_rechts:'Flügelende rechts',Fluegelende_links:'Flügelende links',Flosse_rechts:'Flosse rechts',Flosse_links:'Flosse links',Holmverbinder_Mitte:'Holmverbinder Mitte',Leitwerksholm_rechts:'Holm der rechten Flosse',Leitwerksholm_links:'Holm der linken Flosse',Passstift_Mitte:'Passstift',Passstift_innen_rechts:'Passstift',Passstift_innen_links:'Passstift',Passstift_aussen_v_rechts:'Passstift',Passstift_aussen_h_rechts:'Passstift',Passstift_aussen_v_links:'Passstift',Passstift_aussen_h_links:'Passstift',Servodeckel_rechts:'Servodeckel rechts',Servodeckel_links:'Servodeckel links',Keilscheibe:'Keilscheibe für den Motor',Motor:'Motor'},vektor64:{Rumpf_1:'Rumpf 1, Nase mit Akkuraum',Rumpf_2:'Rumpf 2, Lufteinlauf',Rumpf_3:'Rumpf 3, Impeller',Rumpf_4:'Rumpf 4, Heck',HLW_R:'Höhenflosse rechts',HLW_L:'Höhenflosse links',SLW:'Seitenflosse',Hoehenruder_innen_R:'Höhenruder innen rechts',Hoehenruder_innen_L:'Höhenruder innen links'}};
  const teilName=(id,n)=>{let s=(EIGEN[id]||NAME)[n]||NAME[n];if(!s){const m=n.match(/^(.*?)_([RL])(\d?)$/),q=m&&(NAME[m[1]]||m[1]);s=m?q+(m[3]?' '+m[3]:'')+(m[2]==='R'?' rechts':' links'):n}
    s=s.replace(/Hoehen/g,'Höhen').replace(/Fluegel/g,'Flügel').replace(/fluegel/g,'flügel').replace(/Empfaenger/g,'Empfänger').replace(/buegel/g,'bügel').replace(/flaechen/g,'flächen').replace(/Flaechen/g,'Flächen').replace(/_/g,' ');return PL[id]&&PL[id][n]?s+', Platte '+PL[id][n]:s};

  /* ---- Netze entpacken: Int16-Koordinaten (mm × q) und Uint16-Dreiecke je Teil ---- */
  const atem=()=>new Promise(r=>setTimeout(r,0));
  async function decode(X){
    const bin=await(await fetch('data:application/octet-stream;base64,'+X.d)).blob(),buf=await new Response(bin.stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
    let t0=performance.now();const out=[];let at=0;
    for(const [name,nv,nt,ne] of X.h){
      const q=new Int16Array(buf,at,nv*3);at+=nv*6;const pos=new Float32Array(nv*3);for(let i=0;i<pos.length;i++)pos[i]=q[i]*X.q;const idx=new Uint16Array(buf.slice(at,at+nt*6));at+=nt*6;
      /* Teile, die mit der Innenseite nach außen gespeichert sind, erkennt man am Vorzeichen des Volumens; sie werden umgestülpt. Steht r in der Datei, ist schon alles richtig herum */
      let vol=0;for(let i=0;i<idx.length;i+=3){const a=idx[i]*3,b=idx[i+1]*3,c=idx[i+2]*3;vol+=pos[a]*(pos[b+1]*pos[c+2]-pos[b+2]*pos[c+1])-pos[a+1]*(pos[b]*pos[c+2]-pos[b+2]*pos[c])+pos[a+2]*(pos[b]*pos[c+1]-pos[b+1]*pos[c])}
      if(vol<0&&!X.r)for(let i=0;i<idx.length;i+=3){const t=idx[i+1];idx[i+1]=idx[i+2];idx[i+2]=t}
      const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setIndex(new T.BufferAttribute(idx,1));g.computeVertexNormals();g.computeBoundingSphere();
      if(ne!==undefined){const el=new Uint16Array(buf.slice(at,at+ne*4));at+=ne*4;const ge=new T.BufferGeometry();ge.setAttribute('position',g.getAttribute('position'));ge.setIndex(new T.BufferAttribute(el,1));g.userData.edge=ge}
      out.push([name,g]);if(performance.now()-t0>8){await atem();t0=performance.now()}
    }
    return out;
  }
  function build(M){
    if(M.ready)return M.ready;
    const plane=new T.Group();plane.rotation.order='YXZ';plane.visible=false;scene.add(plane);
    const S=M.S,model=new T.Group();model.matrixAutoUpdate=false;model.matrix.set(-S,0,0,M.pivot[0]*S, 0,0,S,-M.pivot[1]*S, 0,S,0,0, 0,0,0,1);plane.add(model);
    const parts=[],ctl={},partG={},ziele=[];
    const add=(name,obj)=>{const g=new T.Group();g.add(obj);model.add(g);partG[name]=g;parts.push({name,obj:g,off:M.OFF[name]||[0,0,0,0]})};
    const P=M.prop();add('Prop',P.group);(P.more||[]).forEach(([n,o])=>add(n,o));
    Object.assign(M,{plane,model,parts,ctl,ziele,spin:P.prop,disc:P.disc});
    return M.ready=fetch('/data/'+M.id+'.json?v=6').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(decode).then(async list=>{
      let t0=performance.now();
      for(const [name,g] of list){
        if(performance.now()-t0>8){await atem();t0=performance.now()}
        const kind=M.MAT[name],isC=M.CTL.test(name),mat=kind==='motor'?M_.motor:kind==='dark'?M_.dunkel:isC||kind==='ruder'?M_.ruder:DUENN.test(name)?M_.haut:name==='Rumpf_hinten_VLeitwerk'?M_.heck:M_.rumpf,m=new T.Group(),me=new T.Mesh(g,mat);me.userData.teil=name;m.add(me);ziele.push(me);
        if(!kind)m.add(new T.LineSegments(g.userData.edge||new T.EdgesGeometry(g,28),M_.kante));
        if(M.HINGE[name]){const [p,a]=M.HINGE[name],piv=new T.Group();piv.position.set(...p);m.position.set(-p[0],-p[1],-p[2]);piv.add(m);ctl[name]={piv,mesh:m,p:new T.Vector3(...p),axis:new T.Vector3(...a),ang:0};add(name,piv)}else add(name,m);
      }
      M.links=(M.SERVOS||[]).map(v=>servo(v,partG,ctl,model)).filter(Boolean);
      model.traverse(o=>{if(o.isMesh&&!o.material.transparent){o.castShadow=true;o.receiveShadow=true}});
      calibrate(M);
      /* Größe für die Kamera, ohne Luftschraube */
      plane.position.set(0,0,0);plane.rotation.set(0,0,0);plane.updateMatrixWorld(true);const bb=new T.Box3();parts.forEach(p=>{if(!/^Prop/.test(p.name))bb.expandByObject(p.obj)});M.gr=bb.getSize(new T.Vector3());M.mi=bb.getCenter(new T.Vector3());
    });
  }
  /* ---- Servo mit Hebel, Gestänge und Ruderhorn ---- */
  const V=a=>new T.Vector3(...a),Y=new T.Vector3(0,1,0);
  function servo(sv,partG,ctl,model){
    const host=partG[sv.host],c=ctl[sv.ctl];if(!host||!c)return null;
    const a=V(sv.a).normalize(),d=V(sv.d).normalize(),sz=V(sv.s),grp=new T.Group();host.add(grp);
    const body=new T.Mesh(new T.BoxGeometry(sz.x,sz.y,sz.z),M_.servo);body.position.copy(V(sv.c));grp.add(body);
    const along=[0,1,2].filter(i=>Math.abs(sv.a[i])<.5),li=sz.getComponent(along[0])>=sz.getComponent(along[1])?along[0]:along[1],tab=sz.clone();tab.setComponent(li,sz.getComponent(li)+10);
    const ai=[0,1,2].find(i=>Math.abs(sv.a[i])>.5);tab.setComponent(ai,2.4);const tm=new T.Mesh(new T.BoxGeometry(tab.x,tab.y,tab.z),M_.servo);tm.position.copy(V(sv.c)).addScaledVector(a,sz.getComponent(ai)/2-5.2);grp.add(tm);
    const g=sv.g||0;if(g){const dome=new T.Mesh(new T.CylinderGeometry(5.9,5.9,g,24),M_.servo);dome.quaternion.setFromUnitVectors(Y,a);dome.position.copy(V(sv.S)).addScaledVector(a,g/2);grp.add(dome)}
    const bh=g?1.5:3,boss=new T.Mesh(new T.CylinderGeometry(g?2.4:3,g?2.4:3,bh,16),g?M_.arm:M_.servo);boss.quaternion.setFromUnitVectors(Y,a);boss.position.copy(V(sv.S)).addScaledVector(a,g+bh/2);grp.add(boss);
    const piv=new T.Group();piv.position.copy(V(sv.S)).addScaledVector(a,g+(g?2.1:3.6));grp.add(piv);
    const yv=new T.Vector3().crossVectors(a,d),basis=new T.Matrix4().makeBasis(d,yv,a),armG=new T.BoxGeometry(sv.r+4,4,1.6);armG.translate(sv.r/2,0,0);
    const arm=new T.Mesh(armG,M_.arm);arm.quaternion.setFromRotationMatrix(basis);piv.add(arm);const tip=new T.Object3D();tip.position.copy(d).multiplyScalar(sv.r);piv.add(tip);
    const horn=new T.Object3D();horn.position.copy(V(sv.H));c.mesh.add(horn);const rod=new T.Mesh(new T.CylinderGeometry(.65,.65,1,8),M_.draht);model.add(rod);
    const zG=new T.CylinderGeometry(.65,.65,4.4,8),z1=new T.Mesh(zG,M_.draht),z2=new T.Mesh(zG,M_.draht);z1.quaternion.setFromUnitVectors(Y,a);tip.add(z1);z2.quaternion.setFromUnitVectors(Y,c.axis);horn.add(z2);
    const hv=V(sv.H).sub(c.p),hr=hv.clone().sub(c.axis.clone().multiplyScalar(hv.dot(c.axis))).length();return {c,a,piv,tip,horn,rod,z1,z2,k:hr/sv.r,sign:1};
  }
  const vA=new T.Vector3(),vB=new T.Vector3(),qa=new T.Quaternion();
  const linkLen=(M,L)=>{M.plane.updateMatrixWorld(true);M.model.worldToLocal(L.tip.getWorldPosition(vA));M.model.worldToLocal(L.horn.getWorldPosition(vB));return vA.distanceTo(vB)};
  const setLink=L=>L.piv.quaternion.setFromAxisAngle(L.a,L.sign*L.k*L.c.ang);
  function calibrate(M){for(const L of M.links){L.c.ang=0;L.c.piv.quaternion.identity();L.piv.quaternion.identity();const L0=linkLen(M,L),dev=[];
    for(const s of [1,-1]){L.sign=s;L.c.ang=.2;L.c.piv.quaternion.setFromAxisAngle(L.c.axis,.2);setLink(L);dev.push(Math.abs(linkLen(M,L)-L0))}L.sign=dev[0]<=dev[1]?1:-1;L.c.ang=0;L.c.piv.quaternion.identity();L.piv.quaternion.identity()}}
  function updateLinks(M,ex){
    if(!M.links.length)return;const zu=ex<.03;for(const L of M.links)setLink(L);M.plane.updateMatrixWorld(true);
    for(const L of M.links){L.rod.visible=L.z1.visible=L.z2.visible=zu;if(!zu)continue;M.model.worldToLocal(L.tip.getWorldPosition(vA));M.model.worldToLocal(L.horn.getWorldPosition(vB));const len=vA.distanceTo(vB);L.rod.position.addVectors(vA,vB).multiplyScalar(.5);L.rod.quaternion.setFromUnitVectors(Y,vB.sub(vA).normalize());L.rod.scale.set(1,len,1)}
  }

  /* ---- Flug ---- */
  let cur=null,ex=0,exZ=0,ft=0,yaw=0,ankunft=1,orbit=0,orbitZ=0,vo=0,tilt=0,tiltZ=0,zug=null,dKam=0;
  const START={o:.14,t:-.10};      /* Kamera etwas unter dem Flugzeug, die Sonne steht dahinter; die flache F2 zeigt sich besser von oben */
  function frame(dt){
    const M=cur;if(!M)return;
    ex+=(exZ-ex)*(1-Math.exp(-dt*7));if(Math.abs(exZ-ex)<.0005)ex=exZ;const k=ease(clamp(ex,0,1)),ruhe=1-k;
    ft+=dt*ruhe;ankunft=Math.min(1,ankunft+dt/1.5);const an=1-Math.pow(1-ankunft,3);
    /* weite Rechtskurve: die Querlage atmet, das Drehen folgt ihr */
    const roll=(.36+.13*Math.sin(ft*.5))*ruhe,pitch=(.07+.035*Math.sin(ft*.43+1))*ruhe;yaw-=dt*.085*ruhe*(roll/.36);
    const pl=M.plane;pl.rotation.set(roll,yaw,pitch);pl.position.set(0,.09*Math.sin(ft*.7)*ruhe,0);
    if(an<1){const h=1-an;pl.position.x-=Math.cos(yaw)*h*7;pl.position.z+=Math.sin(yaw)*h*7;pl.position.y-=h*.9}
    const da=clamp(.13*Math.cos(ft*.5)*.6-.05,-.26,.26)*ruhe,de=(.07+.03*Math.sin(ft*.43))*ruhe,dr=.03*Math.sin(ft*.31)*ruhe;M.ft=ft;
    M.controls((n,g)=>{const c=M.ctl[n];if(c){c.ang=g;qa.setFromAxisAngle(c.axis,g);c.piv.quaternion.copy(qa)}},{da,de,dr},M,k);
    for(const p of M.parts){const q=ease(clamp((ex-p.off[3])/.8,0,1));p.obj.position.set(p.off[0]*q,p.off[1]*q,p.off[2]*q)}
    updateLinks(M,ex);
    M.spin.rotation.x+=dt*38*ruhe;M.disc.material.opacity=.16*ruhe;M.spin.visible=true;
    /* Kamera: folgt der Kurve, dazu die Hand des Besuchers mit etwas Schwung */
    if(!zug){orbitZ+=vo*dt;vo*=Math.exp(-dt*3.2)}
    orbit+=(orbitZ-orbit)*(1-Math.exp(-dt*12));tilt+=(tiltZ-tilt)*(1-Math.exp(-dt*12));
    const a=yaw+BASIS+orbit,el=clamp(START.t+tilt+(.62-Math.max(0,START.t)*.85)*k,-.5,1.25),asp=camera.aspect,weit=Math.max(M.gr.z,M.gr.x*(asp<1.1?1.12:1)),f=Math.tan(camera.fov*Math.PI/360),d0=weit*(.5+.08*k)/(f*Math.min(asp*.97,1.42))+M.gr.x*.25,d=d0*(1+(asp<1.1?.16:.24)*k);
    dKam=dKam&&dt?dKam+(d-dKam)*(1-Math.exp(-dt*6)):d;
    camera.position.set(Math.sin(a)*Math.cos(el)*dKam,Math.sin(el)*dKam,Math.cos(a)*Math.cos(el)*dKam);camera.lookAt(0,.05+.42*k,0);auf.intensity=.55*k+(START.t>0?.42*(1-k):0);
    if(kv!==k){kv=k;blick()}
    sun.position.copy(U.uS.value).multiplyScalar(14);
    sky.material.uniforms.uK.value.copy(camera.position);sky.material.uniforms.uO.value=k;renderer.render(scene,camera);
  }
  /* Blick anfangs gegen die Sonne: Nase 138 Grad neben der Sonne, Kamera ihr gegenüber */
  let BASIS=0;
  const aufstellen=O=>{START.t=cur.id==='f2'?.52:-.10;START.o=cur.id==='f2'?.9:.14;const as=Math.atan2(O.sun[0],O.sun[2]);yaw=as+138*Math.PI/180-Math.PI/2;BASIS=as+Math.PI+START.o-yaw};
  let pxr=1,stufe=0,kv=0;
  /* unten liegt am Rechner die Leiste über dem Bild: das zerlegte Modell rückt dafür höher */
  const blick=()=>{const w=canvas.clientWidth,h=canvas.clientHeight;camera.setViewOffset(w,h,0,h*(w<620?.045:.02+.05*kv),w,h)};
  const size=()=>{const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;pxr=Math.min(window.devicePixelRatio||1,coarse?2.4:2,Math.sqrt(3.7e6/(w*h)))*[1,.8,.8,.62][stufe];renderer.setPixelRatio(pxr);renderer.setSize(w,h,false);camera.aspect=w/h;camera.fov=w<620?34:30;blick();if(cur&&!raf)frame(0)};
  if(window.ResizeObserver)new ResizeObserver(size).observe(canvas);else window.addEventListener('resize',size);

  /* ---- Hand anlegen: ziehen dreht, beim zerlegten Modell sagt ein Teil seinen Namen ---- */
  const ray=new T.Raycaster(),mp=new T.Vector2();let warm=null,tz=0;
  const markieren=me=>{if(warm===me)return;if(warm)warm.material=warm.userData.alt;warm=me;if(me){me.userData.alt=me.material;const i=HELLE.indexOf(me.material);if(i>=0){hell[i].color.copy(me.material.color);me.material=hell[i]}}if(!raf)frame(0)};
  const suche=e=>{if(!cur||ex<.3){markieren(null);opt.teil&&opt.teil(null);return}
    const r=canvas.getBoundingClientRect();mp.set((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2);camera.updateMatrixWorld();ray.setFromCamera(mp,camera);const h=ray.intersectObjects(cur.ziele,false)[0];markieren(h?h.object:null);opt.teil&&opt.teil(h?teilName(cur.id,h.object.userData.teil):null,e.clientX-r.left,e.clientY-r.top)};
  canvas.addEventListener('pointerdown',e=>{zug={x:e.clientX,y:e.clientY,o:orbitZ,t:tiltZ,m:0,lx:e.clientX,lt:performance.now()};vo=0;try{canvas.setPointerCapture(e.pointerId)}catch(q){}canvas.classList.add('zieht')});
  canvas.addEventListener('pointermove',e=>{
    if(zug){const dx=e.clientX-zug.x,dy=e.clientY-zug.y,n=performance.now();zug.m=Math.max(zug.m,Math.abs(dx)+Math.abs(dy));orbitZ=zug.o-dx*.0075;if(e.pointerType==='mouse')tiltZ=clamp(zug.t+dy*.006,-.42,1.25);if(n>zug.lt+8){vo=lerp(vo,-(e.clientX-zug.lx)*.0075/((n-zug.lt)/1000),.5);zug.lx=e.clientX;zug.lt=n}if(!raf)frame(.05)}
    else if(e.pointerType==='mouse'&&performance.now()-tz>50){tz=performance.now();suche(e)}});
  const los=e=>{if(!zug)return;if(performance.now()-zug.lt>90)vo=0;vo=clamp(vo,-5,5);const tipp=zug.m<8;zug=null;canvas.classList.remove('zieht');if(tipp&&e.type==='pointerup')suche(e)};
  canvas.addEventListener('pointerup',los);canvas.addEventListener('pointercancel',los);canvas.addEventListener('pointerleave',e=>{if(!zug&&e.pointerType==='mouse'){markieren(null);opt.teil&&opt.teil(null)}});

  /* ---- Lauf: nur solange die Bühne zu sehen ist. Wird es dauerhaft langsam, sinkt die Auflösung, zuletzt fällt der Schatten weg ---- */
  let raf=0,last=0,will=false,sicht=true,lang=0,zahl=0,gl=0;
  const loop=t=>{raf=requestAnimationFrame(loop);const roh=last?Math.min(.1,(t-last)/1000):0;last=t;gl=gl?gl+(Math.min(.05,roh)-gl)*.25:roh;
    if(roh&&++zahl>60&&stufe<3){lang=roh>.027?lang+1:Math.max(0,lang-.6);if(lang>28){lang=0;zahl=0;stufe++;if(stufe===2){renderer.shadowMap.enabled=false;sun.castShadow=false;scene.traverse(o=>{if(o.material)o.material.needsUpdate=true})}size()}}
    frame(reduce?0:gl)};
  const takt=()=>{const an=will&&sicht&&!document.hidden&&!!cur;if(an&&!raf&&!reduce){last=0;raf=requestAnimationFrame(loop)}else if(!an&&raf){cancelAnimationFrame(raf);raf=0}};
  if(window.IntersectionObserver)new IntersectionObserver(e=>{sicht=e[e.length-1].isIntersecting;takt()}).observe(canvas);
  document.addEventListener('visibilitychange',takt);
  size();
  return {
    async zeige(id){
      const M=MODELS.find(m=>m.id===id),O=await ort(M.ort||id===M.id&&ORT_VON[id]);await build(M);
      const erst=!cur;if(cur&&cur!==M)cur.plane.visible=false;markieren(null);
      sky.material.uniforms.uSo.value.set(...O.sun);
      scene.environment=O.env;U.uS.value.set(...O.sun).normalize();const c=new T.Color(...O.farbe);sun.color.copy(c);sun.intensity=O.kraft;U.uL.value.copy(c).multiplyScalar(O.kraft);renderer.toneMappingExposure=O.bel;
      cur=M;M.plane.visible=true;{const u=sky.material.uniforms;u.uG.value=256*M.model.getWorldScale(new T.Vector3()).x;u.uH.value=Math.max(M.gr.x,M.gr.z)*.42}ex=exZ=0;aufstellen(O);orbit=orbitZ=tilt=tiltZ=vo=0;ft=0;dKam=0;ankunft=reduce||erst?1:0;size();frame(0);takt();
    },
    zerlege(v){exZ=clamp(v,0,1);if(exZ<.3){markieren(null);opt.teil&&opt.teil(null)}if(!raf){ex=exZ;frame(0)}},
    farbe(a,b){M_.rumpf.color.copy(lin(a));M_.haut.color.copy(lin(a));M_.heck.color.copy(lin(a));M_.ruder.color.copy(lin(b));if(!raf)frame(0)},
    an(v){will=v;takt()},
    probe:{frame,scene,camera,renderer,get cur(){return cur},set yaw(v){yaw=v},get yaw(){return yaw},drehen(o,t){orbit=orbitZ=o;tilt=tiltZ=t}}
  };
};
})();
