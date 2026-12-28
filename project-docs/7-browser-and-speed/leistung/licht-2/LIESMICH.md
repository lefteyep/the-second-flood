# Schatten und Raumlicht günstiger, Paket 2 (für die Version nach 0.8)

Grundlage: **quellstand-28-zwischen**. Einspielen im Hauptordner: `patch -p1 < licht-2.patch`. Geändert: `render/lichtsparen.js`, `render/bild/bild.js`, `render/arena/index.js`, `render/arena/arena-modul.js`, `render/crowd.js` (eine Zeile). Keine Bilder, Figuren oder Regeln.

**Zeiten der Grafikkarte mit diesem Patch sind noch nicht gemessen.** Alles hier ist in der Cloud ohne Grafikkarte gezählt.

**Was zu erwarten ist:** wenig. Nach der Messung vom 24.12. (Gewühl, 4K Hoch, Schärfe 0,76) kostet das Neuzeichnen der Schatten im schweren Bild rund 0,5 ms; `verteilt` nimmt davon etwa die Hälfte weg. Eckenschatten, Strahlen, Wischen und Sammeln kosten zusammen rund 0,6 ms, `ecken` und `dunst` sparen davon höchstens ein paar Hundertstel. `kacheln` ist offen, weil das Ablesen der Schatten dort nicht verlässlich gemessen wurde. Die großen Posten sind Figuren (2,9 ms), Arena (1,5), Hochrechnen (0,9) und Endbild (0,65).

## Warum jedes zweite Bild schwerer war
Alle Figurenschatten entstanden in einem Bild (250.000 bis 550.000 Dreiecke), im nächsten keiner. Wandert die Kamera, kamen im selben Bild feste Schatten dazu. Auf dem PC macht das rund 0,5 ms aus. Die Spitzen von 16 ms erklärt es allein nicht.

## Schalter
Adresse: `?sparlicht=aus` oder eine Liste, z. B. `?sparlicht=verteilt,kacheln`. Im Spiel: `__fw.view.arena.raw.schattenStand().spar.kacheln = false` (alle außer `zellen` wirken sofort).

| Schalter | was | Wirkung (gezählt) | Bild |
|---|---|---|---|
| `verteilt` | Die Schattenkarte hat zwei Hälften, jedes Bild erneuert eine. Die Trennlinie liegt in der Mitte der Figuren. Wandert der Ausschnitt, werden die festen Schatten ein Bild vorher bereitgelegt | Dreiecke je Bild vorher / jetzt: nah 0 und 254.000 / 191.000 und 199.000; normal 0 und 388.000 / 238.000 und 294.000; weit 0 und 551.000 / 308.000 und 347.000 | jeder Schatten so frisch wie vorher: höchstens ein Bild alt |
| `zellen` | grobe Schattennetze der Arena in Feldern von 20 statt 48 m | beim Schwenken etwa 250.000 statt 480.000 feste Dreiecke im Streifen | gleich |
| `kacheln` | je 8 x 8 Punkte der Schattenkarte die geringste Tiefe. Was davor liegt, ist sicher in der Sonne | ohne eine einzige Schattenabfrage: nah 77 %, normal 74 %, weit 42 % der Bildpunkte (vorher mindestens 8 Abfragen, wenn die Fläche zur Sonne zeigt) | gleich (einzelne Punkte 1 bis 2 von 255) |
| `ecken` | keine Eckenschatten tiefer als 7,6 m in der Schlucht, dort zählten sie schon nicht | nur in der Fernsicht | gleich |
| `dunst` | halb so viele Schritte für Sonnenstrahlen, wo der Blick auf dem Boden endet | 7 statt 14 Schritte | höchstens 1 von 255 |

Mehr Arbeit insgesamt: Figuren über der Trennlinie werden in beiden Hälften gezeichnet, zusammen etwa ein Fünftel mehr Schattendreiecke. Das schwerste Bild wird leichter, das Mittel durch `verteilt` allein nicht. Speicher: eine Schattenkarte mehr (18 MB), dafür eine Kopie weniger beim Schwenken.

## Was nicht drin ist
- **Feuerlampen**: unverändert. Im Schnitt erreicht nur knapp eine Lampe jeden Bildpunkt (0,5 bis 0,95), der Rest ist seit dem ersten Schattenpaket übersprungen. Weniger ginge nur sichtbar.
- **Eckenschatten mit weniger Abfragen**: ausprobiert, spart höchstens ein Drittel, ändert aber das Bild. Verworfen.
- **Drehende Brücke**: Schatten entstehen dort weiter in jedem Bild ganz. Verteilt wären die Kanten in jedem zweiten Bild sichtbar versetzt (bis 118 von 255), das hätte geflimmert.

## Geprüft
- Vorher und nachher auf derselben Szene, 1600 x 900: im Mittel 0,003 bis 0,004 von 255 Unterschied, größter Wert 2 (nah, normal) und 6 (weit, 4 Punkte über 2). `bilder/links-vorher-rechts-nachher.jpg`
- Schwenken schnell und langsam, je 16 Bilder gegen vollständig neu gezeichnet: höchstens 7 Punkte über 4 von 255. Zoomen: nur in dem Bild, in dem die Karte ihre Größe wechselt, etwa 250 von 90.000 Punkten (höchstens 18), weil der Wechsel jetzt ein Bild früher oder später fällt.
- Brücke dreht: Vorrat und vollständig neu gezeichnet gleich.
- Ganze Partie auf Stand 28 mit und ohne Patch (24,4 Minuten Spielzeit, 29.300 Bilder): keine Fehler, gleiche Prüfsumme der Regeln. Zwei Shader entstehen erst im Spiel, in beiden Fassungen dieselben.
- Zweite Partie auf derselben Seite: kein Fehler.
- Alle sieben Heimatkarten (Amboss, Hafen, Hirsch, Glocke, Kiefer, Falke, Ochse; 320 x 180, Mitte und Gefecht): keine Shaderfehler, alles an gegen alles aus höchstens 2 von 255, höchstens 13 von 16 Texturen je Shader. Bewegte Teile der Karten (z. B. der schlagende Hammer) standen in der Probe still, bitte auf dem PC mit ansehen.
- Prozessor: `verteilt` kostet je Bild etwa 0,1 ms mehr (0,20 statt 0,09 ms), weil jetzt jedes Bild Schatten zeichnet.

## Messen auf dem PC
Die halbe Karte wird mit `blitFramebuffer` auf einen Teil der Tiefe kopiert. Unter Windows nimmt der Browser dafür einen anderen Weg als für die ganze Karte, darum ist `verteilt` dort als Erstes anzusehen.
`messen/licht-messen.js` in die Konsole einer laufenden Partie einfügen (4K, Hoch, 130 bis 160 Kämpfer). Es schaltet 100 Sekunden lang alles reihum an und aus und druckt eine Tabelle: Mittel, schweres und leichtes Bild von je zweien. Zwei Läufe: Kamera ruhig mitten im Gefecht, dann beim Schwenken. Dazu bitte einmal hinsehen: flimmert beim Schwenken ein Schatten, oder läuft eine senkrechte Linie durch die Schatten in der Bildmitte?
Bringt ein Schalter nichts oder schadet, in `lichtsparen.js` aus der Liste `SPAR` nehmen.

## Für andere Patches
`sun.shadow.map` bleibt dasselbe Objekt und passt immer zu `sun.shadow.matrix`. `sparLicht()` in `materials.js` und der Text des Bausteins `lights_fragment_begin` müssen so bleiben. Jeder beleuchtete Stoff hat eine Textur mehr (`fwKachel`), Grenze sind 16.
