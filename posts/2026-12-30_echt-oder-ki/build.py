# Karussell "Echt oder KI?" (30.12.2026). *Wort* = gelb kursiv, "|" = neue Zeile. Aufruf: python3 build.py <Ausgabeordner>
import re,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
OUT=sys.argv[1]; POOL='/home/user/insta-media/fotos/pool/'; G='/tmp/fonts/'
W,H=1080,1350; Y=(255,230,0); WH=(255,255,255); BK=(12,12,12); GR=(185,185,185)
def P(w,s): return ImageFont.truetype(G+f'Poppins-{w}.ttf',s)
def PF(s,it=False):
    f=ImageFont.truetype(G+('PFI.ttf' if it else 'PF.ttf'),s); f.set_variation_by_axes([800 if it else 700]); return f
def segs(l): return [(t,i%2==1) for i,t in enumerate(l.split('*')) if t]
def width(d,l,s): return sum(d.textlength(t,font=PF(s,i)) for t,i in segs(l))
def head(d,txt,y,size,base=WH,hi=Y,maxw=900):
    L=txt.split('|')
    while max(width(d,l,size) for l in L)>maxw: size-=2
    for l in L:
        x=(W-width(d,l,size))/2
        for t,i in segs(l):
            f=PF(size,i); d.text((x,y+size),t,font=f,fill=hi if i else base,anchor='ls'); x+=d.textlength(t,font=f)
        y+=int(size*1.2)
    return y
def hh(txt,size,d,maxw=900):
    L=txt.split('|')
    while max(width(d,l,size) for l in L)>maxw: size-=2
    return len(L)*int(size*1.2)
def sub(d,txt,y,size=36,fill=WH,w='Medium'):
    for l in txt.split('|'):
        d.text((W/2,y),l,font=P(w,size),fill=fill,anchor='ma'); y+=int(size*1.45)
    return y
def label(d,t,y,size=32,bg=Y,fg=BK):
    f=P('Bold',size); w=d.textlength(t,font=f); h=int(size*1.75)
    d.rectangle(((W-w)/2-22,y,(W+w)/2+22,y+h),fill=bg); d.text((W/2,y+h/2),t,font=f,fill=fg,anchor='mm'); return y+h
def chrome(d,n,N,fg=WH):
    d.text((70,66),'GET THE JOB',font=P('Bold',26),fill=fg); d.text((W-70,66),f'{n}/{N}',font=P('Medium',26),fill=fg,anchor='ra')
    d.text((70,1268),'@alexrogerwolf',font=P('SemiBold',26),fill=fg)
def full(name,fx=.5,fy=.2,zoom=1.0,dark=700):
    p=Image.open(POOL+name).convert('RGB'); r=max(W/p.width,H/p.height)*zoom
    p=p.resize((round(p.width*r),round(p.height*r)),Image.LANCZOS)
    l=int((p.width-W)*fx); t=int((p.height-H)*fy); p=p.crop((l,t,l+W,t+H))
    g=Image.linear_gradient('L').resize((W,dark)).point(lambda v:min(255,int(v*1.7)))
    p.paste(Image.new('RGB',(W,dark),(6,6,6)),(0,H-dark),g.point(lambda v:int(v*.93)))
    p.paste(Image.new('RGB',(W,190),(6,6,6)),(0,0),Image.linear_gradient('L').resize((W,190)).transpose(1).point(lambda v:int(v*.7)))
    return p
