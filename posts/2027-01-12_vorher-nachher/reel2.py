# Vorher/Nachher – „KI schneidet, ich geh spazieren“
OUT='r2'
RAW=[(0.5,4.75),(92.6,99.95)]
SEG=[(0.62,4.12),(92.64,99.93),(6.9,14.3),(51.2,52.34),(101.64,106.5)]
CARDS={92.64:("STEP 1","KI SCHNEIDET","Ich geh so lange spazieren."),6.9:("STEP 2","HINSCHAUEN","Gleiches Video. Kein Trick."),101.64:("STEP 3","SCHREIB MIR","Dann mach ich's auch für dich.")}
FIRST=[("Wie",6.96,6.97),("Und",92.64,92.66),("Wenn",101.64,101.66)]
HOOKS=[(0.62,4.1,"SPAZIERGANG?","WARTE KURZ!",1290)]
CHIPS=[(0.62,4.11,'VORHER',(35,35,35),(255,255,255)),(92.66,99.92,'VORHER',(35,35,35),(255,255,255))]
STICK=[(93.45,95.25,"PAUSEN RAUS","✂️",'y',1330),(95.3,97.1,"UNTERTITEL REIN","💬",'w',1330),(97.4,98.45,"FARBE REIN","🎨",'k',1330),(98.7,99.9,"SOUND REIN","🔊",'y',1330),
 (11.7,13.0,"GLEICHES VIDEO","👀",'w',1330),(13.1,14.28,"FERTIGES REEL","🎬",'y',1330),(51.3,52.32,"VIEL BESSER","👌",'w',1330),
 (101.66,102.85,"1:53 MIN ROH","🥱",'k',1330),(102.9,104.7,"47 SEK FERTIG","🚀",'y',1330),(105.65,106.48,"SCHREIB MIR","💌",'w',1330)]
BIG=[(2.0,3.9,"🚶",0,1590,170,'walk'),(92.9,99.9,"🤖",905,1010,260,'drop')]
RAIN=[(104.3,106.45,["💌","📩","💛"])]
WIPE=6.92
SOUNDS=[(2.1,'steps'),(3.0,'steps'),(92.9,'whdown'),(93.15,'boing'),(93.5,'snip'),(95.3,'type'),(97.4,'splash'),(98.7,'success'),(11.7,'pop1'),(13.1,'shutter'),(51.3,'ding'),(101.66,'sad'),(102.9,'whup'),(103.1,'success'),(105.65,'send')]
GR=("eq=contrast=1.10:saturation=1.08:gamma=1.16,colorbalance=rs=.03:bs=-.03:rm=.075:bm=-.075:rh=.035:bh=-.06,"
    "curves=master='0/0.03 0.25/0.25 0.5/0.57 0.75/0.84 1/1',vignette=PI/7,unsharp=5:5:.5,noise=alls=4:allf=t")
