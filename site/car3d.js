// The live 3D taxi. One canvas moves between the pages; window.Car is the only thing the rest of the site uses.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

const V=(x,y,z)=>new THREE.Vector3(x,y,z);
// where each part goes when the cab is pulled apart (metres)
const APART={shell:[0,1.18,-.12],kit:[0,1.18,-.12],plateF:[0,1.18,-.12],plateR:[0,1.18,-.12],rack:[0,1.42,-.12],cabin:[0,.42,-.12],chas:[0,0,0],stw:[0,.5,0],engine:[.05,.3,.55],airbox:[-.42,.5,.72],hose:[-.1,1.02,.95],clamp:[-.1,1.02,.95],battery:[.62,.5,.62],cooling:[.3,0,1.05],cat:[1,-.08,-.1],exhaust:[1,-.08,-.1],beacon:[-1.05,.55,.35],w_fl:[.42,0,0],w_rl:[.42,0,0],w_fr:[-.42,0,0],w_rr:[-.42,0,0]};
// the later a part starts, the later it leaves
const LATE={rack:0,shell:.06,kit:.06,plateF:.06,plateR:.06,stw:.16,cabin:.18,hose:.22,clamp:.22,beacon:.24,airbox:.28,battery:.3,engine:.32,cooling:.26,w_fl:.3,w_fr:.3,w_rl:.34,w_rr:.34,cat:.36,exhaust:.36};
const VIEWS={
  hero:{pos:[0,1.55,9.6],look:[-.12,1.22,0],h:33.4,a:1.4706,turn:-36},
  xray:{pos:[-.5,4.3,7.6],look:[.02,.62,-.08],h:34.5,a:1.5385,turn:-36},
  close:{pos:[-.1,1.5,8.2],look:[-.02,.74,0],h:29,a:1.62,turn:-32}};
const PARTS={hose:['hose'],battery:['battery'],cooling:['cooling'],engine:['engine'],cat:['cat','exhaust']};
const SOLID=new Set(['Steel','Cast','Spring','Damper','Pad','Bolt','Lens','Lens_Smoke','Lamp_Red','LED_Red','LED','Projector','Reflector','Mirror','Chrome']);

const calm=matchMedia('(prefers-reduced-motion: reduce)');
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'});
renderer.toneMapping=THREE.NeutralToneMapping;renderer.setClearColor(0,0);
const canvas=renderer.domElement;canvas.className='car-canvas';canvas.setAttribute('aria-hidden','true');
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(23,1.47,.1,60),car=new THREE.Group();scene.add(car);

// a dark photo studio with strip lights, so black paint has something to reflect
{const s=new THREE.Scene();s.background=new THREE.Color(.028,.029,.032);
 const strip=(w,h,p,l,c=0xffffff)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(l),side:THREE.DoubleSide}));m.position.set(...p);m.lookAt(0,.4,0);s.add(m);};
 strip(1.3,7,[0,5,-.3],9);strip(5,1,[-5,2.2,-2],8);strip(5,1,[5.2,2.4,-2.8],5,0xfff2d6);strip(4,2.2,[-3.8,2.6,5.2],6);strip(3,1.2,[3.8,1.1,5],3.2);strip(9,.5,[0,.5,-7],2.2);
 const g=new THREE.PMREMGenerator(renderer);scene.environment=g.fromScene(s,.02).texture;g.dispose();}
const sun=(c,i,p)=>{const l=new THREE.DirectionalLight(c,i);l.position.set(...p);scene.add(l);};
sun(0xffffff,1.5,[-3.2,3,5.2]);sun(0xffffff,1.2,[0,5,0]);sun(0xfff0d0,1.3,[4.8,2.6,-3]);

const fresnel=(color,a,b,p)=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{c:{value:new THREE.Color(color)},a:{value:a},b:{value:b},p:{value:p},g:{value:0}},
  vertexShader:'varying vec3 n,v;void main(){vec4 m=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',
  fragmentShader:'uniform vec3 c;uniform float a,b,p,g;varying vec3 n,v;void main(){float f=1.-abs(dot(normalize(n),normalize(v)));gl_FragColor=vec4(c,(b+a*pow(f,p))*g);\n#include <colorspace_fragment>\n}'});
