# Bearbeitbare Quelle: Schnittliste, Untertitel-Korrekturen, Hook und Labels stehen hier oben.
import json,re,subprocess as sp,numpy as np,cv2,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
SEG=[(6.9,14.3),(16.08,21.45),(21.8,29.74),(36.78,39.42),(39.7,43.33),(43.74,52.34),(52.7,59.98),(60.12,66.36),
     (68.0,80.98),(83.25,87.6),(92.64,99.93),(101.64,109.3)]
HOOK=("LICHT MIES?","DREH TROTZDEM!")
LAB=[(39.75,44.95,"SO NICHT",(235,45,45)),(46.3,52.3,"1  GITTER AN",None),(53.0,59.95,"2  LICHT SUCHEN",None),
     (60.2,63.95,"3  BLURRY-MODE",None),(68.3,80.9,"4  STRUKTUR",None),(105.7,109.3,"SCHREIB MIR",None)]
GRID=(46.45,52.3)
FIX={"kacke":"kacke","Blurry-Mode":"Blurry-Mode","sollte die":"sollten die"}
DING=["schnell","Gitter","Augen","Sonne?","Blurry-Mode","Struktur","Hooks","Mehrwert","Nachricht"]
FPS=30;W,H=1080,1920;Y=(255,230,0)
a,sr=sf.read('a.wav');n=int(sr*.02)
r=20*np.log10(np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1))+1e-6)
cuts=[]
for s,e in SEG:                       # Pausen >0.28 s raus
    sp_=[i*.02 for i in range(int(s/.02),int(e/.02)) if r[i]>-41]
    runs=[[sp_[0],sp_[0]]]
    for t in sp_[1:]:
        if t-runs[-1][1]>.28: runs.append([t,t])
        runs[-1][1]=t
    runs=[x for x in runs if x[1]-x[0]>.07]
    for b,c in runs: cuts.append([max(s,b-.08),min(e,c+.15)])
m=[cuts[0]]
for c in cuts[1:]:
    if c[0]-m[-1][1]<.05: m[-1][1]=c[1]
    else: m.append(c)
cuts=[(round(s*FPS)/FPS,round(e*FPS)/FPS) for s,e in m]
off=[];T=0
for s,e in cuts: off.append(T);T+=e-s
print(len(cuts),'Schnitte',round(T,2),'s');print([(round(s,2),round(e,2)) for s,e in cuts])
def mp(t):
    for (s,e),o in zip(cuts,off):
        if t<s: return o
        if t<e: return o+t-s
    return T
ws=[]
for w,t in json.load(open('words.json')):
    if not any(s-.45<=t<e-.02 for s,e in SEG) : continue
    # Wort ausserhalb (in Pause vor Segment) -> nur wenn naechstes Segment beginnt
    seg=[x for x in SEG if x[0]<=t<x[1]-.02]
    if not seg:
        continue
    ws.append([w,mp(t+.04),t])
# von Hand ergaenzt: Woerter, deren Zeitstempel knapp vor dem Schnitt liegt
for w,t,at in [("Ich",16.08,16.1),("Ich",36.70,36.78),("So,",52.5,52.72),("So",43.74,43.75),("Tja,",68.0,68.02),("Und",92.64,92.66),("Wenn",101.64,101.66)]:
    ws=[x for x in ws if not(x[0].lower()==w.lower() and abs(x[2]-t)<.5)]
    ws.append([w,mp(at),at])
ws.sort(key=lambda x:x[2])
for i in range(len(ws)-1):
    if ws[i][0]=="sollte" and ws[i+1][0]=="die": ws[i][0]="sollten"
for x in ws:
    if x[0]=="wie" and abs(x[2]-6.96)<.1: x[0]="Wie"
for i in range(1,len(ws)): ws[i][1]=max(ws[i][1],ws[i-1][1]+.07)
# Zeilen: Satzteile gleichmaessig in 2-3 (max. 4 kurze) Woerter teilen
L=[];cl=[];cur=[]
for i,w in enumerate(ws):
    cur.append(i)
    if w[0][-1] in '.,?!' or i==len(ws)-1 or ws[i+1][1]-w[1]>.9 or any(w[2]<x[0]-.1<=ws[i+1][2] for x in SEG): cl.append(cur);cur=[]
def ln(c): return sum(len(ws[k][0])+1 for k in c)-1
def split(c):
    best={0:(0,[])}
    for j in range(1,len(c)+1):
        for q in range(max(0,j-4),j):
            if q in best:
                p=c[q:j];x=ln(p)
                if x>20 and len(p)>1: continue
                cost=best[q][0]+(x-14)**2+(60 if len(p)==1 else 0)+(25 if len(p)==4 else 0)
                if j not in best or cost<best[j][0]: best[j]=(cost,best[q][1]+[p])
    return best[len(c)][1]
