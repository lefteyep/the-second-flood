# The Sleepless Stag (Silentwing), gemalte Fassung
Stand 24.12.2026, Regel geprüft auf quellstand-10, gemalte Fassung auf quellstand-13 (alle drei Karten nacheinander eingebaut, tests/sim 26 von 26; ebenso auf quellstand-14-zwischen, 39 von 39; Prüfsumme ohne Karte gleich dem unveränderten Stand). Vorlage: ../heimat/3-elfen-hirsch.png, Plan: ../heimat/konzept.md („Nachtregel der Elfenkarte“). Bilder: bilder/vorher-nachher.jpg (fünf Momente, grau und gemalt); graue Fassung: bilder/uebersicht.jpg (Tag, Nacht, Nacht in der Spielkamera).

## Einbau (im Hauptordner des Spiels, nach karten/amboss/ und karten/hafen/)
1. `neu/` über das Spiel kopieren (sim/nacht.js, render/arena/hirsch.js, render/arena/hirschform.js, render/arena/hof.js, ui/karte-hirsch.js).
2. `python3 einbau_regel.py`, `python3 einbau_bild.py`, `python3 einbau_karte.py`. Jedes prüft alle Stellen und schreibt nichts, wenn eine nicht passt.
3. Aufruf: `index.html?karte=hirsch`. Fest an: `match.nacht.an: true` in data/browser_tuning.json. Ohne beides bleibt das Spiel bitgleich (Zustand nach 700 s verglichen).
tests/sim auf quellstand-10 mit allen drei Karten: alle bestanden.

## Regel (js/sim/nacht.js)
Offener Hof ohne Schlucht und Brücke. Nach 170 s, dann alle 170 s: 10 s Dämmerung, 20 s Nacht. Nachts sieht ein Team Gegner nur, wenn eine eigene Einheit auf 8 m heran ist (Kaserne 12 m). Zwei Kreise Mondlicht (Radius 11,5 m) wandern gegenüber über den Hof: Wer darin steht, ist für alle sichtbar und wird von Schützen aus 1,5-facher Entfernung getroffen. Flächenzauber treffen auch Ungesehene, Kasernen sieht man immer. Computergegner kennen nachts nur, was ihr Team sieht. Die große Flut geht vor (3 Partien mit erzwungener Flut durchgespielt, eine davon mitten in der Nacht).

Computergegner, 240 Partien je Fassung, 3 je Team, vier alte Völker, quellstand-10, Streuung je Volk 2 bis 3,6 Punkte:
| Fassung | Dauer | erste Kaserne | Elfen | Menschen | Orcs | Untote |
|---|---|---|---|---|---|---|
| Hof ohne Nacht | 17,4 min | 8,5 | 18 | 25 | 27 | 30 |
| Nacht 20 s, Reichweite im Mondlicht 1,25 | 17,8 | 8,4 | 17 | 26 | 33 | 25 |
| **Nacht 20 s, Reichweite 1,5 (gilt)** | **17,7** | **8,4** | **20** | **25** | **33** | **23** |
| Nacht 30 s alle 150 s | 17,5 | 8,2 | 19 | 25 | 33 | 24 |

Die drei Nachtfassungen unterscheiden sich nicht sicher voneinander. Elfen liegen auch ohne Nacht nur bei 18 %: Das kommt nicht von der Nacht, sondern von den Werten auf offenem Boden (Hafen: 15 %). Der Ausgleich gehört in die Völkerwerte.

## Bild
Die Nacht ist ein Block im letzten Bilddurchgang (render/bild/bild.js, uNa/uMo/tSi): keine Lichter, keine Schatten, tagsüber ein Vergleich je Bildpunkt. Ungesehene Gegner blenden aus, samt Balken und Effekten. **Das gilt auch für den Zauber Unsichtbarkeit auf allen Karten:** bisher blieben unsichtbare Gegner im 3D-Bild und mit Balken voll zu sehen.
Zeichenaufrufe in der Spielkamera 38 bis 102, in der Übersicht rund 260. hof.js enthält die gemeinsamen Teile für Karten mit offenem Boden.
Falle: „Rasen“ und „Korn“ stellt die Arena je Bild neu ein, `visible = false` wirkt dort nicht; hof.js blendet sie über `layers` aus.

