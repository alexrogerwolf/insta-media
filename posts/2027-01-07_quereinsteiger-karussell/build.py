# -*- coding: utf-8 -*-
"""
Bearbeitbare Quelle: Karussell "Quereinsteiger ohne Schauspielstudium" (8 Folien, 1080x1350)
Get the Job – @alexrogerwolf. Nur echte Fotos von Alexander (keine KI-Bilder).

Texte ändern: unten in SLIDES. *Wort* = gelb. "|" = neue Zeile.
Neu bauen:  python3 build.py   (braucht Pillow, ffmpeg, Poppins + Anton, song.mp3 optional)
Ergebnis:   folie01.jpg … folie08.jpg  +  folie01.mp4 … folie08.mp4 (je 6 s, Musik, erstes Bild sofort sichtbar)
"""
import os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = os.path.join(HERE, "..", "..", "fotos", "pool")
SONG = os.environ.get("SONG", os.path.join(HERE, "song.mp3"))   # einer von Alexanders Songs
SONG_START = float(os.environ.get("SONG_START", "199"))        # starke Stelle im Song (Sekunde)

W, H = 1080, 1350
YEL, WHITE, GREY, BLACK = (255, 230, 0), (255, 255, 255), (170, 170, 170), (8, 8, 8)
GF = "/usr/share/fonts/truetype/google-fonts/"
POP_B, POP_M, POP_R = GF + "Poppins-Bold.ttf", GF + "Poppins-Medium.ttf", GF + "Poppins-Regular.ttf"
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
SONG_CREDIT = "Songwriting: Alexander Roger Wolf"

# ---------------------------------------------------------------- TEXTE
SLIDES = [
    dict(layout="poster", photo="sakko-studio-knopf.jpg", kicker="QUEREINSTEIGER",
         head="Kein Schauspielstudium.|*Über 200 Produktionen.*",
         sub="Was dir angeblich fehlt – und was *wirklich* zählt."),
    dict(layout="text", kicker="DU KENNST DAS",
         head="Du siehst einen Werbespot|und denkst:|*„Das könnte ich auch.“*",
         sub="Zwei Sekunden später:|„Aber ich hab das ja nie gelernt.“"),
    dict(layout="quote", kicker="DIE MEISTEN DENKEN",
         head="Ohne Ausbildung brauch|ich mich gar nicht erst|zu *bewerben*.",
         sub="Also bewerben sie sich nicht. Jahrelang."),
    dict(layout="photo_top", photo="nahaufnahme-augen.jpg", kicker="MEINE ERFAHRUNG",
         head="IN DER WERBUNG|ZÄHLT DEIN *TYP*.|NICHT DEIN ZEUGNIS."),
    dict(layout="poster", photo="brille-arme.jpg", kicker="MEIN WEG",
         head="Ich bin|*Diplom-Informatiker.*",
         sub="Kein Schauspielstudium. Lange hab ich alles allein probiert.|Erst als ich auf Leute mit Plan gehört hab, ging's los."),
    dict(layout="note",
         head="Dein Leben vor der Kamera|ist kein Nachteil.|*Es ist dein Typ.*",
         sub="Lehrerin, Handwerker, Mama von drei Kindern –|die Werbung braucht echte Gesichter."),
    dict(layout="fullphoto", photo="sakko-hand-vorn.jpg",
         head="DU BRAUCHST|KEIN ZEUGNIS.|DU BRAUCHST|EINEN *PLAN.*",
         sub="Wie der aussieht, zeig ich dir hier im Feed."),
    dict(layout="cta", photo="sakko-zeigt.jpg", kicker="UND JETZT DU",
         head="Fang an, *bevor*|du dich bereit fühlst.",
         target="Für Best Ager, Werbegesichter, UGC-Creator, Models & Actors",
         box1="FOLG MIR", box2="für mehr Jobs vor der Kamera",
         mitmach="Schick das an jemanden, der immer sagt: „Ich hab das nie gelernt.“"),
]
# ----------------------------------------------------------------------

def F(path, size): return ImageFont.truetype(path, size)

def segs(line):
    """'a *b* c' -> [(text, yellow?)]"""
    out = []
    for i, part in enumerate(re.split(r"\*", line)):
        if part: out.append((part, i % 2 == 1))
    return out

def line_w(d, line, font):
    return sum(d.textlength(t, font=font) for t, _ in segs(line))

def draw_lines(d, lines, font, y, x=None, align="center", base=WHITE, hi=YEL, gap=1.15, maxw=880):
    for line in lines:
        f = font
        while line_w(d, line, f) > maxw and f.size > 20:
            f = F(f.path, f.size - 2)
        w = line_w(d, line, f)
        cx = (W - w) / 2 if align == "center" else x
        for t, yel in segs(line):
            d.text((cx, y), t, font=f, fill=hi if yel else base)
            cx += d.textlength(t, font=f)
        y += int(f.size * gap)
    return y

