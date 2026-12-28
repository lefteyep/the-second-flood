# Kaserne der Greentusk (Orcs), neu nach dem Gemälde

Nachgebaut nach `bilder/v6/orc-kaserne/ergebnis/orc-kaserne.png`. Ersetzt `modelle/greentusk-kaserne/` (dort liegt die ältere Fassung zum Vergleich). Von Paulo noch nicht beurteilt.

Gemalte Oberflächen (24.12.): `blaetter/teile-1-gemalt.png` bis `teile-4-gemalt.png` sind aufgetragen. Im Spiel ändert sich nur `greentusk_c.webp` (588.368 Bytes, vorher 611.656); Form, Netze und die beiden anderen Bilder sind gleich. Mittlere Helligkeit je Teil wie vorher (der gemalte Stein war nur halb so hell), blanke Kanten aus der alten Fassung erhalten, große dunkle Flecken im Tuch abgeschwächt. Neu auftragen: `python3 blaetter.py ein <Ordner blaetter>`, dann `python3 farbe.py greentusk <Bytes>`; ausgabe.py schreibt das Farbbild wieder größer. Angesehen mit quellstand-28: alle Stufen, Ruine, vier Teamfarben, von hinten. Bild `bilder/gemalt-vorher-nachher.jpg`; vergleich.jpg zeigt noch die alte Farbe.

Eisen überarbeitet (24.12., 10:25 UTC), ohne Malerei, nur gerechnet: Hammerfelder, abgeplatzter Zunder, Rost an Bruchkanten und unter Nieten, tiefe Risse, blank gestoßene Kanten, größere Nieten. Amboss und Torpfeiler haben eigene Bildfelder (`amb`, `pfeiler` in tex.py) und harte Kanten. Am Turmrücken schmalere Platten, weil die breiten das Bild in die Länge zogen. Vorher und nachher: `bilder/vorher-nachher.jpg`.

Torpfeiler und Eckeisen zurückgezogen (24.12., 11:10 UTC): die Regeln halten Soldaten nur bis 5,5 m plus halbe Breite von der Mitte fern, vorher standen sie in den Pfeilerfüßen. Vorn reicht jetzt nichts mehr weiter als etwa 6,3 m. Geprüft mit quellstand-25-zwischen, Bild `bilder/pfeiler.jpg`, Skript `skripte/test/pfeiler.mjs`. Vorher-nachher.jpg zeigt noch die alten Pfeiler.

Mit Absicht anders als gemalt: der Turm ist höher und geneigt wie im ersten Versuch, die Glutlöcher sind unregelmäßig verteilt, am Heck liegt mehr Eisen frei. Das gewebte Band läuft ohne Unterbrechung um das ganze Tuch. Teamfarbe: Tuch und Banner; das Band bleibt schwarz.

- `spiel/einbauen.mjs`: `node einbauen.mjs <Quellstand>` ersetzt in bau_orcs.json halle1 bis halle3 und ruine (die Schmiede bleibt), auch eine schon eingebaute ältere Greentusk-Kaserne. Bricht ab, wenn eine Stelle anders aussieht. Geprüft: quellstand-23-zwischen (hat die ältere Fassung) und quellstand-22-zwischen; auf 23 zweimal gestartet mit gleichem Ergebnis.
- Im Spiel angesehen mit quellstand-22-zwischen: alle Stufen, Ruine, von hinten, vier Teamfarben, Ausbau, Einsturz. Nicht geprüft: Zeit auf der Grafikkarte.
- `voll/`: volle Modelle (.glb, echtes Relief). `blaetter/`: Blätter zum Übermalen, Auftrag in AUFTRAG.md. `stufen.json`: was jede Stufe dazubekommt, mit Maßen.
- `bilder/`: vergleich.jpg (Gemälde oben, Modell unten), im-spiel.jpg, vorher-nachher.jpg.
- `skripte/`: schmiede.py (Form), orc.py (Platten, Ketten, Dornen, Schornsteine), ruine.py, tex.py (Atlas, 80 s; einzelne Teile mit Namen), ausgabe.py (Spieldateien; stufen.json verliert dabei die Zeilen "neu"), voll.py, blaetter.py, rend.py, vergleich.py, test/. Pfade in dr.sh, bilder.py, alles.sh und vergleich.py anpassen; tex.py legt out/atlas.npz neu an.

| | nah | mittel | fern | Höhe | volles Modell |
|---|---|---|---|---|---|
| Stufe 1 | 24.552 | 7.282 | 3.590 | 7,76 m | 877.110 |
| Stufe 2 | 35.052 | 10.541 | 5.178 | 10,19 m | 890.366 |
| Stufe 3 | 53.320 | 16.373 | 8.258 | 16,8 m | 1.059.534 |
| Ruine | 38.040 | 12.099 | 7.151 | 6,63 m | 946.176 |

Dreiecke. Grundfläche Stufe 3: 12,8 m breit, 14,6 m tief mit Pfeilern und überstehenden Dornen. Zwei Netze je Fassung, jedes unter 65.536 Punkten; alle teilen drei Bilder zu 2048.
