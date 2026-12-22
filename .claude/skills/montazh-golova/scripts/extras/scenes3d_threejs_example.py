"""3D cartoon B-roll with three.js (cinematic sunset light, toy-like rounded characters).
usage: scenes3d.py jobdir [--only name ...] [--still] [--jobs N]  -> jobdir/broll_3d/*.mp4 + broll_anim.json"""
import json, os, sys, subprocess, shutil, concurrent.futures as cf
J = sys.argv[1]
HOME = '/home/user/Meruyett/montazh3/.montazh'
W = json.load(open(os.path.join(J, 'words_cut.json'), encoding='utf-8'))
TOTAL = json.load(open(os.path.join(J, 'pieces.json')))['total']
FONT = HOME + '/fonts/Montserrat/Montserrat-800.ttf'
THREE = HOME + '/three/package/build/three.min.js'
END_HOLD = 1.5
SRC = {}
for _k, _w in enumerate(W): SRC.setdefault(_w['src'], _k)
def ci(src):
    while src not in SRC: src += 1
    return SRC[src]
def ws(i): return W[i]['s']
def we(i): return W[i]['e']

SC = [('quarrel', 27, 35, {'mood': 'storm'}), ('three', 59, 69, {'mood': 'warm'}), ('anger', 78, 84, {'mood': 'storm'}),
      ('words', 111, 128, {'mood': 'dusk', 'shoot': 112, 'crack': 125}), ('kids', 165, 176, {'mood': 'night', 'fear': 175}),
      ('aside', 235, 244, {'mood': 'warm'}), ('secret', 251, 267, {'mood': 'dusk', 'lock': 266}),
      ('gossip', 309, 319, {'mood': 'dusk', 'hug': 310, 'mem': 316}),
      ('senmen', 375, 420, {'mood': 'warm', 'bad': 388, 'good': 400, 'easy': 417}),
      ('family', 446, 454, {'mood': 'gold', 'title': 452})]

HEAD = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:H;src:url("file://__FONT__")}
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#000}
canvas{position:absolute;left:0;top:0}
#ttl{position:absolute;left:0;right:0;top:95px;text-align:center;font-family:H;font-size:76px;color:#FFF4E6;letter-spacing:8px;text-shadow:0 0 24px rgba(255,200,140,.8),0 4px 18px rgba(0,0,0,.5);opacity:0}
</style><script src="file://__THREE__"></script></head><body><canvas id="c" width="1920" height="1080"></canvas><div id="ttl"></div><script>
const DUR=__DUR__, D=__DATA__, K=D.k||[];
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), prog=(t,a,b)=>clamp((t-a)/(b-a));
const oB=(p,s=1.7)=>{p-=1;return p*p*((s+1)*p+s)+1}, oC=p=>1-Math.pow(1-p,3), ioS=p=>.5-.5*Math.cos(Math.PI*p);
const spr=(t,t0,f=2.2,d=6.5)=>{const x=t-t0;return x<=0?0:1-Math.exp(-d*x)*Math.cos(2*Math.PI*f*x)};
const rnd=i=>{let x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const KK=(n,def)=>(D[n]!==undefined&&K[D[n]]!==undefined)?K[D[n]]:def;
const PAL={
 warm:{top:'#2E1E45',mid:'#9A4A6A',hor:'#F6A070',sun:'#FFE2B4',ground:'#5A3440',hs:'#FFC9A0',hg:'#5A3040',sl:'#FFB27A'},
 gold:{top:'#3B2346',mid:'#C2586A',hor:'#FFC27A',sun:'#FFF0C8',ground:'#6A3A3A',hs:'#FFD9A8',hg:'#603838',sl:'#FFC890'},
 storm:{top:'#1A1026',mid:'#5B1E3A',hor:'#C9553F',sun:'#FFB08A',ground:'#3A1A26',hs:'#FF9A7A',hg:'#401A28',sl:'#FF8A5A'},
 dusk:{top:'#1C1A3F',mid:'#5A3D78',hor:'#E59A8E',sun:'#FFD8C2',ground:'#3A2C50',hs:'#E8B0C8',hg:'#30264A',sl:'#FFB0A0'},
 night:{top:'#0B0F26',mid:'#1F2A55',hor:'#6A6AA8',sun:'#E6E3FF',ground:'#1E2346',hs:'#A8B4FF',hg:'#181C3A',sl:'#B8C4FF'}};
const C=h=>new THREE.Color(h);
const R=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:true,preserveDrawingBuffer:true});
R.setSize(1920,1080,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=.92;R.outputEncoding=THREE.sRGBEncoding;R.localClippingEnabled=true;
const S=new THREE.Scene();const CAM=new THREE.PerspectiveCamera(30,1920/1080,.1,2000);
const M=(c,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:C(c),roughness:.6,metalness:0},o));
function mesh(g,m,cast=true){const x=new THREE.Mesh(g,m);x.castShadow=cast;x.receiveShadow=true;return x}
// ---------- world ----------
let P=PAL[D.mood||'warm'];const skyU={top:{value:C(P.top)},mid:{value:C(P.mid)},hor:{value:C(P.hor)}};
const sky=new THREE.Mesh(new THREE.SphereGeometry(900,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:skyU,
 vertexShader:'varying vec3 vp;void main(){vp=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'uniform vec3 top,mid,hor;varying vec3 vp;void main(){float h=clamp(vp.y,-.1,1.);vec3 c=h<.12?mix(hor,mid,smoothstep(-.02,.12,h)):mix(mid,top,smoothstep(.12,.6,h));gl_FragColor=vec4(c,1.);}'}));
S.add(sky);
function glowTex(c1){const cv=document.createElement('canvas');cv.width=cv.height=256;const x=cv.getContext('2d');const gr=x.createRadialGradient(128,128,0,128,128,128);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.18,'rgba(255,255,255,.9)');gr.addColorStop(.45,'rgba(255,255,255,.25)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,256,256);return new THREE.CanvasTexture(cv)}
const GT=glowTex();
const sun=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,color:C(P.sun),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));sun.position.set(0,6,-200);sun.scale.set(150,150,1);S.add(sun);
S.fog=new THREE.Fog(C(P.hor),22,160);
const hemi=new THREE.HemisphereLight(C(P.hs),C(P.hg),.5);S.add(hemi);
const SL=new THREE.DirectionalLight(C(P.sl),3.0);SL.position.set(-3,6,-10);SL.castShadow=true;SL.shadow.mapSize.set(2048,2048);SL.shadow.camera.left=-8;SL.shadow.camera.right=8;SL.shadow.camera.top=8;SL.shadow.camera.bottom=-8;SL.shadow.radius=6;S.add(SL);
const FILL=new THREE.DirectionalLight(0xffffff,.55);FILL.position.set(2,3,8);S.add(FILL);
const gGeo=new THREE.PlaneGeometry(240,240,120,120);{const p=gGeo.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i);const d=Math.max(0,Math.hypot(x,y+0)-10);p.setZ(i,Math.sin(x*.12)*Math.cos(y*.1)*d*.12+Math.sin(x*.05+1)*d*.08)}gGeo.computeVertexNormals()}
const ground=mesh(gGeo,M(P.ground,{roughness:.95,color:C(P.ground).multiplyScalar(.8)}),false);ground.rotation.x=-Math.PI/2;S.add(ground);
function tree(x,z,s){const g=new THREE.Group();g.add(mesh(new THREE.CylinderGeometry(.08,.12,1,8),M('#3A2228')));g.children[0].position.y=.5;
 const f=M(P.mid,{roughness:.8});[[0,1.5,0,.7],[-.4,1.2,.1,.5],[.42,1.25,-.05,.52]].forEach(([a,b,c,r])=>{const m=mesh(new THREE.SphereGeometry(r,20,14),f);m.position.set(a,b,c);g.add(m)});g.position.set(x,0,z);g.scale.setScalar(s);S.add(g);return g}