def bg_poster():
    im = Image.new("RGB", (W, H), BLACK)
    glow = Image.new("RGB", (W, H), BLACK)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-400, 800, 500, 1700), fill=(90, 70, 0))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    im = Image.blend(im, glow, 0.85)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 40, W - 40, H - 40), outline=YEL, width=6)
    d.rectangle((58, 58, W - 58, H - 58), outline=(60, 60, 60), width=2)
    return im, d

def chrome(d, n, total, credit=False, dark=False):
    d.text((100, 102), "GET THE JOB", font=F(POP_B, 28), fill=BLACK if dark else YEL)
    t = f"{n}/{total}"
    f = F(POP_R, 28)
    d.text((W - 100 - d.textlength(t, font=f), 102), t, font=f, fill=(60, 60, 60) if dark else GREY)
    d.text((100, 1222), "@alexrogerwolf", font=F(POP_M, 28), fill=(40, 40, 40) if dark else (200, 200, 200))
    if credit:
        f = F(POP_R, 20)
        d.text(((W - d.textlength(SONG_CREDIT, font=f)) / 2, 1180), SONG_CREDIT, font=f,
               fill=(60, 60, 60) if dark else (150, 150, 150))

def kicker(d, text, y, inv=False):
    f = F(POP_B, 32)
    w = d.textlength(text, font=f)
    x = (W - w) / 2
    d.rectangle((x - 24, y, x + w + 24, y + 58), fill=BLACK if inv else YEL)
    d.text((x, y + 8), text, font=f, fill=YEL if inv else BLACK)
    return y + 58

def photo(name):
    return Image.open(os.path.join(POOL, name)).convert("RGB")

def framed(im, ph, box_w, box_h, cx, y):
    p = ph.copy()
    r = max(box_w / p.width, box_h / p.height)
    p = p.resize((int(p.width * r), int(p.height * r)), Image.LANCZOS)
    l, t = (p.width - box_w) // 2, max(0, int((p.height - box_h) * 0.15))
    p = p.crop((l, t, l + box_w, t + box_h))
    x = int(cx - box_w / 2)
    ImageDraw.Draw(im).rectangle((x - 7, y - 7, x + box_w + 7, y + box_h + 7), fill=YEL)
    im.paste(p, (x, y))

def cover(ph, w, h, top_bias=0.2):
    r = max(w / ph.width, h / ph.height)
    p = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
    l, t = (p.width - w) // 2, int((p.height - h) * top_bias)
    return p.crop((l, t, l + w, t + h))

