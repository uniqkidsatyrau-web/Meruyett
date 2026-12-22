"""Uniqkids testimonial: soft-pastel cartoon B-roll (mom + boy, kids centre). usage: pastel_kids.py jobdir [--only n..] [--still]"""
import json, os, sys
sys.path.insert(0, '/home/user/Meruyett/.claude/skills/montazh-golova/scripts')
import mz
from render_html import render, stills
J = sys.argv[1]
W = json.load(open(os.path.join(J, 'words_cut.json'), encoding='utf-8'))
TOTAL = json.load(open(os.path.join(J, 'pieces.json')))['total']
FONT = os.path.abspath(os.path.join(mz.home(), 'fonts', 'Pangolin', 'Pangolin-400.ttf'))
LOGO = 'file://' + os.path.abspath(os.path.join(mz.home(), '..', 'Исходники', 'Логотип', 'logo.png'))
OUTRO_TAIL = 2.6
SRC = {}
for _k, _w in enumerate(W): SRC.setdefault(_w['src'], _k)
def ci(src):
    while src not in SRC: src += 1
    return SRC[src]
def ws(i): return W[i]['s']
def we(i): return W[i]['e']
SC = [('comment',502,517,{}),('open',392,398,{}),('search',136,145,{}),('happy',275,292,{}),('welcome',327,336,{}),('warm',364,388,{'q':379}),('sadik',664,677,{}),('report',955,970,{'a':966,'b':967}),('teacher',1003,1011,{}),('outro',1178,1183,{})]
HEAD = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:H;src:url("file://__FONT__")}
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#EEE3D3}
svg{position:absolute;left:0;top:0}
</style></head><body><svg id="s" width="1920" height="1080" viewBox="0 0 1920 1080"></svg><script>
const DUR=__DUR__, D=__DATA__;
const P={wall:'#EFE5D6',wall2:'#E8DCCB',floor:'#C9A48E',rug:'#B98476',win:'#DCE7EA',frame:'#F6F0E8',shelf:'#CDB6A2',
 sage:'#9DB59B',sageD:'#86A086',terra:'#C8675C',blue:'#7189AA',mustard:'#E3C47C',pink:'#E9B3AE',skin:'#EBC8A6',
 hijab:'#E9DCCB',hijabD:'#DCCBB6',hair:'#43372F',ink:'#4B3E38',white:'#FBF7F1',lav:'#BFAFD6',mint:'#A9D5C4',teal:'#8FCFC6',yel:'#EDE48A',sky:'#8CCBE6',lime:'#C3DE8A',orng:'#F2BE9C',grey:'#A9A39E',greyD:'#8E8883',cardi:'#7E9B78',cardiD:'#6C8867'};
const LOGO=__LOGO__;const SC5=[P.teal,P.yel,P.sky,P.lime,P.orng];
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