### Gemalte Fassung (Regel unverändert)
- Alle Stoffe werden gerechnet und nutzen die immer geladenen Arenatexturen (kante, quader, balken); keine neuen Bilddateien. Muster und Neigungskachel kommen aus render/arena/hafen.js, der Hafen muss also eingebaut sein.
- Hirsch: glatte Körper, Fell, Behang aus Haar und Moos als Exemplare, Augen schließen sich nachts. Geweih aus Rinde wie Äste mit hängenden Weidenzweigen, kein Rad und kein Kranz.
- Boden: Steinplatten mit Moos in den Fugen, Weidenzweige aus hellem Stein in einer Richtung, wandernder Blätterschatten. Teiche mit Spiegelung, Moosufer, treibenden Blättern, Schilf.
- Nacht: heller als zuvor, weicherer Rand der Mondkreise, blauer Himmel, Nebel über den Teichen. Die Regel rechnet weiter mit Radius 11,5 m; der weiche Rand liegt mittig darauf.
- Teile zum Abschalten: hirsch, dunst, weiden, wasser, nebel, ufer, lichter, blaetter, strahl, nacht.
- Kosten in der Cloud ohne Grafikkarte, grau zu gemalt, nur Richtung: Mitte am Tag etwa 1,14-fach, Mitte bei Nacht 1,1-fach, Teich am Rand 1,6- bis 1,9-fach. Reicht es nicht: zuerst nebel, dann die Blätter und die zweite Welle im Teich.
- Falle: Bei beidseitigen Streifen dreht three.js die Normale der Rückseite um, sie werden dunkel gefleckt; `normal*=faceDirection` hebt das auf.

### Zweite gemalte Fassung: neuer Hirsch (24.12., Bilder: bilder/vorher-nachher-2.jpg, bilder/kopf-nah.jpg, Tonbild: bilder/tonbild.jpg)
- Körper als eigenes Netz (render/arena/hirschform.js, 22.000 Punkte, 44.000 Dreiecke, 860 KB): langer Hals, kurze Schnauze, seitliche Ohren, angewinkelte Läufe. Erzeugt von `skripte/form.py` (Maße) und `skripte/netz.py` (Netz, Strichrichtung, Verschattung; braucht numpy, numba, scikit-image, trimesh, fast-simplification; `python3 netz.py` schreibt hirschform.js in den aktuellen Ordner). `skripte/tonbild.py` zeichnet die Ansichten von der Seite und von vorne.
- Fell: Muster entlang der gebackenen Strichrichtung plus 27.000 feine Strähnen, Moos auf Rücken und an der Brust. Geweih hoch und klar gegabelt, wenige Weidenzweige, Gegenlicht (GEGEN) tags warm, nachts blau. Dunst: Teil `dunst`, einzeln abschaltbar.
- Auftakt: Die Kamerafahrt zu Beginn zeigt auf dieser Karte zuerst den Hirsch und dauert 2,4 s länger (9,6 statt 7,2 s, jede Taste überspringt sie). Bisher war der Hirsch im Spiel nie ganz zu sehen. Einbau in view.js über einbau_bild.py, Kamerapunkte in hirsch.js (`auftakt`).
- Silber im Boden: abgenutzt, mit Lücken, dunkler als vorher.
- Einbau geprüft auf quellstand-13 und quellstand-15-zwischen: 9 von 9 Skripten, tests/sim 26 von 26 und 39 von 39, Prüfsumme ohne Karte gleich dem unveränderten Stand. einbau_bild.py erkennt jetzt auch die weichen Unsichtbaren aus quellstand-15.
- Abendhof-Halle: nur modelle/elfen/abendhof-halle/spiel/einbauen.mjs benutzen (passt zu Stand 9 und 15). Die frühere Kopie hier ist stillgelegt.

## Offen
- PC-Messung bei 4K: `messen/hirsch-messen.js` in die Konsole einfügen (sechs Momente, neu: Auftakt mit dem Hirsch im Bild; Teile einzeln aus). Ablauf in der Cloud geprüft, Zeiten gibt es nur mit Grafikkarte.
- Ton: Ereignis {type:'nacht', state:'warn'|'nacht'|'ende'}, Warnung 10 s, Nacht 20 s.
- Texte: stehen seit 03:50 deutsch und englisch in sprache/
- Neue Völker und zweiter Held sind hier nicht gemessen.

## Nachtrag: Holz am Geweih (24.12.), bilder/geweih-holz-vorher-nachher.jpg
hirsch.js in neu/ ist jetzt die Fassung aus Stand 29 plus eine Zeile: balken_c und balken_n gespiegelt wiederholt. Vorher verschmierte das Holzbild am Geweih jenseits des Bildrands. hirschform.js in neu/ ist älter als die Umstellung auf assets/arena/form und darf nicht kopiert werden.
