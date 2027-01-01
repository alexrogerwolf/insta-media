# Render-Motor im Story-Stil (Step-Karten, Sticker, Emojis, Sounds). Schnitt + Texte: reel1.py / reel2.py
import importlib.util,sys,json,random,subprocess as sp,numpy as np,cv2,soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageFilter
_s=importlib.util.spec_from_file_location('cfg',sys.argv[1]);C=importlib.util.module_from_spec(_s);_s.loader.exec_module(C)
g=lambda n,d:getattr(C,n,d)
SEG,OUT,CARDS=C.SEG,C.OUT,C.CARDS;RAW=g('RAW',[]);WIPE=g('WIPE',None);GRID=g('GRID',None);FOCUS=g('FOCUS',None)
FPS=30;W,H=1080,1920;Y=(255,230,0);S=48000;CD=1.15
israw=lambda t:any(x<=t<y for x,y in RAW)
a,sr=sf.read('a.wav');n=int(sr*.02);r=20*np.log10(np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1))+1e-6)
cuts=[];off=[];cards=[];T=0
for s,e in SEG:
    if s in CARDS: cards.append((T,T+CD,CARDS[s],len(cuts)));T+=CD
    q=[i*.02 for i in range(int(s/.02),int(e/.02)) if r[i]>-41];runs=[[q[0],q[0]]]
    for t in q[1:]:
        if t-runs[-1][1]>.28: runs.append([t,t])
        runs[-1][1]=t
    m=[]
    for b,c in [x for x in runs if x[1]-x[0]>.07]:
        b,c=max(s,b-.08),min(e,c+.15)
        if m and b-m[-1][1]<.05: m[-1][1]=c
        else: m.append([b,c])
    for b,c in m:
        b,c=round(b*FPS)/FPS,round(c*FPS)/FPS;cuts.append((b,c));off.append(T);T+=c-b
print(len(cuts),'Schnitte',round(T,2),'s')
def mp(t):
    for (s,e),o in zip(cuts,off):
        if s<=t<e: return o+t-s
    c=[(s-t,o) for (s,e),o in zip(cuts,off) if s>=t];d=[(t-e,o+e-s) for (s,e),o in zip(cuts,off) if e<=t]
    return min(c+d)[1]
ws=[[w,mp(t+.04),t] for w,t in json.load(open('words.json')) if any(s<=t<e-.02 for s,e in SEG)]
for w,t,at in C.FIRST:
    ws=[x for x in ws if not(x[0].lower().strip(',.')==w.lower().strip(',.') and abs(x[2]-t)<.5)];ws.append([w,mp(at),at])
ws.sort(key=lambda x:x[1])
for i in range(1,len(ws)):
    if ws[i-1][0]=='sollte' and ws[i][0]=='die': ws[i-1][0]='sollten'
    ws[i][1]=max(ws[i][1],ws[i-1][1]+.07)
for a_,b_ in g('FIX',{}).items():
    for x in ws:
        if x[0]==a_: x[0]=b_
L=[];cl=[];cur=[]
for i,w in enumerate(ws):
    cur.append(i)
    if w[0][-1] in '.,?!' or i==len(ws)-1 or ws[i+1][1]-w[1]>.9 or ws[i+1][2]-w[2]>1.3 or ws[i+1][2]<w[2]: cl.append(cur);cur=[]
ln=lambda c:sum(len(ws[k][0])+1 for k in c)-1
def split(c):
    best={0:(0,[])}
    for j in range(1,len(c)+1):
        for q in range(max(0,j-4),j):
            if q in best:
                p=c[q:j];x=ln(p)
                if x>21 and len(p)>1: continue
                k=best[q][0]+(x-14)**2+(60 if len(p)==1 else 0)+(25 if len(p)==4 else 0)
                if j not in best or k<best[j][0]: best[j]=(k,best[q][1]+[p])
    return best[len(c)][1]
for c in cl: L+=split(c)
cap=[]
for j,l in enumerate(L):
    s=ws[l[0]][1];e=ws[L[j+1][0]][1] if j+1<len(L) else T
    for c0,c1,_,_ in cards:
        if s<c0<e: e=c0
    cap.append((s,e,l))
