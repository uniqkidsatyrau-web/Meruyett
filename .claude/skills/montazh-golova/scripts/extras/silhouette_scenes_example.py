"""Cinematic silhouette cartoon B-roll (1920x1080): sunset gradient sky, parallax layers, rim-lit silhouettes, slow camera push.
usage: sil_scenes.py jobdir [--only name ...] [--still]  -> jobdir/broll_sil/*.mp4 + broll_anim.json"""
import json, os, sys
sys.path.insert(0, '/home/user/Meruyett/.claude/skills/montazh-golova/scripts')
import mz
from render_html import render, stills
J = sys.argv[1]
W = json.load(open(os.path.join(J, 'words_cut.json'), encoding='utf-8'))
TOTAL = json.load(open(os.path.join(J, 'pieces.json')))['total']
FONT = os.path.abspath(os.path.join(mz.home(), 'fonts', 'Montserrat', 'Montserrat-800.ttf'))
LOGO = 'file://' + os.path.abspath(os.path.join(mz.home(), '..', 'Исходники', 'Логотип', 'logo.png'))
OUTRO_TAIL = 2.6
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
      ('gossip', 309, 319, {'mood': 'dusk', 'hug': 310, 'mem': 316}), ('family', 446, 454, {'mood': 'gold', 'title': 452})]

HEAD = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:H;src:url("file://__FONT__")}
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#000}
svg{position:absolute;left:0;top:0}
</style></head><body><svg id="s" width="1920" height="1080" viewBox="0 0 1920 1080"></svg><script>
const DUR=__DUR__, D=__DATA__, LOGO=__LOGO__;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), prog=(t,a,b)=>clamp((t-a)/(b-a));
const oB=(p,s=1.7)=>{p-=1;return p*p*((s+1)*p+s)+1}, oC=p=>1-Math.pow(1-p,3), ioS=p=>.5-.5*Math.cos(Math.PI*p);
const spr=(t,t0,f=2.2,d=6.5)=>{const x=t-t0;return x<=0?0:1-Math.exp(-d*x)*Math.cos(2*Math.PI*f*x)};
const rnd=i=>{let x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const g=(c,tr='')=>`<g transform="${tr}">${c}</g>`;
const T=(x,y,s=1,r=0)=>`translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${r.toFixed(2)}) scale(${Math.max(0,s).toFixed(4)})`;
const hx=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16)), mixc=(a,b,p)=>{const A=hx(a),B=hx(b);return 'rgb('+A.map((v,i)=>Math.round(v+(B[i]-v)*p)).join(',')+')'};
const PAL={
 warm:{top:'#2E1E45',mid:'#9A4A6A',low:'#F08A5D',hor:'#FFC27A',sun:'#FFE3B0',far:'#6B3A5C',mid2:'#3A2140',sil:'#140C17',rim:'#FFB36B'},
 gold:{top:'#3B2346',mid:'#C2586A',low:'#FFA45B',hor:'#FFD98A',sun:'#FFF1C9',far:'#8A4A5E',mid2:'#45253F',sil:'#150D16',rim:'#FFCB7A'},
 storm:{top:'#1A1026',mid:'#5B1E3A',low:'#B8433F',hor:'#E8774E',sun:'#FFB38A',far:'#47203A',mid2:'#26132A',sil:'#0E0811',rim:'#FF7A55'},
 dusk:{top:'#1C1A3F',mid:'#5A3D78',low:'#C2668A',hor:'#F2A08A',sun:'#FFD8C2',far:'#4A3466',mid2:'#2A1F45',sil:'#0F0B1C',rim:'#F7A6B8'},
 night:{top:'#0B0F26',mid:'#1F2A55',low:'#4A4E86',hor:'#8C7FB0',sun:'#E6E3FF',far:'#2A3160',mid2:'#171C3D',sil:'#07091A',rim:'#9FB4FF'}};