[[-5.2,-3,1.0],[5.6,-4,1.2],[-9,-12,1.8],[10,-13,2],[-14,-24,2.6],[15,-26,2.8]].forEach(a=>tree(...a));
const dust=[];for(let i=0;i<60;i++){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,color:C(P.sun),transparent:true,opacity:.25+.4*rnd(i),depthWrite:false,blending:THREE.AdditiveBlending}));const k=.04+.08*rnd(i+3);s.scale.set(k,k,1);s.userData={x:(rnd(i+1)-.5)*10,y:rnd(i+2)*4,z:(rnd(i+5)-.5)*8+1,v:.1+.2*rnd(i+7)};S.add(s);dust.push(s)}
function setMood(p){P=p;skyU.top.value.set(p.top);skyU.mid.value.set(p.mid);skyU.hor.value.set(p.hor);S.fog.color.set(p.hor);sun.material.color.set(p.sun);hemi.color.set(p.hs);hemi.groundColor.set(p.hg);SL.color.set(p.sl);ground.material.color.set(p.ground)}
const lerpP=(a,b,q)=>Object.fromEntries(Object.keys(a).map(k=>[k,'#'+C(a[k]).lerp(C(b[k]),q).getHexString()]));
// ---------- characters ----------
const SKIN='#C98E68',INK='#2A1C1C',BLUSH='#F08A8A';
function face(parent,y,z,r){const f={};const em=M(INK,{roughness:.3});
 f.eyes=[-1,1].map(s=>{const e=mesh(new THREE.SphereGeometry(r*.12,12,10),em,false);e.position.set(s*r*.36,y+r*.12,z);e.scale.set(1,1.25,.6);parent.add(e);return e});
 f.lids=[-1,1].map(s=>{const e=mesh(new THREE.TorusGeometry(r*.11,r*.03,6,12,Math.PI),em,false);e.position.set(s*r*.36,y+r*.1,z);e.visible=false;parent.add(e);return e});
 f.smile=mesh(new THREE.TorusGeometry(r*.22,r*.045,8,20,Math.PI),em,false);f.smile.rotation.z=Math.PI;f.smile.position.set(0,y-r*.2,z);parent.add(f.smile);
 f.frown=mesh(new THREE.TorusGeometry(r*.18,r*.045,8,20,Math.PI),em,false);f.frown.position.set(0,y-r*.38,z);f.frown.visible=false;parent.add(f.frown);
 f.o=mesh(new THREE.SphereGeometry(r*.13,12,10),M('#5A1E24'),false);f.o.position.set(0,y-r*.32,z);f.o.scale.set(1,1.3,.5);f.o.visible=false;parent.add(f.o);
 [-1,1].forEach(s=>{const c=mesh(new THREE.SphereGeometry(r*.16,12,10),M(BLUSH,{transparent:true,opacity:.55}),false);c.position.set(s*r*.58,y-r*.12,z-r*.06);c.scale.set(1,.6,.3);parent.add(c)});
 return f}
function mood(f,m,blink=false){f.smile.visible=m=='smile'||m=='closed';f.frown.visible=m=='sad';f.o.visible=m=='wide';const cl=m=='closed'||blink;f.eyes.forEach(e=>e.visible=!cl);f.lids.forEach(e=>e.visible=cl)}
function limb(len,r,mat,hand){const s=new THREE.Group(),u=mesh(new THREE.CapsuleGeometry(r,len*.45,6,12),mat);u.position.y=-len*.27;s.add(u);
 const e=new THREE.Group();e.position.y=-len*.52;s.add(e);const l=mesh(new THREE.CapsuleGeometry(r*.92,len*.4,6,12),mat);l.position.y=-len*.24;e.add(l);
 if(hand){const h=mesh(new THREE.SphereGeometry(r*1.25,14,12),M(SKIN));h.position.y=-len*.5;e.add(h)}return {s,e}}
