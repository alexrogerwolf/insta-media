#!/usr/bin/env python3
"""Gagen-Check, 10 Folien im Look „Echt oder KI?“. Aufruf: build.py FOTOORDNER AUSGABE [SONG START]
Die Fotos mit Kollegen liegen nur auf Alexanders Mac („meine videos“), nicht im Pool."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "vorlagen" / "karussell-look"))
import karussell as k
from PIL import Image, ImageDraw, ImageFont, ImageOps

F = Path(sys.argv[1])
AUS = Path(sys.argv[2])
SONG = sys.argv[3] if len(sys.argv) > 3 else None
START = float(sys.argv[4]) if SONG else 0

FOLIEN = [
    dict(art="start", foto="studio-schwarz-arme.jpg", fx=0.55, label="GAGEN-CHECK",
         titel="WER VERDIENT WAS *VOR DER KAMERA?*",
         text="Von 123 € am Tag bis 250.000 € pro Folge."),
    dict(foto="business-telefon-koffer.jpg", label="KOMPARSE", zahl="123 €", einheit="pro Tag, bis 8,5 Stunden",
         text="Edelkomparsen bekommen 264 €.", quelle="Tarifvertrag TV-FFS, Stand 2026"),
    dict(foto="tennis-schlag.jpg", label="TÄNZER", zahl="294 €", einheit="pro Tag bei Film und TV",
         text="Mit Solo 50 % mehr. Und ja, ich weiß: Das auf dem Foto ist Tennis.",
         quelle="Tarifvertrag TV-FFS, Stand 2026"),
    dict(foto="sofa-tablet.jpg", fx=0.42, label="UGC-CREATOR", zahl="150–300 €", einheit="pro Video am Anfang",
         text="Mit Erfahrung 300 bis 500 €, Spezialisten bekommen oft noch mehr.",
         quelle="Marktbeobachtung SkillSprinters, Mai 2026"),
    dict(foto="koch-eier.jpg", label="WERBUNG", zahl="800–1.500 €", einheit="pro Drehtag",
         text="Dazu kommt das Buyout, also Geld für die Nutzung: online für ein Jahr rund 1.500 €, im TV etwa 3.000 €.",
         quelle="WEB.DE, Richtwerte von Casting-Agenturen, Juni 2026"),
    dict(foto=str(F / "bmw_top.jpg"), fx=0.8, label="MODERATION", zahl="800–5.000 €", einheit="pro Einsatz bei Events",
         text="Markus Lanz beim ZDF: laut Welt am Sonntag rund 1,9 Millionen € im Jahr.",
         quelle="livekuenstler24.de, April 2026; WamS via kress.de, Januar 2024"),
    dict(foto=str(F / "ehrich.jpg"), bild="Mit Maria Ehrich", label="FILM & TV", zahl="1.100 €",
         einheit="Einstiegsgage pro Drehtag", text="Ab dem 6. Drehtag 900 €. Proben und Textlernen? Sind da schon mit drin.",
         quelle="Schauspieltarifvertrag, Stand 2026"),
    dict(paar=[(F / "neldel.jpg", (330, 0, 1405, 1536), "Mit Alexandra Neldel"),
               (F / "rieke.jpg", (140, 50, 492, 600), "Mit Janek Rieke")], label="KINO", zahl="AB 1.100 €",
         einheit="pro Drehtag nach Tarif", text="Nach oben ist alles offen. Stars verhandeln frei, und offiziell verrät dir das KEINER.",
         quelle="Schauspieltarifvertrag, Stand 2026"),
    dict(art="zahl", zahl="250.000 €", gelb=True, titel="pro „Tatort“ aus Münster",
         text="So viel sollen Axel Prahl und Jan Josef Liefers bekommen, und zwar jeder. Das ist geschätzt, bestätigt hat es niemand.",
         quelle="Medieninsider via vermoegenmagazin.de"),
    dict(art="schluss", foto="brille-sakko.jpg", label="UND DU?", titel="Welche Zahl hat dich *am meisten* überrascht?",
         mitmach="Schreib's mir in die Kommentare.", cta="folgen"),
]


def zu_zweit(paar, fh):
    """Zwei Fotos nebeneinander, Name jeweils unten im Bild."""
    bild = Image.new("RGB", (k.W, fh), k.GELB)
    d = ImageDraw.Draw(bild)
    for i, (datei, ausschnitt, name) in enumerate(paar):
        foto = k.foto_laden(str(datei)).crop(ausschnitt)
        bild.paste(ImageOps.fit(foto, (537, fh), Image.LANCZOS, centering=(0.5, 0.3)), (i * 543, 0))
        d.text((i * 543 + 268, fh - 185), name, font=k.poppins("SemiBold", 26), fill=k.WEISS, anchor="ms",
               stroke_width=2, stroke_fill=k.SCHWARZ)
    return bild


def gage(s):
    """Foto oben, darunter Label, große Zahl, Einheit, Text."""
    text_h = k.text_hoehe(s["text"], 36, 920)
    groesse = 210
    anton = str(k.SCHRIFTEN / "Anton-Regular.ttf")
    while ImageFont.truetype(anton, groesse).getlength(s["zahl"]) > 940:
        groesse -= 4
    zahl_h = int(groesse * 1.0)
    hoehe = 63 + 34 + zahl_h + 24 + 62 + 14 + text_h
    y = 1185 - hoehe
    bild = k.flaeche((8, 8, 8))[0]
    fh = y + 130  # Foto endet hinter dem Verlauf, Gesichter bleiben frei
    foto = zu_zweit(s["paar"], fh) if s.get("paar") else k.foto_laden(s["foto"])
    f = max(k.W / foto.width, fh / foto.height)
    foto = foto.resize((round(foto.width * f), round(foto.height * f)), Image.LANCZOS)
    x0 = int((foto.width - k.W) * s.get("fx", 0.5))
    y0 = int((foto.height - fh) * s.get("fy", 0.0))
    foto = foto.crop((x0, y0, x0 + k.W, y0 + fh))
    maske = Image.new("L", foto.size, 255)
    maske.paste(Image.linear_gradient("L").resize((k.W, 230)).point(lambda v: 255 - v), (0, fh - 230))
    bild.paste(foto, (0, 0), maske)
    kopf = Image.linear_gradient("L").resize((k.W, 190)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    bild.paste((6, 6, 6), (0, 0, k.W, 190), kopf.point(lambda v: int(v * 0.7)))
    d = ImageDraw.Draw(bild)
    if s.get("bild"):
        d.text((k.W - 40, y - 40), s["bild"], font=k.poppins("SemiBold", 26), fill=k.WEISS, anchor="rs",
               stroke_width=2, stroke_fill=k.SCHWARZ)
    y = k.label(d, s["label"], y, 36) + 34
    d.text((k.W / 2, y), s["zahl"], font=ImageFont.truetype(anton, groesse), fill=k.GELB, anchor="mt")
    y += zahl_h + 24
    d.text((k.W / 2, y), s["einheit"], font=k.poppins("Bold", 44), fill=k.WEISS, anchor="ma")
    y += 62 + 14
    k.fliesstext(d, s["text"], y, 36, breite=920)
    k.fliesstext(d, "Quelle: " + s["quelle"], 1205, 23, k.GRAU)
    return bild


k.schriften_laden()
AUS.mkdir(parents=True, exist_ok=True)
bilder = []
for n, s in enumerate(FOLIEN, 1):
    if "art" in s:
        b = k.bauen(s, n, len(FOLIEN), bool(SONG))
    else:
        b = gage(s)
        k.rahmentext(ImageDraw.Draw(b), n, len(FOLIEN))
    jpg = AUS / f"folie{n:02d}.jpg"
    b.save(jpg, quality=92)
    if SONG:
        k.video(jpg, jpg.with_suffix(".mp4"), SONG, START + 6 * (n - 1))
    bilder.append(b)
bogen = Image.new("RGB", (5 * 440, 2 * 550), (40, 40, 40))
for i, b in enumerate(bilder):
    bogen.paste(b.resize((432, 540), Image.LANCZOS), (i % 5 * 440 + 4, i // 5 * 550 + 4))
bogen.save(AUS / "vorschau.jpg", quality=90)
