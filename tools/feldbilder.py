#!/usr/bin/env python3
"""Bilder der Schlachtfelder für die Auswahl vor der Partie: python3 -I tools/feldbilder.py <ordner footmen>
Schneidet die gemalten Bilder aus karten/heimat/ auf 28:11 und legt sie als eine Datei ab (game/assets/ui/felder.webp, 2 Spalten, 4 Zeilen).
Die Reihenfolge ist die von FELDER in game/js/ui/texts.js."""
import os, sys
from PIL import Image
F, B, H = sys.argv[1], 1120, 440
# Datei und obere Kante des Ausschnitts (Anteil des Überstands: 0 oben, 1 unten) oder links, oben, Breite.
# Beim Sonnenuhr-Bild ist der Ausschnitt so eng, weil am Rand des Gemäldes Zahnräder stehen, und die sind im Spiel tabu
L = [('bilder/v3/schlacht-sonnenuhr-v5.png', (270, 100, 1200)), ('karten/heimat/seite/1-menschen-schwingen.jpg', .12), ('karten/heimat/seite/2-orcs-amboss.jpg', .15), ('karten/heimat/seite/3-elfen-hirsch.jpg', .3),
     ('karten/heimat/seite/4-untote-glocke.jpg', .15), ('karten/heimat/seite/6-meervolk-hafen.jpg', .1), ('karten/heimat/seite/5-karawane-wandernder-berg.jpg', .55), ('karten/heimat/seite/7-duenenfang-kiefer.jpg', .2)]
bogen = Image.new('RGB', (2 * B, 4 * H))
for i, (p, o) in enumerate(L):
    b = Image.open(os.path.join(F, p)).convert('RGB'); (x, y, w) = o if isinstance(o, tuple) else (0, round((b.height - b.width * H / B) * o), b.width)
    bogen.paste(b.crop((x, y, x + w, y + round(w * H / B))).resize((B, H), Image.LANCZOS), (i % 2 * B, i // 2 * H))
z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/assets/ui/felder.webp'); bogen.save(z, quality=80, method=6); print(os.path.getsize(z), 'Bytes')
