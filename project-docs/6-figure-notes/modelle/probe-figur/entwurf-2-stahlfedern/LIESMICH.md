# Fußsoldat der Menschen, genau nach Modellblatt, mit gemalten Farben

Vorlage: `bilder/v2/menschen-modellblatt.jpg`. Paulo hat am 24.12.2026 die Fassung ohne Umhang gewählt.

## Dateien
- `web/Footman.glb`: 96.000 Dreiecke, Texturen 2048 (Spiel). `web/Footman_32000.glb` (1024) und `web/Footman_8300.glb` (512) für die Ferne, `web/Footman_320000.glb` (4096) für Nahansichten. `genau-nach-blatt/web/Footman.glb` ist dieselbe Datei wie `web/Footman.glb`.
- `Footman.fig`, `Footman.txt`, `T_Footman_C/N/O.png`: Unreal, 320.000 Dreiecke und drei leichtere Stufen, Texturen 4096. In Unreal nicht geprüft.
- Skelett unverändert (24 Knochen). Zu den sieben Bewegungen sind `ready2` und `ready3` gekommen (256 statt 192 Bilder in der .fig).
- `vergleich-vorher-nachher.jpg`: Probe-Arena mit 50 Grad, daneben das Artwork.
- `alt-berechnete-farben/`: der vorige Stand, auch mit Umhang.

## Farben
Gemalte Blätter aus `vergleich/handgemacht/uebermalen/fusssoldat/`, mit `gemalt.py` zurückgelegt (Ablauf: `flach.py`, übermalen, `GEMALT=<Ordner> python game.py`, `grade.py`, `fig2glb.py`). 43 % aller Punkte sind direkt gemalt, viele der übrigen sind verdeckte Innenseiten. Der Rest hat den gemalten Farbton desselben Teils. `grade.py` rechnet dunkle Fugen in die Farbe, macht die Füße dunkler und den Kopf heller und dämpft Stahl und Tuch.
Der goldene Schnabel ist ein eigenes Teil: `SCHNABEL=0` lässt ihn weg.

## Umriss gegen das Modellblatt (`sil.py`, ohne Schwert und Schild, gemessen vor den letzten Formkorrekturen)
Überdeckung vorn 89 %, Seite 90 %, hinten 87 %. Die Figur ist meist etwas zu groß, vor allem an den Oberarmen.

## Weißer Stahl im Browser: Ursache (frühere Messung)
Helligkeit am Helm von oben, Werte 0 bis 255 (dunkelste 10 %, Mitte, hellste 10 %, Spitzen):

| | 10 % | Mitte | 90 % | 98 % |
|---|---|---|---|---|
| Artwork 02 | 65 | 83 | 103 | 121 |
| Artwork 02, zweite Messstelle | 72 | 97 | 153 | 186 |
| Entwurf 1, Lichtprobe (Helm und Schulter) | 70 | 135 | 225 | 255 |
| Entwurf 1, Probe-Arena | 61 | 121 | 191 | 244 |
| Entwurf 2, Lichtprobe | 19 | 45 | 138 | 211 |
| Entwurf 2, Lichtprobe, mehr Himmelslicht | 26 | 69 | 158 | 216 |
| Entwurf 2, Probe-Arena | 48 | 98 | 203 | 254 |

- Entwurf 1 war in beiden Szenen zu hell. Der größte Anteil kommt also aus der Stahlfarbe, die auf großen glatten Flächen Sonne und Spiegelung zusammen abbekommt. Entwurf 2 hat dunkleren Stahl (`STEEL2=.50` in `foot.py`) und mehr Unruhe in der Fläche.
- Leuchten (Bloom), Randlicht und die Sonne im Spiegelbild änderten einzeln fast nichts. Eine schwächere Spiegelung dunkelte sichtbar ab.
- Mit richtigem Stahl ist die Schattenseite in der Lichtprobe zu dunkel, auch das Blau. Vorschlag für `look.js`: `skyPower` 0,62 auf 2,2, `sunPower` 8,2 auf 6,5, `env` 0,50 auf 0,60. Der Boden wird dadurch kühler. Nur an dieser Szene ausprobiert, in `licht-probe/` nichts geändert.
- Die Messstellen sind von Hand gesetzt, fünf Helme je Szene. Die Zahlen zeigen die Richtung, keine Feinheiten.

