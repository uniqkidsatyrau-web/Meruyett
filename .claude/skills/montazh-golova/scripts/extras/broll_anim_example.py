"""Animated full-screen B-roll inserts (1920x1080) rendered with the skill's HTML renderer.
usage: broll_scenes.py jobdir   -> jobdir/broll_anim/sNN.mp4 + broll_anim.json (timeline windows)"""
import json, os, sys
sys.path.insert(0, '/home/user/Meruyett/.claude/skills/montazh-golova/scripts')
import mz
from render_html import render

J = sys.argv[1]
W = json.load(open(os.path.join(J, 'words_cut.json'), encoding='utf-8'))
B = mz.brand()
ACC = B['colors']['accent']
FONT = os.path.abspath(os.path.join(mz.home(), 'fonts', 'Montserrat', 'Montserrat-800.ttf'))
FONT2 = os.path.abspath(os.path.join(mz.home(), 'fonts', 'Onest', 'Onest-600.ttf'))

def ws(i): return W[i]['s']
def we(i): return W[i]['e']

# (name, word_from, word_to, extra data)
SC = [
    ('five', 8, 12, {}),
    ('clock', 31, 35, {}),
    ('rocket', 40, 45, {}),
    ('help', 49, 54, {}),
    ('crowd', 73, 76, {}),
    ('ceiling', 80, 82, {}),
    ('roles', 89, 94, {'chips': [90, 91, 92, 94]}),
    ('domino', 103, 104, {}),
    ('stairs', 115, 124, {}),
]

