# Licht und Schatten auf dem Wasser, dazu die letzten Punkte vor dem Einschalten der Flut
Patch gegen quellstand-28: `patch -p1 < licht-wasser-fuer-stand-28.patch` im Ordner, der `game/` enthält. Lässt sich vor und nach `figuren-licht/figuren-licht.patch` anwenden (beides trocken geprüft). `match.flut.an` bleibt unverändert auf false.

**Berichtigt am 24.12. nach 16:20 Berliner Zeit:** Die erste Fassung startete unter Windows nicht (Direct3D X4532: `textureLod` auf einer Schattenkarte geht im Vertexshader nicht). Jetzt steht an allen zehn Stellen `texture`. Wer die Fassung von 15:45 eingebaut hat, tauscht das in `flut/bild.js` und `arena/hafen.js`.

## Was sich ändert
- Flut (`render/flut/bild.js`, `flut/index.js`, `view.js`): Schatten von Bäumen, Häusern und Wasserbergen auf dem Wasser, Licht durch den Kamm, Tiefenfarbe, Spiegelung, Glanzpunkte, beleuchteter Schaum. Alles Licht wird je Ecke gerechnet, drei Bildzugriffe je Bildpunkt sind dafür weggefallen. Im Flutfilm reicht die Schattenkarte über die ganze Karte.
- Hafenfluss (`arena/hafen.js`): Schatten, Wellen, Glanz, tiefere Farbe, beleuchteter Schaum. Außerdem lag auf dem Hafen immer ein großer Schatten in der Mitte, den nichts warf: die verborgene Krebsschere steckte im festen Schattennetz der Arena.
- Grüner Kasten bei Sekunde 62 (`vfx/combat.js`, `umwelt/index.js`): das war die Lichtsäule eines Heldentods. Wen die Flut holt, der bekommt keine Todeswirkung mehr.
- Todesliste (`ui/hud.js`, `texte/de.js`, `texte/en.js`): „Die Flut“ / “The Flood” statt „Der Turm“.
- Klick, der den Film überspringt (`main.js`): die Bedienoberfläche erscheint zwei Bilder nach dem Kamerasprung.

## Geprüft (ohne Grafikkarte)
Sonnenuhr High bei 62, 63, 67 und 76 s, alt und neu aus derselben Seite; Hafenfluss bei 1,2, 4 und 6,5 s; Flut auf dem Hafen bei 62 und 67 s (vor der letzten Änderung am Wasser); Klick zum Überspringen; keine Shaderfehler; keine zusätzlichen Programme beim Hafen.
Reine Wasserfläche in 2918 x 1642 in Software: alt 3323/3302 ms, neu 3176/3214 ms, also rund 4 % weniger. Die Arbeit je Ecke steigt dabei (493 auf 614 ms bei winzigem Bild); ob das auf der RX 5700 XT genauso ausgeht, zeigt erst die Messung.

## Offen, bitte auf dem PC messen
1. `?flut=60`, 4K High, 0,76: Film mit Welle, 67 bis 72 s, Ablaufen, Film übersprungen, nah herangezoomt. Vergleich: 15,6 / 16,1 / 13,8 / 12,2 / 11,6 ms.
2. Lücke beim Klick (vorher 50 bis 83 ms).
3. Hafenfluss: `karten/hafen/messen/hafen-messen.js`.
4. Windows, Firefox: Konsole auf Shaderfehler prüfen.
Schalter zum Messen: `__fw.view.flut.schatten = false` (keine Schattenkarte auf dem Wasser), `__fw.view.flut.weit = false` (Schattenkarte im Film nur um die Kamera).

Bilder vorher/nachher: `bilder/`.
