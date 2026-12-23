import sys,os,json,subprocess,numpy as np,cv2,onnxruntime as o
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
S=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,S)
from text import FIX,KEY,BREAK,CARDS
P0='/home/user/Meruyett/.montazh/'; J=P0+'jobs/dji/'
P=json.load(open(J+'pieces.json'));PC=P['pieces'];FPS=30;TOTAL=P['total'];WC=json.load(open(J+'words_cut.json'))
cv2.setNumThreads(1); W,H=1080,1920; ACC=(255,77,46); PROXY=S+'/proxy.mkv'
so=o.SessionOptions();so.intra_op_num_threads=1;so.inter_op_num_threads=1
net=o.InferenceSession(S+'/models/rvm.onnx',so)
def matte(x,r,ratio):
    x=x.transpose(2,0,1)[None].astype('f4')/255
    _,a,*r=net.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([ratio],'f4')))
    return a[0,0],r
R0=lambda:[np.zeros((1,1,1,1),'f4')]*4
def decode(ss,n,w,h,step=1):
    vf=(f"select='not(mod(n\\,{step}))',"if step>1 else'')+f'scale={w}:{h}:in_color_matrix=bt709,format=rgb24'
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{ss:.4f}','-i',PROXY,'-vf',vf,'-fps_mode','passthrough','-frames:v',str(n),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3:break
        yield np.frombuffer(b,'u1').reshape(h,w,3)
    p.wait()