HEAD = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:M;src:url("file://%(font)s")}
@font-face{font-family:O;src:url("file://%(font2)s")}
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#141414}
#bg{position:absolute;inset:0;background:radial-gradient(1200px 800px at 50%% 38%%,#3a1d14 0%%,#1b1110 55%%,#0f0d0d 100%%)}
.e{position:absolute;font-family:"Noto Color Emoji";line-height:1;transform-origin:50%% 50%%}
.t{position:absolute;font-family:M;color:#fff;text-transform:uppercase;letter-spacing:-.02em;white-space:nowrap;transform-origin:50%% 50%%}
.chip{position:absolute;font-family:M;color:#fff;text-transform:uppercase;font-size:64px;padding:18px 34px 14px;border-radius:28px;
 background:linear-gradient(90deg,%(acc)s,#e8381c);box-shadow:0 14px 0 rgba(120,30,10,.55),0 24px 50px rgba(0,0,0,.45);white-space:nowrap;transform-origin:50%% 50%%}
.bub{position:absolute;font-family:M;color:#141414;font-size:54px;background:#fff;padding:20px 34px 16px;border-radius:40px;white-space:nowrap;
 box-shadow:0 18px 40px rgba(0,0,0,.4);transform-origin:50%% 100%%}
.blk{position:absolute;border-radius:18px;box-shadow:inset 0 -10px 0 rgba(0,0,0,.18),0 16px 30px rgba(0,0,0,.4)}
.ray{position:absolute;left:960px;top:420px;width:8px;height:900px;transform-origin:50%% 0;background:linear-gradient(rgba(255,77,46,.18),rgba(255,77,46,0))}
</style></head><body><div id="bg"></div><div id="root"></div><script>
const ACC="%(acc)s";
const $=s=>document.querySelector(s);
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const prog=(t,a,b)=>clamp((t-a)/(b-a));
const outBack=(p,s=1.7)=>{p-=1;return p*p*((s+1)*p+s)+1};
const outCubic=p=>1-Math.pow(1-p,3);
const inCubic=p=>p*p*p;
const spring=(t,t0,f=2.2,d=6.5)=>{const x=t-t0;return x<=0?0:1-Math.exp(-d*x)*Math.cos(2*Math.PI*f*x)};
const root=$('#root');
const mk=(cls,html,st={})=>{const d=document.createElement('div');d.className=cls;d.innerHTML=html;Object.assign(d.style,st);root.appendChild(d);return d};
const put=(el,x,y,s=1,r=0,o=1)=>{el.style.left='0px';el.style.top='0px';
 const w=el.offsetWidth,h=el.offsetHeight;el.style.transform=`translate(${(x-w/2).toFixed(1)}px,${(y-h/2).toFixed(1)}px) rotate(${r.toFixed(2)}deg) scale(${Math.max(0,s).toFixed(4)})`;el.style.opacity=o.toFixed(3)};
const DUR=%(dur).3f, D=%(data)s;
// rays behind everything
const rays=[];for(let i=0;i<14;i++){rays.push(mk('ray',''))}
function drawRays(t){rays.forEach((r,i)=>{r.style.transform=`rotate(${(i*360/14+t*12).toFixed(2)}deg)`;r.style.opacity=(0.9*outCubic(prog(t,0,.4))).toFixed(3)})}
// global in/out: whole scene zooms slightly
function camera(t){const k=1+0.04*t/DUR;root.style.transform=`scale(${k.toFixed(4)})`;root.style.transformOrigin='50%% 45%%';
 const o=Math.min(prog(t,0,.12),1-prog(t,DUR-.12,DUR));document.body.style.opacity=1}
'''

SCENES = {
'five': r'''
const big=mk('t','5',{fontSize:'420px',color:ACC,textShadow:'0 20px 0 rgba(120,30,10,.6)'});
const cap=mk('t','НӘРСЕ',{fontSize:'96px'});
const ticks=[];for(let i=0;i<5;i++)ticks.push(mk('e','✅',{fontSize:'96px'}));
window.frameAt=async t=>{drawRays(t);camera(t);
 put(big,960,400,outBack(prog(t,0,.35),2.2),-8*(1-prog(t,0,.35)));
 put(cap,960,690,outBack(prog(t,.2,.5)));
 ticks.forEach((e,i)=>{const a=-150+i*75, R=360, x=960+R*Math.cos((a-90)*Math.PI/180)*1.25, y=410+R*Math.sin((a-90)*Math.PI/180)*.0+ (i%2?40:-40);
   const s=spring(t,.25+i*.12,2.4,7);put(e,[400,620,960,1300,1520][i],[300,170,120,170,300][i],s,0,s>0?1:0)});return null};''',
'clock': r'''
const ck=mk('e','⏰',{fontSize:'330px'});
const t1=mk('t','ИДЕАЛ МОМЕНТ',{fontSize:'110px'});
const line=mk('blk','',{background:'#ff2b2b',height:'22px',width:'10px',borderRadius:'11px'});
const no=mk('chip','ЖОҚ!');
window.frameAt=async t=>{drawRays(t);camera(t);
 const sh=Math.sin(t*60)*7*clamp(1-prog(t,.9,1.3));
 put(ck,960,330,outBack(prog(t,0,.35),2),sh);
 put(t1,960,640,outBack(prog(t,.15,.45)));
 const p=outCubic(prog(t,.55,.85));line.style.width=(880*p).toFixed(0)+'px';put(line,960,640,1,-4,p>0?1:0);
 put(no,1420,520,spring(t,.85,2.4,7),8);return null};''',
'rocket': r'''
const rk=mk('e','🚀',{fontSize:'300px'});
const fl=[];for(let i=0;i<10;i++)fl.push(mk('e','💨',{fontSize:'90px'}));
const go=mk('t','БАСТА!',{fontSize:'190px',color:'#fff',textShadow:'0 14px 0 '+ACC});
window.frameAt=async t=>{drawRays(t);camera(t);
 const p=inCubic(prog(t,.15,1.4));const x=620+700*p, y=760-620*p;
 put(rk,x,y,outBack(prog(t,0,.3)),0);
 fl.forEach((e,i)=>{const tt=t-.15-i*.09;const q=prog(tt,0,1.2);const pp=inCubic(prog(tt,0,1.25));
   put(e,620+700*pp-90,760-620*pp+90,0.6+q*.8,0,tt>0?clamp(.9-q):0)});
 put(go,960,540,outBack(prog(t,.55,.85),2.4),-6);return null};''',
'help': r'''
const hs=mk('e','🤝',{fontSize:'360px'});
const cap=mk('t','КӨМЕК СҰРА',{fontSize:'120px'});
const hearts=[];for(let i=0;i<8;i++)hearts.push(mk('e',['🧡','❤️','💛'][i%3],{fontSize:'80px'}));
window.frameAt=async t=>{drawRays(t);camera(t);
 const s=spring(t,.0,1.8,6);put(hs,960,360,s*(1+.04*Math.sin(t*9)));
 put(cap,960,700,outBack(prog(t,.3,.6)));
 hearts.forEach((e,i)=>{const t0=.35+i*.13,q=prog(t,t0,t0+1.2);const x=960+(i%2?1:-1)*(260+60*(i%4))+30*Math.sin(t*4+i);put(e,x,520-420*q,.6+.6*outBack(prog(t,t0,t0+.25)),0,t>t0?clamp(1.4-q*1.4):0)});return null};''',
'crowd': r'''
const c=mk('e','🙉',{fontSize:'300px'});
const L=[['ҰЯТ!',420,250,-6],['НЕ ДЕЙДІ?',1480,230,5],['МАСҚАРА!',380,560,4],['😒😒',1520,560,-4],['ҚОЙШЫ...',960,120,0],['?!',1650,400,8],['ОЙБАЙ!',270,400,-8]];
const bs=L.map(b=>mk('bub',b[0]));
window.frameAt=async t=>{drawRays(t);camera(t);
 put(c,960,450,outBack(prog(t,0,.3),2)*(1+.03*Math.sin(t*14)));
 bs.forEach((e,i)=>{const b=L[i];const s=spring(t,.1+i*.17,2.6,7);put(e,b[1]+6*Math.sin(t*5+i),b[2]+6*Math.cos(t*4+i),s,b[3],s>0?1:0)});return null};''',
'ceiling': r'''
const bars=[];const H=[120,190,270,360];for(let i=0;i<4;i++)bars.push(mk('blk','',{background:i<3?'#fff':ACC,width:'150px'}));
const roof=mk('blk','',{background:'#ff2b2b',width:'1100px',height:'26px',borderRadius:'13px'});
const stop=mk('e','⛔',{fontSize:'150px'});
const ar=mk('e','📈',{fontSize:'170px'});
window.frameAt=async t=>{drawRays(t);camera(t);
 bars.forEach((b,i)=>{let h=H[i]*outCubic(prog(t,.05+i*.12,.35+i*.12));if(i==3){const bump=Math.max(0,Math.sin((t-.75)*14))*clamp(1-prog(t,.75,1.5));h=Math.min(h,330)-30*bump}
  b.style.height=h.toFixed(0)+'px';b.style.left=(570+i*200)+'px';b.style.top=(800-h)+'px';b.style.transform='none'});
 put(roof,960,450,1,0,outCubic(prog(t,.5,.7)));roof.style.transform+=` scaleX(${outBack(prog(t,.5,.75)).toFixed(3)})`;
 put(stop,1560,450,spring(t,.75,2.4,7),Math.sin(t*20)*4*clamp(1-prog(t,.9,1.4)));
 put(ar,360,330,outBack(prog(t,.1,.4)));return null};''',
'roles': r'''
const R=[['👩','ӘЙЕЛ'],['🤱','АНА'],['💼','КӘСІПКЕР'],['🎓','СТУДЕНТ']];const P=[[600,300],[1320,300],[600,640],[1320,640]];
const el=R.map(r=>mk('chip','<span style="font-family:\'Noto Color Emoji\';margin-right:22px">'+r[0]+'</span>'+r[1],{fontSize:'78px'}));
const you=mk('t','СІЗ',{fontSize:'150px',color:ACC});
window.frameAt=async t=>{drawRays(t);camera(t);
 put(you,960,470,outBack(prog(t,0,.3)));
 el.forEach((e,i)=>{const t0=D.chips[i]-.08;const s=spring(t,t0,2.4,7);put(e,P[i][0],P[i][1],s,(i%2?3:-3)*(1+Math.sin(t*3+i)*.3),s>0?1:0)});return null};''',
'domino': r'''
const C=['#fff',ACC,'#fff',ACC,'#fff'];const bl=C.map((c,i)=>mk('blk','',{background:c,width:'300px',height:'120px'}));
const cap=mk('t','БӘРІ ҚҰЛАЙДЫ',{fontSize:'110px'});
window.frameAt=async t=>{drawRays(t);camera(t);
 bl.forEach((b,i)=>{const y0=860-60-i*118;const app=outBack(prog(t,i*.05,i*.05+.2));const f=inCubic(prog(t,.35+(4-i)*.05,1.0+(4-i)*.05));
  const x=960+f*(i%2?1:-1)*(120+i*90),y=y0+f*(860-y0+i*20);put(b,x,y,app,f*(i%2?1:-1)*(60+i*15),1)});
 put(cap,960,110,outBack(prog(t,.3,.6),2.2),-3);return null};''',
'stairs': r'''
const N=5;const st=[];for(let i=0;i<N;i++)st.push(mk('blk','',{background:i==N-1?ACC:'#fff',width:'260px',height:(110+i*110)+'px'}));
const ball=mk('e','🏃‍♀️',{fontSize:'130px'});
const tag=mk('chip','ҚАТЕЛІК',{fontSize:'56px',background:'#ff2b2b'});
const tr=mk('e','🏆',{fontSize:'200px'});
const cap=mk('t','ТАБЫС',{fontSize:'120px',color:ACC});
window.frameAt=async t=>{drawRays(t);camera(t);
 st.forEach((b,i)=>{const h=(110+i*110)*outCubic(prog(t,i*.08,.3+i*.08));b.style.height=h.toFixed(0)+'px';b.style.left=(330+i*260)+'px';b.style.top=(900-h)+'px'});
 const T=DUR-1.2;let p=clamp((t-.5)/T);let k=p*(N-1);let i=Math.floor(k),f=k-i;if(i>=N-1){i=N-1;f=0}
 const topY=j=>900-(110+j*110);const x=460+(i+f)*260;const hop=Math.sin(Math.PI*f)*120;let y=topY(i)+(topY(Math.min(N-1,i+1))-topY(i))*f-hop-60;
 const trip=prog(t,.5+T*.25,.5+T*.25+.5);const shake=trip>0&&trip<1?Math.sin(trip*30)*18:0;
 put(ball,x+shake,y,outBack(prog(t,.3,.5)),shake);
 put(tag,330+260*1+130,topY(1)-220,spring(t,.5+T*.22,2.4,7),-6,t>.5+T*.22?clamp(1.6-prog(t,.5+T*.22,.5+T*.22+1.6)):0);
 put(tr,330+260*4+130,topY(4)-150,spring(t,DUR-.9,2.2,6));
 put(cap,1530,topY(4)-330,outBack(prog(t,DUR-.7,DUR-.4),2));return null};''',
}

out_dir = os.path.join(J, 'broll_anim'); os.makedirs(out_dir, exist_ok=True)
items = []
for n, (name, a, b, extra) in enumerate(SC):
    t0 = max(0, ws(a) - 0.12); t1 = we(b) + (0.75 if name == 'domino' else 0.15)
    dur = round(t1 - t0, 3)
    data = dict(extra)
    if 'chips' in data:
        data['chips'] = [ws(i) - t0 for i in data['chips']]
    html = HEAD % dict(font=FONT, font2=FONT2, acc=ACC, dur=dur, data=json.dumps(data)) + SCENES[name] + '\n</script></body></html>'
    hp = os.path.join(out_dir, 's%02d_%s.html' % (n, name))
    open(hp, 'w', encoding='utf-8').write(html)
    mp = os.path.join(out_dir, 's%02d_%s.mp4' % (n, name))
    if '--only' not in sys.argv or name in sys.argv:
        render(hp, mp, dur, 30, alpha=False, size=(1920, 1080), label=name)
    items.append(dict(name=name, t0=round(t0, 3), t1=round(t1, 3), file=mp))
    print(name, t0, t1)
json.dump(items, open(os.path.join(J, 'broll_anim.json'), 'w'), indent=1)
