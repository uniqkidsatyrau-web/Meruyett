"""Notebook doodle B-roll (1920x1080): lined paper, ballpoint-ink stick figures with boiling hand-drawn lines,
draw-on strokes, felt-tip colour fills, handwritten Caveat titles with highlighter.
usage: doodle_scenes.py jobdir [--only name ...] [--still]  -> jobdir/broll_doodle/*.mp4 + broll_anim.json"""
import json, os, sys
sys.path.insert(0, '/home/user/Meruyett/.claude/skills/montazh-golova/scripts')
import mz
from render_html import render, stills
J = sys.argv[1]
W = json.load(open(os.path.join(J, 'words_cut.json'), encoding='utf-8'))
TOTAL = json.load(open(os.path.join(J, 'pieces.json')))['total']
FONT = os.path.abspath(os.path.join(mz.home(), 'fonts', 'Caveat', 'Caveat-600.ttf'))
END_HOLD = 1.5
SRC = {}
for _k, _w in enumerate(W): SRC.setdefault(_w['src'], _k)
def ci(src):
    while src not in SRC: src += 1
    return SRC[src]
def ws(i): return W[i]['s']
def we(i): return W[i]['e']

SC = [('quarrel', 27, 36, {}), ('three', 59, 69, {}), ('anger', 78, 84, {}),
      ('words', 111, 128, {'shoot': 112, 'crack': 125}), ('kids', 165, 176, {}),
      ('aside', 235, 244, {}), ('secret', 251, 267, {'lock': 266}),
      ('gossip', 309, 319, {'hug': 310, 'mem': 316}),
      ('senmen', 375, 420, {'bad': 388, 'good': 400, 'easy': 417}),
      ('family', 446, 454, {'title': 452})]