const GHOST={shell:fresnel(0xdfe3e6,.62,.045,1.7),roof:fresnel(0xffc60a,.75,.10,1.4),line:fresnel(0xffffff,.0,.6,1),dim:fresnel(0xffffff,.10,.012,2)};
const SEAT=new THREE.MeshStandardMaterial({color:0xaab5af,roughness:.9,transparent:true});

const groups={},solids=[],ghosts=[],skins={};let led=[];
const now={k:0,g:0,turn:-36,pos:V(...VIEWS.hero.pos),look:V(...VIEWS.hero.look),h:33.4,a:1.4706,spin:0};
let want={k:0,g:0,view:'hero',faults:[],sel:'',run:0,plate:'',drag:true},user=0,slot=null,ready=false,seen=true,raf=0,last=0,scanT=-1,scanCb=null,speed=0;

const bar=new THREE.Mesh(new THREE.PlaneGeometry(2.1,1.55),new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 u;void main(){float e=smoothstep(0.,.12,u.x)*smoothstep(0.,.12,1.-u.x);float b=.10+.9*(1.-smoothstep(0.,.03,u.y))+.35*(1.-smoothstep(0.,.02,1.-u.y));gl_FragColor=vec4(1.,.76,.04,b*e*.8);}'}));bar.visible=false;bar.position.y=.80;car.add(bar);

// number plates are drawn, so every cab shows its own
const pc=document.createElement('canvas');pc.width=1024;pc.height=232;const plateTex=new THREE.CanvasTexture(pc);plateTex.colorSpace=THREE.SRGBColorSpace;plateTex.anisotropy=8;
function drawPlate(t){const x=pc.getContext('2d');x.fillStyle='#ffc60a';x.fillRect(0,0,1024,232);x.strokeStyle='#151515';x.lineWidth=12;x.strokeRect(14,14,996,204);x.fillStyle='#151515';x.textAlign='center';x.textBaseline='middle';let z=178;do{x.font=`800 ${z}px "Barlow Condensed",sans-serif`;z-=6;}while(x.measureText(t).width>900);x.fillText(t,512,124);plateTex.needsUpdate=true;}

function build(root){
  const box=new THREE.Box3(),c=V();
  for(const name of Object.keys(APART)){
    const o=root.getObjectByName(name);if(!o)continue;
    const g=new THREE.Group();car.add(g);groups[name]=g;
    if(name.startsWith('w_')){box.setFromObject(o).getCenter(c);g.userData.home=c.clone();g.userData.wheel=true;const spin=new THREE.Group();g.add(spin);g.userData.spin=spin;spin.add(o);o.position.sub(c);}
    else{g.userData.home=V(0,0,0);box.setFromObject(o).getCenter(c);g.userData.mid=c.clone();g.add(o);}
    o.traverse(m=>{if(!m.isMesh)return;const n=m.material.name;m.frustumCulled=false;
      if(name==='shell'||(name==='stw'&&0)){
        if(/^LED$|^Projector/.test(n)){m.material=m.material.clone();m.material.emissive=new THREE.Color(0xffffff);m.material.emissiveIntensity=.5;led.push(m.material);}
        if(SOLID.has(n))return;
        m.material=m.material.clone();solids.push(m);
        if(n==='Carpet'||n==='Arch')return;
        const q=new THREE.Mesh(m.geometry,n==='Paint_Red'?GHOST.shell:n==='roofY'?GHOST.roof:n==='Gap'||n==='Seal'?GHOST.line:GHOST.dim);q.position.copy(m.position);q.quaternion.copy(m.quaternion);q.scale.copy(m.scale);q.frustumCulled=false;m.parent.add(q);ghosts.push(q);}
      if(name==='cabin'&&/^Seat/.test(n)){const q=new THREE.Mesh(m.geometry,SEAT);q.position.copy(m.position);q.quaternion.copy(m.quaternion);q.scale.copy(m.scale);m.parent.add(q);ghosts.push(q);m.material=m.material.clone();solids.push(m);}
      for(const[p,l]of Object.entries(PARTS))if(l.includes(name)){m.material=m.material.clone();(skins[p]??=[]).push({m:m.material,c:m.material.color.clone(),map:m.material.map,t:0,hue:0});}
    });}
  const flat=new THREE.MeshStandardMaterial({map:plateTex,roughness:.45});
  const pl=(n,p,q)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(.532,.121),flat),g=new THREE.Group();m.position.set(...p);m.quaternion.copy(q);g.add(m);g.userData.home=V(0,0,0);car.add(g);groups[n]=g;};
  const X=V(1,0,0),qf=new THREE.Quaternion().setFromAxisAngle(X,.0298),qr=new THREE.Quaternion().setFromAxisAngle(X,-.5949).multiply(new THREE.Quaternion().setFromAxisAngle(V(0,1,0),Math.PI));
  pl('plateF',[0,.3999,2.1445],qf);pl('plateR',[0,.7976,-2.0842],qr);
}
const ease=t=>t<0?0:t>1?1:1-Math.pow(1-t,3);
function pose(){
  for(const[n,g]of Object.entries(groups)){const o=APART[n],l=LATE[n]??.2,t=ease((now.k-l*.55)/(1-l*.55)),h=g.userData.home;g.position.set(h.x+o[0]*t,h.y+o[1]*t,h.z+o[2]*t);if(g.userData.spin)g.userData.spin.rotation.x=now.spin;}
  const G=now.g,solid=1-G;for(const m of solids){m.visible=solid>.01;m.material.transparent=solid<.99||m.material.name==='Glass';m.material.opacity=(m.material.name==='Glass'?.62:1)*solid;m.material.depthWrite=solid>.5;}
  for(const q of ghosts)q.visible=G>.01;for(const f of Object.values(GHOST))f.uniforms.g.value=G;SEAT.opacity=G;
  car.rotation.y=THREE.MathUtils.degToRad(now.turn+user);
  cam.position.copy(now.pos);cam.lookAt(now.look);const a=cam.aspect,th=Math.tan(THREE.MathUtils.degToRad(now.h/2));cam.fov=THREE.MathUtils.radToDeg(2*Math.atan(a>=now.a?th/now.a:th/a));cam.updateProjectionMatrix();
}
const RED=new THREE.Color(0xe8240a),YEL=new THREE.Color(0xffc60a),tmp=new THREE.Color();
function skin(dt){let busy=false;for(const[p,l]of Object.entries(skins)){const bad=want.faults.includes(p),sel=want.sel===p&&!bad,t=bad?1:sel?.55:0;for(const s of l){if(bad!==!!s.bad&&t){s.bad=bad;}const d=t-s.t;if(Math.abs(d)>.004){s.t+=d*Math.min(1,dt*7);busy=true;}else s.t=t;const col=s.bad?RED:YEL;s.m.color.copy(s.c).lerp(col,s.t);if(s.m.map&&s.bad&&s.t>.9){s.m.map=null;s.m.needsUpdate=true;}if(!s.m.map&&s.map&&s.t<.5){s.m.map=s.map;s.m.needsUpdate=true;}s.m.emissive.copy(col);s.m.emissiveIntensity=s.t*(s.bad?.45:.12);}}return busy;}
function near(a,b,e){return Math.abs(a-b)<e;}
function frame(t){
  raf=0;const dt=Math.min(.05,(t-last)/1000||.016);last=t;if(!ready||!slot)return;
  const v=VIEWS[want.view],f=calm.matches?1:1-Math.exp(-dt*6.5);let busy=false;
  const go=(k,to,e,q=f)=>{if(near(now[k],to,e))now[k]=to;else{now[k]+=(to-now[k])*q;busy=true;}};
  go('k',want.k,.0008,calm.matches?1:want.live?1-Math.exp(-dt*14):f*.75);go('g',want.g,.002);go('turn',v.turn+(want.turn||0),.02);go('h',v.h,.01);go('a',v.a,.001);
  for(const[k,to]of[['pos',v.pos],['look',v.look]]){const d=V(...to);if(now[k].distanceTo(d)<.002)now[k].copy(d);else{now[k].lerp(d,f);busy=true;}}
  if(skin(dt))busy=true;
  const target=want.run?(want.speed??30):0;speed+=(target-speed)*Math.min(1,dt*2);if(speed>.2&&!calm.matches){now.spin+=speed/3.6/.32*dt;busy=true;}
  for(const m of led)m.emissiveIntensity=want.run?6:.5;
  if(scanT>=0){scanT+=dt/(calm.matches?.6:4.2);bar.visible=true;bar.position.z=2.25-4.5*Math.min(1,scanT);busy=true;scanCb?.(Math.min(1,scanT));if(scanT>=1){scanT=-1;bar.visible=false;scanCb=null;}}
  pose();renderer.render(scene,cam);tag();
  if(busy)kick();
}
const kick=()=>{if(!raf&&ready&&slot&&seen&&!document.hidden)raf=requestAnimationFrame(frame);};
// keep a label pinned to a part
const w=V();function where(p){const g=groups[PARTS[p]?.[0]];if(!g||!slot)return null;w.copy(g.userData.mid).add(g.position);car.localToWorld(w);w.project(cam);return{x:(w.x*.5+.5)*slot.clientWidth,y:(-w.y*.5+.5)*slot.clientHeight};}
function tag(){const el=slot.querySelector('[data-pin]');if(!el)return;const q=where(el.dataset.pin);if(q){el.style.transform=`translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`;el.classList.add('on');}}
const size=()=>{if(!slot)return;const W=slot.clientWidth,H=slot.clientHeight;if(!W||!H)return;renderer.setPixelRatio(Math.min(devicePixelRatio||1,W<700?2:1.75));renderer.setSize(W,H,false);cam.aspect=W/H;if(ready){pose();renderer.render(scene,cam);tag();}kick();};
const ro=new ResizeObserver(size),io=new IntersectionObserver(e=>{seen=e[e.length-1].isIntersecting;if(seen)kick();},{rootMargin:'80px'});
document.addEventListener('visibilitychange',kick);
let grab=null;
canvas.addEventListener('pointerdown',e=>{if(want.drag===false)return;grab={x:e.clientX,u:user};canvas.setPointerCapture(e.pointerId);canvas.classList.add('held');});
canvas.addEventListener('pointermove',e=>{if(!grab)return;user=grab.u+(e.clientX-grab.x)*.35;kick();});
const drop=()=>{grab=null;canvas.classList.remove('held');};canvas.addEventListener('pointerup',drop);canvas.addEventListener('pointercancel',drop);

