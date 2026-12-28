# Kaserne der Steelcrown (Menschen)

Von Hand gebaut nach `bilder/v2/menschen-kaserne.jpg`, ersetzt die alte Kaserne aus quellstand-15. Von Paulo noch nicht beurteilt. Teamfarbe: Vordach, Wappendach, Banner, Fahnen.

Gemalte Oberflächen (24.12.): `blaetter/teile-1-gemalt.png` bis `teile-3-gemalt.png` sind aufgetragen. Im Spiel ändert sich nur `steelcrown_c.webp` (675.690 Bytes, kleiner als vorher); Form, Netze und die beiden anderen Bilder sind gleich. Mittlere Helligkeit je Teil und Teamfarbe wie vorher; nicht gemalte Teile sind im Ton angeglichen. Neu auftragen: `python3 blaetter.py ein <Ordner blaetter>`, dann `python3 farbe.py steelcrown <Bytes>`; ausgabe.py schreibt das Farbbild wieder größer. Angesehen mit quellstand-28: alle Stufen, Ruine, Teamfarben blau, rot, grün. Bild `bilder/vorher-nachher.jpg`; vergleich.jpg zeigt noch die alte Farbe.

Abweichung vom Blatt: keine Vogelköpfe auf den Dächern (gültiges Zeichen ist der geschlossene Flügel ohne Vogel), Kanonen auf Holzschlitten ohne Räder, dazu Fahnen.

- `spiel/einbauen.mjs`: `node einbauen.mjs <Quellstand>` ersetzt in bau_menschen.json halle1 bis halle3 und ruine (der Horst bleibt), legt drei Bilder an, ergänzt lod.json und passt arena-modul.js an. Geprüft mit quellstand-15-zwischen zusammen mit der Silentwing-Halle und der Dunefang-Kaserne: vier Reihenfolgen, je zweimal gestartet, immer derselbe Stand. Bricht ab, wenn eine Stelle anders aussieht.
- `voll/`: volle Modelle (.glb, echtes Relief). `blaetter/`: Blätter zum Übermalen, Auftrag in AUFTRAG.md. `stufen.json`: was jede Stufe dazubekommt, mit Maßen.
- `bilder/`: vergleich.jpg (Blatt oben, 3D-Modell unten), im-spiel.jpg.
- `skripte/`: tex.py (Atlas, 80 s; einzelne Teile mit Namen), netz.py, bauteile.py (Mauer, Balken, Dach, Feder, Trümmer; auch für andere Bauten), mensch.py (Form), ruine.py, ao.py, rend.py, ausgabe.py (Spieldateien; stufen.json verliert dabei die Zeilen "neu"), voll.py, blaetter.py, bilder.py, test/. tex.py legt out/atlas.npz neu an. Pfade in lauf.sh, dr.sh und test/lib.mjs anpassen.

| | nah | mittel | fern | Höhe | volles Modell |
|---|---|---|---|---|---|
| Stufe 1 | 19.928 | 7.432 | 4.408 | 7,5 m | 559.708 |
| Stufe 2 | 38.760 | 14.474 | 9.100 | 12,6 m | 827.100 |
| Stufe 3 | 58.338 | 19.370 | 13.936 | 15,1 m mit Fahne | 1.015.716 |
| Ruine | 35.460 | 11.000 | 7.976 | 5,4 m | 872.050 |

Dreiecke. Grundfläche Stufe 3 mit Federspitzen 14,5 x 11,8 m. Zwei Netze je Fassung (Stein, Dach), jedes unter 65.536 Punkten; alle teilen drei Bilder zu 2048. Zeit auf der Grafikkarte nicht gemessen.
