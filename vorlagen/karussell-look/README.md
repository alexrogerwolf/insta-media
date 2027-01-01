# Karussell-Look „Echt oder KI?“

Vorlage für alle neuen Karussells (Alexander, 23.12.2026: „behalte das auf jeden Fall bei“).
Ob sie gilt, steht im Posting-Plan unter „Karussell-Look“ (Schalter NEU/ALT).

    pip install pillow            # falls nicht vorhanden, dazu ffmpeg
    python3 vorlagen/karussell-look/karussell.py folien.json posts/<ordner> --song "<Song>.mp3" --start <Sekunde>

Erzeugt folie01.jpg …, folie01.mp4 … (6 s, Song läuft durch) und vorschau.jpg. Die Vorschau immer ansehen und danach nicht mit einchecken.

## folien.json
Liste mit 2 bis 10 Folien, siehe beispiel.json (die Texte dort sind nur Platzhalter, nicht posten).
`*Wort*` = gelb und kursiv, `|` = fester Zeilenumbruch. Sonst bricht die Vorlage selbst um.

| art | Felder | wofür |
|---|---|---|
| start | foto, label, titel, text?, stil?, kasten? | Startfolie, Label = Name des Formats. `stil`: schwarz (Standard, Foto mit dunklem Verlauf), gelb (gelber Grund, schwarze Schrift, Foto darunter) oder foto (helles Bild, kurzer Titel im gelben Streifen). `kasten` = [groß, klein], nur bei gelb |
| foto | foto, titel, label?, text? | Aussage auf Foto |
| text | titel, label?, text?, gelb? | Aussage auf Schwarz oder Gelb |
| zahl | zahl, titel, text?, quelle?, gelb? | eine große Zahl mit Quelle |
| info | label, titel, text, move?, move_titel?, quelle? | eine Neuerung im Radar; `move` nur, wenn die Folie den einen Tipp tragen darf |
| casting | label, titel, zeilen, quelle? | ein Inserat, Zeilen = [Name, Wert, gelb?] |
| schluss | foto, label, titel, mitmach, cta, zielgruppe? | cta = folgen, call oder masterclass; `cta_zeilen` = [groß, klein] für einen eigenen Text im gelben Kasten |

Foto-Feineinstellung: `fx`, `fy` (0 bis 1, Ausschnitt), `zoom`; auf der Schlussfolie `gesicht` = [Mitte x, Mitte y, Größe], relativ zum Foto. Fotos liegen in fotos/pool/, Regeln in fotos/pool/README.md.

## Gestaltung
- Startfolie immer mit Foto von Alex, `stil` im Wechsel laut Posting-Plan „Startbilder im Wechsel“. Danach Schwarz, Gelb und Foto abwechseln, höchstens eine oder zwei gelbe Folien.
- Startfolie und Aussagen in GROSSBUCHSTABEN, Sätze auf Fotos und Info-Folien normal. Pro Titel ein Akzent.
- Wenig Text. Meldet die Vorlage „zu voll“, Text kürzen.
- Text nie über dem Gesicht, das in der Vorschau prüfen.