function setLimb(a,z=0,x=0,ez=0,ex=0){a.s.rotation.set(x,0,z);a.e.rotation.set(ex,0,ez)}
function woman(o={}){const g=new THREE.Group(),dm=M(o.dress||'#8FB08A'),hm=M(o.hijab||'#EFE6DA');
 const pts=[[0,0],[.46,0],[.4,.4],[.3,.8],[.22,1.05],[.18,1.16],[0,1.18]].map(([x,y])=>new THREE.Vector2(x,y));g.add(mesh(new THREE.LatheGeometry(pts,32),dm));
 const dr=mesh(new THREE.LatheGeometry([[0,1.0],[.3,1.02],[.28,1.18],[.22,1.3],[0,1.36]].map(([x,y])=>new THREE.Vector2(x,y)),32),hm);g.add(dr);
 const head=new THREE.Group();head.position.y=1.5;g.add(head);
 const hj=mesh(new THREE.SphereGeometry(.3,32,24),hm);hj.scale.set(1,1.08,1);head.add(hj);
 const fc=mesh(new THREE.SphereGeometry(.215,32,24),M(SKIN));fc.position.set(0,-.02,.17);fc.scale.set(1,1.08,.85);head.add(fc);
 const f=face(head,0,.35,.22);
 const A=[-1,1].map(s=>{const a=limb(.62,.07,dm,true);a.s.position.set(s*.24,1.18,0);g.add(a.s);return a});
 g.userData={head,f,A,type:'w'};return g}
function man(o={}){const g=new THREE.Group(),sm=M(o.shirt||'#6F8FB8'),pm=M(o.pants||'#3A3550');
 const L=[-1,1].map(s=>{const a=limb(.86,.09,pm,false);a.s.position.set(s*.12,.86,0);g.add(a.s);const sh=mesh(new THREE.SphereGeometry(.11,12,10),M('#2A2026'));sh.scale.set(1,.6,1.5);sh.position.set(0,-.43,.05);a.e.add(sh);return a});
 const tor=mesh(new THREE.CapsuleGeometry(.24,.42,8,16),sm);tor.position.y=1.12;tor.scale.set(1,1,.75);g.add(tor);
 const head=new THREE.Group();head.position.y=1.66;g.add(head);
 head.add(mesh(new THREE.SphereGeometry(.25,32,24),M(SKIN)));
 const hair=mesh(new THREE.SphereGeometry(.262,32,16,0,Math.PI*2,0,Math.PI*.42),M(o.hair||'#2B1E1A',{roughness:.8}));hair.rotation.x=-.25;head.add(hair);
 [-1,1].forEach(s=>{const e=mesh(new THREE.SphereGeometry(.06,10,8),M(SKIN));e.position.set(s*.25,-.02,0);head.add(e)});
 const f=face(head,-.03,.235,.24);
 const A=[-1,1].map(s=>{const a=limb(.66,.075,sm,true);a.s.position.set(s*.3,1.38,0);g.add(a.s);return a});
 g.userData={head,f,A,L,type:'m'};return g}
function kid(o={}){const g=man({shirt:o.shirt||'#E3B75A',pants:o.pants||'#5A6FA0',hair:o.hair});g.scale.setScalar(.62);const h=g.userData.head;h.scale.setScalar(1.45);h.position.y=1.78;if(o.pony){const p=mesh(new THREE.SphereGeometry(.1,12,10),M('#2B1E1A'));p.position.set(.2,.12,-.14);h.add(p)}return g}
function walk(ch,t,amp=.5,sp=7){if(ch.userData.L){ch.userData.L[0].s.rotation.x=Math.sin(t*sp)*amp;ch.userData.L[1].s.rotation.x=-Math.sin(t*sp)*amp}}
// ---------- props ----------
function heartGeo(){const s=new THREE.Shape();s.moveTo(0,-.5);s.bezierCurveTo(-.9,.1,-.5,.8,0,.35);s.bezierCurveTo(.5,.8,.9,.1,0,-.5);const g=new THREE.ExtrudeGeometry(s,{depth:.22,bevelEnabled:true,bevelThickness:.12,bevelSize:.1,bevelSegments:6,curveSegments:24});g.center();return g}
const HG=heartGeo();
function heart(col='#FF5C7A',em=.6){return mesh(HG,M(col,{emissive:C(col),emissiveIntensity:em*.35,roughness:.35}))}
function bolt(){const s=new THREE.Shape();[[0,0],[.25,0],[.08,-.4],[.3,-.4],[-.12,-1.1],[0,-.6],[-.22,-.6]].forEach(([x,y],i)=>i?s.lineTo(x,y):s.moveTo(x,y));const g=new THREE.ExtrudeGeometry(s,{depth:.08,bevelEnabled:true,bevelThickness:.03,bevelSize:.03});g.center();return mesh(g,M('#FFE9A0',{emissive:C('#FFD45A'),emissiveIntensity:1.6}),false)}
function cloud(col='#3A2A40'){const g=new THREE.Group();const m=M(col,{roughness:.9});[[0,0,0,.5],[-.5,-.1,0,.38],[.5,-.08,0,.42],[.2,.25,0,.4],[-.25,.2,.05,.35]].forEach(([x,y,z,r])=>{const s=mesh(new THREE.SphereGeometry(r,20,14),m,false);s.position.set(x,y,z);g.add(s)});return g}
function label(text,o={}){const fs=o.fs||64,pad=o.pad||40;const cv=document.createElement('canvas');const x=cv.getContext('2d');x.font=`${fs}px H`;const w=Math.ceil(x.measureText(text).width)+pad*2,h=fs+pad*1.4;cv.width=w;cv.height=h+(o.tail?30:0);
 x.font=`${fs}px H`;x.fillStyle=o.bg||'rgba(255,246,236,.96)';if(o.jag){x.beginPath();const n=14;for(let i=0;i<=n;i++){const px=i/n*w,py=i%2?8:24;i?x.lineTo(px,py):x.moveTo(px,py)}for(let i=n;i>=0;i--){const px=i/n*w,py=h-(i%2?8:24);x.lineTo(px,py)}x.closePath();x.fill()}
 else{const r=h/2;x.beginPath();x.moveTo(r,0);x.lineTo(w-r,0);x.arc(w-r,r,r,-Math.PI/2,Math.PI/2);x.lineTo(r,h);x.arc(r,r,r,Math.PI/2,Math.PI*1.5);x.fill();if(o.tail){x.beginPath();x.moveTo(w*.3,h-2);x.lineTo(w*.22,h+28);x.lineTo(w*.42,h-2);x.fill()}}
 x.fillStyle=o.fg||'#5A3050';x.textAlign='center';x.textBaseline='middle';x.fillText(text,w/2,h/2+fs*.05);
 const t=new THREE.CanvasTexture(cv);t.encoding=THREE.sRGBEncoding;const s=new THREE.Sprite(new THREE.SpriteMaterial({map:t,transparent:true,depthWrite:false,fog:false,toneMapped:false}));const k=(o.size||.5)/fs*.55;s.scale.set(cv.width*k,cv.height*k,1);s.userData.base=s.scale.clone();return s}
