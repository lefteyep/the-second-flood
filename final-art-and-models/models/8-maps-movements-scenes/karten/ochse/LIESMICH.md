# The Walking Mountain (Bronzehorn), gemalte Fassung
Stand 24.12.2026, 08:32 UTC. Regel und Bild zusammen. Vorlage: ../heimat/5-karawane-wandernder-berg.png. Bilder: bilder/vergleich.jpg (Gemälde, Auftakt, Kopf nah, Warnung), bilder/uebersicht.jpg.

## Einbau (im Hauptordner des Spiels, als letzte Karte: nach Amboss, Hafen, Hirsch, Glocke, Kiefer, Falke)
1. `neu/` über das Spiel kopieren (sim/ochse.js, render/arena/ochse.js, ochsenform.js, ui/karte-ochse.js, Formen und Bilder).
2. `python3 einbau_regel.py`, `python3 einbau_bild.py`, `python3 einbau_karte.py`. Jedes prüft alle Stellen und schreibt nichts, wenn eine nicht passt. Von den anderen Karten braucht sie nur den Hafen.
3. Aufruf: `index.html?karte=ochse`. Fest an: `match.ochse.an: true` in data/browser_tuning.json. Ohne beides bleibt jede Partie gleich.

Geprüft auf quellstand-19-zwischen mit allen sieben Karten nacheinander: alle Skripte eingebaut, tests/sim 41 von 41, Prüfsumme ohne Karte (drei Startwerte, je 450 s) gleich dem unveränderten Stand 19, jede der sieben Karten im Bild gestartet.

## Regel (js/sim/ochse.js)
Offener Bohlenboden ohne Schlucht und Brücke. Nach 160 s, dann alle 160 s strauchelt der Ochse:
- 10 s vorher Warnung: Pfeile auf dem Boden und auf der kleinen Karte zeigen bergab.
- 10 s lang neigt sich der Rücken weg von dem Team, das die Mitte hält; hält sie niemand, geht es reihum. Alle rutschen mit bis zu 4,5 m/s bergab, Helden mit 70 %, bergauf kommt man nur halb voran. 62 m vor der Ecke hört das Rutschen auf, niemand fällt herunter.
- In der großen Flut setzt das Kippen aus.
Ereignisse: `{type:'ochse', state:'warn'|'kippt'|'steht', ecke}`.

Computergegner, 144 Partien, 3 je Team, vier alte Völker, quellstand-16: 18,0 min, erste Kaserne 8,8 min, Ecken 23 bis 26 %, Elfen 17, Menschen 31, Orcs 29, Untote 20 %. Mit Zug 6 statt 4,5: 17,7 min, aber Elfen 14 und Orcs 35 %, deshalb verworfen.

## Bild (js/render/arena/ochse.js)
- Der Spielboden bleibt gerechnet waagerecht. Beim Kippen drehen sich Kamera, Himmel und Steppe um den Blickpunkt, dazu rollen Fässer.
- Auftakt mit eigenem Flug: Der Blitz schlägt nach gut einer Sekunde in die Hornspitze. Atem aus beiden Nüstern.
- Fell: Haarrichtung im Netz gespeichert, Muster längs dazu verwischt, dazu dünne Strähnen. Skripte: skripte/form.py, netz.py, ton.py.
- Alte Eckfelsen und Orc-Steinhaufen der Arena sind hier ausgeblendet, ebenso der alte Himmel.

## Kosten
Gezählt am selben Blick: Auftakt 144 Zeichenaufrufe und 1,87 Mio Dreiecke, Mitte 59 und 3,49 Mio, Rand 81 und 1,32 Mio.
**Nicht gemessen:** Bildzeit bei 4K auf der RX 5700 XT. Dafür messen/ochse-messen.js.

## Offen
- Aus der Spielkamera (50 Grad) sieht man den Ochsen nie ganz, nur im Auftakt und am Rand.
- Abstand zum Gemälde: Platte und Zelte sind im Verhältnis weiter kleiner, die Hornringe gröber, vorn fehlt das Tuch im Bild.

## Zweite Fassung (09:20 UTC), bilder/vergleich-2.jpg
Kopf kürzer, breiter und zottig, gespaltene Hufe, Fell bis zu den Hufen, 12 Rundzelte mit Dachstreifen in Teamfarbe, Himmel stürmischer. Geändert sind nur `ochse.js` und `ochsenform.js` in render/arena: Wer die Karte schon hat (Stand 21), kopiert nur diese zwei. Regel, Ereignisse und Zeiten sind gleich, die Töne passen weiter. Auf Stand 21 gestartet, ohne Fehler. Dreiecke der Karte 618.000 statt 555.000, gleich viele Netze (26). Nicht am PC gemessen.

## Dritte Fassung (24.12., nach der PC-Messung), bilder/vergleich-3.jpg
Nur `neu/game/js/render/arena/ochse.js` geändert, gegen Stand 25.
- Mitte: Bernsteinbrocken aus ebenen Bruchflächen mit glühendem Kern, Sprüngen und dunkler Rinde, gehalten von vier verschnürten Balken. Der Steinkreis ist weg, er las sich als Lagerfeuer.
- Steppe: dicht gepackte Basaltsäulen mit Trümmern; die runden "Felsen" waren die Herde, jetzt Moschusochsen mit Buckel, Fell, Hörnern und Beinen.
- Himmel: heller, senkrecht abgeschnittener Fleck am Horizont im Auftakt entfernt.
- Billiger: Das Fell wurde vor dem Boden gezeichnet und unter den Bohlen ganz ausgerechnet. Jetzt kommt der Boden zuerst, und wenn alle vier Bildecken auf den Bohlen liegen, werden Ochse, Steppe und Himmel gar nicht gezeichnet (abschaltbar: `ochse.teile.verdeckt = false`). Bohlenboden: Teppich, Randband, Balken und Stroh lesen ihre Bilder nur noch dort, wo sie liegen (textureGrad).
- Zeit je Bild ohne Grafikkarte, 1600x900, alt zu neu: Mitte etwa 3,8 zu 2,3 s, weit 4,6 zu 2,3 s, Ostrand 3,4 zu 1,6 s. Getrennte Läufe, nur ein Hinweis. **Am PC nicht gemessen.**