let P=PAL[D.mood||'warm'];
const DEFS=()=>`<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${P.top}"/><stop offset=".55" stop-color="${P.mid}"/><stop offset=".8" stop-color="${P.low}"/><stop offset="1" stop-color="${P.hor}"/></linearGradient>
<radialGradient id="sun"><stop offset="0" stop-color="${P.sun}"/><stop offset=".25" stop-color="${P.sun}" stop-opacity=".9"/><stop offset=".6" stop-color="${P.hor}" stop-opacity=".35"/><stop offset="1" stop-color="${P.hor}" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
<radialGradient id="bok"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<filter id="b6" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="b14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="b30" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="30"/></filter>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
function hills(y,amp,f,ph,col,extra=''){let d=`M-200 1200 L-200 ${y}`;for(let x=-200;x<=2120;x+=40)d+=` L${x} ${(y-amp*(Math.sin(x*f+ph)*.6+Math.sin(x*f*2.3+ph*1.7)*.4)).toFixed(1)}`;return `<path d="${d} L2120 1200Z" fill="${col}" ${extra}/>`}
function tree(x,y,s,col){return g(`<rect x="-7" y="-70" width="14" height="70" fill="${col}"/><circle cx="0" cy="-110" r="56" fill="${col}"/><circle cx="-36" cy="-84" r="36" fill="${col}"/><circle cx="36" cy="-86" r="38" fill="${col}"/>`,T(x,y,s))}
function sky(t,sunY=640){
 let s=`<rect x="-100" y="-100" width="2120" height="1280" fill="url(#sky)"/>`;
 s+=`<circle cx="960" cy="${sunY}" r="520" fill="url(#sun)"/><circle cx="960" cy="${sunY}" r="120" fill="${P.sun}" opacity=".95"/>`;
 for(let i=0;i<7;i++){const a=-Math.PI/2+(i-3)*.32+Math.sin(t*.4+i)*.03;s+=`<polygon points="960,${sunY} ${960+Math.cos(a-.05)*1600},${sunY+Math.sin(a-.05)*1600} ${960+Math.cos(a+.05)*1600},${sunY+Math.sin(a+.05)*1600}" fill="${P.sun}" opacity=".06"/>`}
 s+=g(hills(720,70,.004,1.2,P.far,'filter="url(#b6)" opacity=".9"'),`translate(${-t*6} 0)`);
 s+=g(hills(800,60,.006,2.6,P.mid2)+tree(250,790,1.0,P.mid2)+tree(1700,800,1.2,P.mid2)+tree(1820,820,.8,P.mid2),`translate(${-t*14} 0)`);
 s+=hills(900,26,.003,.4,P.sil);
 return s;
}
function fx(t){let s='';for(let i=0;i<22;i++){const x=(rnd(i)*2000-40+t*12*(rnd(i+4)-.5))%1960,y=(1100-((t*(18+rnd(i+2)*30)+rnd(i+9)*1100)%1100)),r=4+rnd(i+6)*14;
  s+=`<circle cx="${x}" cy="${y}" r="${r}" fill="url(#bok)" opacity="${.15+.35*rnd(i+1)}"/>`}
 return s+`<rect width="1920" height="1080" fill="url(#vig)"/>`}
// silhouette with rim light: shape(fill) -> string
function lit(shape,dx=-4){return g(shape(P.rim),`translate(${dx} -2)`)+shape(P.sil)}
function limb(sx,sy,ang,len,w,col,bend=0){const a=ang*Math.PI/180,b=(ang+bend)*Math.PI/180,mx=sx+Math.sin(a)*len*.55,my=sy+Math.cos(a)*len*.55,ex=mx+Math.sin(b)*len*.5,ey=my+Math.cos(b)*len*.5;
 return `<path d="M${sx} ${sy} L${mx.toFixed(1)} ${my.toFixed(1)} L${ex.toFixed(1)} ${ey.toFixed(1)}" stroke="${col}" stroke-width="${w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="${w*.55}" fill="${col}"/>`}
// woman: hijab dome, A-line dress; man: round head + hair tuft, broad body, legs; kid: big head
function woman(x,y,s,o={}){const la=o.la??12,ra=o.ra??-12;
 const sh=c=>`<path d="M-70 -300 Q0 -322 70 -300 L130 -10 Q0 10 -130 -10Z" fill="${c}"/>`+limb(-58,-282,la,200,34,c,o.lb||0)+limb(58,-282,ra,200,34,c,o.rb||0)+
  `<path d="M-78 -300 Q-96 -400 0 -440 Q96 -400 78 -300 Q0 -270 -78 -300Z" fill="${c}"/><g transform="translate(0 -398) rotate(${o.tilt||0})"><circle r="86" fill="${c}"/><path d="M-86 10 Q-60 90 0 96 Q60 90 86 10Z" fill="${c}"/></g>`;
 return g(`<ellipse cx="0" cy="4" rx="150" ry="22" fill="#000" opacity=".45" filter="url(#b14)"/>`+lit(sh),T(x,y,s,o.rot||0)+(o.flip?' scale(-1,1)':''))}