function pop(s,k){s.visible=k>0.001;s.scale.copy(s.userData.base).multiplyScalar(Math.max(0,k))}
function orb(n,col){const g=new THREE.Group();const m=mesh(new THREE.SphereGeometry(.32,32,24),M(col,{emissive:C(col),emissiveIntensity:.25,roughness:.35}),false);g.add(m);const gl=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,color:C(col),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));gl.scale.set(1.3,1.3,1);gl.material.opacity=.35;g.add(gl);const l=label(String(n),{fs:90,bg:'rgba(0,0,0,0)',fg:'#5A1E36',size:.55});l.position.z=.45;g.add(l);return g}
const TTL=document.getElementById('ttl');function title(str,t,t0){const p=oC(prog(t,t0,t0+.6));TTL.textContent=str;TTL.style.opacity=p;TTL.style.letterSpacing=(8+14*(1-p))+'px';TTL.style.transform=`translateY(${30*(1-p)}px)`}
function camAt(t,p0,p1,look){const q=ioS(clamp(t/DUR));CAM.position.set(p0[0]+(p1[0]-p0[0])*q,p0[1]+(p1[1]-p0[1])*q,p0[2]+(p1[2]-p0[2])*q);CAM.lookAt(...look)}
let frame=t=>{};let ready=false;
'''

SCENES = {
'quarrel': r'''
const w=woman({dress:'#B86A6A'}),m=man();w.position.set(-.85,0,0);w.rotation.y=.55;m.position.set(.85,0,0);m.rotation.y=-.55;S.add(w,m);
const b=[bolt(),bolt(),bolt()];b.forEach((x,i)=>{x.position.set(-.3+i*.3,2.55+(i%2)*.25,0);x.scale.setScalar(.6+.15*i);S.add(x)});
const L1=label('!!!',{jag:true,bg:'#D0453E',fg:'#fff',fs:80,size:.7}),L2=label('?!',{jag:true,bg:'#7A2A55',fg:'#fff',fs:80,size:.7});L1.position.set(-1.35,2.3,0);L2.position.set(1.35,2.35,0);S.add(L1,L2);
frame=t=>{const sh=Math.sin(t*18);mood(w.userData.f,'sad');mood(m.userData.f,'wide');
 setLimb(w.userData.A[1],2.2+sh*.25,-.4,0,-.6);setLimb(w.userData.A[0],-.15,0);setLimb(m.userData.A[0],-2.0-sh*.25,-.5,0,-.4);setLimb(m.userData.A[1],.15,0);
 w.userData.head.rotation.z=.1*sh;m.userData.head.rotation.z=-.1*sh;
 b.forEach((x,i)=>{x.visible=Math.sin(t*10+i*2.1)>.3;x.rotation.z=.3*Math.sin(t*20+i)});
 pop(L1,spr(t,.15,2.4,7));pop(L2,spr(t,.45,2.4,7));title('ҚАЛАЙ ҰРЫСПАУҒА БОЛАДЫ?',t,(K[4]||1)-.2);
 camAt(t,[0,1.7,7.6],[0,1.6,6.6],[0,1.45,0])};''',
'three': r'''
const w=woman(),m=man();w.position.set(-.45,0,0);m.position.set(.45,0,0);w.rotation.y=.15;m.rotation.y=-.15;S.add(w,m);
const O=[orb(1,'#FFD27A'),orb(2,'#FFB38A'),orb(3,'#FF9AA8')];O.forEach(o=>S.add(o));
frame=t=>{mood(w.userData.f,'smile',t%3>2.85);mood(m.userData.f,'smile',(t+1)%3>2.85);setLimb(w.userData.A[1],.55,0,.2);setLimb(m.userData.A[0],-.55,0,-.2);setLimb(w.userData.A[0],-.1);setLimb(m.userData.A[1],.1);
 O.forEach((o,i)=>{const k=oB(prog(t,(K[0]||.3)+i*.25,(K[0]||.3)+i*.25+.6));o.scale.setScalar(k);o.position.set(-1.2+i*1.2,2.6+Math.sin(i/2*Math.PI)*.3+Math.sin(t*2+i)*.05,-.3);o.children[0].rotation.y=t});
 title('3 ЕРЕЖЕ',t,K[1]||.5);camAt(t,[0,1.6,7.8],[0,1.7,6.8],[0,1.7,0])};''',
'anger': r'''
const w=woman();S.add(w);const cl=cloud();cl.position.set(0,2.45,0);S.add(cl);const bl=bolt();bl.position.set(.05,1.95,.2);bl.scale.setScalar(.55);S.add(bl);
const red=new THREE.PointLight(0xff3a1e,0,6);red.position.set(0,1.3,1);S.add(red);
const aura=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,color:C('#FF4A2E'),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));aura.position.set(0,1.2,-.3);aura.scale.set(3.2,3.6,1);S.add(aura);
frame=t=>{const p=oC(prog(t,DUR*.4,DUR));setMood(lerpP(PAL.storm,PAL.dusk,p));const f=1-p,sh=Math.sin(t*16)*f;
 mood(w.userData.f,p<.5?'sad':'closed');setLimb(w.userData.A[0],-2.3*f-.1+sh*.15,-.3*f,-.4*f);setLimb(w.userData.A[1],2.3*f+.1-sh*.15,-.3*f,.4*f);
 w.userData.head.rotation.z=.08*sh;red.intensity=3*f*(1+.3*Math.sin(t*9));aura.material.opacity=.7*f;
 cl.scale.setScalar(.5+.5*f);cl.position.y=2.45+.3*p;bl.visible=f>.2&&Math.sin(t*11)>.2;
 title('1 · АШУДЫ БАСҚАРУ',t,K[0]||.1);camAt(t,[0,1.5,6.4],[0,1.6,5.4],[0,1.55,0])};''',
'words': r'''
const w=woman(),m=man();w.position.set(-1.6,0,0);w.rotation.y=.7;m.position.set(1.6,0,0);m.rotation.y=-.7;S.add(w,m);
const cpL=[new THREE.Plane(new THREE.Vector3(-1,0,0),0)],cpR=[new THREE.Plane(new THREE.Vector3(1,0,0),0)];
const hL=heart(),hR=heart();hL.material=hL.material.clone();hL.material.clippingPlanes=cpL;hR.material=hR.material.clone();hR.material.clippingPlanes=cpR;
const H=new THREE.Group();H.add(hL,hR);H.position.set(0,1.75,0);S.add(H);const hl=new THREE.PointLight(0xff5c7a,2,5);hl.position.set(0,1.75,.8);S.add(hl);
const SH=[];for(let i=0;i<5;i++){const c=mesh(new THREE.ConeGeometry(.06,.35,8),M('#FFE6C8',{emissive:C('#FFC890'),emissiveIntensity:1.4}),false);c.rotation.z=Math.PI/2;S.add(c);SH.push(c)}
frame=t=>{const sh=KK('shoot',.4),cr=KK('crack',DUR*.7);const c=oC(prog(t,cr-.1,cr+.6));
 mood(w.userData.f,c>.2?'sad':'smile');mood(m.userData.f,'sad');setLimb(m.userData.A[0],-1.5,-.3,0,-.1);setLimb(m.userData.A[1],.1);setLimb(w.userData.A[0],-.1);setLimb(w.userData.A[1],.15);
 const k=oB(prog(t,0,.4));H.scale.setScalar(k*.9);H.rotation.y=Math.sin(t*1.5)*.4;H.position.y=1.75+Math.sin(t*2)*.05;
 hL.position.x=-.25*c;hR.position.x=.25*c;hL.rotation.z=.35*c;hR.rotation.z=-.35*c;[hL,hR].forEach(h=>{h.material.color.set(c>.1?'#C24A60':'#FF5C7A');h.material.emissiveIntensity=.6*(1-c*.6)});hl.intensity=2*(1-c*.5);
 SH.forEach((s,i)=>{const q=prog(t,sh+i*.22,sh+i*.22+.7);s.visible=q>0&&q<1;s.position.set(1.2-1.1*q,1.9+(i-2)*.08+Math.sin(q*Math.PI)*.15,.1)});
 camAt(t,[0,1.6,7.4],[0,1.65,6.4],[0,1.5,0])};''',
'kids': r'''
const w=woman({dress:'#7A6A9A'}),m=man();w.position.set(-1.3,0,-3);w.rotation.y=.6;m.position.set(.2,0,-3);m.rotation.y=-.6;S.add(w,m);
const k=kid({shirt:'#E8C26A'});k.position.set(1.45,0,1.3);k.rotation.y=-.35;S.add(k);
const b=bolt();b.position.set(-.55,2.05,-3);b.scale.setScalar(.6);S.add(b);const L=label('!!!',{jag:true,bg:'#C23A48',fg:'#fff',fs:80,size:.6});L.position.set(-.55,2.45,-3);S.add(L);
const tear=mesh(new THREE.SphereGeometry(.035,12,10),M('#BFD4FF',{emissive:C('#8FB0FF'),emissiveIntensity:.8}),false);S.add(tear);
frame=t=>{const sh=Math.sin(t*16);mood(w.userData.f,'sad');mood(m.userData.f,'wide');mood(k.userData.f,'sad',true);
 setLimb(w.userData.A[1],2.1+sh*.3,-.3,0,-.5);setLimb(m.userData.A[0],-2.0-sh*.3,-.4);
 setLimb(k.userData.A[0],-2.6,0,1.9);setLimb(k.userData.A[1],2.6,0,-1.9);k.rotation.z=.03*Math.sin(t*30);k.userData.head.rotation.x=.15;
 b.visible=Math.sin(t*9)>.2;pop(L,spr(t,.2,2.4,7));
 const q=(t*1.1)%1;tear.position.set(1.45+.12,1.62-q*.9,1.3+.42);tear.visible=q<.9;
 title('2 · БАЛАНЫҢ КӨЗІНШЕ ЕМЕС',t,.15);camAt(t,[1.0,1.3,5.6],[1.25,1.2,4.6],[.6,1.2,0])};''',
'aside': r'''
const w=woman(),m=man();S.add(w,m);
const door=new THREE.Group();door.position.set(2.6,0,-.5);door.rotation.y=-.35;S.add(door);
const fr=M('#2A1C24');[[-.62,1.15,.12,2.4],[.62,1.15,.12,2.4],[0,2.38,1.36,.12]].forEach(([x,y,w_,h])=>{const b=mesh(new THREE.BoxGeometry(w_,h,.16),fr);b.position.set(x,y,0);door.add(b)});
const lit=mesh(new THREE.PlaneGeometry(1.12,2.3),new THREE.MeshBasicMaterial({color:C(P.sun)}),false);lit.position.set(0,1.15,0);door.add(lit);
const dl=new THREE.PointLight(C(P.sun),3,6);dl.position.set(0,1.2,.8);door.add(dl);
const L=label('екеуара сөйлесейік',{tail:true,fs:56,size:.55});L.position.set(0,2.75,0);S.add(L);
frame=t=>{const end=DUR-.9,q=ioS(prog(t,.2,end)),cls=oC(prog(t,end,DUR-.1));
 const x=-1.6+3.9*q;w.position.set(x-.35,0,-.1*q);m.position.set(x+.35,0,0);w.rotation.y=m.rotation.y=q>0&&q<1?1.0:.2;
 const mv=q>0&&q<1?1:0;walk(m,t,.55*mv);w.position.y=Math.abs(Math.sin(t*7))*.04*mv;setLimb(w.userData.A[1],.5,0);setLimb(m.userData.A[0],-.5,0);setLimb(w.userData.A[0],-.1+.3*Math.sin(t*7)*mv);setLimb(m.userData.A[1],.1-.3*Math.sin(t*7)*mv);
 mood(w.userData.f,'smile');mood(m.userData.f,'smile');w.visible=m.visible=cls<.5;lit.scale.x=1-cls;dl.intensity=3*(1-cls);
 pop(L,spr(t,K[2]||.6,2.4,7));L.position.x=Math.min(x,1.3);camAt(t,[0,1.6,8.2],[.4,1.6,7.4],[.4,1.4,0])};''',
'secret': r'''
const hs=new THREE.Group();S.add(hs);const wm=M('#E7D3C2'),rm=M('#B4545A');
const body=mesh(new THREE.BoxGeometry(2.2,1.5,1.8),wm);body.position.y=.75;hs.add(body);
const rs=new THREE.Shape();rs.moveTo(-1.35,0);rs.lineTo(0,1.05);rs.lineTo(1.35,0);rs.lineTo(-1.35,0);const roof=mesh(new THREE.ExtrudeGeometry(rs,{depth:2.1,bevelEnabled:true,bevelThickness:.05,bevelSize:.05}),rm);roof.position.set(0,1.5,-1.05);hs.add(roof);
const ch=mesh(new THREE.BoxGeometry(.28,.6,.28),rm);ch.position.set(.6,2.2,-.3);hs.add(ch);
const wl=new THREE.MeshStandardMaterial({color:C('#FFD9A0'),emissive:C('#FFB860'),emissiveIntensity:1.4});[[-.6,.9],[.6,.9]].forEach(([x,y])=>{const p=mesh(new THREE.PlaneGeometry(.5,.45),wl,false);p.position.set(x,y,.91);hs.add(p)});
const dr=mesh(new THREE.PlaneGeometry(.45,.8),M('#7A4A3A'),false);dr.position.set(0,.4,.91);hs.add(dr);
const hl=new THREE.PointLight(0xffb860,2,4);hl.position.set(0,.9,1.4);hs.add(hl);
const dome=mesh(new THREE.SphereGeometry(2.1,48,24,0,Math.PI*2,0,Math.PI/2),new THREE.MeshStandardMaterial({color:C('#FFE8C8'),emissive:C('#FFC88A'),emissiveIntensity:.5,transparent:true,opacity:.18,side:THREE.DoubleSide,depthWrite:false}),false);S.add(dome);
const ring=mesh(new THREE.TorusGeometry(2.1,.03,8,96),M('#FFE0B0',{emissive:C('#FFD090'),emissiveIntensity:1.5}),false);ring.rotation.x=Math.PI/2;S.add(ring);
const g1=woman({dress:'#8A7AA8'}),g2=woman({dress:'#A88A7A'});g1.scale.setScalar(.8);g2.scale.setScalar(.8);g1.position.set(-3.1,0,.6);g1.rotation.y=.9;g2.position.set(3.1,0,.6);g2.rotation.y=-.9;S.add(g1,g2);
frame=t=>{const lk=KK('lock',DUR*.7),d=oC(prog(t,lk-.8,lk+.2));dome.scale.setScalar(Math.max(.001,d));ring.scale.setScalar(Math.max(.001,d));dome.visible=ring.visible=d>.01;
 [g1,g2].forEach((g,i)=>{const s=i?-1:1;const push=d*.25*Math.abs(Math.sin(t*4+i));g.position.x=s*(-3.1)+(-s)*0+s*-push*0;g.position.x=(i?3.1:-3.1)+(i?push:-push);mood(g.userData.f,d>.5?'wide':'smile');setLimb(g.userData.A[i?0:1],(i?-1:1)*1.3,-.6,0,-.4)});
 hs.rotation.y=Math.sin(t*.3)*.15;title('3 · СЫР — ҮЙДЕ ҚАЛСЫН',t,.15);camAt(t,[0,2.0,9.4],[0,2.1,8.2],[0,1.2,0])};''',
'gossip': r'''
const w=woman(),m=man();w.position.set(-2.3,0,0);m.position.set(-.9,0,0);w.rotation.y=.5;m.rotation.y=-.5;S.add(w,m);
const G=[woman({dress:'#8A7AA8'}),woman({dress:'#7AA89A'}),woman({dress:'#B8907A'})];G.forEach((g,i)=>{g.scale.setScalar(.85);g.position.set(1.2+i*.75,0,-.4+(i%2)*.3);g.rotation.y=i==2?-.6:.3;S.add(g)});
const B=[label('• • •',{tail:true,fs:60,size:.45}),label('• • •',{tail:true,fs:60,size:.45})];B[0].position.set(1.4,2.05,0);B[1].position.set(2.3,2.15,0);S.add(...B);
const T=new THREE.Group();const b1=bolt(),b2=bolt();b1.scale.setScalar(.55);b2.scale.setScalar(.55);b1.position.set(-.25,0,.05);b2.position.set(.25,0,.05);T.add(b1,b2);T.position.set(2.0,2.75,0);S.add(T);
const HS=[];for(let i=0;i<5;i++){const h=heart('#FF7A90',.8);h.scale.setScalar(.18);S.add(h);HS.push(h)}
frame=t=>{const hg=KK('hug',.5),mm=KK('mem',DUR*.7),h=oC(prog(t,hg-.3,hg+.5));
 w.position.x=-2.3+.45*h;m.position.x=-.9-.45*h;setLimb(w.userData.A[1],1.2*h+.1,-.8*h,.6*h);setLimb(m.userData.A[0],-1.2*h-.1,-.8*h,-.6*h);mood(w.userData.f,h>.5?'closed':'sad');mood(m.userData.f,h>.5?'closed':'sad');
 HS.forEach((x,i)=>{const q=prog(t,hg+.2+i*.18,hg+1.6+i*.18);x.visible=q>0&&q<1;x.position.set(-1.6+(i-2)*.12,2.0+q*1.2,.2);x.rotation.y=t*2})
 G.forEach((g,i)=>{mood(g.userData.f,i==1?'wide':'smile');setLimb(g.userData.A[1],.6+.2*Math.sin(t*6+i),-.8,0,-1.2);g.userData.head.rotation.z=.12*Math.sin(t*3+i)});
 B.forEach((b,i)=>pop(b,spr(t,.3+i*.35,2.4,7)));const k=oB(prog(t,mm-.2,mm+.35));T.scale.setScalar(Math.max(.001,k));T.visible=k>.01;b1.visible=b2.visible=Math.sin(t*9)>-.3;
 camAt(t,[0,1.8,8.6],[0,1.8,7.8],[0,1.5,0])};''',
'senmen': r'''
const w=woman(),m=man();w.position.set(-.95,0,0);w.rotation.y=.5;m.position.set(.95,0,0);m.rotation.y=-.5;S.add(w,m);
const bad=label('«Сен жалқаусың!»',{jag:true,bg:'#D0453E',fg:'#fff',fs:62,size:.55}),good=label('«Маған көмек керек»',{tail:true,fs:62,size:.55,fg:'#6A3050'});bad.position.set(-.7,2.3,0);good.position.set(-.7,2.3,0);S.add(bad,good);
const X=new THREE.Group();[1,-1].forEach(s=>{const b=mesh(new THREE.BoxGeometry(1.9,.08,.04),M('#fff',{emissive:C('#fff'),emissiveIntensity:1}),false);b.rotation.z=s*.32;X.add(b)});X.position.set(-.7,2.3,.1);S.add(X);
const HS=[];for(let i=0;i<6;i++){const h=heart('#FF7A90',.8);h.scale.setScalar(.16);S.add(h);HS.push(h)}
frame=t=>{const bd=KK('bad',1.5),gd=KK('good',DUR*.6),ez=KK('easy',DUR-1.2);
 const phase=t<gd-.3?0:1;pop(bad,phase?Math.max(0,1-oC(prog(t,gd-.3,gd)))*1:spr(t,bd-.1,2.4,7));const xk=oC(prog(t,gd-.9,gd-.5));X.visible=xk>0&&t<gd;X.scale.set(xk,1,1);
 pop(good,spr(t,gd,2.4,7));
 const c=oC(prog(t,gd+.2,gd+1.0));m.position.x=.95-.3*c;mood(w.userData.f,phase?'smile':(t>bd?'sad':'smile'));mood(m.userData.f,t<bd?'smile':(c>.3?'closed':'sad'));
 setLimb(w.userData.A[1],t>bd&&!phase?1.4+.2*Math.sin(t*14):.4*c,-.6,0,-.3);setLimb(m.userData.A[0],-1.0*c-.1,-.9*c,-.4*c);setLimb(w.userData.A[0],-.1);setLimb(m.userData.A[1],.1);
 HS.forEach((x,i)=>{const q=prog(t,ez+i*.15,ez+1.4+i*.15);x.visible=q>0&&q<1;x.position.set((rnd(i)-.5)*1.2,1.9+q*1.1,.3);x.rotation.y=t*2});
 title('«СЕН» ЕМЕС — «МЕН»',t,.15);camAt(t,[0,1.6,7.4],[0,1.65,6.4],[0,1.55,0])};''',
'family': r'''
const w=woman(),m=man(),k=kid({pony:true,shirt:'#F2A0A8'});w.position.set(-.9,0,0);m.position.set(.9,0,0);k.position.set(0,0,.15);w.rotation.y=.15;m.rotation.y=-.15;S.add(w,m,k);
const HS=[];for(let i=0;i<9;i++){const h=heart('#FF9AA8',.9);h.scale.setScalar(.14+.08*rnd(i));S.add(h);HS.push(h)}
frame=t=>{mood(w.userData.f,'smile',t%3.2>3.05);mood(m.userData.f,'smile',(t+1.3)%3.2>3.05);mood(k.userData.f,'closed');
 setLimb(w.userData.A[1],.75,0,.2);setLimb(k.userData.A[0],-.9,0);setLimb(k.userData.A[1],.9,0);setLimb(m.userData.A[0],-.75,0,-.2);setLimb(w.userData.A[0],-.1);setLimb(m.userData.A[1],.1);
 k.position.y=Math.abs(Math.sin(t*5))*.06;
 HS.forEach((x,i)=>{const q=((t*.35+rnd(i)))%1;x.position.set((rnd(i+3)-.5)*3.4,1.2+q*2.4,-.6+rnd(i+5));x.rotation.y=t*1.5+i;x.visible=true;x.material.opacity=1});
 title('ОТБАСЫ БЕРІК БОЛСЫН',t,KK('title',DUR*.4));camAt(t,[0,1.5,7.6],[0,1.6,6.4],[0,1.45,0])};''',
}
TAIL = r'''
window.frameAt=async t=>{if(!ready){await document.fonts.load('80px H');ready=true;__BUILD__}
 frame(t);dust.forEach(s=>{const u=s.userData;s.position.set(u.x+Math.sin(t*.5+u.z)*.2,(u.y+t*u.v)%4,u.z)});R.render(S,CAM);return null};
