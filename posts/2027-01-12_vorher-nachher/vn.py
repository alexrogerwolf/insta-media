# Vorher/Nachher-Reel aus demselben Video
OUT='vn'
RAW=[(0.5,4.75),(92.6,99.95)]           # unbearbeitetes Bild + Originalton
SEG=[(0.62,4.12),(92.64,99.93),(6.9,14.3),(51.2,52.34),(101.64,106.5)]
FIRST=[("Wie",6.96,6.97),("Wenn",101.64,101.66)]
# TXT: Zeiten in Original-Sekunden
TXTS=[(0.62,4.1,"SPAZIERGANG?","WARTE KURZ!",1195),(92.66,99.9,"KI SCHNEIDET.","ICH GEH SPAZIEREN.",1195),(11.3,14.28,"GLEICHES VIDEO.","FERTIGES REEL.",1195),(101.66,105.5,"1:53 MIN ROH.","44 SEK FERTIG.",1160)]
HOOK=HOOKT=None;TXT=[]
CHECK=[(93.3,"PAUSEN RAUS"),(95.9,"UNTERTITEL REIN"),(97.5,"FARBE REIN"),(98.8,"SOUND REIN")]
LAB=[(0.62,4.1,"VORHER",(40,40,40)),(92.66,99.9,"VORHER",(40,40,40)),(105.65,106.5,"SCHREIB MIR",None)]
WIPE=6.92
GRID=None;B0=None;DING=["Nachricht"]
GR=("eq=contrast=1.10:saturation=1.08:gamma=1.16,colorbalance=rs=.03:bs=-.03:rm=.075:bm=-.075:rh=.035:bh=-.06,"
    "curves=master='0/0.03 0.25/0.25 0.5/0.57 0.75/0.84 1/1',vignette=PI/7,unsharp=5:5:.5,noise=alls=4:allf=t")
