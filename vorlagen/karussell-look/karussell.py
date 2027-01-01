#!/usr/bin/env python3
"""Karussell-Look „Echt oder KI?“ (Get the Job, @alexrogerwolf), 1080x1350.

Aufruf:
  python3 karussell.py folien.json AUSGABEORDNER [--song LIED.mp3 --start SEKUNDE]

Ergebnis: folie01.jpg … und vorschau.jpg (Kontaktbogen), mit --song dazu
folie01.mp4 … (je 6 s, der Song läuft über alle Folien weiter).
Aufbau von folien.json: siehe README.md und beispiel.json.
"""
import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

HIER = Path(__file__).resolve().parent
POOL = HIER.parent.parent / "fotos" / "pool"
SCHRIFTEN = Path("/tmp/fonts")
QUELLE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
DATEIEN = {
    "PF.ttf": "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "PFI.ttf": "playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf",
    "Anton-Regular.ttf": "anton/Anton-Regular.ttf",
    **{f"Poppins-{w}.ttf": f"poppins/Poppins-{w}.ttf"
       for w in ("Medium", "SemiBold", "Bold", "ExtraBold")},
}

W, H = 1080, 1350
GELB, WEISS, SCHWARZ, GRAU = (255, 230, 0), (255, 255, 255), (12, 12, 12), (185, 185, 185)
OBEN, UNTEN = 150, 1225  # Inhalt bleibt zwischen diesen Linien
SONG_ZEILE = "Songwriting: Alexander Roger Wolf"
ZIELGRUPPE = "Für Best Ager, Werbegesichter, UGC-Creator, Models & Actors"
CTA = {
    "folgen": ("FOLG MIR GERNE", "für mehr Jobs vor der Kamera"),
    "call": ("15 MIN. GRATIS MIT MIR", "Termin-Link in meiner Bio"),
    "masterclass": ("KOMMENTIERE CAST", "und ich schick dir meine kostenlose Masterclass"),
}


def schriften_laden():
    SCHRIFTEN.mkdir(parents=True, exist_ok=True)
    for name, pfad in DATEIEN.items():
        ziel = SCHRIFTEN / name
        if not ziel.exists():
            with urllib.request.urlopen(QUELLE + pfad, timeout=60) as antwort:
                ziel.write_bytes(antwort.read())


def poppins(gewicht, groesse):
    return ImageFont.truetype(str(SCHRIFTEN / f"Poppins-{gewicht}.ttf"), groesse)


def playfair(groesse, kursiv=False):
    schrift = ImageFont.truetype(str(SCHRIFTEN / ("PFI.ttf" if kursiv else "PF.ttf")), groesse)
    schrift.set_variation_by_axes([800 if kursiv else 700])
    return schrift


def woerter(text):
    """'a *b c* d' -> Liste je Zeile aus (Wort, hervorgehoben, Leerzeichen davor)."""
    zeilen = []
    hervor = False
    for zeile in text.split("|"):
        liste, wort, leer = [], "", False
        for zeichen in zeile + " ":
            if zeichen in "* ":
                if wort:
                    liste.append((wort, hervor, leer))
                    wort, leer = "", False
                if zeichen == "*":
                    hervor = not hervor
                else:
                    leer = True
            else:
                wort += zeichen
        zeilen.append(liste)
    return zeilen


class Titel:
    """Playfair-Überschrift: bricht um und schrumpft, bis sie in Breite und Höhe passt."""

    def __init__(self, text, groesse, max_breite=900, max_hoehe=600):
        self.text = text
        while True:
            self.groesse = groesse
            self.schrift = {False: playfair(groesse), True: playfair(groesse, True)}
            self.abstand = int(groesse * 1.2)
            self.zeilen = self._umbrechen(max_breite)
            passt = all(self._breite(z) <= max_breite for z in self.zeilen)
            if passt and self.hoehe <= max_hoehe:
                self._ausgleichen(max_breite)
                return
            if groesse <= 40:
                raise ValueError(f"Titel zu lang, bitte kürzen: {text}")
            groesse -= 2

    @property
    def hoehe(self):
        return len(self.zeilen) * self.abstand

    def _breite(self, zeile):
        return sum(self.schrift[h].getlength((" " if vor and i else "") + w)
                   for i, (w, h, vor) in enumerate(zeile))

    def _ausgleichen(self, breite):
        """Zeilen gleichmäßig füllen, damit kein einzelnes Wort übrig bleibt."""
        while breite > 300:
            breite -= 20
            probe = self._umbrechen(breite)
            if len(probe) > len(self.zeilen) or any(self._breite(z) > breite for z in probe):
                return
            self.zeilen = probe

    def _umbrechen(self, max_breite):
        fertig = []
        for zeile in woerter(self.text):
            aktuell = []
            for wort in zeile:
                if aktuell and wort[2] and self._breite(aktuell + [wort]) > max_breite:
                    fertig.append(aktuell)
                    aktuell = []
                aktuell.append(wort)
            fertig.append(aktuell)
        return fertig

    def zeichnen(self, d, y, grund=WEISS, akzent=GELB, links=None):
        for zeile in self.zeilen:
            x = (W - self._breite(zeile)) / 2 if links is None else links
            for i, (wort, hervor, vor) in enumerate(zeile):
                stueck = (" " if vor and i else "") + wort
                schrift = self.schrift[hervor]
                d.text((x, y + self.groesse), stueck, font=schrift,
                       fill=akzent if hervor else grund, anchor="ls")
                x += schrift.getlength(stueck)
            y += self.abstand
        return y