def render(s, n, total):
    lay = s["layout"]
    if lay == "poster":
        im, d = bg_poster(); chrome(d, n, total)
        y = kicker(d, s["kicker"], 170) + 50
        y = draw_lines(d, s["head"].split("|"), F(POP_B, 78), y, gap=1.18) + 10
        d.rectangle((W / 2 - 60, y, W / 2 + 60, y + 8), fill=YEL)
        y = draw_lines(d, s["sub"].split("|"), F(POP_M, 34), y + 34, gap=1.4, maxw=900) + 30
        framed(im, photo(s["photo"]), 470, 1170 - y, W / 2, y)
    elif lay == "text":
        im, d = bg_poster(); chrome(d, n, total)
        y = kicker(d, s["kicker"], 300) + 90
        y = draw_lines(d, s["head"].split("|"), F(POP_B, 70), y, gap=1.25) + 70
        draw_lines(d, s["sub"].split("|"), F(POP_M, 42), y, base=(215, 215, 215), gap=1.4)
    elif lay == "quote":
        im = Image.new("RGB", (W, H), (18, 18, 18)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 22, H), fill=YEL)
        chrome(d, n, total)
        d.text((100, 230), s["kicker"], font=F(POP_B, 36), fill=YEL)
        d.text((80, 270), "„", font=F(POP_B, 300), fill=YEL)
        y = draw_lines(d, s["head"].split("|"), F(POP_B, 70), 660, x=100, align="left", gap=1.25)
        d.rectangle((100, y + 40, 260, y + 48), fill=YEL)
        draw_lines(d, s["sub"].split("|"), F(POP_M, 42), y + 90, x=100, align="left", base=(200, 200, 200))
    elif lay == "photo_top":
        im = Image.new("RGB", (W, H), BLACK); d = ImageDraw.Draw(im)
        im.paste(cover(photo(s["photo"]), W, 620, 0.3), (0, 0))
        fade = Image.linear_gradient("L").resize((W, 220))
        im.paste(Image.new("RGB", (W, 220), BLACK), (0, 400), fade)
        d = ImageDraw.Draw(im)
        t = f"{n}/{total}"; d.text((W - 100 - d.textlength(t, font=F(POP_R, 28)), 60), t, font=F(POP_R, 28), fill=WHITE)
        y = kicker(d, s["kicker"], 660) + 50
        draw_lines(d, s["head"].split("|"), F(ANTON, 112), y, gap=1.1, maxw=860)
        d.text((100, 1222), "@alexrogerwolf", font=F(POP_M, 28), fill=(200, 200, 200))
        d.text((W - 100 - d.textlength("GET THE JOB", font=F(POP_B, 28)), 1222), "GET THE JOB", font=F(POP_B, 28), fill=YEL)
    elif lay == "note":
        im = Image.new("RGB", (W, H), YEL); d = ImageDraw.Draw(im)
        for yy in range(260, 1150, 90):
            d.line((90, yy, W - 90, yy), fill=(230, 205, 0), width=2)
        chrome(d, n, total, dark=True)
        y = draw_lines(d, s["head"].split("|"), F(POP_B, 74), 380, x=100, align="left", base=BLACK, hi=WHITE, gap=1.25)
        hl = s["head"].split("|")
        # gelbes Hervorheben auf Gelb: letzte Zeile schwarz hinterlegt
        last = hl[-1].replace("*", "")
        f = F(POP_B, 74); lw = d.textlength(last, font=f)
        ly = y - int(74 * 1.25)
        d.rectangle((90, ly - 6, 110 + lw, ly + 96), fill=BLACK)
        d.text((100, ly), last, font=f, fill=YEL)
        draw_lines(d, s["sub"].split("|"), F(POP_M, 40), y + 70, x=100, align="left", base=(40, 40, 40), gap=1.4)
    elif lay == "fullphoto":
        im = cover(photo(s["photo"]), W, H, 0.1)
        sh = Image.linear_gradient("L").resize((W, 760))
        im.paste(Image.new("RGB", (W, 760), BLACK), (0, H - 760), sh)
        d = ImageDraw.Draw(im)
        t = f"{n}/{total}"; d.text((W - 100 - d.textlength(t, font=F(POP_R, 28)), 60), t, font=F(POP_R, 28), fill=WHITE)
        y = 640
        f = F(ANTON, 118)
        for line in s["head"].split("|"):
            for txt, yel in segs(line):
                pass
            plain = line.replace("*", "")
            if "*" in line:
                lw = d.textlength(plain, font=f)
                d.rectangle((60, y + 8, 100 + lw, y + 140), fill=YEL)
                d.text((80, y), plain, font=f, fill=BLACK)
            else:
                d.text((80, y), plain, font=f, fill=WHITE)
            y += 132
        d.text((80, y + 30), s["sub"], font=F(POP_M, 36), fill=(230, 230, 230))
        d.text((80, 1250), "GET THE JOB  ·  @alexrogerwolf", font=F(POP_B, 26), fill=YEL)
    elif lay == "cta":
        im, d = bg_poster(); chrome(d, n, total, credit=True)
        y = kicker(d, s["kicker"], 150) + 40
        y = draw_lines(d, s["head"].split("|"), F(POP_B, 66), y, gap=1.15) + 20
        framed(im, photo(s["photo"]), 300, 340, W / 2, y)
        y += 340 + 40
        y = draw_lines(d, [s["target"]], F(POP_B, 32), y) + 18
        d.rectangle((170, y, W - 170, y + 150), fill=YEL)
        f1, f2 = F(POP_B, 62), F(POP_B, 34)
        d.text(((W - d.textlength(s["box1"], font=f1)) / 2, y + 12), s["box1"], font=f1, fill=BLACK)
        d.text(((W - d.textlength(s["box2"], font=f2)) / 2, y + 92), s["box2"], font=f2, fill=BLACK)
        draw_lines(d, [s["mitmach"]], F(POP_M, 30), y + 185, maxw=880)
    return im

def to_mp4(jpg, mp4, n):
    start = SONG_START + (n - 1) * 6
    vf = ("scale=1188:1485,zoompan=z='min(1+0.0004*on,1.07)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          ":d=180:s=1080x1350:fps=30,setsar=1,format=yuv420p")
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-loop", "1", "-i", jpg]
    if os.path.exists(SONG):
        cmd += ["-ss", str(start), "-t", "6", "-i", SONG,
                "-af", "afade=t=in:st=0:d=0.15,afade=t=out:st=5.7:d=0.3", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-vf", vf, "-t", "6", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-movflags", "+faststart", "-shortest", mp4]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    only_jpg = "--nur-bilder" in sys.argv
    for i, s in enumerate(SLIDES, 1):
        jpg = os.path.join(HERE, f"folie{i:02d}.jpg")
        render(s, i, len(SLIDES)).save(jpg, quality=92)
        if not only_jpg:
            to_mp4(jpg, os.path.join(HERE, f"folie{i:02d}.mp4"), i)
        print("ok", jpg)