def track(p):
    f=S+f'/trk/{p["k"]}.json'
    if os.path.exists(f):return json.load(open(f))
    r=R0();c=[];t=[]
    for i,x in enumerate(decode(p['a'],(p['frames']+4)//5,512,288,5)):
        for _ in range(3 if i==0 else 1):a,r=matte(x,r,1.0)
        m=a>.5;rows=np.where(m.sum(1)>12)[0];q=rows[0] if len(rows) else 40
        band=m[q+15:q+110];xs=np.where(band)[1];c.append(float(xs.mean()/512) if len(xs) else .5);t.append(q/288)
    json.dump([c,t],open(f,'w'));return [c,t]
CLOSE=1.34
@lru_cache(1)
def plan():
    """zoom per output frame: wide shot (sky + titles above) or close-up when the hood touches the frame edge"""
    N=sum(p['frames'] for p in PC);top=np.zeros(N);cut=np.zeros(N,bool);n=0
    for p in PC:
        t=track(p)[1];f=p['frames'];top[n:n+f]=np.interp(np.arange(f),np.arange(len(t))*5,t);cut[n]=True;n+=f
    card=np.zeros(N,bool)
    for c in CT:card[int((c[0]-.25)*30):int((c[0]+CD+.1)*30)]=True
    cw=np.where(top<.014,1.0,0.);cc=np.where(top>.05,1.0,.004);cw[card]=0;cc[card]=50
    # DP with switch cost: cheap on a cut, expensive inside a phrase
    D=np.zeros((N,2));B=np.zeros((N,2),int);D[0]=[cw[0],cc[0]]
    for i in range(1,N):
        sw=7 if cut[i] else 22
        for a in (0,1):
            q=(D[i-1,a],D[i-1,1-a]+sw);b=int(q[1]<q[0]);B[i,a]=a if not b else 1-a;D[i,a]=q[b]+(cw,cc)[a][i]
    st=np.zeros(N,int);st[-1]=int(D[-1].argmin())
    for i in range(N-1,0,-1):st[i-1]=B[i,st[i]]
    z=np.where(st==1,CLOSE,1.0);last=0;cur=z[0];n=0
    for p in PC:   # variety: punch in/out on cuts inside long wide stretches
        e=n+p['frames'];w=z[n:e]
        if n and z[n]!=cur and not(z[n]==1.0 and cur in(1.08,1.16)):last=n
        if (w==1).all() and not card[n:e].any():
            m=top[n:e].min();opt=[q for q in (1.16,1.08) if 1920-1440*q+m*1440*q>=475]
            if cur in (1.08,1.16) and n-last<75 and opt:w[:]=min(cur,opt[0])
            elif cur==1.0 and n-last>=75 and opt:w[:]=opt[0]
        if z[e-1]!=cur:last=n
        cur=z[e-1];n=e
    return z,top
# ---- bokeh: 3-ring disc like the BokehShader tap pattern, continuous
@lru_cache(64)
def disc(r):
    n=int(np.ceil(r));y,x=np.mgrid[-n:n+1,-n:n+1];d=np.hypot(x,y)
    k=np.clip(r+.5-d,0,1)*(1+.45*np.clip((d-r*.72)/(r*.28),0,1));return (k/k.sum()).astype('f4')
def bokeh(l,r):
    r=round(r*2)/2
    return l if r<.5 else cv2.filter2D(l,-1,disc(r),borderType=cv2.BORDER_REFLECT)
LUT=((np.arange(256)/255)**2.2).astype('f4')
def lin(x):return LUT[x]
def srgb(l):return np.clip(l,0,1)**(1/2.2)
# ---- captions
MF=P0+'fonts/Montserrat/Montserrat-800.ttf';OF=P0+'fonts/Oswald/Oswald-600.ttf'
@lru_cache(8)
def font(f,s):return ImageFont.truetype(f,s)
def chunks():
    out=[];cur=[];ln=0
    for i,w in enumerate(WC):
        t=FIX.get(w['src'],w['w'])
        if not t:continue
        it=dict(t=t,s=w['s'],e=w['e'],key=w['src'] in KEY)
        if cur and (w['src'] in BREAK or len(cur)>=3 or ln+len(t)>19 or w['s']-cur[-1]['e']>.45):out.append(cur);cur=[];ln=0
        cur.append(it);ln+=len(t)+1
    out.append(cur);res=[]
    for i,c in enumerate(out):
        a=c[0]['s']-.04;b=out[i+1][0]['s']-.04 if i+1<len(out) else TOTAL
        res.append((a,min(b,c[-1]['e']+.7),c))
    return res
CH=chunks()
CT=[(next(w['s'] for w in WC if w['src']==s),a,b) for s,a,b in CARDS];CD=2.0
@lru_cache(48)
def cap_img(ci,n,dark=False):
    c=CH[ci][2];f=font(MF,78);sp=22;px=20
    ws=[(f.getlength(x['t'])+(2*px if x['key'] else 0)) for x in c]
    lines=[[0]]
    for i in range(1,len(c)):
        cur=lines[-1]
        if sum(ws[j] for j in cur)+ws[i]+sp*len(cur)>930:lines.append([i])
        else:cur.append(i)
    im=Image.new('RGBA',(W,360),(0,0,0,0));sh=Image.new('L',(W,360),0);d=ImageDraw.Draw(im);ds=ImageDraw.Draw(sh)
    y=180-(len(lines)-1)*50
    for L in lines:
        x=(W-sum(ws[j] for j in L)-sp*(len(L)-1))/2
        shown=[j for j in L if j<n]
        if dark and shown:d.rounded_rectangle([x-30,y-62,x+sum(ws[j] for j in shown)+sp*(len(shown)-1)+30,y+62],30,fill=(16,26,48,175))
        for j in L:
            if j<n:
                w=c[j]
                if w['key']:
                    ds.rounded_rectangle([x,y-50,x+ws[j],y+50],22,fill=150);d.rounded_rectangle([x,y-50,x+ws[j],y+50],22,fill=ACC+(255,))
                    d.text((x+px,y),w['t'],font=f,fill='white',anchor='lm')
                else:
                    ds.text((x,y+3),w['t'],font=f,fill=235,anchor='lm',stroke_width=5);d.text((x,y),w['t'],font=f,fill='white',anchor='lm')
            x+=ws[j]+sp
        y+=106
    s=Image.new('RGBA',im.size,(12,28,58,0));s.putalpha(sh.filter(ImageFilter.GaussianBlur(9)));return Image.alpha_composite(s,im)
@lru_cache(4)
def card_img(k):
    _,a,b=CT[k];im=Image.new('RGBA',(W,420),(0,0,0,0));sh=Image.new('L',im.size,0);d=ImageDraw.Draw(im);ds=ImageDraw.Draw(sh)
    f=font(OF,74);w=f.getlength(a)+56;d.rounded_rectangle([540-w/2,40,540+w/2,150],24,fill=ACC+(255,));d.text((540,93),a,font=f,fill='white',anchor='mm')
    g=font(OF,92)
    for i,t in enumerate(b):
        ds.text((540,212+i*106),t,font=g,fill=200,anchor='mm',stroke_width=4);d.text((540,209+i*106),t,font=g,fill='white',anchor='mm')
    s=Image.new('RGBA',im.size,(12,28,58,0));s.putalpha(sh.filter(ImageFilter.GaussianBlur(12)));return Image.alpha_composite(s,im)
def paste(fr,im,cy,op=1,bl=0,sc=1):
    if sc!=1:
        w,h=im.size;im=im.resize((int(w*sc),int(h*sc)),Image.BILINEAR);l=(im.width-w)//2;im=im.crop((l,0,l+w,im.height))
    a=np.asarray(im,'f4')/255;a=a*np.r_['-1',[1,1,1,1]].astype('f4');rgb=a[...,:3]*a[...,3:];al=a[...,3:]
    if bl>=1:
        q=cv2.filter2D(np.dstack([rgb,al]),-1,disc(round(bl)));rgb=q[...,:3];al=q[...,3:]
    y=int(cy-im.height/2);y0=max(y,0);h=im.height-(y0-y);rgb=rgb[y0-y:];al=al[y0-y:]
    fr[y0:y0+h]=fr[y0:y0+h]*(1-al*op)+rgb*op
ease=lambda x:1-(1-min(max(x,0),1))**3
def rack(t):  # whole-image defocus amount 0..1 (focus pull)
    v=1-ease(t/.7)
    for c,_,_ in CT:
        if c-.15<=t<=c+CD:v=max(v,min(ease((t-c+.15)/.3),ease((c+CD-t)/.45)))
    return max(v,1-min(1,(TOTAL-t)/.45))
GY=np.clip((np.arange(960)[:,None,None])/1.0,0,None).astype('f4')
def compose(x,a,z,t):
    x=x[-H:];a=a[-H:];h=x.shape[0];top=H-h;hh=h//2;tp=960-hh
    s=cv2.resize(x,(540,hh),interpolation=cv2.INTER_AREA);sa=cv2.resize(a,(540,hh),interpolation=cv2.INTER_AREA)
    sa=np.clip(cv2.dilate(sa,np.ones((7,7)))*1.2,0,1)
    l=cv2.copyMakeBorder(lin(s),tp,0,0,0,cv2.BORDER_REFLECT);w=1-cv2.copyMakeBorder(sa,tp,0,0,0,cv2.BORDER_REFLECT)
    q=cv2.resize(np.dstack([l*w[...,None],w]),(68,120),interpolation=cv2.INTER_AREA)
    q1=cv2.GaussianBlur(q,(0,0),5)+.02*cv2.GaussianBlur(q,(0,0),18);q2=cv2.GaussianBlur(q,(0,0),16)
    up=lambda q:cv2.resize(q[...,:3]/(q[...,3:]+1e-6),(540,960),interpolation=cv2.INTER_CUBIC)
    fill=up(q1);l=l*w[...,None]+fill*(1-w[...,None])
    if tp:   # synthetic sky above the frame: only smooth gradients, no mirrored edges
        g=1-np.clip((GY-tp*.75)/(tp*.7),0,1);l=l*(1-g)+up(q2)*g
    k=rack(t);bg=bokeh(l,13+5*k)
    bg=cv2.resize(srgb(bg).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
    fa=np.zeros((H,W),'f4');fa[top:]=a
    if top:fa[top:top+16]*=np.linspace(0,1,16)[:,None]
    fa=fa[...,None]
    fr=bg*(1-fa);fr[top:]+=(x.astype('f4')/255)*fa[top:]
    if k>.02:
        m=cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA);m=cv2.resize(srgb(bokeh(np.clip(m,0,1)**2.2,max(.5,9*k))).astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR)
        b=min(1,k*4);fr=fr*(1-b)+m*b
    for c in range(len(CT)):
        u=t-CT[c][0]+.05
        if 0<=u<CD:
            e=ease(u/.4);o_=min(1,(CD-u)/.25);paste(fr,card_img(c),372,min(1,u/.2)*o_,(1-e)*20+(1-o_)*12,1.12-.12*e);return fr
    for i,(s0,e0,c) in enumerate(CH):
        if s0<=t<e0:
            n=sum(w['s']-.04<=t for w in c);u=t-s0;e=ease(u/.2);paste(fr,cap_img(i,n,z>1.3),370 if z<1.3 else 1470,min(1,.35+u/.12),(1-e)*9);break
    return fr
def piece(p,only=None,sink=None):
    c,_=track(p);n=p['frames'];xs=np.arange(n);cx=np.interp(xs,np.arange(len(c))*5,c);off=round(p['t0']*30);Z=plan()[0]
    g=np.exp(-.5*(np.arange(-45,46)/15)**2);cx=np.convolve(np.pad(cx,45,'edge'),g/g.sum(),'valid')
    r=R0();i0=max(0,min(only)-6) if only else 0
    for i,f in enumerate(decode(p['a']+i0/30,(max(only)-i0+1) if only else n,2560,1440),i0):
        x0=min(max(cx[i]*2560-540,0),1480);z=float(Z[off+i])
        M=np.array([[1,0,-x0],[0,1,0]],'f4');x=cv2.warpAffine(f,M,(1080,1440),flags=cv2.INTER_LINEAR)
        lo=cv2.resize(x,(448,592),interpolation=cv2.INTER_AREA)
        for _ in range(3 if i==i0 else 1):a,r=matte(lo,r,.6)
        if only is not None and i not in only:continue
        a=cv2.resize(a,(1080,1440),interpolation=cv2.INTER_CUBIC)
        if z!=1:
            hh=int(1440*z)//2*2;M=np.array([[z,0,540*(1-z)],[0,hh/1440,0]],'f4')
            x=cv2.warpAffine(x,M,(W,hh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(a,M,(W,hh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        a=np.clip((a-.06)/.88,0,1)
        fr=compose(x,a,z,p['t0']+i/FPS);sink((np.clip(fr,0,1)*255+.5).astype('u1'),i)
def full(a):
    p=a;out=S+f'/seg/{p["k"]:03d}.mp4'
    if os.path.exists(out):return p['k']
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','1','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','15360',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    c=[0]
    def sk(f,i):e.stdin.write(f.tobytes());c[0]+=1;sk.l=f
    piece(p,None,sk)
    while c[0]<p['frames']:sk(sk.l,0)
    e.stdin.close();e.wait();os.rename(out+'.tmp.mp4',out);print(p['k'],c[0],flush=True);return p['k']
if __name__=='__main__':
    os.makedirs(S+'/trk',exist_ok=True);os.makedirs(S+'/seg',exist_ok=True)
    from multiprocessing import Pool
    if sys.argv[1]=='track':
        with Pool(4) as q:q.map(track,PC,1)
    elif sys.argv[1]=='plan':
        z,top=plan();a=0
        for i in range(1,len(z)+1):
            if i==len(z) or z[i]!=z[a]:print(f'{a/30:.1f}-{i/30:.1f}:{z[a]:.2f}(top {top[a:i].min():.2f}..{top[a:i].max():.2f})',end='  ');a=i
    elif sys.argv[1]=='full':
        plan()
        with Pool(4) as q:
            for _ in q.imap_unordered(full,sorted(PC,key=lambda a:-a['frames']),1):pass
    else:
        def one(t):
            p=next(p for p in PC if p['t0']<=t<p['t1']);i=int((t-p['t0'])*30)
            piece(p,{i},lambda f,i:Image.fromarray(f).save(S+f'/prev_{t:06.2f}.jpg',quality=92))
        with Pool(4) as q:q.map(one,list(map(float,sys.argv[2:])),1)
