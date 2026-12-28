# The First King (Nightsworn), gemalte Fassung
Stand 24.12.2026, 06:29 UTC. Die Regel ist dieselbe wie in der grauen Fassung, nur das Bild ist neu. Geprüft auf quellstand-13 und quellstand-15-zwischen mit regelpaket-14 (Amboss, Hafen, Hirsch, Glocke nacheinander eingebaut): tests/sim 26 von 26 und 41 von 41, Prüfsumme ohne Karte gleich dem Stand ohne die vier Karten. Vorlage: ../heimat/4-untote-glocke-c.png und -d.png. Bilder: bilder/uebersicht-gemalt.jpg, bilder/vorher-nachher.jpg, bilder/uebersicht-grau.jpg.

## Einbau (im Hauptordner des Spiels, nach regelpaket-14.patch, karten/amboss/, karten/hafen/ und karten/hirsch/)
1. `neu/` über das Spiel kopieren (sim/glocke.js, render/arena/glocke.js, render/arena/koenigform.js, wachsform.js, ui/karte-glocke.js). render/arena/glocke.js holt Muster und Relief aus hafen.js, der Hafen muss also eingebaut sein.
2. `python3 einbau_regel.py`, `python3 einbau_bild.py`, `python3 einbau_karte.py`. Jedes prüft alle Stellen und schreibt nichts, wenn eine nicht passt.
3. Aufruf: `index.html?karte=glocke`. Fest an: `match.glocke.an: true` in data/browser_tuning.json. Ohne beides bleibt das Spiel bitgleich.

## Regel (js/sim/glocke.js)
Grundriss, Wege und Brücken wie auf der Sonnenuhr. Zum ersten Mal nach 180 s, dann alle 180 s schlägt die Mitternachtsglocke zwölfmal, einmal je Sekunde. Mit dem zwölften Schlag öffnet der König die Augen: Wer dann die meisten Kämpfer in der Mitte hat (mindestens vier, Radius 14 m), für den stehen die letzten zwölf Soldaten wieder auf, die seit dem letzten Läuten auf dem Deckel gefallen sind (Radius 20 m, gleich aus welchem Team, kein Belagerungsgerät). Sie kämpfen 30 s mit 60 % Leben. Steht es unentschieden oder ist die Mitte leer, schläft der König weiter und die Toten warten auf das nächste Mal. 10 s nach dem Schlag schwenkt der Deckel mit den Brücken eine Stellung weiter. Während der großen Flut schweigt die Glocke.

Computergegner, 3 je Team, vier alte Völker, quellstand-15-zwischen mit regelpaket-14, Streuung je Volk 3 bis 6 Punkte:
| Fassung | Partien | Dauer | erste Kaserne | Elfen | Menschen | Orcs | Untote | umsonst geläutet |
|---|---|---|---|---|---|---|---|---|
| Sonnenuhr (heute) | 96 | 17,2 min | 8,1 | 26 | 24 | 24 | 26 | |
| Tote für das Team, das die Mitte hält (55 %) | 96 | 16,5 | 8,2 | 26 | 27 | 23 | 24 | 46 % |
| 18 Tote mit 80 % Leben, sonst gleich | 96 | 16,5 | 8,2 | 30 | 28 | 25 | 17 | 46 % |
| **Tote für das Team mit den meisten Kämpfern (gilt)** | 144 | **17,2** | **8,4** | **24** | **31** | **24** | **22** | **14 %** |

Ecken in der geltenden Fassung 21 bis 31 %. Etwa fünf Läuten je Partie. Ein eigener Ausgleich je Volk ist noch nicht eingetragen, Schalter für raceByMap ist `glocke`. Die drei neuen Völker sind hier nicht gemessen.