json.dump([(round(s,2),round(e,2),' '.join(ws[k][0] for k in l)) for s,e,l in cap],open(OUT+'_untertitel.json','w'),ensure_ascii=False,indent=0)
print(' | '.join(' '.join(ws[k][0] for k in l) for _,_,l in cap));print('Karten',[round(c[0],2) for c in cards])
if 'plan' in sys.argv: sys.exit()
GF='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';LB='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf';EM='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
f_=lambda p,s:ImageFont.truetype(p,s)
def emoji(ch,s):
    im=Image.new('RGBA',(160,160),(0,0,0,0));ImageDraw.Draw(im).text((80,80),ch,font=f_(EM,109),embedded_color=True,anchor='mm')
    return im.crop(im.getbbox()).resize((s,int(s*im.crop(im.getbbox()).height/im.crop(im.getbbox()).width)),Image.LANCZOS)
def sticker(t,em,k,rot,size=86):
    F=f_(GF,size);tw=int(F.getlength(t));E=emoji(em,int(size*1.02)) if em else None
    w=tw+72+(E.width+22 if E else 0);h=int(size*1.55);P=40
    im=Image.new('RGBA',(w+2*P,h+2*P),(0,0,0,0));d=ImageDraw.Draw(im)
    bg,fg,ol={'y':(Y,(0,0,0),(0,0,0)),'w':((255,255,255),(0,0,0),(0,0,0)),'k':((12,12,12),Y,Y),'r':((225,35,35),(255,255,255),(255,255,255))}[k]
    sh=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle((P+7,P+10,P+w+7,P+h+10),16,fill=(0,0,0,170));im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d.rounded_rectangle((P,P,P+w,P+h),16,fill=bg+(255,),outline=ol+(255,),width=4)
    d.text((P+36,P+h/2+1),t,font=F,fill=fg,anchor='lm')
    if E: im.alpha_composite(E,(P+36+tw+22,P+(h-E.height)//2))
    return np.array(im.rotate(rot,expand=True,resample=Image.BICUBIC))
def fit(t,q,mx):
    while f_(GF,q).getlength(t)>mx: q-=2
    return f_(GF,q)
def hook(l1,l2):
    im=Image.new('RGBA',(W,420),(0,0,0,0));d=ImageDraw.Draw(im)
    for y,t,c in((160,l1,(255,255,255)),(325,l2,Y)): d.text((W/2,y),t,font=fit(t,140,900),fill=c,stroke_width=10,stroke_fill=(0,0,0),anchor='ms')
    return np.array(im.rotate(2.5,resample=Image.BICUBIC))
def chip(t,bg,fg,size=64):
    F=f_(GF,size);w=int(F.getlength(t))+56;im=Image.new('RGBA',(w,int(size*1.5)),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,int(size*1.5)-1),16,fill=bg+(255,));d.text((w/2,size*.75),t,font=F,fill=fg,anchor='mm');return np.array(im)
def title(t):
    im=Image.new('RGBA',(W,230),(0,0,0,0));ImageDraw.Draw(im).text((W/2,115),t,font=fit(t,160,930),fill=(255,255,255),stroke_width=7,stroke_fill=(0,0,0),anchor='mm');return np.array(im)
def subl(t):
    im=Image.new('RGBA',(W,90),(0,0,0,0));ImageDraw.Draw(im).text((W/2,45),t,font=f_(LB,50),fill=Y,stroke_width=3,stroke_fill=(0,0,0),anchor='mm');return np.array(im)
F1,F2=f_(LB,62),f_(LB,66)
def line(l,act):
    im=Image.new('RGBA',(W,150),(0,0,0,0));d=ImageDraw.Draw(im);b=[F1.getlength(ws[k][0]) for k in l];x=(W-sum(b)-24*(len(l)-1))/2
    for k,q in zip(l,b): d.text((x+q/2,95),ws[k][0],font=F2 if k==act else F1,fill=Y if k==act else (255,255,255),stroke_width=7,stroke_fill=(0,0,0),anchor='ms');x+=q+24
    return np.array(im)
def put(fr,s,cx,cy,sx=1,sy=None,op=1):
    sy=sx if sy is None else sy
    if sx<.03 or sy<.03 or op<=0: return
    if sx!=1 or sy!=1: s=cv2.resize(s,None,fx=sx,fy=sy,interpolation=cv2.INTER_LINEAR)
    h,w=s.shape[:2];x=int(cx-w/2);y=int(cy-h/2);x0,x1,y0,y1=max(0,x),min(W,x+w),max(0,y),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    s=s[y0-y:y1-y,x0-x:x1-x];al=s[...,3:].astype(np.float32)/255*op;R=fr[y0:y1,x0:x1];fr[y0:y1,x0:x1]=(R*(1-al)+s[...,:3]*al).astype(np.uint8)
spring=lambda u:0.0 if u<0 else 1-np.exp(-u*11)*np.cos(u*19)
TX=[(0 if i==0 else mp(s),mp(e),hook(x,y),c) for i,(s,e,x,y,c) in enumerate(C.HOOKS)]
ST=[(mp(s),mp(e),sticker(t,em,k,(3.2,-3,2.2,-3.6)[i%4]),y) for i,(s,e,t,em,k,y) in enumerate(C.STICK)]
BG=[(mp(q[0]),mp(q[1]),np.array(emoji(q[2],q[5])),q[3],q[4],q[6] if len(q)>6 else 'pop') for q in g('BIG',[])]
def stamp(t):
    F=f_(GF,210);w=int(F.getlength(t))+110;im=Image.new('RGBA',(w+80,400),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((47,50,w+47,360),22,fill=(0,0,0,150));d.rounded_rectangle((40,40,w+40,350),22,fill=(228,28,36,255));d.text((40+w/2,195),t,font=F,fill=(255,255,255),anchor='mm');return np.array(im.rotate(7,expand=True,resample=Image.BICUBIC))
STP=[(mp(s),mp(e),stamp(t),y) for s,e,t,y in g('STAMP',[])]
RN=[];rnd=random.Random(4)
for s,e,ems in g('RAIN',[]):
    for i in range(20):
        x=rnd.choice([rnd.randint(30,230),rnd.randint(850,1050)]);RN.append((mp(s)+rnd.random()*.7,x,rnd.uniform(900,1500),np.array(emoji(rnd.choice(ems),rnd.randint(70,120)).rotate(rnd.randint(-25,25),expand=True))))
CH=[(mp(s),mp(e),chip(t,bg,fg)) for s,e,t,bg,fg in g('CHIPS',[])]
CRD=[(c0,c1,chip(c[0],Y,(0,0,0)),title(c[1]),subl(c[2]),k) for c0,c1,c,k in cards]
wo=mp(WIPE) if WIPE else 1e9;WT=[.5,1.1,3.3,3.9];vc,nc=chip('VORHER',(35,35,35),(255,255,255)),chip('NACHHER',Y,(0,0,0))
g0,g1,ge=[mp(x) for x in GRID] if GRID else (1e9,1e9,1e9);fo=mp(FOCUS) if FOCUS else 1e9;nz=mp(C.NOZOOM) if g('NOZOOM',None) else 1e9
Z=[1.0,1.08,1.14,1.05];zt=[0.0];cu=off[1:]
while zt[-1]+1.5<T:
    t=zt[-1]+1.5;c=[x for x in cu if abs(x-t)<.45 and x-zt[-1]>.9];zt.append(min(c,key=lambda x:abs(x-t)) if c else t)
rawt=lambda t:any(mp(x+.15)-.1<=t<mp(y-.1)+.05 for x,y in RAW)
flat=lambda t:rawt(t) or wo-.01<=t<wo+WT[3] or nz-.02<=t<(g1 if GRID else 0) or fo<=t<fo+.9
def zoom(t):
    i=max(k for k,x in enumerate(zt) if x<=t+1e-6);z=Z[i%4]
    if flat(t): return 1.0
    p=Z[(i-1)%4] if i else z;u=min((t-zt[i])/.13,1);u=u*u*(3-2*u);return p+(z-p)*u+.012*(t-zt[i])/1.5
# ---------- Ton
A,_=sf.read('voice.wav');A=A.copy();AR,_=sf.read('roh.wav')
for x,y in RAW: A[int(x*S):int(y*S)]=AR[int(x*S):int(y*S)]
v=np.zeros((int(round(T*S)),2));k=int(.012*S)
for (s,e),o in zip(cuts,off):
    x=A[int(s*S):int(s*S)+int(round((e-s)*S))].copy();x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];i=int(round(o*S));v[i:i+len(x)]+=x[:len(v)-i]
sf.write(OUT+'_v0.wav',v,S);sp.run(f'ffmpeg -v error -y -i {OUT}_v0.wav -af loudnorm=I=-15:TP=-2:LRA=9,aresample={S} {OUT}_v1.wav',shell=True,check=True);v,_=sf.read(OUT+'_v1.wav')
rng=np.random.default_rng(3);fx=np.zeros((len(v)+3*S,2));tt=lambda d:np.arange(int(d*S))/S
def add(t,x,gn,pan=0.):
    i=int(max(t,0)*S);x=x[:len(fx)-i];fx[i:i+len(x),0]+=gn*(1-max(pan,0))*x;fx[i:i+len(x),1]+=gn*(1+min(pan,0))*x
def svf(d,f0,f1,f2,q=.8):
    N=int(d*S);x=rng.standard_normal(N);o=np.zeros(N);lp=bp=0.;p=np.arange(N)/N;F=np.where(p<.5,f0+(f1-f0)*2*p,f1+(f2-f1)*(2*p-1))
    for i in range(N): c=2*np.sin(np.pi*F[i]/S);hp=x[i]-lp-q*bp;bp+=c*hp;lp+=c*bp;o[i]=bp
    return o*np.sin(np.pi*p)**2/np.abs(o).max()
nrm=lambda x:x/np.abs(x).max()
def tone(fs,d,dec,h=(1,.3)):
    o=np.zeros(int((len(fs)*d+.5)*S))
    for i,f in enumerate(fs):
        u=tt(.5);y=sum(a_*np.sin(2*np.pi*f*(j+1)*u) for j,a_ in enumerate(h))*np.exp(-u*dec)*np.minimum(u/.004,1);p=int(i*d*S);o[p:p+len(y)]+=y[:len(o)-p]
    return nrm(o)
def nclick(f,d): u=tt(d);return nrm(np.diff(rng.standard_normal(len(u)+1))*np.exp(-u/d*6)+.6*np.sin(2*np.pi*f*u)*np.exp(-u/d*5))
def seq(*p):
    o=np.zeros(int(1.2*S))
    for t,x in p: i=int(t*S);o[i:i+len(x)]+=x[:len(o)-i]
    return nrm(o)
u=tt(.7);thud=nrm(np.sin(2*np.pi*(44*u+4.5*(1-np.exp(-20*u))))*np.exp(-u*6.5)+.25*np.r_[nclick(180,.03),np.zeros(len(u)-len(nclick(180,.03)))])
u=tt(.45);rise=nrm(np.sin(2*np.pi*(180*u+900*u**2.4))*u**2)*.5;rise=nrm(rise+.8*svf(.45,400,2500,7000)[:len(rise)]*np.linspace(0,1,len(rise))**1.5)
u=tt(.09);pop=lambda f:np.sin(2*np.pi*(f*u+f*9*u*u))*np.exp(-u*45)
u2=tt(.4);boing=np.sin(2*np.pi*(190*u2+ 9*np.sin(2*np.pi*9*u2)*np.exp(-u2*5)))*np.exp(-u2*7)
u3=tt(.4);buzz=np.where((u3<.14)|((u3>.19)&(u3<.38)),np.sign(np.sin(2*np.pi*118*u3))*.7+.3*np.sin(2*np.pi*236*u3),0)
u4=tt(.28);swoop=nrm(np.sin(2*np.pi*(350*u4+2600*u4*u4))*np.sin(np.pi*u4/.28)**.7)
FX={'whoosh':svf(.34,500,3600,700),'whup':svf(.3,300,1500,6500),'whdown':svf(.32,6000,2200,250),'thud':thud,'rise':rise,'pop1':pop(420),'pop2':pop(620),'pop3':pop(300),'boing':boing,'buzz':buzz,
 'ding':tone([1568],.1,7),'sparkle':tone([1568,1976,2349,3136],.055,13,(1,.2)),'sad':tone([392,370,330],.16,7,(1,.5,.3)),'afbeep':tone([2093,2093],.1,38,(1,.1)),'success':tone([784,988,1319],.08,9),
 'click':seq((0,nclick(1900,.018)),(.05,nclick(1300,.02))),'shutter':seq((0,nclick(900,.05)),(.085,nclick(600,.06))),'type':seq(*[(i*.065+rng.random()*.015,nclick(1500+rng.random()*900,.016)) for i in range(7)]),
 'snip':seq((0,svf(.07,3000,7000,5000)),(.05,nclick(3800,.03)),(.19,svf(.07,3000,7000,5000)),(.24,nclick(3800,.03))),'steps':seq(*[(i*.21,nclick(95,.07)) for i in range(4)]),'splash':nrm(seq((0,pop(260)),(.06,pop(380)),(.11,pop(520)),(.17,pop(700)))),'send':swoop,'slam':nrm(np.r_[thud+.5*np.r_[nclick(300,.12),np.zeros(len(thud)-len(nclick(300,.12)))]])}
GN={'slam':.6,'whoosh':.42,'whup':.4,'whdown':.4,'thud':.6,'rise':.2,'pop1':.24,'pop2':.22,'pop3':.26,'boing':.2,'buzz':.13,'ding':.09,'sparkle':.1,'sad':.12,'afbeep':.1,'success':.11,'click':.28,'shutter':.3,'type':.16,'snip':.2,'steps':.34,'splash':.2,'send':.16}
def play(t,nm,k_=1,pan=0): add(t,FX[nm],GN[nm]*k_,pan)
play(0,'thud');play(0,'whup',.7)
for i,(c0,c1,*_) in enumerate(CRD): play(c0-.38,'rise',.8);play(c0-.1,('whoosh','whup','whdown','whoosh')[i%4],1.3,-.3);play(c0+.1,'thud');play(c1-.17,('whdown','whoosh','whup','whdown')[i%4],1.2,.3)
for i,x in enumerate(zt[1:]):
    if i%3==0 and not flat(x) and not any(c0-.3<x<c1+.3 for c0,c1,*_ in CRD): play(x-.14,('whup','whdown')[i%2],.4)
for t,nm in C.SOUNDS: play(mp(t),nm)
if WIPE: play(wo+WT[0],'whoosh',1.2);play(wo+WT[2],'whup',1.2);play(wo+WT[3]-.05,'thud');play(wo+WT[3],'sparkle')
sf.write(OUT+'_mix.wav',np.clip(v+fx[:len(v)],-1,1),S);sf.write(OUT+'_fx.wav',np.clip(fx[:len(v)],-1,1),S)
# ---------- Bild
GR=g('GR',("eq=contrast=1.07:saturation=1.06:gamma=1.15,colorbalance=rs=.02:bs=-.02:rm=.05:bm=-.05:rh=.03:bh=-.045,curves=master='0/0.04 0.25/0.255 0.5/0.555 0.75/0.82 1/0.99',vignette=PI/8,noise=alls=5:allf=t"))
enc=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i {OUT}_mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample={S} -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 24M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -shortest {OUT}_master.mp4',shell=True,stdin=sp.PIPE)
cmd=lambda s,N,gr:f'ffmpeg -v error -ss {s:.4f} -i src.mov -frames:v {N} -vf "{gr}scale=out_color_matrix=bt709:in_color_matrix=bt709,format=rgb24" -f rawvideo -'
def whip(f,p): # p 0..1 Staerke
    k=int(20+260*p);f=cv2.blur(f,(k,1));return cv2.warpAffine(f,np.float32([[1,0,W*.35*p],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
fi=0;cache={}
for ci,(s,e) in enumerate(cuts):
    for c0,c1,cchip,ct,cs,k in CRD:
        if k!=ci: continue
        b=sp.run(cmd(s,1,'' if israw(s+.1) else GR+','),shell=True,stdout=sp.PIPE).stdout;bg=np.frombuffer(b,np.uint8).reshape(H,W,3)
        bg=cv2.resize(cv2.GaussianBlur(cv2.resize(bg,(270,480)),(0,0),13),(W,H));bg=(bg*.42).astype(np.uint8);N=int(CD*FPS)
        for i in range(N):
            u=i/FPS;f=bg.copy();q=spring(u-.05);put(f,cchip,W/2,790,q,min(1.6,max(.04,2-q)) if u<.12 else q);q=spring(u-.1);put(f,ct,W/2,950,q);put(f,cs,W/2,1085,1,1,min(max((u-.22)/.12,0),1))
            if i<3: f=whip(f,(3-i)/3)
            if i>=N-3: f=whip(f,(i-N+4)/3)
            enc.stdin.write(f.tobytes());fi+=1
    N=round((e-s)*FPS);rw=israw(s+.1);wp=WIPE and WIPE-.1<=s<WIPE+7.4
    dec=sp.Popen(cmd(s,N,'' if rw else GR+','),shell=True,stdout=sp.PIPE);dr=sp.Popen(cmd(s,N,''),shell=True,stdout=sp.PIPE) if wp else None
    nextcard=any(k==ci+1 for *_,k in CRD);aftercard=any(k==ci for *_,k in CRD)
    for j in range(N):
        b=dec.stdout.read(W*H*3);b=b if len(b)==W*H*3 else last;last=b;f=np.frombuffer(b,np.uint8).reshape(H,W,3);t=fi/FPS;z=zoom(t);ax,ay=.56*W,.36*H
        if ge<=t<g1: q=min((t-ge)/.25,1);z=1+.14*q*q*(3-2*q);ay=0
        f=cv2.warpAffine(f,np.float32([[z,0,ax*(1-z)],[0,z,ay*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC) if z>1.0005 else f.copy()
        if fo<=t<fo+1.5:
            q=t-fo;sg=22*max(0,1-q/.55)
            if sg>.5: f=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(W//2,H//2)),(0,0),sg/2),(W,H))
            ok=q>.55;cx,cy,hs=int(.55*W),int(.34*H),int(300+90*max(0,1-q/.5));co=Y if ok else (255,255,255)
            for dx in(-1,1):
                for dy in(-1,1):
                    X,Yy=cx+dx*hs,cy+dy*hs;cv2.line(f,(X,Yy),(X-dx*90,Yy),co,8);cv2.line(f,(X,Yy),(X,Yy-dy*90),co,8)
        if wp:
            rb=dr.stdout.read(W*H*3);rb=rb if len(rb)==W*H*3 else lr;lr=rb;q=t-wo;sm=lambda p:p*p*(3-2*p)
            xl=int(W if q<WT[0] else W-W/2*sm((q-WT[0])/.6) if q<WT[1] else W/2 if q<WT[2] else W/2*(1-sm((q-WT[2])/.6)) if q<WT[3] else 0)
            if xl>0:
                f[:,:xl]=np.frombuffer(rb,np.uint8).reshape(H,W,3)[:,:xl]
                if xl<W: cv2.line(f,(xl,0),(xl,H),Y,12)
                if xl>W*.4: put(f,vc,W*.25 if xl<W else W/2,262)
            if xl<=W*.5+1: put(f,nc,W*.75 if xl>10 else W/2,262)
        if g0<=t<g1:
            k_=min((t-g0)/.3,1);ov=f.copy()
            for q in(1,2): cv2.line(ov,(W*q//3,0),(W*q//3,int(H*k_)),(255,255,255),3);cv2.line(ov,(0,H*q//3),(int(W*k_),H*q//3),Y if q==1 else (255,255,255),7 if q==1 else 3)
            f=cv2.addWeighted(ov,.75,f,.25,0)
        for t0,x,vv,im in RN:
            if t>=t0: put(f,im,x+18*np.sin((t-t0)*5),-80+vv*(t-t0))
        for s_,e_,im in CH:
            if s_<=t<e_: put(f,im,W/2,262)
        for s_,e_,im,cy in TX:
            if s_<=t<e_: q=t-s_;put(f,im,W/2,cy,1 if t<.03 else (1+.06*np.exp(-q*9) if s_==0 else spring(q+.03)))
        for s_,e_,im,x,y,md in BG:
            if not s_<=t<e_: continue
            q=t-s_;d_=e_-s_
            if md=='walk': put(f,im,W+150-(W+300)*q/d_,y-26*abs(np.sin(q*9)))
            elif md in('drop','dropfall'):
                yy=-150+(y+150)*min(1,(q/.28)**2) if q<.28 else y-70*abs(np.sin((q-.28)*9))*np.exp(-(q-.28)*5)
                if md=='dropfall' and d_-q<.45: yy=y+(H+200-y)*((.45-(d_-q))/.45)**2
                put(f,im,x,yy,1 if md=='dropfall' or e_-t>.1 else max(.1,(e_-t)/.1))
            else: put(f,im,x,y+10*np.sin(q*6),max(.04,spring(q+.03))*min(1,(e_-t)/.12+.1))
        for s_,e_,im,y in STP:
            if s_<=t<e_: q=t-s_;k_=1+1.1*np.exp(-q*22);put(f,im,W/2+(6*np.sin(q*90) if q<.2 else 0),y,k_ if e_-t>.1 else max(.1,(e_-t)/.1))
        for s_,e_,im,y in ST:
            if s_<=t<e_: q=t-s_;put(f,im,W/2,y,max(.04,spring(q+.03))*min(1,(e_-t)/.1+.1))
        if not rw:
            for c_,ce,l in cap:
                if c_<=t<ce:
                    act=max([k for k in l if ws[k][1]<=t+.001] or [l[0]]);key=(l[0],act)
                    if key not in cache: cache[key]=line(l,act)
                    put(f,cache[key],W/2,1545)
        if nextcard and j>=N-3: f=whip(f,(j-N+4)/3)
        if aftercard and j<3: f=whip(f,(3-j)/4)
        enc.stdin.write(f.tobytes());fi+=1
    dec.stdout.close();dec.wait()
    if dr: dr.stdout.close();dr.wait()
enc.stdin.close();enc.wait();print('frames',fi,fi/30)
