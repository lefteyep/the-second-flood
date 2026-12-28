# Kaserne der Nightsworn (Untote), neue Oberflächen

Gleiche Form wie `modelle/probe-arena/kaserne-untote-3` (unverändert, zum Vergleich): die Lage jedes Steins kommt aus `skripte/quelle/haus_untot.py`, einer Kopie. Neu sind Bauteile, Bilder und Tücher. Vergleich: `bilder/vorher-nachher.jpg`. Von Paulo noch nicht beurteilt. Teamfarbe: Dachdecken, Banner, Standarten.

- `spiel/einbauen.mjs`: `node einbauen.mjs <Quellstand>` ersetzt in bau_untote.json nur halle1 bis halle3 und ruine (Kerze, Gräber, Zypressen bleiben), legt drei Bilder an, ergänzt lod.json, passt arena-modul.js an. Die Bilder elfu1 bis elfu3 werden danach nicht mehr geladen (die Dateien bleiben liegen). Geprüft mit quellstand-17-zwischen nach der Greentusk-Kaserne: zweimal gestartet, Stufen, Ruine, Ausbau, Einsturz. Andere Reihenfolgen der Einbauten sind nicht geprüft.
- `voll/`: volle Modelle (.glb, echtes Relief). `blaetter/`: Blätter zum Übermalen, Auftrag in AUFTRAG.md. `stufen.json`: was jede Stufe dazubekommt, mit Maßen.
- `bilder/`: modell.jpg (mit Grave Guard am Tor), im-spiel.jpg, vorher-nachher.jpg, sieben-kasernen.jpg (alle Völker, Stufe 3).
- `skripte/`: tex.py (Atlas, 64 s), nacht.py (Bauteile und Tücher; liest den Bauplan aus quelle/), ruine.py, netz.py, bauteile.py, ao.py, rend.py, ausgabe.py (Spieldateien; stufen.json verliert dabei die Zeilen "neu"), voll.py, blaetter.py, bilder.py, wache.py, test/. Pfade zeigen auf /root/ns.

| | nah | mittel | fern | Höhe | volles Modell |
|---|---|---|---|---|---|
| Stufe 1 | 51.608 | 23.124 | 11.622 | 7,3 m | 535.018 |
| Stufe 2 | 87.616 | 39.346 | 20.070 | 10,3 m | 655.662 |
| Stufe 3 | 125.422 | 54.612 | 27.918 | 13,1 m | 615.974 |
| Ruine | 48.796 | 17.250 | 12.514 | 4,9 m | 689.780 |

Dreiecke. Die alte Fassung hatte nah 33.989 / 33.964 / 45.960 / 19.999. Drei bis vier Netze je Fassung, jedes unter 65.536 Punkten, ein Bildersatz zu 2048 statt drei. **Zeit auf der Grafikkarte nicht gemessen;** ist sie zu hoch, zuerst Kerzen und Wachsläufe sparen (nacht.py: kerzengruppe, wachslauf).

Lehre: Punkte ohne Lot (Länge 0) geben im Spiel tiefschwarze Flecken; netz.py nimmt dort das Lot der Dreiecke.
