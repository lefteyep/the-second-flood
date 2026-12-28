# Kaserne der Dünenfänge (Dunefang)

Von Hand gebaut nach `bilder/v4/dune/paulo/entwuerfe/29-kaserne-real-2.png`. Paulo hat sie noch nicht beurteilt. Teamfarbe: Segel, Banner und Fahne.

Gemalte Oberflächen (24.12.): `blaetter/teile-1-gemalt.png` bis `teile-3-gemalt.png` sind aufgetragen. Im Spiel ändert sich nur `duenefang_c.webp` (685.236 Bytes, kleiner als vorher); Form, Netze und die beiden anderen Bilder sind gleich. Mittlere Helligkeit je Teil und Teamfarbe wie vorher; nicht gemalte Teile sind im Ton angeglichen. Neu auftragen: `python3 blaetter.py ein <Ordner blaetter>`, dann `python3 farbe.py duenefang <Bytes>`; ausgabe.py schreibt das Farbbild wieder größer. Angesehen mit quellstand-28: alle Stufen, Ruine, Teamfarben grün, gelb. Bild `bilder/vorher-nachher.jpg`; vergleich.jpg zeigt noch die alte Farbe.

- `spiel/einbauen.mjs`: `node einbauen.mjs <Quellstand>` legt bau_duene.json und drei Bilder an, ergänzt lod.json und passt arena-modul.js und arena/index.js an (Dunefang fällt aus OHNE_HALLE). Geprüft mit quellstand-15-zwischen, auch zusammen mit der Halle des Abendhofs, in beiden Reihenfolgen; zweimal starten schadet nicht; bricht ab, wenn eine Stelle anders aussieht. Danach wird das Platzhalterhaus (`Dunefang` in assets/buildings/index.json mit `platzhalter`) in der Arena nicht mehr benutzt.
- `voll/`: volle Modelle (.glb, echtes Relief). `blaetter/`: Blätter zum Übermalen, Auftrag in AUFTRAG.md. `stufen.json`: was jede Stufe dazubekommt, mit Maßen.
- `bilder/`: vergleich.jpg (Blatt oben, 3D-Modell unten), im-spiel.jpg.
- `skripte/`: tex.py (Atlas, 80 s; einzelne Teile mit Namen), netz.py, duene.py (Form), ruine.py, ao.py, rend.py, ausgabe.py (Spieldateien), voll.py, blaetter.py, bilder.py, test/. tex.py legt out/atlas.npz neu an. Für den Krieger am Tor packt test/entpacken.mjs die Spielfigur aus, wache.py legt sie ab. Pfade zu playwright-core in test/lib.mjs anpassen.

| | nah | mittel | fern | Höhe | volles Modell |
|---|---|---|---|---|---|
| Stufe 1 | 27.782 | 8.890 | 5.798 | 5,9 m | 606.634 |
| Stufe 2 | 41.102 | 12.764 | 7.030 | 9,1 m | 806.766 |
| Stufe 3 | 67.418 | 20.808 | 10.840 | 13,8 m | 1.154.946 |
| Ruine | 39.634 | 11.688 | 5.034 | 4,5 m | 932.882 |

Dreiecke. Grundfläche mit Sand 13,1 x 13,4 m. Jede Fassung besteht aus drei Netzen (Wand, Zinne, Tuch), damit jedes unter 65.536 Punkten bleibt; alle teilen drei Bilder zu 2048. Zeit auf der Grafikkarte nicht gemessen.