## Nachtrag: Randbalken (24.12., gegen Stand 28, für 0.8.2)
Einzelne Stücke des Randbalkens waren glatt, mit harter Kante zum Nachbarn. Ursache: Der Stamm wechselte alle 11 m, die dunkle Fuge lag aber 5,5 m daneben, und die Maserung war um den ganzen Stamm gedehnt. Jetzt liegt an jedem Wechsel eine Fuge, die Maserung läuft in Metern längs, und der Ring geht in ganzen Stämmen auf. Nur ochse.js, keine Regel. Mehrkosten: drei Bildzugriffe, nur auf Holzteilen; am PC nicht gemessen. Bild: bilder/randbalken.jpg.

## Mehr Detail (24.12., nach „more details“), Grundlage Stand 29 mit Nachtrag 2
- Zwei Dateien nach game/js/render/arena/: `ochse.js` (ersetzt) und `ochsenlager.js` (neu, wird von ochse.js geladen). Sonst nichts, keine Regel berührt.
- Neu: schärferes Holz, eingelegte Muster, Teppiche, Stroh, Taubünde; Lager am Rand (Schrein, Trommeln, Feuer, Waffenständer, Banner); Behänge an den Flanken; Adler, Spatzen, Rauch, wehendes Stroh; zwei weitere Riesenochsen im Dunst, Grasbüschel; zottige Hufe.
- Schalter in `ochse.teile` zum Messen: `belag`, `kram`, `behang`, `leben`, `karawane`.
- Gezählt mit und ohne die neuen Teile (vor den letzten kleinen Änderungen an Hufen und Heu): Mitte 48 statt 37 Zeichenaufrufe, 286.000 statt 160.000 Dreiecke; Nordrand 71 statt 52, 1,13 statt 0,77 Mio.; Westrand 65 statt 48, 1,05 statt 0,76 Mio.; Ecke 93 statt 75, 1,58 statt 1,22 Mio.
- Shaderzahl bleibt 168, vom Start bis Sekunde 85 mit Kampf und Randansichten. Geometrie der neuen Teile rund 7 MB (vor den letzten Änderungen 6,9 MB).
- Offen: Zeit am PC bei 4K, vor allem Eröffnungsflug und Ecke. Reicht sie nicht, zuerst `karawane` ausschalten (rund 219.000 Dreiecke, nur im Flug sichtbar).
- Falle: Das Holzbild balken_c ist nicht kachelbar und war auf Rand geklemmt; das verschmiert. Hier jetzt gespiegelt wiederholt. Andere Karten mit demselben Bild (hirsch.js) sind nicht geprüft.
- Bild: bilder/mehr-detail-vorher-nachher.jpg
- Achtung: `ochsenform.js` im selben Ordner ist die alte Fassung vor Stand 29 und darf NICHT mitkopiert werden.

## Näher am Gemälde und leichter (24.12., 22 Uhr UTC), bilder/gemaelde-vorher-jetzt.jpg
Ersetzt ochse.js und ochsenlager.js aus „Mehr Detail“. ochsenform.js in neu/ weiterhin NICHT kopieren. Grundlage Stand 29 mit Nachtrag 2; beurteilt mit lichtkraft.patch.
- Deck: silbergrau und heller, Toenung vor Randband, Spirale und Teppichen, damit deren Farben bleiben. Feldmitte im Bild etwa 127/113/100 von 255 (vorher 116/90/69).
- Mähne creme-blond, länger, im Wind. Sechs große Laternen in `FL` vor den Flanken: Leuchten nur im Stoff, kein Licht, keine neuen Aufrufe (gleiche Instanzen wie die kleinen).
- Ferne Ochsen: `TIEFE` statt `LUFT` für fell, horn, kram: oben weniger Dunst, dunkle Schattenseite, goldene Kante.
- Himmel: dunklere Sturmwolken, goldener Bruch am Horizont. Staub: 128 statt 84 Wölkchen, an den Hufen schattiert und am Boden ausgeblendet; im normalen Spielbild ausgeschaltet, nur im Flug und beim Kippen sichtbar.
- Sparen: `feinheit()` lässt Teile unter etwa 3 Pixel (4K) und Stücke außerhalb des Bildes weg (drawRange, nicht visible), `grob()` vereinfacht die beiden fernen Ochsen, Boden in 9 und Rand in 12 Stücken.
- Dreiecke durch die Zusätze (mit gegen ohne, gezählt vor den Laternen und dem Staub): Mitte 41.000 (vorher 126.000), Nordrand 82.000 (vorher 361.000), Ecke 82.000 (vorher 409.000). 9 bis 12 Aufrufe mehr als ohne.
- Programme mit lichtkraft.patch 172 am Start, nach 85 s Kampf und im Eröffnungsflug. Keine Shaderfehler. Zeit am PC offen.