## Runde 3 (24.12., 2 Uhr): Umriss und Helligkeit
- `gestalt.py` läuft nach dem Zurücklegen der Malerei: vier überlappende Federreihen je Schulter (tragen die gemalte Oberfläche der alten Federn, zu 50 bis 93 % an der Brust), Körper 7 bis 15 % kräftiger, Waffenrock und Schuppenrock breiter, Ärmel, Hosen und Stiefel heller. `RUNDE=2` schaltet es ab.
- Knochen unverändert. Aufrechte Kampfhaltung vom Bewegungs-Thread eingebaut.
- `spielfertig/`: sieben Stufen von 96.000 bis 8.000 (größte Abweichung 55 mm), 8,3 MB, mit KTX2 15 MB. Bild: `vergleich-runde-3.jpg`.
- Vom Blatt abweichend: Die Federn beginnen näher am Hals und liegen in mehr Reihen, wie im Schlachtbild.
- Runde 2 liegt in `alt-runde-2/`.
- Nachtrag: 31 Bewegungen, neu die fünf für die Flut (awe, panic, brace, swept, swept2). `grade.py` hellt die schwarzen Wurzeln der unteren Federn auf und dunkelt den glatten Hals im Kragen ab. Beim Fliehen (panic, Blick zurück) sieht man aus flacher Sicht noch in den Kragen.

## Runde 2 (24.12., 1:35 Uhr)
- Schultern: Platte zu 74 bis 90 % und Federn zu 34 bis 70 % an der Brust, Polster und Kugelgelenk darunter schließen die Löcher. In vier Kampfhaltungen nah geprüft.
- Fehler gefunden: `both()` in `foot.py` löschte die Gewichtsangabe `wf`. Wer eine alte `foot.py` als Vorlage nutzt, muss diese Zeile übernehmen.
- Tuch dunkler und stumpfer (`TUCH` in `grade.py`).
- Teamfarbe in der Ferne: `teamfarbe-fern.md`, Bild `bilder/teamfarbe-fern.jpg`.
- Nieten am Waffenrock haben jetzt die Gewichte des Tuchs. Die Teammaske steckt in den .glb weiter als eigene Textur, `lodbau.mjs` des Bewegungs-Threads legt sie in den Alphakanal.
- Stand der ersten Runde: `alt-runde-1/`.

## Noch nicht gut genug
- Die Federn liegen weniger dicht und nicht so breit über beiden Schultern wie im Schlachtbild.
- Von oben ist weniger Blau zu sehen als im Schlachtbild, das die Soldaten mit mehr Tuch zeigt.
- Das Zeichen ist ein Flügel ohne Vogel (Regel der neuen Welt), das Modellblatt zeigt noch einen Vogelkopf.

## Nicht geprüft
Unreal und die Bildrate. Im Bild geprüft sind die Stufen 320.000, 96.000 und 32.000, die kleinste (8.300) ist nur umgewandelt.

## Volles Modell für Porträts und Siegszenen (24.12.)
`spielfertig/HU_Footman_full.glb`: 320.000 Dreiecke, eine Stufe, 4096er Farbe (Teammaske im Alpha), alle 31 Bewegungen, 24 Gelenke wie die Spielstufen, 22 MB. In der Schlacht gilt weiter `HU_Footman_ktx2.glb` ab 96.000.

## Neues Wappen (24.12., 02:00 UTC)
Der Fächer aus fünf Federn wirkte aus der Spielkamera wie eine Hand. Schild und Waffenrock tragen jetzt einen geschlossenen, angelegten Flügel (`stil/wappen/menschen-fluegel-geschlossen.svg/.png`). Nur die Farbtextur ist neu, Form, Punkte, Gelenke und Bewegungen sind unverändert. Letzter Schritt nach `grade.py`: `skripte/emblem.py <Ordner>`. Die alte `stil/wappen/menschen-fluegel.svg` ist genau der Fünf-Federn-Fächer und darf nirgends mehr benutzt werden.

## 2026-12-24, 03:20 UTC
New movement bank (upper arms no longer twisted) and calmer, warmer steel (skripte/angleich.py), same as on crossbowman and knight. File names unchanged.

- 24.12. 04:00 UTC: Farben für das laufende Spiel mit `skripte/spielfarbe.py` (METALL=.6 MATT=.06 STAHL=.020 TUCH=.28): Stahl halb so hell und weniger spiegelnd, Stoff kräftiger. Vorher wirkte der Fußsoldat im Spiel fast weiß.