HEAD = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:H;src:url("file://__FONT__")}
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#FBF8F0}
svg{position:absolute;left:0;top:0}
</style></head><body><svg id="s" width="1920" height="1080" viewBox="0 0 1920 1080"></svg><script>
const DUR=__DUR__, D=__DATA__, K=D.k||[];
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), prog=(t,a,b)=>clamp((t-a)/(b-a));
const oB=(p,s=1.7)=>{p-=1;return p*p*((s+1)*p+s)+1}, oC=p=>1-Math.pow(1-p,3), ioS=p=>.5-.5*Math.cos(Math.PI*p);
const spr=(t,t0,f=2.2,d=6.5)=>{const x=t-t0;return x<=0?0:1-Math.exp(-d*x)*Math.cos(2*Math.PI*f*x)};
const rnd=i=>{let x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const KK=(n,def)=>(D[n]!==undefined&&K[D[n]]!==undefined)?K[D[n]]:def;
const INK='#24315E', RED='#D8433A', PINK='#F7B9C6', BLUE='#A9D3F2', YEL='#FFE36A', GRN='#BFE3B4', ORG='#FFC58A', LIL='#D9C7F2';
const svg=document.getElementById('s');
const g=(c,tr='')=>`<g transform="${tr}">${c}</g>`;
const T=(x,y,s=1,r=0)=>`translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${r.toFixed(2)}) scale(${Math.max(0,s).toFixed(4)})`;
let W8=6;   // stroke width
// draw-on stroke: p 0..1
const st=(d,p=1,col=INK,w=W8,extra='')=>p<=0?'':`<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="${(1-clamp(p)).toFixed(3)}" ${extra}/>`;
const fillp=(d,col,p=1,dx=7,dy=5)=>p<=0?'':`<path d="${d}" fill="${col}" opacity="${(.85*clamp(p*2)).toFixed(2)}" transform="translate(${dx},${dy})"/>`;
const L=(x1,y1,x2,y2,p=1,col=INK,w=W8)=>st(`M${x1.toFixed(1)} ${y1.toFixed(1)} L${x2.toFixed(1)} ${y2.toFixed(1)}`,p,col,w);
const circ=(cx,cy,r)=>`M${cx-r} ${cy} a${r} ${r} 0 1 0 ${2*r} 0 a${r} ${r} 0 1 0 ${-2*r} 0`;
// hand-made circle (slightly open, overshoot)
const hcirc=(cx,cy,r,seed=1)=>{let d='';const n=26;for(let i=0;i<=n+2;i++){const a=-1.9+i/n*Math.PI*2,rr=r*(1+.04*Math.sin(i*1.7+seed));d+=(i?'L':'M')+(cx+Math.cos(a)*rr).toFixed(1)+' '+(cy+Math.sin(a)*rr).toFixed(1)}return d};
function paper(){let s=`<rect width="1920" height="1080" fill="#FBF8F0"/><rect width="1920" height="1080" filter="url(#grain)" opacity=".35"/>`;
 for(let y=150;y<1080;y+=56)s+=`<line x1="0" y1="${y}" x2="1920" y2="${y}" stroke="#AFC6E6" stroke-width="2" opacity=".8"/>`;
 s+=`<line x1="170" y1="0" x2="170" y2="1080" stroke="#E79A9A" stroke-width="2.5"/><line x1="178" y1="0" x2="178" y2="1080" stroke="#E79A9A" stroke-width="1.5" opacity=".6"/>`;
 for(let i=0;i<3;i++)s+=`<circle cx="70" cy="${240+i*300}" r="22" fill="#EDE6D6" stroke="#D6CDB8" stroke-width="2"/>`;return s}
const DEFS=t=>`<defs><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .55  0 0 0 0 .5  0 0 0 0 .42  0 0 0 .5 0"/></filter>
<filter id="boil" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="turbulence" baseFrequency=".018" numOctaves="2" seed="${Math.floor(t*8)%6+1}" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter></defs>`;
// ---------- faces ----------
function face(cx,cy,m,s=1){let o=`<circle cx="${cx-11*s}" cy="${cy-6*s}" r="${4*s}" fill="${INK}"/><circle cx="${cx+11*s}" cy="${cy-6*s}" r="${4*s}" fill="${INK}"/>`;
 if(m=='closed')o=st(`M${cx-17*s} ${cy-6*s} q${6*s} ${5*s} ${12*s} 0 M${cx+5*s} ${cy-6*s} q${6*s} ${5*s} ${12*s} 0`,1,INK,3.5);
 if(m=='angry')o+=st(`M${cx-19*s} ${cy-18*s} L${cx-5*s} ${cy-12*s} M${cx+19*s} ${cy-18*s} L${cx+5*s} ${cy-12*s}`,1,INK,3.5);
 if(m=='smile'||m=='closed')o+=st(`M${cx-12*s} ${cy+7*s} Q${cx} ${cy+19*s} ${cx+12*s} ${cy+7*s}`,1,INK,3.5);
 else if(m=='sad'||m=='angry')o+=st(`M${cx-11*s} ${cy+15*s} Q${cx} ${cy+5*s} ${cx+11*s} ${cy+15*s}`,1,INK,3.5);
 else if(m=='wide')o+=`<ellipse cx="${cx}" cy="${cy+11*s}" rx="${7*s}" ry="${9*s}" fill="none" stroke="${INK}" stroke-width="3.5"/>`;
 else o+=L(cx-8*s,cy+11*s,cx+8*s,cy+11*s,1,INK,3.5);
 return o}
// ---------- stick figures (origin = feet, height ~300) ----------
// pose: la/lb (left arm upper/lower, deg from down, + = outward), ra/rb, ll/rl legs, face
function arm(sx,sy,a,b,side,p,len1=62,len2=56){const r=Math.PI/180,ex=sx+side*Math.sin(a*r)*len1,ey=sy+Math.cos(a*r)*len1,hx=ex+side*Math.sin((a+b)*r)*len2,hy=ey+Math.cos((a+b)*r)*len2;
 return {d:st(`M${sx} ${sy} L${ex.toFixed(1)} ${ey.toFixed(1)} L${hx.toFixed(1)} ${hy.toFixed(1)}`,p),hx,hy}}
function man(o={}){const p=o.p===undefined?1:o.p,P=o;let s='';const q=k=>clamp(p*3-k);
 s+=st(hcirc(0,-268,36,2),q(0));s+=st(`M-28 -292 q10 -22 28 -14 q12 -16 30 4`,q(0.3),INK,5);
 s+=L(0,-232,0,-112,q(.6));
 s+=st(`M${-Math.sin((P.ll||12)*Math.PI/180)*112} 0 L0 -112 L${Math.sin((P.rl||12)*Math.PI/180)*112} 0`,q(1));
 s+=arm(0,-212,P.la??20,P.lb??10,-1,q(1.5)).d+arm(0,-212,P.ra??20,P.rb??10,1,q(1.5)).d;
 if(p>.6)s+=face(0,-266,P.face||'smile');
 return g(s,T(P.x||0,P.y||0,P.s||1,P.rot||0)+(P.flip?' scale(-1,1)':''))}
function woman(o={}){const p=o.p===undefined?1:o.p,P=o;let s='';const q=k=>clamp(p*3-k),col=P.col||PINK;
 const scarf='M-44 -258 Q-56 -318 0 -322 Q56 -318 44 -258 Q36 -214 0 -210 Q-36 -214 -44 -258 Z';
 const dress='M-24 -214 L-74 -52 Q0 -40 74 -52 L24 -214 Z';
 s+=fillp(dress,col,q(1.2))+fillp(scarf,P.scarf||'#FFF0F3',q(.4));
 s+=st(scarf,q(0));s+=st(hcirc(0,-264,28,4),q(.3),INK,4.5);
 s+=st(dress,q(.7));
 s+=L(-26,-48,-30,0,q(1.4))+L(26,-48,30,0,q(1.4));
 s+=arm(-14,-196,P.la??20,P.lb??10,-1,q(1.6),56,52).d+arm(14,-196,P.ra??20,P.rb??10,1,q(1.6),56,52).d;
 if(p>.6)s+=face(0,-262,P.face||'smile',.85);
 return g(s,T(P.x||0,P.y||0,P.s||1,P.rot||0)+(P.flip?' scale(-1,1)':''))}
function kid(o={}){return man(Object.assign({},o,{s:(o.s||1)*.62}))}
// ---------- props ----------
const heartD=(x,y,r)=>`M${x} ${y+r*.9} C${x-r*1.6} ${y-r*.1} ${x-r*.9} ${y-r*1.3} ${x} ${y-r*.45} C${x+r*.9} ${y-r*1.3} ${x+r*1.6} ${y-r*.1} ${x} ${y+r*.9} Z`;
const heart=(x,y,r,p=1,col=RED)=>fillp(heartD(x,y,r),'#FF8FA3',p,5,4)+st(heartD(x,y,r),p,col,5);
const bolt=(x,y,s=1,p=1)=>{const d=`M${x} ${y} l${-30*s} ${60*s} l${26*s} ${-4*s} l${-24*s} ${62*s} l${50*s} ${-76*s} l${-26*s} ${4*s} l${22*s} ${-46*s} Z`;return fillp(d,YEL,p,4,3)+st(d,p,INK,4.5)};
function bubble(x,y,w,h,text,p=1,o={}){if(p<=0)return '';const fs=o.fs||64,r=h/2;
 let d=`M${x-w/2+r} ${y-h/2} L${x+w/2-r} ${y-h/2} Q${x+w/2} ${y-h/2} ${x+w/2} ${y} Q${x+w/2} ${y+h/2} ${x+w/2-r} ${y+h/2} L${x-w*.05} ${y+h/2} L${x-w*.22} ${y+h/2+42} L${x-w*.2} ${y+h/2} L${x-w/2+r} ${y+h/2} Q${x-w/2} ${y+h/2} ${x-w/2} ${y} Q${x-w/2} ${y-h/2} ${x-w/2+r} ${y-h/2} Z`;
 if(o.flip)d=d.replace(/L(\S+) (\S+) L(\S+) (\S+) L(\S+) (\S+) L/,(m)=>m);
 const k=oB(clamp(p*1.4));
 return g(fillp(d,o.fill||'#FFFFFF',1,0,0)+(o.color?fillp(d,o.color,1,6,5):'')+st(d,1,o.ink||INK,5)+`<text x="${x}" y="${y+fs*.32}" text-anchor="middle" font-family="H" font-size="${fs}" fill="${o.ink||INK}">${text}</text>`,`translate(${x},${y}) scale(${k}) translate(${-x},${-y})`)}
let TT='';
function title(str,t,t0,x=960,y=120,fs=118){const p=prog(t,t0,t0+.7);if(p<=0)return '';const w=str.length*fs*.42;
 const hl=st(`M${x-w/2-20} ${y-fs*.18} L${x+w/2+20} ${y-fs*.24}`,prog(t,t0+.35,t0+.9),YEL,fs*.62,'opacity=".75" stroke-linecap="butt"');
 const n=Math.ceil(str.length*oC(p));
 TT=hl+`<text x="${x}" y="${y+fs*.12}" text-anchor="middle" font-family="H" font-size="${fs}" fill="${INK}">${str.slice(0,n)}</text>`;return ''}
function cloud(x,y,s=1,p=1,col='#C9CCD8'){const d=`M${x-90*s} ${y+30*s} Q${x-130*s} ${y-10*s} ${x-80*s} ${y-30*s} Q${x-70*s} ${y-80*s} ${x-10*s} ${y-60*s} Q${x+30*s} ${y-100*s} ${x+70*s} ${y-50*s} Q${x+130*s} ${y-50*s} ${x+100*s} ${y+10*s} Q${x+120*s} ${y+50*s} ${x+60*s} ${y+40*s} Q${x} ${y+70*s} ${x-40*s} ${y+40*s} Q${x-80*s} ${y+60*s} ${x-90*s} ${y+30*s} Z`;return fillp(d,col,p,6,5)+st(d,p,INK,5)}
function scribble(cx,cy,r,t,p,col=RED){let d='';for(let i=0;i<40;i++){const a=i*.9+t*6,rr=r*(.7+.3*Math.sin(i*2.3+t*9));d+=(i?'L':'M')+(cx+Math.cos(a)*rr).toFixed(1)+' '+(cy+Math.sin(a)*rr*.6).toFixed(1)}return st(d,p,col,4)}
function numc(n,x,y,p,col){if(p<=0)return '';return g(fillp(circ(0,0,52),col,1,6,5)+st(hcirc(0,0,52,n),1,INK,5)+`<text x="0" y="24" text-anchor="middle" font-family="H" font-size="78" fill="${INK}">${n}</text>`,T(x,y,oB(p)))}
const cam=t=>{const z=1.32*(1+.04*ioS(clamp(t/DUR)));return `translate(960,985) scale(${z.toFixed(4)}) translate(-960,-960)`};
let frame=t=>'';
'''

SCENES = {
'quarrel': r'''
frame=t=>{const sh=Math.sin(t*16)*6;const da=p=>clamp((t-p)/.6);
 let s=woman({x:720,y:900,p:da(0),face:'angry',ra:150+sh,rb:-30,la:25,col:PINK});
 s+=man({x:1200,y:900,p:da(.15),face:'angry',la:150-sh,lb:-30,ra:20});
 s+=bolt(975,520+Math.sin(t*20)*4,1.1,prog(t,.5,.8));
 s+=bubble(560,470,170,100,'!!!',spr(t,.7,2.2,7),{color:'#FFB3A7',fs:70});s+=bubble(1370,470,170,100,'?!',spr(t,.95,2.2,7),{color:'#C8E2FF',fs:70});
 s+=st('M880 600 l30 -20 l10 30 l30 -25',prog(t,.9,1.2),RED,5)+st('M1040 610 l30 -25 l10 30 l30 -20',prog(t,1.1,1.4),RED,5);
 return s+title('Қалай ұрыспауға болады?',t,(K[4]||1)-.3)};''',
'three': r'''
frame=t=>{const da=p=>clamp((t-p)/.6);let s=woman({x:860,y:920,p:da(0),ra:35,rb:-10,face:'smile',col:GRN});s+=man({x:1060,y:920,p:da(.1),la:35,lb:-10,face:'smile'});
 [PINK,YEL,BLUE].forEach((c,i)=>{const t0=(K[0]||.3)+.2+i*.3;s+=numc(i+1,760+i*200,470-(i==1?40:0)+Math.sin(t*2+i)*5,prog(t,t0,t0+.5),c)});
 return s+title('3 ереже',t,K[1]||.4)};''',
'anger': r'''
frame=t=>{const p=oC(prog(t,DUR*.42,DUR*.95)),f=1-p,sh=Math.sin(t*16)*8*f;const da=q=>clamp((t-q)/.6);
 let s=woman({x:960,y:930,p:da(0),face:p<.5?'angry':'closed',la:150*f+20+sh,lb:-40*f,ra:150*f+20-sh,rb:-40*f,col:ORG});
 if(f>.05){s+=`<g opacity="${f.toFixed(2)}">`+scribble(960,620,150,t,da(.2))+cloud(960,420,1,da(.3),'#9FA3B5')+bolt(950,470,.7,da(.5))+
   st('M840 560 q-30 -40 0 -70 q30 -30 0 -60',da(.4),RED,5)+st('M1080 560 q30 -40 0 -70 q-30 -30 0 -60',da(.4),RED,5)+'</g>'}
 if(p>0)s+=`<g opacity="${p.toFixed(2)}">`+[0,1,2].map(i=>st(`M${900+i*60} ${560-i*8} q10 -14 20 0 q10 14 20 0`,p,BLUE.replace('F2','C8'),5)).join('')+'</g>';
 return s+title('1. Ашуды басқару',t,.1)};''',
'words': r'''
frame=t=>{const sh=KK('shoot',.4),cr=KK('crack',DUR*.7),c=oC(prog(t,cr-.1,cr+.5));const da=q=>clamp((t-q)/.6);
 let s=woman({x:560,y:920,p:da(0),face:c>.2?'sad':'smile',col:LIL});s+=man({x:1360,y:920,p:da(.1),face:'angry',la:80,lb:-10});
 const hx=960,hy=520,hp=oB(prog(t,.2,.7));
 if(c<=0)s+=g(heart(0,0,95,1),T(hx,hy,hp,Math.sin(t*2)*4));
 else{const crack=`M0 -42 l-14 30 l20 18 l-16 26 l14 22 l-6 30`;
  s+=g(`<g transform="translate(${-28*c},${8*c}) rotate(${-12*c})"><clipPath id="cl"><path d="M-200 -200 L0 -200 L0 -42 l-14 30 l20 18 l-16 26 l14 22 l-6 30 L0 200 L-200 200Z"/></clipPath><g clip-path="url(#cl)">${heart(0,0,95,1)}</g></g>`+
   `<g transform="translate(${28*c},${8*c}) rotate(${12*c})"><clipPath id="cr"><path d="M200 -200 L0 -200 L0 -42 l-14 30 l20 18 l-16 26 l14 22 l-6 30 L0 200 L200 200Z"/></clipPath><g clip-path="url(#cr)">${heart(0,0,95,1)}</g></g>`,T(hx,hy,1))}
 for(let i=0;i<4;i++){const q=prog(t,sh+i*.35,sh+i*.35+.7);if(q>0&&q<1){const x=1250-180*q-60,y=440+i*40-Math.sin(q*Math.PI)*30;s+=st(`M${x} ${y} L${x+70} ${y} M${x} ${y} l18 -14 M${x} ${y} l18 14`,1,RED,5)}}
 return s};''',
'kids': r'''
frame=t=>{const sh=Math.sin(t*16)*6;const da=q=>clamp((t-q)/.6);
 let s=woman({x:520,y:780,s:.72,p:da(0),face:'angry',ra:140+sh,rb:-30,col:PINK});s+=man({x:780,y:780,s:.72,p:da(.1),face:'angry',la:140-sh,lb:-30});
 s+=bolt(650,500,.7,prog(t,.5,.8));s+=bubble(650,430,130,80,'!!!',spr(t,.6,2.2,7),{color:'#FFB3A7',fs:56});
 const kx=1300,ky=960;s+=kid({x:kx,y:ky,p:da(.3),face:'sad',la:160,lb:150,ra:160,rb:150,s:1.45});
 const q=(t*1.2)%1;s+=`<path d="M${kx+34} ${ky-235+q*70} q-8 14 0 18 q8 -4 0 -18Z" fill="${BLUE}" stroke="${INK}" stroke-width="3" opacity="${(1-q).toFixed(2)}"/>`;
 [0,1,2].forEach(i=>{s+=st(`M${kx-90-i*18} ${ky-250-i*6} q-12 12 0 24`,prog(t,.8+i*.15,1.1+i*.15),INK,4)});
 return s+title('2. Баланың көзінше емес',t,.1)};''',
'aside': r'''
frame=t=>{const end=DUR-.9,q=ioS(prog(t,.3,end)),cls=prog(t,end,DUR-.2);const da=p=>clamp((t-p)/.6);
 const dx=1480;let s=fillp(`M${dx-90} 940 L${dx-90} 600 L${dx+90} 600 L${dx+90} 940Z`,YEL,da(0))+st(`M${dx-90} 940 L${dx-90} 600 L${dx+90} 600 L${dx+90} 940`,da(0));
 s+=st(`M${dx-90} 600 L${dx-90+180*(1-cls)*.0} 600`,0)+(cls>0?st(`M${dx-90} 940 L${dx+90-180*(1-cls)} ${940-20*(1-cls)} L${dx+90-180*(1-cls)} ${600+10*(1-cls)} L${dx-90} 600`,1):'');
 const x=520+880*q,b=Math.abs(Math.sin(t*7))*8*(q>0&&q<1);
 if(cls<.5){s+=woman({x:x-80,y:940-b,p:da(.1),face:'smile',ra:30,col:BLUE});s+=man({x:x+60,y:940-b,p:da(.2),face:'smile',la:30,ll:12+18*Math.sin(t*7)*(q<1),rl:12-18*Math.sin(t*7)*(q<1)})}
 s+=bubble(Math.min(x,1150),420,560,110,'екеуара сөйлесейік',spr(t,K[2]||.6,2.2,7),{color:'#FFE9A8',fs:66});
 return s};''',
'secret': r'''
frame=t=>{const lk=KK('lock',DUR*.7),d=oC(prog(t,lk-.8,lk+.1));const da=p=>clamp((t-p)/.6);
 const hb='M780 930 L780 680 L1140 680 L1140 930 Z',rf='M740 690 L960 520 L1180 690 Z';
 let s=fillp(hb,ORG,da(0))+fillp(rf,RED,da(.2))+st(hb,da(0))+st(rf,da(.2));
 s+=fillp('M820 720 h90 v80 h-90Z',YEL,da(.4))+st('M820 720 h90 v80 h-90Z M865 720 v80 M820 760 h90',da(.4),INK,4.5)+fillp('M1010 720 h90 v80 h-90Z',YEL,da(.4))+st('M1010 720 h90 v80 h-90Z M1055 720 v80 M1010 760 h90',da(.4),INK,4.5);
 s+=st('M920 930 v-130 h80 v130',da(.5));s+=heart(960,620,26,da(.7));
 if(d>0)s+=st('M640 940 C640 440 1280 440 1280 940',d,'#5B8FD8',6,'stroke-dasharray="1 1" opacity=".9"').replace('stroke-dasharray="1 1" stroke-dashoffset','stroke-dashoffset')+(d>.9?`<path d="M640 940 C640 440 1280 440 1280 940" fill="none" stroke="#5B8FD8" stroke-width="6" stroke-dasharray="18 14"/>`:'');
 s+=woman({x:430,y:940,s:.75,p:da(.3),face:d>.5?'wide':'smile',ra:90,rb:-60,col:LIL});s+=woman({x:1490,y:940,s:.75,p:da(.4),face:d>.5?'wide':'smile',la:90,lb:-60,col:GRN});
 s+=bubble(430,560,140,80,'• • •',spr(t,.8,2.2,7),{fs:52})+bubble(1490,560,140,80,'• • •',spr(t,1.0,2.2,7),{fs:52});
 return s+title('3. Сыр — үйде қалсын',t,.1)};''',
'gossip': r'''
frame=t=>{const hg=KK('hug',.5),mm=KK('mem',DUR*.7),h=oC(prog(t,hg-.3,hg+.5));const da=p=>clamp((t-p)/.6);
 let s=woman({x:520+50*h,y:930,p:da(0),face:h>.5?'closed':'sad',ra:20+70*h,rb:-60*h,col:PINK});s+=man({x:780-50*h,y:930,p:da(.1),face:h>.5?'closed':'sad',la:20+70*h,lb:-60*h});
 for(let i=0;i<4;i++){const q=prog(t,hg+.3+i*.25,hg+1.8+i*.25);if(q>0&&q<1)s+=g(heart(0,0,22,1),T(650+(i%2?40:-40),560-q*220,1,0))}
 [0,1,2].forEach(i=>{s+=woman({x:1180+i*190,y:930,s:.72,p:da(.2+i*.1),face:i==1?'wide':'smile',ra:i==0?110:20,rb:i==0?-90:0,la:i==2?110:20,lb:i==2?-90:0,col:[LIL,GRN,ORG][i]})});
 s+=bubble(1270,560,140,80,'• • •',spr(t,.4,2.2,7),{fs:52})+bubble(1560,540,140,80,'• • •',spr(t,.7,2.2,7),{fs:52});
 const k=prog(t,mm-.2,mm+.3);if(k>0){s+=cloud(1380,330,.9,k,'#E3E6EE')+bolt(1350,280,.55,k)+bolt(1420,290,.5,k)}
 return s};''',
'senmen': r'''
frame=t=>{const bd=KK('bad',1.5),gd=KK('good',DUR*.6),ez=KK('easy',DUR-1.2);const da=p=>clamp((t-p)/.6);const ph=t>=gd-.2;
 const c=oC(prog(t,gd+.2,gd+1.0));
 let s=woman({x:720,y:930,p:da(0),face:ph?'smile':(t>bd?'angry':'smile'),ra:(t>bd&&!ph)?85+8*Math.sin(t*14):30*c+20,rb:0,col:PINK});
 s+=man({x:1200-60*c,y:930,p:da(.1),face:t<bd?'smile':(c>.3?'smile':'sad'),la:20+60*c,lb:-30*c});
 if(!ph){s+=bubble(760,470,520,110,'«Сен жалқаусың!»',spr(t,bd-.1,2.2,7),{color:'#FFB3A7',fs:68});
  const x1=prog(t,gd-1.0,gd-.7),x2=prog(t,gd-.75,gd-.45);s+=L(520,420,1000,520,x1,RED,9)+L(520,520,1000,420,x2,RED,9)}
 else s+=bubble(760,470,560,110,'«Маған көмек керек»',spr(t,gd,2.2,7),{color:'#C9F0C0',fs:68});
 for(let i=0;i<5;i++){const q=prog(t,ez+i*.18,ez+1.5+i*.18);if(q>0&&q<1)s+=g(heart(0,0,20,1),T(900+(rnd(i)-.5)*260,620-q*240))}
 return s+title('«Сен» емес — «Мен»',t,.1)};''',
'family': r'''
frame=t=>{const da=p=>clamp((t-p)/.6);
 let s=woman({x:760,y:930,p:da(0),face:'smile',ra:40,rb:0,col:PINK});s+=kid({x:960,y:930,p:da(.2),face:'closed',la:55,ra:55});s+=man({x:1160,y:930,p:da(.1),face:'smile',la:40,lb:0});
 for(let i=0;i<7;i++){const q=((t*.3+rnd(i)))%1;s+=g(heart(0,0,16+10*rnd(i+2),1),T(560+rnd(i+3)*800,700-q*420,1,Math.sin(t*2+i)*10)).replace('<g ',`<g opacity="${Math.sin(q*Math.PI).toFixed(2)}" `)}
 return s+title('Отбасы берік болсын',t,KK('title',DUR*.4),960,170,110)};''',
}

TAIL = r'''
window.frameAt=async t=>{if(!window._f){await document.fonts.load('80px H');window._f=1}
 TT='';const body=frame(t);svg.innerHTML=DEFS(t)+paper()+`<g transform="${cam(t)}"><g filter="url(#boil)">`+body+`</g></g>`+TT;return null};
</script></body></html>'''

out_dir = os.path.join(J, 'broll_doodle'); os.makedirs(out_dir, exist_ok=True)
only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
if only: only = [x for x in only if not x.startswith('--')]
items = []
for n, (name, a, b, extra) in enumerate(SC):
    a = ci(a); b = ci(b) if b in SRC else ci(b) - 1
    t0 = max(0, ws(a) - 0.12); t1 = max(we(b) + 0.15, ws(a) + 2.0)
    if name == 'family': t1 = TOTAL + END_HOLD
    data = {'k': [round(ws(i) - t0, 3) for i in range(a, b + 1)]}
    for k, v in extra.items():
        data[k] = (ci(v) - a) if isinstance(v, int) else v
    dur = round(t1 - t0, 3)
    html = HEAD.replace('__FONT__', FONT).replace('__DUR__', '%.3f' % dur).replace('__DATA__', json.dumps(data)) + SCENES[name] + TAIL
    hp = os.path.join(out_dir, 's%02d_%s.html' % (n, name)); open(hp, 'w', encoding='utf-8').write(html)
    mp = os.path.join(os.path.abspath(out_dir), 's%02d_%s.mp4' % (n, name))
    if '--still' in sys.argv:
        if not only or name in only:
            stills(hp, os.path.join(out_dir, 'still_%s.jpg' % name), [dur * 0.2, dur * 0.55, dur * 0.95], size=(1920, 1080), cols=3)
    elif not only or name in only:
        render(hp, mp, dur, 30, alpha=False, size=(1920, 1080), label=name)
    items.append(dict(name=name, t0=round(t0, 3), t1=round(t1, 3), file=mp))
json.dump(items, open(os.path.join(J, 'broll_anim.json'), 'w'), indent=1)
print(json.dumps([(i['name'], i['t0'], i['t1']) for i in items]))
