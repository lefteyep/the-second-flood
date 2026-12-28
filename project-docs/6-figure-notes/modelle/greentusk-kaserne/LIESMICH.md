# Kaserne der Greentusk (Orcs)

**Zweite Fassung, 24. Dezember:** breites Maul mit Glut statt des versteckten Tors, zerrissenes und verrusstes Tuch. Alle Dateien in spiel/ sind neu. Im Spiel geprüft mit quellstand-17-zwischen (Stufen, Ruine, Ausbau, Einsturz).

**Dritte Fassung, 24. Dezember:** Die gemalte Kette auf den Tüchern ist weg, weil sie an den Rissen in Stücke brach. Über jedes Satteltuch läuft jetzt eine echte Eisenkette, auch über die Risse hinweg. Geprüft mit quellstand-19-zwischen (Stufen, Ruine, Ausbau, Einsturz).

Von Hand gebaut, ersetzt die alte Kaserne aus quellstand-16-zwischen. Von Paulo noch nicht beurteilt. Teamfarbe: Satteltücher, Kriegstuch, Tücher am Tor, Fahne.

Es gab kein Blatt, das zu den wilden Orcs passt (das alte ist winzig und älter). Der Auftrag für ein neues Gemälde liegt in `bilder/v6/orc-kaserne/auftrag/orc-kaserne.txt`. Die Form folgt dem Text dieses Auftrags; kommt das Bild, wird das Modell damit verglichen.

- `spiel/einbauen.mjs`: `node einbauen.mjs <Quellstand>` ersetzt in bau_orcs.json halle1 bis halle3 und ruine (die Schmiede bleibt), legt drei Bilder an, ergänzt lod.json und passt arena-modul.js an. Bricht ab, wenn eine Stelle anders aussieht. Geprüft mit quellstand-16-zwischen zusammen mit Silentwing-Halle, Dunefang- und Steelcrown-Kaserne: vier Reihenfolgen, je zweimal gestartet, immer dieselben Bauten.
- `voll/`: volle Modelle (.glb, echtes Relief). `blaetter/`: Blätter zum Übermalen, Auftrag in AUFTRAG.md. `stufen.json`: was jede Stufe dazubekommt, mit Maßen.
- `bilder/`: modell.jpg (mit Orc-Krieger am Tor), im-spiel.jpg, sieben-kasernen.jpg (alle Völker, Stufe 3).
- `skripte/`: tex.py (Atlas, 80 s; einzelne Teile mit Namen), netz.py, bauteile.py, orc.py (Form; Platten, Ketten, Dornen, Amboss auch für andere Bauten), ruine.py, ao.py, rend.py, ausgabe.py (Spieldateien; stufen.json verliert dabei die Zeilen "neu"), voll.py, blaetter.py, bilder.py, test/. tex.py legt out/atlas.npz neu an. Pfade in lauf.sh, dr.sh, bilder.py und test/lib.mjs anpassen.

| | nah | mittel | fern | Höhe | volles Modell |
|---|---|---|---|---|---|
| Stufe 1 | 33.058 | 9.780 | 5.430 | 6,4 m | 741.698 |
| Stufe 2 | 58.312 | 17.146 | 8.969 | 9,2 m | 955.392 |
| Stufe 3 | 68.816 | 20.245 | 10.241 | 15,0 m mit Fahne | 1.022.536 |
| Ruine | 44.164 | 13.170 | 7.166 | 5,7 m | 908.358 |

Grundfläche Stufe 3: 12,7 x 13,5 m.

Dreiecke. Zwei Netze je Fassung (Stein mit Dornen und Ketten, Platten mit Tuch), jedes unter 65.536 Punkten; alle teilen drei Bilder zu 2048. Zeit auf der Grafikkarte nicht gemessen.