function mount(el,o={}){if(slot!==el){ro.disconnect();io.disconnect();slot=el;user=0;el.append(canvas);ro.observe(el);io.observe(el);if(o.jump!==false){const v=VIEWS[o.view||'hero'];now.k=o.k??0;now.g=o.g??0;now.turn=v.turn+(o.turn||0);now.pos.set(...v.pos);now.look.set(...v.look);now.h=v.h;now.a=v.a;}want={k:0,g:0,view:'hero',faults:[],sel:'',run:0,plate:want.plate,drag:true};size();}set(o);if(ready)el.classList.add('live');}
function set(o){if(o.plate&&o.plate!==want.plate){drawPlate(o.plate);}if('view'in o&&o.view!==want.view)user=0;Object.assign(want,o);kick();}
function scan(cb){scanT=0;scanCb=cb;kick();}

const loader=new GLTFLoader();
// textures through <img>, which every page policy allows
loader.register(p=>{p.textureLoader=new THREE.TextureLoader(p.options.manager);return{name:'img'};});
const model=()=>import('./taxi-model.js').then(m=>loader.parseAsync(Uint8Array.from(atob(m.default),c=>c.charCodeAt(0)).buffer,''));
Promise.all([model(),document.fonts.load('800 100px "Barlow Condensed"').catch(()=>{})]).then(([g])=>{
  g.scene.updateMatrixWorld(true);build(g.scene);drawPlate(want.plate||'RJ 15 AB 1234');ready=true;size();if(slot)slot.classList.add('live');
  dispatchEvent(new Event('car:ready'));kick();
}).catch(e=>{console.warn('3D taxi unavailable, showing pictures instead',e);});
window.Car={mount,set,scan,get ready(){return ready;},where,nudge(d){user+=d;kick();}};
dispatchEvent(new Event('car:module'));