## Bild (js/render/arena/glocke.js)
Der König liegt im Grab unter dem Feld: Schädel mit Krone im Norden, Rippen im Osten und Westen, die Glocke an Ketten zwischen den unteren Rippen im Süden, darunter sein Mantel. Alles liegt tiefer als die Brücken, darum sieht man es immer aus der 50-Grad-Kamera und es verdeckt nie Einheiten. Die Rippen schwingen gemeinsam nach außen und Süden, nicht strahlenförmig, damit nichts wie ein Rad aussieht.
- Zwölf Kerzen am Rand zählen die Schläge, jeder Schlag läuft als Ring über das Feld, die Glocke schwingt im Takt. Bleiche Flecken zeigen, wer aufstehen wird, danach leuchtet der Boden unter den Auferstandenen.
- Beim Blick brennen die Augen, zwei Strahlen steigen aus dem Grab, und das Licht bricht durch die Fugen des Deckels. Der Ring bei 14 m ist die Grenze der Mitte.
- Die Brücken stehen abwechselnd schräg (Gesicht ganz frei) und gerade: Dann liegt die Nordbrücke über der Nase, die Augen und ihre Strahlen bleiben links und rechts davon sichtbar.
- Körper: 62.500 Punkte, 125.000 Dreiecke, 2,3 MB (koenigform.js), erzeugt von skripte/form.py (Maße, auch Mantel und Wachs) und skripte/netz.py. Je Punkt liegen Verschattung, Eisen, Zahn/Wachs, Augenhöhle, Kerzenschein und Mantel bei. Der Kerzenschein auf den Knochen ist vorgerechnet, es gibt dafür keine Lampen.
- Die Kerzen auf Rippen und Krone stehen in META.kerzen und passen nur zum selben Netz: form.py ändern heißt netz.py neu laufen lassen.
- Elf Rippen je Seite in weichen Bögen, ungleich weit, manche gebrochen, ohne helle Enden am Deckelrand: Wenige dicke Rippen mit hellem Wachs am Rand lasen sich wie Finger. Beim Ändern in form.py darauf achten und mit einem Bild aus der Spielkamera prüfen.
- Wachsvorhänge an der Grabwand: wachsform.js aus skripte/wachs.py, drei Formen zu je 1.500 Dreiecken.
- Nischen und Standbilder in Grabwand und Deckelrand sind gerechnet (Shader, Tiefe folgt dem Blick), kosten also keine Dreiecke.
- Inschrift auf dem Deckel: Je Schlag leuchtet ein Zwölftel auf.
- Mondlicht: Die Karte stellt a.sun und das Himmelslicht kühler, weg() stellt beides zurück.
- Zum Vergleich beim Messen liegt die graue Fassung in grau/ (glocke.js und koenigform.js gegen die gleichnamigen Dateien tauschen).
- Gezählt ohne Grafikkarte, Mitte aus 48 m: Von 459 Zeichenaufrufen und 3,26 Mio. Dreiecken (mit Schatten) gehören 29 Aufrufe und 0,31 Mio. zu dieser Karte. skripte/ton.py zeichnet Tonbilder. Braucht numpy, numba, scikit-image, trimesh, fast-simplification; die Pfade oben in den Skripten anpassen.
- Auftakt: Die Kamerafahrt zeigt zuerst den König, 2,4 s länger als sonst, jede Taste überspringt sie.
- Das Bild hängt nur an sim.time, sim.glocke und sim.bridge. Teile zum Abschalten: koenig, glocke, strahlen, seelen, kerzen.
- Ereignisse für Ton und Meldungen: `{type:'glocke', state:'laeuten'|'blick'|'zu'|'ende'}`. Der Ton der zwölf Schläge fehlt noch; Schlag n fällt auf Beginn + n Sekunden.

## Offen
- Zeit bei 4K auf Paulos PC: messen/glocke-messen.js.
- Die Auferstandenen tragen noch den grünlichen Schimmer, den das Spiel allen Auferstandenen gibt; ein bleicherer Ton nur für diese Karte wäre in render/crowd.js zu machen.

## Nachtrag 24.12., 11:10 UTC: Augen im Blick des Königs
Die Augenhöhlen brannten beim Blick zu reinem Weiß aus. Jetzt: heller Kern tief in der Höhle, nach außen Blau mit ziehenden Schlieren; die Lichtkegel beginnen weich über dem Auge und sind blauer; Punktlicht 180 statt 240. Nur `neu/game/js/render/arena/glocke.js` geändert. Bilder: `bilder/blick-vorher.jpg`, `blick-nachher.jpg`, `blick-nachher-mitte.jpg` (Zwischenstand 24, ohne Grafikkarte gerechnet). Bildzeit auf dem PC danach nicht neu gemessen.