function star(x,y,r,c,rot=0,s=1){let p='';for(let i=0;i<10;i++){const a=i*Math.PI/5-Math.PI/2,rr=i%2?r*.45:r;p+=(i?'L':'M')+(Math.cos(a)*rr).toFixed(1)+' '+(Math.sin(a)*rr).toFixed(1)}return g(`<path d="${p}Z" fill="${c}" stroke="${c}" stroke-width="${r*.18}" stroke-linejoin="round"/>`,T(x,y,s,rot))}
function kroom(t){
 let s=`<rect width="1920" height="1080" fill="${P.wall}"/>`;
 s+=`<rect x="1240" y="150" width="460" height="500" rx="6" fill="${P.frame}"/><rect x="1262" y="172" width="416" height="456" fill="${P.win}"/>`;
 s+=`<rect x="1466" y="172" width="10" height="456" fill="${P.frame}"/><rect x="1262" y="395" width="416" height="10" fill="${P.frame}"/>`;
 s+=`<polygon points="1262,628 1678,628 1300,1080 520,1080" fill="#fff" opacity=".18"/>`;
 s+=`<path d="M0 60 Q960 150 1920 60" stroke="${P.shelf}" stroke-width="4" fill="none"/>`;
 for(let i=0;i<16;i++){const x=60+i*120,y=60+90*(1-Math.pow((x-960)/960,2))*1.0,sw=Math.sin(t*2+i)*4;s+=g(`<path d="M-34 0 L34 0 L0 62Z" fill="${SC5[i%5]}"/>`,T(x,y-4,1,sw))}
 s+=`<rect x="150" y="470" width="360" height="16" rx="8" fill="${P.shelf}"/>`;
 [[200,P.teal,'А'],[268,P.orng,'Ә'],[336,P.sky,'Б'],[404,P.lime,'1']].forEach(([x,c,l],i)=>{s+=`<rect x="${x}" y="406" width="60" height="64" rx="10" fill="${c}"/>`+txt(l,x+30,452,40,P.white)});
 s+=`<rect x="234" y="346" width="60" height="60" rx="10" fill="${P.yel}"/>`+txt('2',264,390,40,P.white);
 s+=`<rect y="830" width="1920" height="250" fill="${P.floor}"/><rect y="830" width="1920" height="10" fill="#BE9883"/>`;
 s+=`<ellipse cx="960" cy="905" rx="720" ry="70" fill="${P.rug}"/><ellipse cx="960" cy="905" rx="680" ry="56" fill="none" stroke="#E6C6BB" stroke-width="4" stroke-dasharray="18 14"/>`;
 for(let i=0;i<9;i++){const sp=.25+rnd(i)*.35,x=(rnd(i+9)*1920+t*40*(rnd(i+3)-.4))%1920,y=(rnd(i+20)*700+t*sp*120)%700+160;
  s+=i%3==0?heart(x,y,13,P.pink,.7):star(x,y,13,SC5[i%5],t*60+i*40,1)}
 return s;
}
// mother: grey beanie, glasses, green cardigan, dark trousers
function mom(x,y,s,o={}){
 const la=o.la??10,ra=o.ra??-10;
 let c=`<rect x="-46" y="-200" width="40" height="190" rx="14" fill="${P.hair}"/><rect x="6" y="-200" width="40" height="190" rx="14" fill="${P.hair}"/>`;
 c+=`<ellipse cx="-30" cy="0" rx="26" ry="12" fill="#2E2622"/><ellipse cx="30" cy="0" rx="26" ry="12" fill="#2E2622"/>`;
 c+=`<path d="M-66 -340 Q0 -356 66 -340 L82 -170 Q0 -150 -82 -170Z" fill="${P.cardi}"/>`;
 for(let i=0;i<4;i++)c+=`<circle cx="0" cy="${-320+i*40}" r="5" fill="${P.cardiD}"/>`;
 c+=arm(-56,-318,la,190,P.cardiD,o.lb||0)+arm(56,-318,ra,190,P.cardiD,o.rb||0);
 c+=`<rect x="-16" y="-370" width="32" height="34" fill="${P.skin}"/>`;
 c+=`<g transform="translate(0 -425) rotate(${o.tilt||0})"><circle r="74" fill="${P.skin}"/><path d="M-74 0 Q-80 50 -54 66 L-50 6Z M74 0 Q80 50 54 66 L50 6Z" fill="${P.hair}"/>`+
   `${g(face(o.mood||'smile',o.blink),'translate(0 18) scale(1.05)')}`+
   `<circle cx="-18" cy="10" r="20" fill="#fff" fill-opacity=".25" stroke="${P.ink}" stroke-width="4"/><circle cx="22" cy="10" r="20" fill="#fff" fill-opacity=".25" stroke="${P.ink}" stroke-width="4"/><line x1="2" y1="8" x2="2" y2="8" stroke="${P.ink}" stroke-width="4"/>`+
   `<path d="M-80 -6 Q-84 -96 0 -98 Q84 -96 80 -6 Z" fill="${P.grey}"/><rect x="-84" y="-22" width="168" height="26" rx="13" fill="${P.greyD}"/></g>`;
 return g(c,T(x,y,s,o.rot||0));
}
function boy(x,y,s,o={}){return kid(x,y,s,Object.assign({shirt:P.teal,pants:P.blue,hair:'#3E322B'},o))}
function cloud(x,y,s,col,str=''){return g(`<ellipse cx="0" cy="0" rx="120" ry="60" fill="${col}"/><circle cx="-60" cy="-20" r="56" fill="${col}"/><circle cx="40" cy="-40" r="70" fill="${col}"/>${str?txt(str,0,22,50,P.white):''}`,T(x,y,s))}
function sun(x,y,s,t){let r='';for(let i=0;i<12;i++){const a=i*Math.PI/6+t;r+=`<line x1="${Math.cos(a)*80}" y1="${Math.sin(a)*80}" x2="${Math.cos(a)*112}" y2="${Math.sin(a)*112}" stroke="${P.yel}" stroke-width="14" stroke-linecap="round"/>`}
 return g(r+`<circle r="66" fill="${P.yel}"/>${g(face('closed'),'scale(.8)')}`,T(x,y,s))}
