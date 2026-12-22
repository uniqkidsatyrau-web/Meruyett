"""Soft-pastel flat cartoon B-roll (1920x1080), style: flat shapes, no outlines, simple faces, cosy room.
usage: pastel_scenes.py jobdir [--only name ...] [--still]  -> jobdir/broll_pastel/*.mp4 + broll_anim.json"""
import json, os, sys
sys.path.insert(0, '/home/user/Meruyett/.claude/skills/montazh-golova/scripts')
import mz
from render_html import render, stills

J = sys.argv[1]
W = json.load(open(os.path.join(J, 'words_cut.json'), encoding='utf-8'))
FONT = os.path.abspath(os.path.join(mz.home(), 'fonts', 'Pangolin', 'Pangolin-400.ttf'))

def ws(i): return W[i]['s']
def we(i): return W[i]['e']

SC = [('five', 8, 12, {}), ('clock', 31, 35, {}), ('start', 40, 45, {}), ('help', 49, 54, {}),
      ('crowd', 73, 76, {}), ('grow', 80, 82, {}), ('roles', 89, 94, {'chips': [90, 91, 92, 94]}),
      ('fall', 103, 104, {}), ('stairs', 115, 124, {})]

HEAD = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:H;src:url("file://__FONT__")}
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#EEE3D3}
svg{position:absolute;left:0;top:0}
</style></head><body><svg id="s" width="1920" height="1080" viewBox="0 0 1920 1080"></svg><script>
const DUR=__DUR__, D=__DATA__;
const P={wall:'#EFE5D6',wall2:'#E8DCCB',floor:'#C9A48E',rug:'#B98476',win:'#DCE7EA',frame:'#F6F0E8',shelf:'#CDB6A2',
 sage:'#9DB59B',sageD:'#86A086',terra:'#C8675C',blue:'#7189AA',mustard:'#E3C47C',pink:'#E9B3AE',skin:'#EBC8A6',
 hijab:'#E9DCCB',hijabD:'#DCCBB6',hair:'#43372F',ink:'#4B3E38',white:'#FBF7F1',lav:'#BFAFD6',mint:'#A9D5C4'};
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const prog=(t,a,b)=>clamp((t-a)/(b-a));
const oB=(p,s=1.7)=>{p-=1;return p*p*((s+1)*p+s)+1};
const oC=p=>1-Math.pow(1-p,3), iC=p=>p*p*p, ioS=p=>.5-.5*Math.cos(Math.PI*p);
const spr=(t,t0,f=2.2,d=6.5)=>{const x=t-t0;return x<=0?0:1-Math.exp(-d*x)*Math.cos(2*Math.PI*f*x)};
const rnd=i=>{let x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const g=(c,tr='')=>`<g transform="${tr}">${c}</g>`;
const T=(x,y,s=1,r=0)=>`translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${r.toFixed(2)}) scale(${Math.max(0,s).toFixed(4)})`;
const txt=(s,x,y,sz=64,col=P.ink,anchor='middle',extra='')=>`<text x="${x}" y="${y}" font-family="H" font-size="${sz}" fill="${col}" text-anchor="${anchor}" ${extra}>${s}</text>`;
// ---------- room ----------
function room(t){
 let s=`<rect width="1920" height="1080" fill="${P.wall}"/>`;
 s+=`<rect x="1240" y="90" width="460" height="560" rx="6" fill="${P.frame}"/><rect x="1262" y="112" width="416" height="516" fill="${P.win}"/>`;
 s+=`<rect x="1466" y="112" width="10" height="516" fill="${P.frame}"/><rect x="1262" y="360" width="416" height="10" fill="${P.frame}"/>`;
 s+=`<polygon points="1262,628 1678,628 1300,1080 520,1080" fill="#fff" opacity=".18"/>`;
 s+=`<rect x="170" y="420" width="340" height="16" rx="8" fill="${P.shelf}"/>`;
 s+=`<path d="M300 420 q-26 -60 0 -120 h56 q26 60 0 120z" fill="${P.mint}"/>`;
 [[312,250,P.pink],[338,236,P.white],[362,252,P.mustard]].forEach(([x,y,c],i)=>{s+=`<line x1="${x}" y1="${y}" x2="${320+i*14}" y2="300" stroke="${P.sageD}" stroke-width="4"/><circle cx="${x}" cy="${y+Math.sin(t*2+i)*2}" r="20" fill="${c}"/>`});
 s+=`<rect y="830" width="1920" height="250" fill="${P.floor}"/><rect y="830" width="1920" height="10" fill="#BE9883"/>`;
 s+=`<ellipse cx="960" cy="905" rx="720" ry="70" fill="${P.rug}"/><ellipse cx="960" cy="905" rx="680" ry="56" fill="none" stroke="#E6C6BB" stroke-width="4" stroke-dasharray="18 14"/>`;
 for(let i=0;i<9;i++){const sp=.25+rnd(i)*.35,x=(rnd(i+9)*1920+t*40*(rnd(i+3)-.4))%1920,y=(rnd(i+20)*700+t*sp*120)%760+40;
  s+=i%3==0?heart(x,y,14,P.pink,.7):`<ellipse cx="${x}" cy="${y}" rx="9" ry="5" fill="${P.pink}" opacity=".65" transform="rotate(${(t*60+i*40)%360} ${x} ${y})"/>`}
 return s;
}
function heart(x,y,r,c,o=1){return `<path d="M${x} ${y+r*.9} C${x-r*1.6} ${y-r*.2} ${x-r*.9} ${y-r*1.4} ${x} ${y-r*.5} C${x+r*.9} ${y-r*1.4} ${x+r*1.6} ${y-r*.2} ${x} ${y+r*.9}z" fill="${c}" opacity="${o}"/>`}
// ---------- characters ----------
function face(mood,blink){
 let s='';
 if(mood=='closed'||blink) s+=`<path d="M-26 -6 q10 9 20 0 M6 -6 q10 9 20 0" stroke="${P.ink}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
 else if(mood=='wide') s+=`<circle cx="-16" cy="-6" r="6.5" fill="${P.ink}"/><circle cx="16" cy="-6" r="6.5" fill="${P.ink}"/>`;
 else s+=`<circle cx="-16" cy="-6" r="5.5" fill="${P.ink}"/><circle cx="16" cy="-6" r="5.5" fill="${P.ink}"/>`;
 if(mood=='sad') s+=`<path d="M-14 26 q14 -12 28 0" stroke="${P.ink}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
 else if(mood=='wide') s+=`<ellipse cx="0" cy="24" rx="9" ry="11" fill="${P.ink}"/>`;
 else s+=`<path d="M-14 16 q14 14 28 0" stroke="${P.ink}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
 s+=`<ellipse cx="-30" cy="12" rx="11" ry="7" fill="${P.pink}" opacity=".85"/><ellipse cx="30" cy="12" rx="11" ry="7" fill="${P.pink}" opacity=".85"/>`;
 return s;
}
function arm(sx,sy,ang,len,col,bend=0,hand=true){
 const a=ang*Math.PI/180,b=(ang+bend)*Math.PI/180,mx=sx+Math.sin(a)*len*.55,my=sy+Math.cos(a)*len*.55,ex=mx+Math.sin(b)*len*.5,ey=my+Math.cos(b)*len*.5;
 return `<path d="M${sx} ${sy} L${mx.toFixed(1)} ${my.toFixed(1)} L${ex.toFixed(1)} ${ey.toFixed(1)}" stroke="${col}" stroke-width="30" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`+(hand?`<circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="15" fill="${P.skin}"/>`:'');
}
// woman in hijab and long dress; o: {dress, la, ra, lb, rb, mood, blink, tilt}
function woman(x,y,s,o={}){
 const d=o.dress||P.sage,dd=o.dressD||P.sageD,la=o.la??10,ra=o.ra??-10;
 let c='';
 c+=`<ellipse cx="-30" cy="0" rx="24" ry="12" fill="${P.hair}"/><ellipse cx="30" cy="0" rx="24" ry="12" fill="${P.hair}"/>`;
 c+=`<path d="M-62 -330 Q0 -350 62 -330 L120 -16 Q0 6 -120 -16Z" fill="${d}"/>`;
 c+=arm(-52,-310,la,190,dd,o.lb||0)+arm(52,-310,ra,190,dd,o.rb||0);
 c+=`<path d="M-70 -340 Q-80 -420 0 -470 Q80 -420 70 -340 Q0 -310 -70 -340Z" fill="${P.hijabD}"/>`;
 c+=`<g transform="translate(0 -425) rotate(${o.tilt||0})"><circle r="78" fill="${P.hijab}"/><ellipse cy="8" rx="54" ry="60" fill="${P.skin}"/>${g(face(o.mood||'smile',o.blink),'translate(0 14) scale(1.1)')}</g>`;
 return g(c,T(x,y,s,o.rot||0));
}
// kid / friend: short hair, shirt + trousers
function kid(x,y,s,o={}){
 const sh=o.shirt||P.terra,pt=o.pants||P.blue,la=o.la??10,ra=o.ra??-10;
 let c=`<rect x="-40" y="-150" width="30" height="140" rx="10" fill="${pt}"/><rect x="10" y="-150" width="30" height="140" rx="10" fill="${pt}"/>`;
 c+=`<ellipse cx="-28" cy="-6" rx="26" ry="13" fill="${P.hair}"/><ellipse cx="28" cy="-6" rx="26" ry="13" fill="${P.hair}"/>`;
 c+=`<path d="M-58 -330 Q0 -342 58 -330 L66 -140 L-66 -140Z" fill="${sh}"/>`;
 c+=arm(-50,-315,la,180,sh,o.lb||0)+arm(50,-315,ra,180,sh,o.rb||0);
 c+=`<g transform="translate(0 -410) rotate(${o.tilt||0})"><circle r="70" fill="${P.skin}"/><path d="M-70 -6 Q-70 -78 0 -78 Q70 -78 70 -6 Q40 -40 -70 -6Z" fill="${o.hair||'#7A5C4A'}"/>${g(face(o.mood||'smile',o.blink),'translate(0 16)')}</g>`;
 return g(c,T(x,y,s,o.rot||0));
}
function bubble(x,y,s,str,col=P.white,tc=P.ink,flip=false){
 const w=Math.max(150,str.length*30+60);
 return g(`<rect x="${-w/2}" y="-62" width="${w}" height="104" rx="52" fill="${col}"/><path d="M${flip?20:-20} 36 l${flip?40:-40} 40 l${flip?-6:6} -44z" fill="${col}"/>${txt(str,0,8,50,tc)}`,T(x,y,s));
}
function box(x,y,w,h,col,label='',r=0,s=1){return g(`<rect x="${-w/2}" y="${-h/2}" width="${w}" height="${h}" rx="14" fill="${col}"/><rect x="${-w/2}" y="${-h/2}" width="${w}" height="14" rx="7" fill="#fff" opacity=".25"/>${label?txt(label,0,14,44,P.white):''}`,T(x,y,s,r))}
function title(str,t,t0=.1,y=170,sz=86){const p=oB(prog(t,t0,t0+.35),1.8);return g(txt(str,0,0,sz,P.ink),T(960,y,p,(1-p)*-4))}
const svg=document.getElementById('s');
function frame(t){return ''}
'''

SCENES = {
'five': r'''
frame=t=>{let s=room(t);
 const up=oB(prog(t,.05,.35));s+=woman(960,860,1.05,{la:12,ra:-150+8*Math.sin(t*10),rb:-10,blink:t>1.2&&t<1.3});
 const C=[P.terra,P.mustard,P.sage,P.blue,P.lav];
 for(let i=0;i<5;i++){const k=spr(t,.15+i*.13,2.4,7);const x=560+i*200,y=250+Math.sin(t*3+i)*8;
  s+=g(`<circle r="70" fill="${C[i]}"/>${txt(i+1,0,24,76,P.white)}`,T(x,y,k))}
 s+=title('5 кеңес',t,.6,120,92);return s};''',
'clock': r'''
frame=t=>{let s=room(t);
 const sp=t*(2+6*prog(t,.3,1.2));
 s+=g(`<circle r="150" fill="${P.white}"/><circle r="150" fill="none" stroke="${P.terra}" stroke-width="18"/>`+
   [0,1,2,3,4,5,6,7,8,9,10,11].map(i=>`<circle cx="${Math.sin(i*Math.PI/6)*118}" cy="${-Math.cos(i*Math.PI/6)*118}" r="7" fill="${P.shelf}"/>`).join('')+
   `<line x1="0" y1="0" x2="${Math.sin(sp)*70}" y2="${-Math.cos(sp)*70}" stroke="${P.ink}" stroke-width="12" stroke-linecap="round"/>`+
   `<line x1="0" y1="0" x2="${Math.sin(sp*8)*110}" y2="${-Math.cos(sp*8)*110}" stroke="${P.terra}" stroke-width="7" stroke-linecap="round"/><circle r="12" fill="${P.ink}"/>`,T(620,330,oB(prog(t,0,.3)),Math.sin(t*40)*3*prog(t,.5,.9)));
 s+=woman(1080,860,1.0,{la:-160,lb:40,ra:-8,tilt:8+4*Math.sin(t*3),mood:t>.9?'sad':'smile'});
 const p=oC(prog(t,.15,.4));s+=g(txt('идеал момент?',0,0,80,P.ink),T(1340,200,p));
 const q=oC(prog(t,.75,1.05));s+=`<path d="M1110 186 q115 -14 ${460*q} 10" stroke="${P.terra}" stroke-width="12" fill="none" stroke-linecap="round" opacity="${q>0?1:0}"/>`;
 return s};''',
'start': r'''
frame=t=>{let s=room(t);
 const j=Math.abs(Math.sin(prog(t,.45,1.25)*Math.PI*2))*90*prog(t,.45,.5);
 const x=760+380*ioS(prog(t,.4,1.6));
 s+=woman(x,860-j,1.0,{mood:'closed',la:t>.4?-140:15,ra:t>.4?140:-15,lb:-20,rb:20,rot:t>.4?6:0});
 for(let i=0;i<3;i++){const o=prog(t,.5+i*.08,.9+i*.08);s+=`<line x1="${x-150-i*20}" y1="${560+i*60}" x2="${x-150-i*20-120*o}" y2="${560+i*60}" stroke="${P.shelf}" stroke-width="10" stroke-linecap="round" opacity="${o>0&&o<1?1-o:0}"/>`}
 const pp=iC(prog(t,.6,1.7));s+=g(`<path d="M0 0 L120 40 L0 80 L28 40Z" fill="${P.blue}"/><path d="M28 40 L120 40 L0 80Z" fill="#5E7699"/>`,T(1180+520*pp,420-300*pp,oB(prog(t,.5,.75)),-20));
 s+=title('Баста!',t,.35,190,120);return s};''',
'help': r'''
frame=t=>{let s=room(t);
 const w=Math.sin(t*9)*4*(1-prog(t,.9,1.3));
 const lift=oC(prog(t,.9,1.5));
 s+=woman(820,860,1.0,{la:-170,lb:20,ra:170,rb:-20,mood:t<.9?'sad':'smile'});
 const C=[[P.terra,'',0],[P.mustard,'',1],[P.blue,'',2],[P.lav,'',3]];
 C.forEach(([c,l,i])=>{const top=i>=2;const bx=top?820+240*lift:820,by=335-i*80-(top?40*Math.sin(lift*Math.PI):0);s+=box(bx,by,190,84,c,l,w*(i+1)*.5)});
 const kx=1500-430*oC(prog(t,.1,.8));s+=kid(kx,860,.95,{la:t>.8?-165:10,ra:t>.8?165:-10,shirt:P.blue,pants:P.hair,mood:'smile'});
 for(let i=0;i<5;i++){const t0=1.0+i*.12,q=prog(t,t0,t0+1);s+=heart(900+i*70,420-280*q,22+6*(i%2),P.terra,t>t0?clamp(1.3-q*1.3):0)}
 s+=title('көмек сұра',t,.25,110,80);return s};''',
'crowd': r'''
frame=t=>{let s=room(t);
 s+=woman(960,860,1.0,{la:-150,lb:-60,ra:150,rb:60,mood:'closed',tilt:Math.sin(t*12)*4});
 const K=[[380,P.terra,P.blue,'ұят!',0],[620,P.mustard,P.sageD,'масқара!',1],[1320,P.lav,P.hair,'не дейді?',1],[1560,P.mint,P.blue,'ойбай!',0]];
 K.forEach(([x,sh,pt,w,f],i)=>{const k=oB(prog(t,.05+i*.08,.35+i*.08));s+=kid(x,860,.62*k,{shirt:sh,pants:pt,la:15,ra:-15,mood:'wide',tilt:x<960?8:-8});
  const b=spr(t,.3+i*.18,2.6,7);s+=bubble(x+(x<960?40:-40),300+(i%2)*70,b,w,P.white,P.ink,x>960)});
 return s};''',
'grow': r'''
frame=t=>{let s=room(t);
 const g1=oC(prog(t,.05,.6)),push=oC(prog(t,.75,1.2));
 const h=300*g1-170*push;
 s+=`<path d="M860 860 L820 700 H1100 L1060 860Z" fill="${P.terra}"/><rect x="805" y="680" width="310" height="40" rx="12" fill="#B95A50"/>`;
 s+=`<path d="M960 690 Q${950+20*push} ${690-h*.5} 960 ${690-h}" stroke="${P.sageD}" stroke-width="14" fill="none" stroke-linecap="round"/>`;
 [[-1,.45],[1,.7],[-1,.9]].forEach(([d,k])=>{s+=`<ellipse cx="${960+d*46}" cy="${690-h*k}" rx="46" ry="20" fill="${P.sage}" transform="rotate(${d*(-25+40*push)} ${960+d*46} ${690-h*k})"/>`});
 s+=g(`<circle r="46" fill="${P.mustard}"/>${g(face(push>.3?'sad':'smile'),'scale(.55)')}`,T(960,690-h-30,1,push*-20));
 const tgt=Math.max(330,690-h-120),cy=-150+(tgt+150)*oC(prog(t,.55,.85));
 s+=bubble(960,cy,1,'жұрт не дейді?',P.lav,P.white);
 s+=woman(1450,860,.8,{la:-150,lb:60,ra:-10,mood:push>.3?'sad':'smile'});
 s+=g(txt('өспейміз',0,0,84,P.ink),T(1450,260,oB(prog(t,.9,1.2))));return s};''',
'roles': r'''
frame=t=>{let s=room(t);
 const C=D.chips,a=clamp(t>C[1]-.1?1:0);
 s+=woman(960,860,1.0,{la:a?18:10,ra:-10,mood:'smile',dress:t>C[2]?P.blue:P.sage,dressD:t>C[2]?'#5E7699':P.sageD});
 if(t>C[1]-.1) s+=kid(1130,860,.55*oB(prog(t,C[1]-.1,C[1]+.2)),{shirt:P.mustard,pants:P.terra,la:-30,ra:-10});
 if(t>C[2]-.1) s+=box(760,700,110,80,P.hair,'',0,oB(prog(t,C[2]-.1,C[2]+.2)));
 if(t>C[3]-.1) s+=g(`<rect x="-80" y="-14" width="160" height="28" fill="${P.ink}"/><polygon points="-110,-14 0,-50 110,-14 0,22" fill="${P.ink}"/><line x1="90" y1="-14" x2="96" y2="40" stroke="${P.mustard}" stroke-width="6"/>`,T(960,350,oB(prog(t,C[3]-.1,C[3]+.2)),-6));
 const L=[['әйел',P.pink,360,330],['ана',P.mustard,1560,330],['кәсіпкер',P.mint,360,560],['студент',P.lav,1560,560]];
 L.forEach(([w,c,x,y],i)=>{const k=spr(t,C[i]-.08,2.4,7);s+=g(`<rect x="-150" y="-60" width="300" height="110" rx="55" fill="${c}"/>${txt(w,0,14,58,P.ink)}`,T(x,y+Math.sin(t*3+i)*6,k,(i%2?4:-4)))});
 return s};''',
'fall': r'''
frame=t=>{let s=room(t);
 const f=prog(t,.35,1.3);
 s+=woman(960,860,1.0,{la:-170,lb:20,ra:170,rb:-20,mood:f>0?'sad':'smile',rot:Math.sin(t*14)*3*clamp(f*3)});
 if(f>0){s+=g(`<rect x="-8" y="-60" width="16" height="70" rx="8" fill="${P.white}"/><circle cy="14" r="14" fill="${P.terra}"/>`,T(1010,420,oB(prog(t,.35,.55)),35));}
 const C=[[P.terra,'үй'],[P.mustard,'балалар'],[P.blue,'жұмыс'],[P.lav,'отбасы']];
 C.forEach(([c,l],i)=>{const q=iC(clamp((f-i*.06)*1.4));const d=(i%2?1:-1);s+=box(960+d*q*(200+i*90),300-i*96+q*(560+i*40),230,90,c,l,d*q*(70+i*20))});
 s+=title('бәрі құлайды',t,.4,130,84);return s};''',
'stairs': r'''
frame=t=>{let s=room(t);
 const N=5,X0=420,SW=230,SH=92;for(let i=0;i<N;i++){const h=(i+1)*SH*oC(prog(t,i*.06,.3+i*.06));s+=`<rect x="${X0+i*SW}" y="${860-h}" width="${SW}" height="${h}" fill="${[P.pink,P.mustard,P.mint,P.lav,P.blue][i]}"/>`}
 const top=i=>860-(i+1)*SH;
 const tt=DUR-1.0;const p=clamp((t-.4)/(tt-.4));let k=p*(N-1);let i=Math.floor(k),fr=k-i;if(i>=N-1){i=N-1;fr=0}
 const trip=prog(t,.4+(tt-.4)*.22,.4+(tt-.4)*.42);const fallen=trip>0&&trip<1;
 const x=X0+SW/2+(i+fr)*SW,y=top(i)+(top(Math.min(N-1,i+1))-top(i))*ioS(fr)-Math.sin(Math.PI*fr)*50;
 s+=g(txt('қателік',0,0,54,P.terra),T(X0+SW*1.5,top(1)-360,spr(t,.6,2.4,7)));
 s+=woman(x,y,.62,{rot:fallen?Math.sin(trip*Math.PI)*-38:0,mood:fallen?'sad':(i==N-1?'closed':'smile'),la:i==N-1?-150:-30+20*Math.sin(t*12),ra:i==N-1?150:30-20*Math.sin(t*12)});
 const fx=X0+SW*(N-.5)+70,fy=top(N-1);const fl=oB(prog(t,tt-.2,tt+.1));
 s+=`<line x1="${fx}" y1="${fy}" x2="${fx}" y2="${fy-260*fl}" stroke="${P.hair}" stroke-width="8"/>`+g(`<path d="M0 0 h150 l-30 40 l30 40 h-150z" fill="${P.terra}"/>${txt('табыс',62,54,40,P.white)}`,T(fx,fy-260*fl,fl));
 for(let c=0;c<16;c++){const t0=tt;const q=prog(t,t0,t0+1.1);if(q>0)s+=`<rect x="${fx+(rnd(c)-.5)*500*q}" y="${fy-280+(rnd(c+5)-.3)*-260*q+300*q*q}" width="14" height="22" fill="${[P.pink,P.mustard,P.mint,P.lav][c%4]}" transform="rotate(${q*500*rnd(c+2)} ${fx} ${fy})"/>`}
 return s};''',
}

TAIL = r'''
window.frameAt=async t=>{svg.innerHTML=frame(t);return null};
</script></body></html>'''

out_dir = os.path.join(J, 'broll_pastel'); os.makedirs(out_dir, exist_ok=True)
only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
items = []
for n, (name, a, b, extra) in enumerate(SC):
    t0 = max(0, ws(a) - 0.12); t1 = we(b) + (0.75 if name == 'fall' else 0.15)
    if name in ('five', 'clock', 'start', 'grow'):
        t1 = max(t1, t0 + 2.0)
    dur = round(t1 - t0, 3)
    data = dict(extra)
    if 'chips' in data:
        data['chips'] = [round(ws(i) - t0, 3) for i in data['chips']]
    html = HEAD.replace('__FONT__', FONT).replace('__DUR__', '%.3f' % dur).replace('__DATA__', json.dumps(data)) + SCENES[name] + TAIL
    hp = os.path.join(out_dir, 's%02d_%s.html' % (n, name)); open(hp, 'w', encoding='utf-8').write(html)
    mp = os.path.join(os.path.abspath(out_dir), 's%02d_%s.mp4' % (n, name))
    if '--still' in sys.argv:
        if not only or name in only:
            stills(hp, os.path.join(out_dir, 'still_%s.jpg' % name), [dur * 0.25, dur * 0.6, dur * 0.95], size=(1920, 1080), cols=3)
    elif not only or name in only:
        render(hp, mp, dur, 30, alpha=False, size=(1920, 1080), label=name)
    items.append(dict(name=name, t0=round(t0, 3), t1=round(t1, 3), file=mp))
json.dump(items, open(os.path.join(J, 'broll_anim.json'), 'w'), indent=1)
print(json.dumps([(i['name'], i['t0'], i['t1']) for i in items]))