for c in cl: L+=split(c)
cap=[]
for j,l in enumerate(L):
    end=ws[L[j+1][0]][1] if j+1<len(L) else T
    cap.append((ws[l[0]][1],end,l))
json.dump([(round(s,2),round(e,2),' '.join(ws[k][0] for k in l)) for s,e,l in cap],open('untertitel.json','w'),ensure_ascii=False,indent=0)
if __name__=='__main__':
    import sys
    print(' | '.join(' '.join(ws[k][0] for k in l) for _,_,l in cap))
    if 'plan' in sys.argv: sys.exit()
    IB='/usr/share/fonts/opentype/inter/Inter-Bold.otf';PB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    F={s:ImageFont.truetype(IB,s) for s in (70,77)}
    def sprite_line(l,act):
        im=Image.new('RGBA',(W,170),(0,0,0,0));d=ImageDraw.Draw(im)
        fs=[F[77] if k==act else F[70] for k in l];wd=[f.getlength(ws[k][0]) for f,k in zip(fs,l)]
        base=[F[70].getlength(ws[k][0]) for k in l];tot=sum(base)+32*(len(l)-1);x=(W-tot)/2
        for f,k,w_,b in zip(fs,l,wd,base):
            d.text((x+b/2,110),ws[k][0],font=f,fill=Y if k==act else (255,255,255),stroke_width=8,stroke_fill=(0,0,0),anchor='ms');x+=b+32
        return np.array(im)
    def sprite_hook():
        im=Image.new('RGBA',(W,400),(0,0,0,0));d=ImageDraw.Draw(im)
        d.text((W/2,160),HOOK[0],font=ImageFont.truetype(PB,122),fill=(255,255,255),stroke_width=11,stroke_fill=(0,0,0),anchor='ms')
        d.text((W/2,295),HOOK[1],font=ImageFont.truetype(PB,106),fill=Y,stroke_width=11,stroke_fill=(0,0,0),anchor='ms')
        return np.array(im)
    def sprite_lab(t,c):
        f=ImageFont.truetype(PB,58);w_=int(f.getlength(t))+72
        im=Image.new('RGBA',(w_,112),(0,0,0,0));d=ImageDraw.Draw(im)
        d.rounded_rectangle((0,0,w_-1,111),22,fill=(c or Y)+(255,));d.text((w_/2,77),t,font=f,fill=(255,255,255) if c else (0,0,0),anchor='ms')
        return np.array(im)
    def put(fr,s,cx,cy,sc=1):
        if sc!=1: s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
        h,w=s.shape[:2];x=int(cx-w/2);y=int(cy-h/2);x0,x1=max(0,x),min(W,x+w)
        s=s[:,x0-x:x1-x];al=s[...,3:].astype(np.float32)/255;R=fr[y:y+h,x0:x1]
        fr[y:y+h,x0:x1]=(R*(1-al)+s[...,:3]*al).astype(np.uint8)
    def popsc(u): return 1 if u>.2 else .6+.48*min(u/.12,1) if u<.12 else 1.08-.08*(u-.12)/.08
    hook=sprite_hook();labs=[(mp(s),mp(e),sprite_lab(t,c)) for s,e,t,c in LAB];g0,g1=mp(GRID[0]),mp(GRID[1])
    b0=mp(39.75);ge=mp(49.2)
    # Zoomwechsel ~1.5 s, an Schnitte angelehnt
    Z=[1.0,1.10,1.18,1.06];zt=[0.0];cu=off[1:]
    while zt[-1]+1.5<T:
        t=zt[-1]+1.5;c=[x for x in cu if abs(x-t)<.45 and x-zt[-1]>.9];zt.append(min(c,key=lambda x:abs(x-t)) if c else t)
    def zoom(t):
        i=max(k for k,x in enumerate(zt) if x<=t+1e-6)
        z=Z[i%4]
        if b0-.02<=t<g1: z=1.0                 # Winkel-Vergleich + Gitter: echtes Bild
        p=Z[(i-1)%4] if i and not (b0-.02<=t<g1) else z
        u=min((t-zt[i])/.13,1);u=u*u*(3-2*u)
        return p+(z-p)*u+(.012*(t-zt[i])/1.5 if z>1 or not(b0<=t<g1) else 0)
    # Ton + Effekte
    A,_=sf.read('voice.wav');
    idx=np.concatenate([np.arange(int(s*48000),int(s*48000)+int(round((e-s)*48000))) for s,e in cuts])
    v=A[np.clip(idx,0,len(A)-1)].copy();p=0;k=int(.012*48000)
    for s,e in cuts:
        q=p+int(round((e-s)*48000));v[p:p+k]*=np.linspace(0,1,k)[:,None];v[q-k:q]*=np.linspace(1,0,k)[:,None];p=q
    sf.write('v0.wav',v,48000)
    sp.run('ffmpeg -v error -y -i v0.wav -af loudnorm=I=-15:TP=-2:LRA=9,aresample=48000 v1.wav',shell=True,check=True)
    v,_=sf.read('v1.wav');fx=np.zeros(len(v)+48000*2);rng=np.random.default_rng(3);S=48000
    def add(t,x,g):
        i=int(max(t,0)*S);fx[i:i+len(x)]+=g*x[:len(fx)-i]
    def whoosh(d=.32):
        N=int(d*S);x=rng.standard_normal(N);o=np.zeros(N);lp=bp=0.
        for i in range(N):
            f=500+3200*np.sin(np.pi*i/N)**2;c=2*np.sin(np.pi*f/S);hp=x[i]-lp-.9*bp;bp+=c*hp;lp+=c*bp;o[i]=bp
        return o*np.sin(np.pi*np.arange(N)/N)**2/np.abs(o).max()
    tt=lambda d:np.arange(int(d*S))/S
    u=tt(.09);pop=np.sin(2*np.pi*(420*u+3800*u*u))*np.exp(-u*45)
    u=tt(.7);bass=np.sin(2*np.pi*(48*u+ (70/18)*(1-np.exp(-18*u))))*np.exp(-u*6)
    u=tt(.8);ding=(np.sin(2*np.pi*1568*u)+.45*np.sin(2*np.pi*3136*u)+.2*np.sin(2*np.pi*4704*u))*np.exp(-u*7)*np.minimum(u/.003,1)
    u=tt(.35);buzz=np.sign(np.sin(2*np.pi*130*u))*np.exp(-u*5)*.5
    wh=whoosh()
    add(0,bass,.55);add(0,wh,.12)
    for i,x in enumerate(zt[1:]):
        if not b0<=x<g1 and i%2==0: add(x-.14,wh,.13)
    for i,(s,e,_) in enumerate(labs):
        add(s,buzz if i==0 else pop,.10 if i==0 else .22)
        if i==1: add(s-.15,wh,.2)
    add(ge-.1,wh,.2)
    for d_ in DING:
        h=[w for w in ws if w[0].strip('.,?!')==d_.strip('.,?!')]
        if h and d_!="schnell": add(h[0][1],ding,.05)
    out=np.clip(v+fx[:len(v),None],-1,1);sf.write('mix.wav',out,S)
    # Bild
    enc=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 24M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -shortest master.mp4',shell=True,stdin=sp.PIPE)
    GR=("eq=contrast=0.97:saturation=0.88:gamma=1.10,colorbalance=rs=.02:bs=-.02:rm=.045:bm=-.045:rh=.03:bh=-.04,"
        "curves=master='0/0.045 0.25/0.26 0.5/0.55 0.75/0.81 1/0.985',vignette=PI/9,noise=alls=5:allf=t")
    fi=0;cache={}
    for s,e in cuts:
        N=round((e-s)*FPS);dec=sp.Popen(f'ffmpeg -v error -ss {s:.4f} -i src.mov -frames:v {N} -vf "{GR},scale=out_color_matrix=bt709:in_color_matrix=bt709,format=rgb24" -f rawvideo -',shell=True,stdout=sp.PIPE)
        for _ in range(N):
            b=dec.stdout.read(W*H*3)
            if len(b)<W*H*3: b=last
            last=b;f=np.frombuffer(b,np.uint8).reshape(H,W,3);t=fi/FPS;z=zoom(t)
            ax,ay=.56*W,.36*H
            if ge<=t<g1: u=min((t-ge)/.25,1);z=1+.14*u*u*(3-2*u);ay=0   # Augen auf die Gitterlinie ziehen
            f=cv2.warpAffine(f,np.float32([[z,0,ax*(1-z)],[0,z,ay*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC) if z>1.0005 else f.copy()
            if g0<=t<g1:
                k_=min((t-g0)/.3,1);ov=f.copy()
                for q in (1,2):
                    cv2.line(ov,(W*q//3,0),(W*q//3,int(H*k_)),(255,255,255),3);
                    cv2.line(ov,(0,H*q//3),(int(W*k_),H*q//3),Y if q==1 else (255,255,255),7 if q==1 else 3)
                f=cv2.addWeighted(ov,.75,f,.25,0)
            if t<3: put(f,hook,W/2,1195,1 if t<.03 else 1+.06*np.exp(-t*9))
            for s_,e_,im in labs:
                if s_<=t<e_: put(f,im,W/2,262,popsc(t-s_))
            for cs,ce,l in cap:
                if cs<=t<ce:
                    act=max([k for k in l if ws[k][1]<=t+.001] or [l[0]])
                    if (l[0],act) not in cache: cache[(l[0],act)]=sprite_line(l,act)
                    put(f,cache[(l[0],act)],W/2,1440 if t<3 else 1395)
            enc.stdin.write(f.tobytes());fi+=1
        dec.stdout.close();dec.wait()
    enc.stdin.close();enc.wait();print('frames',fi)