S=[
 dict(k='photo',img='sakko-arme-verschraenkt.jpg',fy=.0,lab='ECHT ODER KI?',ls=52,head='KEINER WILL|VON KI-MODELS|*KAUFEN?*',hs=108,y=738),
 dict(k='text',lab='HEY, WERBEGESICHTER:',head='ICH HAB MIR|MAL WIRKLICH|DIE *ZAHLEN*|ANGESCHAUT.',hs=104,sub='Worauf Leute Bock haben.|Und worauf so gar nicht.'),
 dict(k='num',bg=Y,num='82 %',head='der Werbechefs glauben:|Junge Leute finden|KI-Werbung *gut.*'),
 dict(k='num',bg=BK,num='45 %',head='der jungen Leute|sagen das *selbst.*',sub='Alter Schwede, was für eine Lücke.'),
 dict(k='photo',img='kueche-tablet.jpg',fx=.93,fy=.5,head='Ich bin Informatiker.|Ich *mag* KI.',hs=84,sub='Ich schneide sogar meine Reels damit.',y=905),
 dict(k='text',lab='ICH SAG NUR:',head='ABER AUF|ZU VIEL DAVON|HAB ICH|*KEINEN BOCK.*',hs=108,sub='Und ich glaub, da bin ich nicht allein.'),
 dict(k='photo',img='sakko-blau-strasse.jpg',fx=.5,fy=.0,lab='BEDEUTET:',head='Dein echtes Gesicht|wird gerade wieder|richtig *interessant.*',hs=76,sub='Mit allem, was du schon erlebt hast.',y=790),
 dict(k='cta',img='sakko-zeigefinger.jpg'),
]
N=len(S)
def render(s,n):
    if s['k']=='photo':
        im=full(s['img'],s.get('fx',.5),s.get('fy',.2)); d=ImageDraw.Draw(im); y=s['y']
        if 'lab' in s: y=label(d,s['lab'],y,s.get('ls',32))+22
        y=head(d,s['head'],y,s['hs'],maxw=940)
        if 'sub' in s: sub(d,s['sub'],y+22)
        chrome(d,n,N)
    elif s['k']=='text':
        im=Image.new('RGB',(W,H),BK); d=ImageDraw.Draw(im)
        tot=56+40+hh(s['head'],s['hs'],d)+40+52*len(s['sub'].split('|')); y=(H-tot)//2
        y=label(d,s['lab'],y)+40; y=head(d,s['head'],y,s['hs']); sub(d,s['sub'],y+40,38); chrome(d,n,N)
    elif s['k']=='num':
        dark=s['bg']==Y; fg=BK if dark else WH
        im=Image.new('RGB',(W,H),s['bg']); d=ImageDraw.Draw(im)
        d.text((W/2,600),s['num'],font=ImageFont.truetype(G+'Anton-Regular.ttf',400),fill=BK if dark else Y,anchor='ms')
        y=head(d,s['head'],690,74,base=fg,hi=BK if dark else Y)
        if 'sub' in s: sub(d,s['sub'],y+30,38,fg)
        sub(d,'Quelle: IAB, „The AI Ad Gap Widens“, Januar 2026 (Umfrage USA)',1150,24,(60,55,0) if dark else GR); chrome(d,n,N,fg)
    else:
        im=Image.new('RGB',(W,H),BK); d=ImageDraw.Draw(im); y=label(d,'ECHT ODER KI?',150,36)+34
        y=head(d,'Würdest du was kaufen,|wenn ein *KI-Model* wirbt?',y,68)+30
        p=Image.open(POOL+s['img']).convert('RGB').crop((290,0,970,680)).resize((290,290),Image.LANCZOS)
        m=Image.new('L',(1160,1160)); ImageDraw.Draw(m).ellipse((0,0,1159,1159),fill=255); x=(W-290)//2
        d.ellipse((x-7,y-7,x+297,y+297),fill=Y); im.paste(p,(x,y),m.resize((290,290),Image.LANCZOS)); y+=330
        y=sub(d,'Schreib’s mir in die Kommentare.',y,38,w='SemiBold')+22
        d.rectangle((150,y,W-150,y+150),fill=Y); d.text((W/2,y+58),'FOLG MIR GERNE',font=P('ExtraBold',58),fill=BK,anchor='mm'); d.text((W/2,y+115),'für mehr Jobs vor der Kamera',font=P('SemiBold',32),fill=BK,anchor='mm')
        sub(d,'Für Best Ager, Werbegesichter, UGC-Creator, Models & Actors',y+185,29)
        sub(d,'Songwriting: Alexander Roger Wolf',1200,20,(150,150,150)); chrome(d,n,N)
    return im
ims=[]
for n,s in enumerate(S,1):
    im=render(s,n); im.save(f'{OUT}/folie{n:02d}.jpg',quality=92); ims.append(im)
sh=Image.new('RGB',(4*400,2*495),(40,40,40))
for i,im in enumerate(ims): sh.paste(im.resize((384,480),Image.LANCZOS),(i%4*400+8,i//4*495+8))
sh.save('/tmp/work/Vorschau.jpg',quality=92)