function phone(x,y,s,inner='',r=0){return g(`<rect x="-150" y="-280" width="300" height="560" rx="40" fill="${P.ink}"/><rect x="-132" y="-250" width="264" height="500" rx="24" fill="${P.white}"/>${inner}`,T(x,y,s,r))}
const svg=document.getElementById('s');
function frame(t){return ''}
'''
SCENES = dict({'comment': '\nframe=t=>{let s=kroom(t);const K=D.k;\n const ph=oB(prog(t,0,.35));\n let inner=`<rect x="-132" y="-250" width="264" height="70" rx="24" fill="${P.teal}"/>`+txt(\'Uniqkids\',0,-204,34,P.white);\n const typing=t<K[5]-.05;\n if(typing){for(let i=0;i<3;i++)inner+=`<circle cx="${-30+i*30}" cy="${-60}" r="12" fill="${P.grey}" opacity="${.4+.6*Math.abs(Math.sin(t*6+i))}"/>`}\n s+=phone(640,540,1.05*ph,inner,-3);\n if(!typing){const k=oB(prog(t,K[5]-.05,K[5]+.3));\n  s+=g(`<rect x="-420" y="-150" width="840" height="300" rx="46" fill="${P.white}"/><path d="M-360 140 l-30 70 l90 -70z" fill="${P.white}"/>`+\n   txt(\'Центр вообще-то\',0,-50,64,P.ink)+txt(\'керек емес қой...\',0,24,64,P.ink)+txt(\'садик тұрғанда?\',0,98,64,P.terra),T(1150,300,k,-2));}\n const e=oB(prog(t,K[11]-.1,K[11]+.3));s+=g(`<circle r="70" fill="${P.yel}"/><circle cx="-24" cy="-6" r="9" fill="${P.ink}"/><circle cx="24" cy="-6" r="9" fill="${P.ink}"/><path d="M-40 -34 l28 10 M40 -38 l-28 4" stroke="${P.ink}" stroke-width="7" stroke-linecap="round"/><path d="M-22 34 h44" stroke="${P.ink}" stroke-width="7" stroke-linecap="round"/>`,T(1500,640,1.7*e,Math.sin(t*5)*6));\n return s};', 'warm': '\nframe=t=>{let s=kroom(t);const K=D.k,c=t>K[D.q]-.1,cl=oC(prog(t,K[D.q+6]-.1,K[D.q+6]+.6));\n if(!c){s+=woman(1300,860,1.0,{dress:P.mint,dressD:\'#8FC0AE\',la:30,ra:-120,rb:-30,mood:\'smile\',tilt:-8});\n  s+=bubble(1300,300,spr(t,K[1],2.4,7),\'♥ жылы сөз\',P.pink,P.white,true);\n  for(let i=0;i<5;i++){const t0=K[2]+i*.15,q=prog(t,t0,t0+1.2);s+=heart(1150-i*50,560-200*q,18+(i%2)*6,P.terra,q>0?1-q:0)}}\n else{const sh=Math.sin(t*18)*4;s+=woman(1300,860,1.0,{dress:P.greyD,dressD:\'#77716C\',la:10,ra:-150+sh,rb:-40,mood:\'sad\',tilt:6});\n  s+=g(`<path d="M-170 -70 L-110 -100 L-60 -70 L0 -110 L60 -70 L120 -100 L170 -60 L150 40 L-150 40Z" fill="${P.terra}"/>`+txt(\'қатал\',0,14,54,P.white),T(1300,300,spr(t,K[D.q],2.4,7)))}\n const op=!c?oC(prog(t,K[3],K[3]+.5)):0;\n s+=sun(620,240,.75*op,t);\n s+=boy(620,860,.95,{mood:c?\'sad\':\'smile\',la:op>.5?-150:10,ra:op>.5?150:-10,tilt:c?-8:0});\n if(cl>0)s+=`<path d="M${620-210} 870 A210 ${300*cl+1} 0 0 1 ${620+210} 870Z" fill="${P.grey}" opacity=".92"/>`;\n return s};', 'sadik': '\nframe=t=>{let s=kroom(t);const K=D.k;\n s+=`<rect x="160" y="250" width="1000" height="600" rx="30" fill="#E6DCCF"/>`;\n for(let i=0;i<30;i++){const k=oB(prog(t,.05+i*.03,.3+i*.03));const x=230+(i%10)*95,y=360+Math.floor(i/10)*150+Math.sin(t*8+i)*6;\n  s+=g(`<circle r="34" fill="${P.skin}"/><path d="M-34 -4 Q-34 -40 0 -40 Q34 -40 34 -4 Q16 -22 -34 -4Z" fill="${[\'#6B5244\',\'#3E322B\',\'#8A6A55\'][i%3]}"/><rect x="-30" y="34" width="60" height="50" rx="14" fill="${SC5[i%5]}"/>`+g(face(i%4==0?\'wide\':(i%3?\'smile\':\'sad\')),\'scale(.4)\'),T(x,y,k))}\n s+=g(txt(\'30 бала\',0,0,70,P.ink),T(660,200,oB(prog(t,K[3],K[3]+.35))));\n const sp=Math.sin(t*16)*10;\n s+=woman(1480,860,1.0,{dress:P.lav,dressD:\'#A898C2\',la:-150+sp,lb:40,ra:150-sp,rb:-40,mood:\'wide\',tilt:sp*.5});\n for(const d of [-1,1]){const q=(t*1.5+(d>0?.5:0))%1;s+=`<ellipse cx="${1480+d*70}" cy="${420+q*50}" rx="10" ry="15" fill="${P.sky}" opacity="${1-q}"/>`}\n s+=g(txt(\'1 мұғалім\',0,0,64,P.ink),T(1480,250,oB(prog(t,K[10],K[10]+.35))));\n return s};', 'report': '\nframe=t=>{let s=kroom(t);const K=D.k;\n const c1=oB(prog(t,.1,.45)),c2=oB(prog(t,K[D.b]-.1,K[D.b]+.3));\n s+=g(`<rect x="-230" y="-260" width="460" height="520" rx="30" fill="${P.white}"/><rect x="-200" y="-230" width="400" height="360" rx="20" fill="#D9D3CC"/>`+g(boy(0,330,.55,{mood:\'sad\',shirt:P.greyD,pants:P.grey}).replace(/^/,\'\'),\'translate(0 -240)\')+txt(\'дейін\',0,210,64,P.ink),T(620,480,c1,-4));\n s+=g(`<rect x="-230" y="-260" width="460" height="520" rx="30" fill="${P.white}"/><rect x="-200" y="-230" width="400" height="360" rx="20" fill="${P.mint}"/>`+g(boy(0,330,.55,{mood:\'closed\',la:-150,ra:150}),\'translate(0 -240)\')+star(-140,-170,30,P.yel,t*60)+star(140,-150,24,P.orng,-t*60)+txt(\'кейін\',0,210,64,P.teal),T(1300,480,c2,4));\n const a=oC(prog(t,K[D.b]-.3,K[D.b]));s+=`<path d="M880 480 h${160*a}" stroke="${P.terra}" stroke-width="16" stroke-linecap="round"/><path d="M${880+160*a} 480 l-34 -30 M${880+160*a} 480 l-34 30" stroke="${P.terra}" stroke-width="16" stroke-linecap="round" opacity="${a}"/>`;\n s+=g(txt(\'әр айдың соңында\',0,0,70,P.ink),T(960,160,oB(prog(t,0,.35))));\n return s};'}, **{'open': '\nframe=t=>{let s=kroom(t);const K=D.k,op=prog(t,K[1]-.1,K[1]+.4);\n if(op<1) s+=g(cloud(0,0,1,P.grey),T(960,190,.85*(1-oC(op))));\n s+=sun(960,190,.85*oB(prog(t,K[1],K[1]+.45)),t);\n s+=boy(960,860,1.05,{mood:op<.3?\'sad\':\'smile\',la:op<.5?8:-150,ra:op<.5?-8:150,lb:op<.5?0:-30,rb:op<.5?0:30,tilt:op<.3?-8:Math.sin(t*6)*5});\n const L=[\'А\',\'Ә\',\'Б\',\'В\'];L.forEach((l,i)=>{const k=spr(t,K[2]+i*.1,2.4,7);s+=g(`<circle r="52" fill="${SC5[i]}"/>`+txt(l,0,20,60,P.white),T(1160+i*40+i*i*18,520-i*70,k))});\n const I=[[P.orng,\'♪\'],[P.sky,\'★\'],[P.lime,\'●\'],[P.teal,\'♥\']];I.forEach(([c,l],i)=>{const k=oB(prog(t,K[3]+i*.1,K[3]+i*.1+.35));s+=g(`<rect x="-50" y="-50" width="100" height="100" rx="26" fill="${c}"/>`+txt(l,0,20,56,P.white),T(560+i*-30+(i%2)*60,330+i*120,k,Math.sin(t*3+i)*6))});\n return s};', 'stress': '\nframe=t=>{let s=kroom(t);const K=D.k;\n for(let i=0;i<11;i++){const x=180+i*150+(i%2)*30,sc=.38+rnd(i)*.06,lean=prog(t,K[5],K[5]+.6)*(x<960?-1:1);\n  s+=g(kid(0,0,sc,{shirt:[\'#BDB5AE\',\'#C9C1B9\',\'#B2AAA3\'][i%3],pants:\'#9C948D\',hair:\'#8E8580\',mood:\'wide\',la:15,ra:-15}),`translate(${x+lean*60} ${720+(i%3)*14})`)}\n const sh=oC(prog(t,K[6],K[6]+.5));\n s+=mom(1320,860,1.0,{mood:\'sad\',la:40+20*sh,lb:20,ra:-10});\n s+=boy(960+110*sh,880,.95,{mood:\'sad\',la:-10,ra:10,tilt:-6+Math.sin(t*14)*2});\n const cx=960+110*sh;s+=cloud(cx,300,oB(prog(t,0,.35)),P.greyD,\'стресс\');\n for(let i=0;i<8;i++){const q=((t*1.6+rnd(i))%1);s+=`<line x1="${cx-90+i*26}" y1="${360+q*220}" x2="${cx-96+i*26}" y2="${390+q*220}" stroke="${P.sky}" stroke-width="7" stroke-linecap="round" opacity="${t>.3?1-q:0}"/>`}\n for(const d of [-1,1]){const q=(t*1.3+(d>0?.5:0))%1;s+=`<ellipse cx="${cx+d*36}" cy="${470+q*60}" rx="8" ry="12" fill="${P.sky}" opacity="${1-q}"/>`}\n return s};', 'search': '\nframe=t=>{let s=kroom(t);const K=D.k;\n const rv=[[\'★★★★★\',\'керемет!\'],[\'★★★★★\',\'балам риза\'],[\'★★★★★\',\'рахмет!\']];\n let inner=\'\';rv.forEach(([a,b],i)=>{const k=oB(prog(t,.2+i*.35,.55+i*.35));inner+=g(`<rect x="-112" y="-60" width="224" height="120" rx="20" fill="${[P.teal,P.orng,P.sky][i]}"/>`+txt(a,0,-8,40,P.yel)+txt(b,0,40,34,P.white),T(0,-150+i*140,k))});\n s+=phone(620,470,1.0*oB(prog(t,0,.3)),inner,-4);\n const happy=t>K[7]-.1;\n s+=mom(1120,860,1.0,{la:happy?-140:-40,lb:happy?-20:-70,ra:-10,mood:happy?\'smile\':\'smile\',tilt:happy?0:-8});\n if(happy){const k=oB(prog(t,K[7]-.1,K[7]+.25));const j=Math.abs(Math.sin(t*9))*40;s+=boy(1400,860-j,.7*k,{la:-150,ra:150,mood:\'closed\'});\n  for(let i=0;i<4;i++){const q=prog(t,K[8]+i*.12,K[8]+i*.12+1);s+=heart(1360+i*40,520-200*q,20,P.terra,q>0?1-q:0)}}\n return s};', 'happy': '\nframe=t=>{let s=kroom(t);const K=D.k,back=t>K[7]-.15;\n // door with sign\n s+=`<rect x="1520" y="380" width="260" height="450" rx="14" fill="${P.teal}"/><circle cx="1560" cy="620" r="12" fill="${P.yel}"/>`;\n s+=g(`<rect x="-150" y="-40" width="300" height="80" rx="40" fill="${P.white}"/>`+txt(\'Uniqkids\',0,16,46,P.teal),T(1650,330,1));\n if(!back){const p=ioS(prog(t,.1,K[6]+.4));const bx=700+640*p,j=Math.abs(Math.sin(t*10))*36;\n  s+=mom(bx-260,860,.95,{ra:-60,rb:-10,la:10,mood:\'smile\',rot:4});\n  s+=boy(bx,860-j,.75,{la:60,lb:10,ra:-150,mood:\'closed\',rot:10});\n  s+=bubble(bx+40,380,spr(t,K[2],2.4,7),\'қашан барамыз?\',P.white,P.ink,true);\n }else{const q=prog(t,K[7]-.15,DUR);const pull=Math.sin(t*12)*10;\n  s+=mom(1060-40*q,860,.95,{la:10,ra:-150+pull*.5,rb:-40,mood:\'smile\',tilt:-6});\n  s+=boy(1460+pull*.3,860,.75,{la:70+pull,lb:-30,ra:-140,rb:40,mood:\'sad\',rot:-8});\n  s+=bubble(1300,420,spr(t,K[9],2.4,7),\'қайтпаймын!\',P.orng,P.white);\n  s+=`<ellipse cx="1430" cy="${560+((t*1.4)%1)*50}" rx="8" ry="12" fill="${P.sky}"/>`;}\n return s};', 'welcome': '\nframe=t=>{let s=kroom(t);const K=D.k;\n const wv=Math.sin(t*10)*25;\n s+=woman(1240,860,.95,{dress:P.lav,dressD:\'#A898C2\',la:10,ra:-150+wv,rb:-20,mood:\'smile\'});\n s+=`<rect x="1000" y="640" width="500" height="200" rx="20" fill="${P.mustard}"/><rect x="980" y="620" width="540" height="34" rx="14" fill="#D6B36A"/>`;\n s+=g(`<rect x="-120" y="-30" width="240" height="60" rx="30" fill="${P.white}"/>`+txt(\'Uniqkids\',0,14,36,P.teal),T(1250,740,1));\n const e=oC(prog(t,0,1.2));s+=mom(260+260*e,860,.95,{la:10,ra:-40,mood:\'smile\'});s+=boy(430+260*e,860,.65,{la:40,ra:-10,mood:\'smile\'});\n s+=bubble(1200,300,spr(t,K[5],2.4,7),\'Сәлеметсіз бе!\',P.teal,P.white);\n for(let i=0;i<5;i++){const t0=K[2]+i*.15,q=prog(t,t0,t0+1.2);s+=heart(1050+i*60,600-300*q,18+(i%2)*6,P.pink,q>0?1-q:0)}\n return s};', 'play': '\nframe=t=>{let s=kroom(t);const K=D.k;\n s+=`<rect x="560" y="640" width="800" height="40" rx="16" fill="${P.shelf}"/><rect x="620" y="680" width="30" height="160" fill="${P.shelf}"/><rect x="1270" y="680" width="30" height="160" fill="${P.shelf}"/>`;\n const B=[[\'А\',P.teal,700,0],[\'Ә\',P.orng,800,0],[\'Б\',P.sky,900,0],[\'1\',P.lime,750,1],[\'2\',P.yel,850,1],[\'★\',P.pink,800,2]];\n B.forEach(([l,c,x,row],i)=>{const q=oB(prog(t,.1+i*.16,.4+i*.16),1.2);const y=590-row*100;s+=g(`<rect x="-46" y="-46" width="92" height="92" rx="16" fill="${c}"/>`+txt(l,0,20,56,P.white),T(x,-100+(y+100)*q,1,(1-q)*30))});\n const j=Math.abs(Math.sin(t*8))*30*prog(t,1.0,1.1);\n s+=boy(1120,860-j,.8,{la:t>1.0?-150:40,ra:t>1.0?150:-40,mood:t>1.0?\'closed\':\'smile\'});\n s+=mom(1500,860,.9,{la:20,ra:-20,mood:\'smile\',tilt:-6});\n s+=g(txt(\'ойын арқылы\',0,0,80,P.ink),T(960,200,oB(prog(t,K[0],K[0]+.35))));\n return s};', 'teacher': "\nframe=t=>{let s=kroom(t);const K=D.k;\n const r=ioS(prog(t,.1,1.1));\n s+=woman(1180,860,1.0,{dress:P.mint,dressD:'#8FC0AE',la:-100+20*r,lb:-40,ra:100-20*r,rb:40,mood:'smile'});\n const j=Math.abs(Math.sin(t*10))*30*(1-r);\n s+=boy(500+560*r,860-j,.75,{la:r>.9?-110:40,ra:r>.9?-80:-40,mood:'closed',rot:r<1?8:0});\n for(let i=0;i<7;i++){const t0=1.05+i*.1,q=prog(t,t0,t0+1.2);const a=-Math.PI/2+(i-3)*.35;s+=heart(1120+Math.cos(a)*240*q,520+Math.sin(a)*260*q,18+(i%3)*6,[P.terra,P.pink,P.orng][i%3],q>0?1-q*.8:0)}\n s+=bubble(720,300,spr(t,K[5]-.1,2.4,7),'Перизат апай!',P.orng,P.white,true);\n return s};", 'result': '\nframe=t=>{let s=kroom(t);const K=D.k;\n const c=oB(prog(t,0,.3));let cal=`<rect x="-170" y="-150" width="340" height="320" rx="24" fill="${P.white}"/><rect x="-170" y="-150" width="340" height="80" rx="24" fill="${P.terra}"/>`+txt(\'2 апта\',0,-94,48,P.white);\n for(let i=0;i<14;i++){const x=-125+(i%7)*42,y=-20+Math.floor(i/7)*70;const on=t>.3+i*.08;cal+=`<circle cx="${x}" cy="${y}" r="16" fill="${on?P.teal:\'#E8DFD3\'}"/>`+(on?`<path d="M${x-7} ${y} l5 6 l10 -11" stroke="#fff" stroke-width="4" fill="none"/>`:\'\')}\n s+=g(cal,T(680,500,c));\n const H=[120,210,320];H.forEach((h,i)=>{const q=oC(prog(t,K[3]+i*.15,K[3]+i*.15+.5));s+=`<rect x="${1040+i*150}" y="${840-h*q}" width="110" height="${h*q}" rx="12" fill="${[P.sky,P.lime,P.orng][i]}"/>`});\n const st=oB(prog(t,K[5],K[5]+.4));s+=star(1340,440,62,P.yel,t*40,st);\n s+=boy(1690,860,.75,{la:-150,ra:150,mood:\'closed\'});\n s+=g(txt(\'нәтиже\',0,0,84,P.ink),T(1190,230,oB(prog(t,K[5],K[5]+.35))));\n return s};', 'outro': '\nframe=t=>{let s=`<rect width="1920" height="1080" fill="${P.wall}"/>`;\n for(let i=0;i<26;i++){const q=(t*.25+rnd(i))%1;s+=star(rnd(i+3)*1920,1100-q*1200,10+rnd(i+7)*18,SC5[i%5],t*90*rnd(i),1)}\n const k=oB(prog(t,.05,.6),1.4);s+=`<image href="${LOGO}" x="-330" y="-330" width="660" height="660" transform="${T(960,500,1.45*k)}"/>`;\n return s};'})
TAIL = r'''
window.frameAt=async t=>{svg.innerHTML=frame(t);return null};
</script></body></html>'''
out_dir = os.path.join(J, 'broll_pastel'); os.makedirs(out_dir, exist_ok=True)
only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
items = []
for n, (name, a, b, extra) in enumerate(SC):
    a, b = ci(a), ci(b) if b in SRC else ci(b) - 1
    extra = {k: (ci(v) - a if k in ('q', 'a', 'b') else v) for k, v in extra.items()}
    t0 = max(0, ws(a) - 0.12); t1 = we(b) + 0.15
    if name == 'outro': t1 = TOTAL + OUTRO_TAIL
    t1 = max(t1, t0 + 2.0)
    dur = round(t1 - t0, 3)
    data = dict(extra); data['k'] = [round(ws(i) - t0, 3) for i in range(a, b + 1)]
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