</script></body></html>'''

RENDER = r'''
import sys, json, os
from playwright.sync_api import sync_playwright
html, outdir, dur, fps, still = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
os.makedirs(outdir, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--disable-web-security'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('file://' + html); pg.wait_for_function('window.frameAt !== undefined')
    ts = json.loads(still) if still != '-' else [i / fps for i in range(int(round(dur * fps)))]
    for i, t in enumerate(ts):
        pg.evaluate('t => window.frameAt(t)', t)
        pg.screenshot(path=os.path.join(outdir, '%05d.jpg' % i), type='jpeg', quality=93)
    b.close()
'''

out_dir = os.path.join(J, 'broll_3d'); os.makedirs(out_dir, exist_ok=True)
rp = os.path.join(out_dir, '_render.py'); open(rp, 'w').write(RENDER)
only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
if only: only = [x for x in only if not x.startswith('--')]
njobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 3
PY = HOME + '/venv/bin/python'
items, tasks = [], []
for n, (name, a, b, extra) in enumerate(SC):
    a = ci(a); b = ci(b) if b in SRC else ci(b) - 1
    t0 = max(0, ws(a) - 0.12); t1 = max(we(b) + 0.15, ws(a) + 2.0)
    if name == 'family': t1 = TOTAL + END_HOLD
    data = {'k': [round(ws(i) - t0, 3) for i in range(a, b + 1)]}
    for k, v in extra.items():
        data[k] = (ci(v) - a) if isinstance(v, int) else v
    dur = round(t1 - t0, 3)
    build = SCENES[name]
    html = (HEAD.replace('__FONT__', FONT).replace('__THREE__', THREE).replace('__DUR__', '%.3f' % dur).replace('__DATA__', json.dumps(data))
            + 'function __build(){' + build + '}' + TAIL.replace('__BUILD__', '__build();'))
    hp = os.path.abspath(os.path.join(out_dir, 's%02d_%s.html' % (n, name))); open(hp, 'w', encoding='utf-8').write(html)
    mp = os.path.abspath(os.path.join(out_dir, 's%02d_%s.mp4' % (n, name)))
    items.append(dict(name=name, t0=round(t0, 3), t1=round(t1, 3), file=mp))
    if not only or name in only:
        tasks.append((name, hp, mp, dur))
def work(job):
    name, hp, mp, dur = job
    fd = hp[:-5] + '_frames'; shutil.rmtree(fd, ignore_errors=True)
    if '--still' in sys.argv:
        ts = [round(dur * x, 3) for x in (0.2, 0.55, 0.95)]
        r = subprocess.run([PY, '-I', rp, hp, fd, str(dur), '30', json.dumps(ts)], capture_output=True, text=True)
        if r.returncode: return name + ' ERR ' + r.stderr[-800:]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-filter_threads', '1', '-i', fd + '/%05d.jpg', '-vf', 'scale=640:-2,tile=3x1', '-frames:v', '1', os.path.join(out_dir, 'still_%s.jpg' % name)])
        return name + ' still'
    r = subprocess.run([PY, '-I', rp, hp, fd, str(dur), '30', '-'], capture_output=True, text=True)
    if r.returncode: return name + ' ERR ' + r.stderr[-800:]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', fd + '/%05d.jpg', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-t', '%.3f' % dur, mp], check=True)
    shutil.rmtree(fd, ignore_errors=True)
    return name + ' ok'
with cf.ThreadPoolExecutor(njobs) as ex:
    for res in ex.map(work, tasks): print(res, flush=True)
json.dump(items, open(os.path.join(J, 'broll_anim.json'), 'w'), indent=1)
print(json.dumps([(i['name'], i['t0'], i['t1']) for i in items]))
