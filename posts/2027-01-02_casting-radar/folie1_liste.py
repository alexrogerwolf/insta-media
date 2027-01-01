"""Folie 1 (gelb) mit Listen-Angebot: python3 folie1_liste.py AUSGABE.jpg "KOMMENTIERE CAST" (aus dem Repo-Ordner starten)"""
import sys; sys.path.insert(0,'vorlagen/karussell-look'); sys.dont_write_bytecode=True
import karussell as k
k.schriften_laden()
k.bauen({"art":"start","stil":"gelb","foto":"sakko-zeigt.jpg","label":"CASTING RADAR","titel":"DU WILLST EINE LISTE|MIT *FETTEN CASTINGS?*",
 "text":"Zu alt mit 60? Hier gibt's 900 € am Tag + Buyout.","kasten":[sys.argv[2],"und ich schick sie dir"]},1,3,True).save(sys.argv[1],quality=92)