function man(x,y,s,o={}){const la=o.la??10,ra=o.ra??-10;
 const sh=c=>`<rect x="-54" y="-200" width="46" height="200" rx="20" fill="${c}"/><rect x="8" y="-200" width="46" height="200" rx="20" fill="${c}"/>`+
  `<path d="M-84 -370 Q0 -392 84 -370 L74 -180 Q0 -166 -74 -180Z" fill="${c}"/>`+limb(-72,-352,la,210,40,c,o.lb||0)+limb(72,-352,ra,210,40,c,o.rb||0)+
  `<rect x="-20" y="-410" width="40" height="44" fill="${c}"/><g transform="translate(0 -470) rotate(${o.tilt||0})"><circle r="82" fill="${c}"/><path d="M-80 -20 Q-70 -100 10 -96 Q80 -90 78 -30 Q40 -70 -80 -20Z" fill="${c}"/><ellipse cx="-80" cy="4" rx="12" ry="20" fill="${c}"/><ellipse cx="80" cy="4" rx="12" ry="20" fill="${c}"/></g>`;
 return g(`<ellipse cx="0" cy="4" rx="140" ry="22" fill="#000" opacity=".45" filter="url(#b14)"/>`+lit(sh),T(x,y,s,o.rot||0)+(o.flip?' scale(-1,1)':''))}
function kid(x,y,s,o={}){const la=o.la??12,ra=o.ra??-12;
 const sh=c=>`<rect x="-34" y="-120" width="28" height="120" rx="12" fill="${c}"/><rect x="6" y="-120" width="28" height="120" rx="12" fill="${c}"/>`+
  `<path d="M-52 -250 Q0 -262 52 -250 L60 -110 Q0 -100 -60 -110Z" fill="${c}"/>`+limb(-46,-238,la,140,26,c,o.lb||0)+limb(46,-238,ra,140,26,c,o.rb||0)+
  `<g transform="translate(0 -330) rotate(${o.tilt||0})"><circle r="84" fill="${c}"/><path d="M-84 -10 Q-80 -96 0 -98 Q84 -96 84 -10 Q30 -60 -84 -10Z" fill="${c}"/>${o.pony?`<circle cx="70" cy="-60" r="28" fill="${c}"/>`:''}</g>`;
 return g(`<ellipse cx="0" cy="4" rx="100" ry="18" fill="#000" opacity=".45" filter="url(#b14)"/>`+lit(sh),T(x,y,s,o.rot||0)+(o.flip?' scale(-1,1)':''))}