def umbruch(text, schrift, breite):
    zeilen = []
    for absatz in text.split("|"):
        aktuell = ""
        for wort in absatz.split():
            probe = f"{aktuell} {wort}".strip()
            if aktuell and schrift.getlength(probe) > breite:
                zeilen.append(aktuell)
                aktuell = wort
            else:
                aktuell = probe
        zeilen.append(aktuell)
    return zeilen


def text_hoehe(text, groesse, breite=880, gewicht="Medium"):
    return len(umbruch(text, poppins(gewicht, groesse), breite)) * int(groesse * 1.45)


def fliesstext(d, text, y, groesse=38, farbe=WEISS, gewicht="Medium", breite=880, links=None):
    schrift = poppins(gewicht, groesse)
    for zeile in umbruch(text, schrift, breite):
        if links is None:
            d.text((W / 2, y), zeile, font=schrift, fill=farbe, anchor="ma")
        else:
            d.text((links, y), zeile, font=schrift, fill=farbe)
        y += int(groesse * 1.45)
    return y


def label(d, text, y, groesse=32, grund=GELB, farbe=SCHWARZ):
    schrift = poppins("Bold", groesse)
    while schrift.getlength(text) > 850:
        groesse -= 1
        schrift = poppins("Bold", groesse)
    breite, hoehe = schrift.getlength(text), int(groesse * 1.75)
    d.rectangle(((W - breite) / 2 - 22, y, (W + breite) / 2 + 22, y + hoehe), fill=grund)
    d.text((W / 2, y + hoehe / 2), text, font=schrift, fill=farbe, anchor="mm")
    return y + hoehe


def rahmentext(d, n, gesamt, farbe=WEISS):
    d.text((70, 66), "GET THE JOB", font=poppins("Bold", 26), fill=farbe)
    d.text((W - 70, 66), f"{n}/{gesamt}", font=poppins("Medium", 26), fill=farbe, anchor="ra")
    d.text((70, 1268), "@alexrogerwolf", font=poppins("SemiBold", 26), fill=farbe)


def foto_laden(name):
    pfad = POOL / name
    if not pfad.exists():
        pfad = Path(name)
    return ImageOps.exif_transpose(Image.open(pfad)).convert("RGB")


