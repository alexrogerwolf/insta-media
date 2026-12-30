"""Folie 1 mit Listen-Angebot: python3 folie1_liste.py AUSGABE.jpg "KOMMENTIERE CAST" (aus dem Repo-Ordner starten)"""
import sys; sys.path.insert(0,'vorlagen/karussell-look'); sys.dont_write_bytecode=True
import karussell as k
from PIL import ImageDraw
k.schriften_laden()
b=k.foto_voll({"foto":"sakko-zeigt.jpg"},1000); d=ImageDraw.Draw(b)
t=k.Titel("DU WILLST EINE LISTE|MIT *FETTEN CASTINGS?*",84,980,205)
y=1225-170-28-60-24-t.hoehe-22-70
y=k.label(d,"CASTING RADAR",y,40)+22
y=t.zeichnen(d,y)+24
k.fliesstext(d,"Zu alt mit 60? Hier gibt's 900 € am Tag + Buyout.",y,37,gewicht="SemiBold",breite=980)
y=1225-170
d.rectangle((70,y,k.W-70,y+170),fill=k.GELB)
d.text((k.W/2,y+66),sys.argv[2],font=k.poppins("ExtraBold",78),fill=k.SCHWARZ,anchor="mm")
d.text((k.W/2,y+131),"und ich schick sie dir",font=k.poppins("SemiBold",36),fill=k.SCHWARZ,anchor="mm")
k.rahmentext(d,1,3); b.save(sys.argv[1],quality=92)