function heart(x,y,r,c,o=1,extra=''){return `<path d="M${x} ${y+r*.9} C${x-r*1.6} ${y-r*.2} ${x-r*.9} ${y-r*1.4} ${x} ${y-r*.5} C${x+r*.9} ${y-r*1.4} ${x+r*1.6} ${y-r*.2} ${x} ${y+r*.9}z" fill="${c}" opacity="${o}" ${extra}/>`}
function title(str,t,t0,y=170,sz=78,col='#FFF4E6'){const p=oC(prog(t,t0,t0+.6));return `<text x="960" y="${y+30*(1-p)}" font-family="H" font-size="${sz}" fill="${col}" text-anchor="middle" letter-spacing="${(6+10*(1-p)).toFixed(1)}" opacity="${p}" filter="url(#glow)">${str}</text>`}
function jag(x,y,s,str,col){return g(`<path d="M-150 -60 L-90 -96 L-40 -64 L20 -104 L70 -64 L140 -92 L160 -20 L130 50 L-140 50 L-170 -10Z" fill="${col}" filter="url(#glow)"/><text x="0" y="16" font-family="H" font-size="56" fill="#fff" text-anchor="middle">${str}</text>`,T(x,y,s))}
function bolt(x,y,s,o){return g(`<path d="M0 0 L40 0 L10 70 L50 70 L-20 190 L0 100 L-40 100Z" fill="#FFF3C4" opacity="${o}" filter="url(#glow)"/>`,T(x,y,s))}
function cam(t){const k=1+.06*ioS(t/DUR);return `translate(960 560) scale(${k.toFixed(4)}) translate(${(-960-14*Math.sin(t*.5)).toFixed(1)} -560)`}
const svg=document.getElementById('s');
let frame=t=>'';
'''

SCENES = {
'quarrel': r'''
frame=t=>{let s=sky(t);const K=D.k,sh=Math.sin(t*20)*3;
 s+=woman(700,900,1.0,{la:-120+sh*4,lb:-30,ra:-20,rot:4,tilt:-6});
 s+=man(1240,900,1.0,{flip:true,la:-110-sh*4,lb:-30,ra:-15,rot:-4,tilt:6});
 for(let i=0;i<3;i++){const f=(Math.sin(t*9+i*2.1)>.6)?1:0;s+=bolt(900+i*60,240+i*50,.9+i*.15,f*.95)}
 s+=jag(560,300,spr(t,.15,2.4,7),'!!!','#C2413A')+jag(1380,280,spr(t,.45,2.4,7),'?!','#7A2A55');
 s+=title('ҚАЛАЙ ҰРЫСПАУҒА БОЛАДЫ?',t,K[4]-.2,140,76);
 return s+fx(t)};''',
'three': r'''
frame=t=>{let s=sky(t);const K=D.k;
 s+=woman(870,900,.95,{ra:-38,rb:0})+man(1050,900,.95,{la:38,lb:0});
 [0,1,2].forEach(i=>{const k=oB(prog(t,K[0]+i*.25,K[0]+i*.25+.6));const x=660+i*300,y=320-Math.sin(i/2*Math.PI)*70+Math.sin(t*2+i)*8;
  s+=g(`<circle r="95" fill="${P.sun}" opacity=".35" filter="url(#b30)"/><circle r="70" fill="${P.sun}" opacity=".95"/><text x="0" y="28" font-family="H" font-size="84" fill="${P.mid}" text-anchor="middle">${i+1}</text>`,T(x,y,k))});
 s+=title('3 ЕРЕЖЕ',t,K[1],150,90);
 return s+fx(t)};''',
'anger': r'''
frame=t=>{const p=oC(prog(t,DUR*.45,DUR));P=Object.fromEntries(Object.keys(PAL.storm).map(k=>[k,mixc(PAL.storm[k],PAL.dusk[k],p)]));
 const K=D.k;let s=sky(t);
 const fl=(1-p);for(let i=0;i<6;i++){const a=t*3+i;s+=`<ellipse cx="${960+Math.sin(a)*40}" cy="${560-i*30}" rx="${220-i*20}" ry="${300-i*30}" fill="#FF4A2E" opacity="${.18*fl}" filter="url(#b30)"/>`}
 s+=woman(960,900,1.05,{la:fl>.5?-160:20,lb:fl>.5?40:0,ra:fl>.5?160:-20,rb:fl>.5?-40:0,tilt:Math.sin(t*14)*4*fl});
 const cl=1-p;s+=g(`<ellipse rx="190" ry="70" fill="#2A1A2E"/><circle cx="-90" cy="-26" r="70" fill="#2A1A2E"/><circle cx="50" cy="-50" r="90" fill="#2A1A2E"/>`,`translate(960 230) scale(${(.6+.4*cl).toFixed(3)})`)+`<g opacity="${cl}">`+bolt(940,270,.8,(Math.sin(t*11)>.5?1:0))+'</g>';
 s+=title('1 · АШУДЫ БАСҚАРУ',t,K[0],120,72);
 return s+fx(t)};''',
'words': r'''
frame=t=>{let s=sky(t,600);const K=D.k,sh=K[D.shoot]??.4,cr=K[D.crack]??DUR*.7;
 s+=woman(470,900,.95,{flip:true,la:-10,ra:-90,rb:-20})+man(1450,900,.95,{flip:true,la:-100,lb:-10,ra:-10});
 const hk=oB(prog(t,0,.4)),crack=oC(prog(t,cr-.1,cr+.5));
 s+=`<circle cx="960" cy="520" r="150" fill="#FF6B8A" opacity=".35" filter="url(#b30)"/>`;
 s+=g(heart(-10*crack,0,95,'#FF5C7A',1,'filter="url(#glow)"'),`translate(${960-40*crack} 520) rotate(${-14*crack}) scale(${hk})`)
   .replace(/^/,'')+(crack>0?`<path d="M960 440 l-20 40 l24 30 l-22 40 l18 40" stroke="${P.sil}" stroke-width="10" fill="none" opacity="${crack}"/>`:'');
 for(let i=0;i<5;i++){const q=prog(t,sh+i*.22,sh+i*.22+.7);if(q>0&&q<1){const x=1350-380*q,y=430+i*30-Math.sin(q*Math.PI)*60;s+=`<polygon points="${x},${y} ${x+70},${y-14} ${x+70},${y+14}" fill="#FFE0C2" filter="url(#glow)"/>`}}
 return s+fx(t)};''',
'kids': r'''
frame=t=>{let s=sky(t,700);const K=D.k,fr=K[D.fear]??DUR*.8;const sh=Math.sin(t*16)*3;
 s+=`<g filter="url(#b6)" opacity=".85">`+woman(560,820,.75,{la:-130+sh*5,ra:-20})+man(900,820,.75,{flip:true,la:-120-sh*5,ra:-20})+jag(730,300,.8,'!!!','#B23A48')+`</g>`;
 const big=oC(prog(t,fr-.6,fr+.4));
 s+=`<ellipse cx="1500" cy="910" rx="${110+500*big}" ry="${22+10*big}" fill="#000" opacity=".55" filter="url(#b14)"/>`;
 s+=g(kid(0,0,.95,{la:-155,lb:-70,ra:155,rb:70,tilt:-12+Math.sin(t*22)*2}),`translate(1500 910)`);
  const q=(t*1.2)%1;s+=`<ellipse cx="1560" cy="${600+q*60}" rx="8" ry="13" fill="${P.rim}" opacity="${1-q}" filter="url(#glow)"/>`;
 s+=title('2 · БАЛАНЫҢ КӨЗІНШЕ ЕМЕС',t,.15,130,70);
 return s+fx(t)};''',
'aside': r'''
frame=t=>{let s=sky(t);const K=D.k;
 const dx=1500,cls=oC(prog(t,DUR-.9,DUR-.1));const dw=200*(1-cls);
 s+=`<rect x="${dx-110}" y="430" width="220" height="470" fill="${P.sil}"/><rect x="${dx-100+ (200-dw)/2}" y="440" width="${dw}" height="455" fill="${P.sun}" filter="url(#glow)"/>`;
 s+=`<polygon points="${dx-100+(200-dw)/2},895 ${dx+100-(200-dw)/2},895 ${dx+260},1080 ${dx-300},1080" fill="${P.sun}" opacity="${.25*(1-cls)}"/>`;
 const w=ioS(prog(t,.2,DUR-.9));const x=620+760*w,b=Math.abs(Math.sin(t*7))*10*(w<1&&w>0?1:0);
 if(cls<.6){s+=woman(x-80,900-b,.85,{ra:-30,la:20+Math.sin(t*7)*15,rb:0})+man(x+90,900-b,.85,{la:30,ra:-20-Math.sin(t*7)*15,lb:0});}
 s+=g(`<rect x="-280" y="-58" width="560" height="104" rx="52" fill="#FFF4E6" opacity=".95"/><text x="0" y="14" font-family="H" font-size="44" fill="${P.mid}" text-anchor="middle">екеуара сөйлесейік</text>`,T(1000,250,spr(t,K[2],2.4,7)));
 return s+fx(t)};''',
'secret': r'''
frame=t=>{let s=sky(t,620);const K=D.k,lk=K[D.lock]??DUR*.7;
 const house=c=>`<rect x="-220" y="-260" width="440" height="260" fill="${c}"/><polygon points="-270,-250 0,-450 270,-250" fill="${c}"/><rect x="120" y="-420" width="50" height="110" fill="${c}"/>`;
 s+=g(lit(house),'translate(960 900)');
 [[-120,-170],[120,-170]].forEach(([x,y])=>{s+=`<rect x="${960+x-50}" y="${900+y-45}" width="100" height="90" fill="${P.sun}" opacity="${.85+.15*Math.sin(t*3)}" filter="url(#glow)"/>`});
 s+=`<rect x="925" y="770" width="70" height="130" fill="${P.sun}" opacity=".7"/>`;
 const dm=oC(prog(t,lk-.8,lk+.2));s+=`<ellipse cx="960" cy="760" rx="${380*dm}" ry="${400*dm}" fill="${P.sun}" opacity=".10"/><ellipse cx="960" cy="760" rx="${380*dm}" ry="${400*dm}" fill="none" stroke="${P.sun}" stroke-width="6" opacity="${.8*dm}" filter="url(#glow)"/>`;
 [[330,1],[1590,-1]].forEach(([x,d],i)=>{const push=dm*40*Math.abs(Math.sin(t*4+i));s+=kid(x-d*push,905,.75,{flip:d<0,la:-60,ra:-80,rb:-20,tilt:10})});
 s+=title('3 · СЫР — ҮЙДЕ ҚАЛСЫН',t,.15,130,70);
 return s+fx(t)};''',
'gossip': r'''
frame=t=>{let s=sky(t);const K=D.k,hg=K[D.hug]??.5,mm=K[D.mem]??DUR*.7;
 const h=oC(prog(t,hg-.3,hg+.4));s+=woman(430+50*h,900,.85,{ra:-60-60*h,rb:-30})+man(720-50*h,900,.85,{flip:true,ra:-60-60*h,rb:-30});
 for(let i=0;i<4;i++){const q=prog(t,hg+.1+i*.15,hg+1.3+i*.15);s+=heart(575+(i-1.5)*30,520-220*q,22,'#FF6B8A',q>0?1-q:0,'filter="url(#glow)"')}
 [[1230,0],[1440,1],[1650,2]].forEach(([x,i])=>{s+=woman(x,905,.62,{flip:i==2,la:-60,lb:-60,ra:-10,tilt:(i-1)*-10})});
 [0,1].forEach(i=>{const k=spr(t,.3+i*.35,2.4,7);s+=g(`<ellipse rx="70" ry="44" fill="#FFF4E6" opacity=".92"/><path d="M-20 36 l-18 34 l40 -30z" fill="#FFF4E6" opacity=".92"/><circle cx="-24" cy="0" r="7" fill="${P.mid}"/><circle cx="0" cy="0" r="7" fill="${P.mid}"/><circle cx="24" cy="0" r="7" fill="${P.mid}"/>`,T(1330+i*220,470,k))});
 const m=oB(prog(t,mm-.2,mm+.3));s+=g(`<ellipse rx="210" ry="110" fill="#FFF4E6" opacity=".92"/><circle cx="-150" cy="120" r="20" fill="#FFF4E6" opacity=".9"/><circle cx="-180" cy="160" r="12" fill="#FFF4E6" opacity=".9"/>`+bolt(-70,-80,.8,1)+bolt(40,-80,.8,1),T(1500,230,m));
 return s+fx(t)};''',
'family': r'''
frame=t=>{let s=sky(t,600);const K=D.k,tt=K[D.title]??DUR*.4;
 s+=woman(800,900,.95,{ra:-38})+kid(960,900,.9,{la:40,ra:-40,pony:true})+man(1120,900,.95,{la:38});
 for(let i=0;i<8;i++){const t0=.2+i*.25,q=prog(t,t0,t0+2);s+=heart(700+rnd(i)*520,440-300*q,12+rnd(i+3)*14,'#FFB0A0',q>0?(1-q)*.9:0,'filter="url(#glow)"')}
 s+=title('ОТБАСЫ БЕРІК БОЛСЫН',t,tt,150,80);
 return s+fx(t)};''',
'outro': r'''
frame=t=>{let s=sky(t,620);
 s+=`<rect width="1920" height="1080" fill="#000" opacity=".25"/>`;
 const k=oB(prog(t,.05,.7),1.3);
 s+=`<rect x="${960-470*k}" y="${520-250*k}" width="${940*k}" height="${500*k}" rx="${70*k}" fill="#FFF8EE" opacity=".55" filter="url(#b30)"/><rect x="${960-440*k}" y="${520-225*k}" width="${880*k}" height="${450*k}" rx="${60*k}" fill="#FFF8EE" opacity=".93"/>`;
 s+=`<image href="${LOGO}" x="-330" y="-330" width="660" height="660" transform="${T(960,520,1.3*k)}"/>`;
 return s+fx(t)};''',
}
TAIL = r'''
window.frameAt=async t=>{const body=frame(t);svg.innerHTML=DEFS()+`<g transform="${cam(t)}">`+body+`</g>`;return null};
</script></body></html>'''

out_dir = os.path.join(J, 'broll_sil'); os.makedirs(out_dir, exist_ok=True)
only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
items = []
for n, (name, a, b, extra) in enumerate(SC):
    data = {}
    if name == 'outro':
        t0, t1 = TOTAL - 0.05, TOTAL + OUTRO_TAIL
        data['k'] = []
    else:
        a = ci(a); b = ci(b) if b in SRC else ci(b) - 1
        t0 = max(0, ws(a) - 0.12); t1 = max(we(b) + 0.15, ws(a) + 2.0)
        if name == 'family': t1 = TOTAL + END_HOLD
        data['k'] = [round(ws(i) - t0, 3) for i in range(a, b + 1)]
    for k, v in extra.items():
        data[k] = (ci(v) - a) if isinstance(v, int) else v
    dur = round(t1 - t0, 3)
    html = HEAD.replace('__FONT__', FONT).replace('__DUR__', '%.3f' % dur).replace('__DATA__', json.dumps(data)).replace('__LOGO__', json.dumps(LOGO)) + SCENES[name] + TAIL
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