def foto_voll(folie, dunkel=700):
    bild = foto_laden(folie["foto"])
    f = max(W / bild.width, H / bild.height) * folie.get("zoom", 1.0)
    bild = bild.resize((round(bild.width * f), round(bild.height * f)), Image.LANCZOS)
    links = int((bild.width - W) * folie.get("fx", 0.5))
    oben = int((bild.height - H) * folie.get("fy", 0.0))
    bild = bild.crop((links, oben, links + W, oben + H))
    verlauf = Image.linear_gradient("L")
    schatten = verlauf.resize((W, dunkel)).point(lambda v: int(min(255, int(v * 1.7)) * 0.93))
    bild.paste((6, 6, 6), (0, H - dunkel, W, H), schatten)
    kopf = verlauf.resize((W, 190)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    bild.paste((6, 6, 6), (0, 0, W, 190), kopf.point(lambda v: int(v * 0.7)))
    return bild


def flaeche(farbe=SCHWARZ):
    bild = Image.new("RGB", (W, H), farbe)
    return bild, ImageDraw.Draw(bild)


def folie_foto(s, start=False):
    """Vollbild-Foto, Text unten. Mit start=True größer (Startfolie)."""
    titel = Titel(s["titel"], 108 if start else 84, 940, 420)
    label_groesse = 52 if start else 32
    hoehe = titel.hoehe
    if s.get("label"):
        hoehe += int(label_groesse * 1.75) + 22
    if s.get("text"):
        hoehe += 22 + text_hoehe(s["text"], 36)
    bild = foto_voll(s, max(700, hoehe + 260))
    d = ImageDraw.Draw(bild)
    y = UNTEN - hoehe
    if s.get("label"):
        y = label(d, s["label"], y, label_groesse) + 22
    y = titel.zeichnen(d, y)
    if s.get("text"):
        fliesstext(d, s["text"], y + 22, 36)
    return bild, WEISS


def folie_text(s):
    gelb = s.get("gelb", False)
    bild, d = flaeche(GELB if gelb else SCHWARZ)
    grund, akzent = (SCHWARZ, SCHWARZ) if gelb else (WEISS, GELB)
    titel = Titel(s["titel"], 108, 900, 640)
    hoehe = titel.hoehe
    if s.get("label"):
        hoehe += 56 + 40
    if s.get("text"):
        hoehe += 40 + text_hoehe(s["text"], 38)
    y = (H - hoehe) // 2
    if s.get("label"):
        y = label(d, s["label"], y, grund=SCHWARZ if gelb else GELB,
                  farbe=GELB if gelb else SCHWARZ) + 40
    y = titel.zeichnen(d, y, grund, akzent)
    if s.get("text"):
        fliesstext(d, s["text"], y + 40, 38, grund)
    return bild, grund


def folie_zahl(s):
    gelb = s.get("gelb", False)
    bild, d = flaeche(GELB if gelb else SCHWARZ)
    grund = SCHWARZ if gelb else WEISS
    groesse = 400
    anton = str(SCHRIFTEN / "Anton-Regular.ttf")
    while ImageFont.truetype(anton, groesse).getlength(s["zahl"]) > 920:
        groesse -= 10
    d.text((W / 2, 600), s["zahl"], font=ImageFont.truetype(anton, groesse),
           fill=SCHWARZ if gelb else GELB, anchor="ms")
    y = Titel(s["titel"], 74, 900, 300).zeichnen(d, 690, grund, SCHWARZ if gelb else GELB)
    if s.get("text"):
        fliesstext(d, s["text"], y + 30, 38, grund)
    if s.get("quelle"):
        fliesstext(d, "Quelle: " + s["quelle"], 1150, 24, (60, 55, 0) if gelb else GRAU)
    return bild, grund


def folie_info(s):
    """Eine Neuerung oder Info: Label, Titel, kurzer Text, optional Move-Box und Quelle."""
    bild, d = flaeche()
    titel = Titel(s["titel"], 80, 920, 400)
    move_h = 0
    if s.get("move"):
        move_h = 50 + 46 + text_hoehe(s["move"], 34, 760, "SemiBold") + 40
    text_h = text_hoehe(s["text"], 38, 900)
    hoehe = 56 + 36 + titel.hoehe + 30 + text_h + (46 + move_h if move_h else 0)
    platz = UNTEN - OBEN - 60
    if hoehe > platz:
        raise ValueError(f"Info-Folie zu voll ({hoehe} statt {platz}), bitte kürzen: {s['titel']}")
    y = OBEN + (platz - hoehe) // 2
    y = label(d, s["label"], y) + 36
    y = titel.zeichnen(d, y) + 30
    y = fliesstext(d, s["text"], y, 38, breite=900)
    if move_h:
        y += 46
        d.rectangle((110, y, W - 110, y + move_h), fill=GELB)
        d.text((W / 2, y + 34), s.get("move_titel", "Dein Move:"), font=poppins("ExtraBold", 32),
               fill=SCHWARZ, anchor="ma")
        fliesstext(d, s["move"], y + 34 + 56, 34, SCHWARZ, "SemiBold", 760)
    if s.get("quelle"):
        fliesstext(d, "Quelle: " + s["quelle"], 1195, 24, GRAU)
    return bild, WEISS


def folie_casting(s):
    """Ein Inserat: Label, Titel und Tabelle; Zeilen mit "gelb" werden hervorgehoben."""
    bild, d = flaeche()
    titel = Titel(s["titel"], 74, 920, 280)
    zeilen = []
    for zeile in s["zeilen"]:
        gelb = len(zeile) > 2 and bool(zeile[2])
        schrift = poppins("Bold" if gelb else "Medium", 38)
        teile = umbruch(zeile[1], schrift, 610)
        zeilen.append((zeile[0], teile, schrift, gelb, len(teile) * 54 + 40))
    hoehe = 56 + 36 + titel.hoehe + 36 + sum(z[4] for z in zeilen)
    platz = UNTEN - OBEN - 60
    if hoehe > platz:
        raise ValueError(f"Casting-Folie zu voll ({hoehe} statt {platz}), bitte kürzen: {s['titel']}")
    y = OBEN + (platz - hoehe) // 2
    y = label(d, s["label"], y) + 36
    y = titel.zeichnen(d, y) + 36
    for name, teile, schrift, gelb, h in zeilen:
        d.line((90, y, W - 90, y), fill=(70, 70, 70), width=2)
        d.text((90, y + 24), name, font=poppins("SemiBold", 30), fill=GRAU)
        for i, teil in enumerate(teile):
            d.text((370, y + 18 + i * 54), teil, font=schrift, fill=GELB if gelb else WEISS)
        y += h
    if s.get("quelle"):
        fliesstext(d, s["quelle"], 1195, 24, GRAU)
    return bild, WEISS


def folie_cta(s, song):
    bild, d = flaeche()
    zeile1, zeile2 = s.get("cta_zeilen") or CTA[s.get("cta", "folgen")]
    zielgruppe = s.get("zielgruppe", ZIELGRUPPE)
    ziel_groesse = 29 if len(zielgruppe) < 90 else 25
    titel = Titel(s["titel"], 68, 920, 250)
    mitmach_h = text_hoehe(s["mitmach"], 36, 880, "SemiBold")
    rest = (63 + 34 + titel.hoehe + 30 + 34 + mitmach_h + 20 + 150 + 30
            + text_hoehe(zielgruppe, ziel_groesse, 920))
    ende = 1185 if song else UNTEN
    kreis_px = min(290, ende - 130 - rest)  # langer Zielgruppen-Satz: Foto wird kleiner
    if kreis_px < 170:
        raise ValueError("Schlussfolie zu voll, bitte Titel oder Mitmach-Zeile kürzen")
    hoehe = rest + kreis_px
    y = 130 + (ende - 130 - hoehe) // 2
    y = label(d, s["label"], y, 36) + 34
    y = titel.zeichnen(d, y) + 30
    bild_foto = foto_laden(s["foto"])
    cx, cy, groesse = s.get("gesicht", [0.5, 0.21, 0.56])  # Mitte x/y und Größe, relativ
    r = bild_foto.width * groesse / 2
    mitte_x = min(max(bild_foto.width * cx, r), bild_foto.width - r)
    mitte_y = min(max(bild_foto.height * cy, r), bild_foto.height - r)
    kreis = bild_foto.crop(tuple(round(v) for v in (mitte_x - r, mitte_y - r, mitte_x + r, mitte_y + r)))
    kreis = kreis.resize((kreis_px, kreis_px), Image.LANCZOS)
    maske = Image.new("L", (1160, 1160))
    ImageDraw.Draw(maske).ellipse((0, 0, 1159, 1159), fill=255)
    x = (W - kreis_px) // 2
    d.ellipse((x - 7, y - 7, x + kreis_px + 7, y + kreis_px + 7), fill=GELB)
    bild.paste(kreis, (x, y), maske.resize((kreis_px, kreis_px), Image.LANCZOS))
    y += kreis_px + 34
    y = fliesstext(d, s["mitmach"], y, 36, gewicht="SemiBold") + 20
    d.rectangle((130, y, W - 130, y + 150), fill=GELB)
    d.text((W / 2, y + 56), zeile1, font=poppins("ExtraBold", 56), fill=SCHWARZ, anchor="mm")
    d.text((W / 2, y + 113), zeile2, font=poppins("SemiBold", 30), fill=SCHWARZ, anchor="mm")
    fliesstext(d, zielgruppe, y + 180, ziel_groesse, breite=920)
    if song:
        fliesstext(d, SONG_ZEILE, 1205, 20, (150, 150, 150))
    return bild, WEISS


def start_gelb(s):
    """Startfolie Gelb: schwarze Schrift oben, darunter ein Foto von Alex."""
    bild, d = flaeche(GELB)
    titel = Titel(s["titel"], 112, 940, 220 if s.get("kasten") else 430)
    y = label(d, s["label"], 140, 44, SCHWARZ, GELB) + 26 if s.get("label") else 150
    y = titel.zeichnen(d, y, SCHWARZ, SCHWARZ)
    if s.get("text"):
        y = fliesstext(d, s["text"], y + 14, 36, SCHWARZ, "SemiBold", 940)
    oben = int(y + 34)
    unten = UNTEN
    if s.get("kasten"):  # [groß, klein]: schwarzer Kasten für den CTA
        unten = UNTEN - 170 - 24
        d.rectangle((70, UNTEN - 170, W - 70, UNTEN), fill=SCHWARZ)
        d.text((W / 2, UNTEN - 104), s["kasten"][0], font=poppins("ExtraBold", 78), fill=GELB, anchor="mm")
        d.text((W / 2, UNTEN - 39), s["kasten"][1], font=poppins("SemiBold", 36), fill=WEISS, anchor="mm")
    b, h = W - 140, unten - oben
    if h < 330:
        raise ValueError(f"Gelbe Startfolie zu voll (Foto nur {h} px hoch), bitte kürzen: {s['titel']}")
    foto = foto_laden(s["foto"])
    f = max(b / foto.width, h / foto.height) * s.get("zoom", 1.0)
    foto = foto.resize((round(foto.width * f), round(foto.height * f)), Image.LANCZOS)
    x0 = int((foto.width - b) * s.get("fx", 0.5))
    y0 = int((foto.height - h) * s.get("fy", 0.0))
    bild.paste(foto.crop((x0, y0, x0 + b, y0 + h)), (70, oben))
    return bild, SCHWARZ


def start_bild(s):
    """Startfolie Foto: helles Bild ohne dunklen Verlauf, kurzer Titel im gelben Streifen."""
    bild = foto_voll(s, 1)
    d = ImageDraw.Draw(bild)
    titel = Titel(s["titel"], 76, 880, 290)
    hoehe = titel.hoehe + 56
    y = UNTEN - hoehe
    d.rectangle((70, y, W - 70, UNTEN), fill=GELB)
    titel.zeichnen(d, y + 20, SCHWARZ, SCHWARZ)
    label(d, s["label"], y - 66, 38, SCHWARZ, GELB)
    return bild, WEISS


STARTS = {"schwarz": lambda s: folie_foto(s, True), "gelb": start_gelb, "foto": start_bild}


def bauen(folie, n, gesamt, song):
    arten = {
        "start": lambda s: STARTS[s.get("stil", "schwarz")](s),
        "foto": folie_foto,
        "text": folie_text,
        "zahl": folie_zahl,
        "info": folie_info,
        "casting": folie_casting,
        "schluss": lambda s: folie_cta(s, song),
    }
    if folie["art"] not in arten:
        raise ValueError(f"Unbekannte Art „{folie['art']}“, erlaubt: {', '.join(arten)}")
    bild, farbe = arten[folie["art"]](folie)
    rahmentext(ImageDraw.Draw(bild), n, gesamt, farbe)
    return bild


def video(jpg, mp4, song, start):
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-loop", "1", "-t", "6", "-i", str(jpg),
         "-ss", str(start), "-t", "6", "-i", str(song),
         "-af", "afade=t=in:d=0.02,afade=t=out:st=5.98:d=0.02",
         "-vf", "setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-r", "30",
         "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-t", "6",
         "-map_metadata", "-1", "-movflags", "+faststart", str(mp4)], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folien")
    ap.add_argument("ausgabe")
    ap.add_argument("--song")
    ap.add_argument("--start", type=float, default=0)
    a = ap.parse_args()
    folien = json.loads(Path(a.folien).read_text(encoding="utf-8"))
    if not 2 <= len(folien) <= 10:
        sys.exit("Ein Karussell braucht 2 bis 10 Folien.")
    schriften_laden()
    aus = Path(a.ausgabe)
    aus.mkdir(parents=True, exist_ok=True)
    bilder = []
    for n, folie in enumerate(folien, 1):
        bild = bauen(folie, n, len(folien), bool(a.song))
        jpg = aus / f"folie{n:02d}.jpg"
        bild.save(jpg, quality=92)
        if a.song:
            video(jpg, jpg.with_suffix(".mp4"), a.song, a.start + 6 * (n - 1))
        bilder.append(bild)
    reihen = (len(bilder) + 3) // 4
    bogen = Image.new("RGB", (4 * 400, reihen * 495), (40, 40, 40))
    for i, bild in enumerate(bilder):
        bogen.paste(bild.resize((384, 480), Image.LANCZOS), (i % 4 * 400 + 8, i // 4 * 495 + 8))
    bogen.save(aus / "vorschau.jpg", quality=90)
    print(f"{len(bilder)} Folien fertig: {aus}")


if __name__ == "__main__":
    main()
