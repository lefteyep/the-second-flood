# Arena und Gebäude schneller zeichnen, Stufe 2 (enthält Stufe 1)

Grundlage: `browser/quellstand-7.tar.gz` (0.6). Läuft auch auf `probe-arena/naechster-stand/`: Stand 00:50 UTC mit 4K-Bildpaar je Ecke, Stand 01:12 UTC mit sechs Blicken in 1280x720 (Mittel 0,02 bis 0,93 von 255) geprüft.

**Stand 24.12., 04:15 UTC:** In quellstand-13 eingebaut, `schnell.js` dort gleich mit dieser. `arena-schnell.mjs` ist die an das Spiel angepasste Fassung von dort. Sie läuft auf dem nächsten Arena-Stand (arena-modul.js von 03:23 UTC) ohne Abbruch durch, nur das Skript geprüft, kein Bild. Schwelle, Gischt, Reste, Beiwerk und Wasserfall brauchen keinen Eintrag in der Reihenfolge.

## Einbau
1. `schnell.js` nach `game/js/render/arena/`.
2. `arena-schnell.mjs` nach `tools/`, dann nach `arena-holen` und `arena-anpassen` ausführen: `node tools/arena-schnell.mjs`. Findet es eine Stelle nicht genau so oft wie erwartet, bricht es ab und schreibt nichts.
3. Mit `leistung/schatten`: **erst schatten.patch, dann dieses Skript.** Andersherum passt eine Stelle des Patches nicht. Zusammen gestartet, zwei Blicke geprüft: höchstens 0,13 von 255 mittlere Abweichung.

## Was sich ändert
- **Reihenfolge** (`ordnung`): Himmel und Tiefe zuletzt statt zuerst, Fels, Basalt, Ketten und Gewichte der Schlucht nach dem Boden, sonst von vorn nach hinten. three.js sortierte zuerst nach Stoff, dadurch wurde verdeckter Fels voll gerechnet. renderOrder: -2 bis -1 Figuren (frei für den Figuren-Thread), 0 alles auf dem Boden, 2 Boden, 4 Schlucht, 5 Tiefe, 6 Himmel.
- **Rauschen** (`rauschen`): vn() der Arena und fwN() der Kasernen lesen je eine 3D-Tafel (64 x 64 x 64, je 2 MB) mit denselben Zufallswerten, 2 Zugriffe statt 8 Formeln. Seit Stufe 2 mischt der Shader selbst mit voller Genauigkeit, nicht mehr die Karte mit 256 Stufen. Die Streifen, vor denen die Bildabnahme warnt, können so nicht entstehen.
- **Fels** (`fels`): Farbe der Ecke je Eckpunkt statt je Bildpunkt.
- **Schichten** (`schichten`, neu): Schutzsaum der Kasernen als Ring statt Viereck, leere Punkte im Schluchtdunst und Bodenfleck werden übersprungen. Kleiner Posten.

## Schalter zum Messen
`?schnell=aus` alles alt, `?schnell=ordnung`, `?schnell=rauschen`, `?schnell=fels`, `?schnell=schichten` einzeln, auch mit Komma. Ohne Angabe ist alles an.

## Gezählt (1280x720, 151 Einheiten, wie oft jeder Bildpunkt berechnet wird)
| Blick | undurchsichtig vorher | nachher | durchsichtig (gleich) |
| --- | --- | --- | --- |
| Kampf nah, 11 m | 3,14 | 1,37 | 0,70 |
| Spielentfernung, 20 m | 2,94 | 1,26 | 0,73 |
| Mitte, 30 m | 3,18 | 1,28 | 0,36 |
| Hof der Menschen | 3,31 | 1,29 | 0,78 |
| Hof der Orcs | 3,25 | 1,18 | 0,61 bis 0,76 |

Auf dem nächsten Arena-Stand (vier Völker): nah 3,43 auf 1,28, Spielentfernung 3,27 auf 1,36, Hof der Menschen nachher 1,29 (vorher dort nicht gezählt). Durchsichtig bleibt übrig: Bodenringe bis 0,47 (Figuren-Thread), Bodennebel 0,42 im Hof.

**Arena ohne Räder (Stand 24.12. 01:39 UTC, Ketten, Gewichte, Basalt, Wasserfälle):** Brücke 3,27 auf 1,74, ganz weit 2,93 auf 1,74. Der teure Stoff `felsRand` (Basalt und Randfelsen) füllt an der Brücke vorher 0,28, jetzt 0,17 Bildflächen, ganz weit vorher 0,33, jetzt 0,24. Bildvergleich in 1280x720, fünf Blicke: Mittel 0,02 bis 0,85 von 255.

**Zeichenaufrufe:** im nächsten Stand ohne Schatten (01:12 UTC) 102 im Hof, 179 nah, 385 ganz weit. Weiteres Zusammenfassen lohnt nach meiner Einschätzung nicht: es nähme das Weglassen außerhalb des Bildes und die groben Fassungen wieder weg.

**Zeit auf der RX 5700 XT: noch nicht gemessen.**

## Bildvergleich (3840x2160, innere Auflösung 1,0, gleicher Startwert und Zeitpunkt)
- `bilder/`: Stufe 1 auf quellstand-7-zwischen, bereits abgenommen.
- `bilder/ecken/`: Stufe 2 auf dem nächsten Arena-Stand. Mittlere Abweichung von 255: Menschen 0,12, Orcs 0,17, Elfen 0,02, Untote 0,61, Kampf nah 0,44.
- Was man sieht: etwas andere Flecken im Fahnentuch der Kasernen. Im Kampfbild stehen einige Fußsoldaten in minimal anderer Haltung, das kommt vom Testlauf: zwei Starts ohne Patch unterscheiden sich genauso (0,41).
- 0.6 selbst in 1280x720: nah 0,02, Spielentfernung 0,37, weit 0,88, Höfe bis 0,18.
- `kant/`: Vergleich zu den heute wirkungslosen Optionen kant und moos, Entscheidung beim Arena-Thread.

## Geprüft
Keine Shaderfehler, niedrige Grafik, Wechsel zurück auf hoch, zweites Spiel mit anderen Völkern ohne Neuladen. Seite mit Sicherheitsregeln (FW_CSP=1) läuft fehlerfrei. Wasser über acht Bilder: Änderung von Bild zu Bild vorher und nachher gleich, siehe `bilder/wasser-acht-bilder-oben-alt-unten-neu.png`. Nicht geprüft: echte Grafikkarte.
