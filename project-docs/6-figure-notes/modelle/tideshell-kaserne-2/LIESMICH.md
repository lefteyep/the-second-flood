# Kaserne der Tideshell, Neubau

Ersetzt im Spiel die gröbere Fassung in `modelle/tideshell-kaserne/` (bleibt liegen). Von Hand gebaut nach `bilder/v4/keel/krieger/entwuerfe/festung-final.png`. Paulo hat sie noch nicht beurteilt.

- `spiel/einbauen.mjs`: `node einbauen.mjs <Quellstand>` legt bau_see.json und drei Bilder an, ergänzt lod.json, passt arena-modul.js und arena/index.js an. Geprüft an quellstand-15-zwischen: allein und in drei Reihenfolgen mit den einbauen.mjs der Dunefang- und der Steelcrown-Kaserne (Steelcrown nur als Code geprüft, nicht im Bild); zweimal starten schadet nicht; bricht ab, wenn eine Stelle anders aussieht. Danach wird die alte GLB-Kaserne in der Arena nicht mehr geladen. Zuerst ecken-neue-voelker/einbau_ecken.py, dann dieses.
- `bilder/`: vergleich.jpg (Gemälde oben, 3D unten), im-spiel.jpg (Stufe 2, Stufe 3, Ruine; von Hand nebeneinander gestellt). `stufen.json`: Maße. `skripte/stufenplan.json`: was jede Stufe dazubekommt.
- `skripte/`: tex.py (Atlas), netz.py, werk.py, tide.py (Form), ruine.py, ao.py, rend.py (Bilder), ausgabe.py (Spieldateien). Pfade darin zeigen auf /root/ts.

| | nah | mittel | fern | Höhe |
|---|---|---|---|---|
| Stufe 1 | 29.120 | 8.872 | 4.538 | 8,9 m |
| Stufe 2 | 50.760 | 15.222 | 7.814 | 11,3 m |
| Stufe 3 | 82.830 | 24.652 | 12.247 | 13,8 m |
| Ruine | 36.868 | 11.236 | 5.286 | 5,3 m |

Dreiecke. Jede Fassung: drei Netze unter 65.536 Punkten, ein gemeinsamer Bildersatz (3 x 2048). Teamfarbe: Segel, Fahnen, Banner, Vordach.

Bewusst anders als das Gemälde: keine Fächermuscheln (Krabbenpanzer über dem Tor, Austern daneben), dazu ein Sturmsegel, damit die Teamfarbe von oben zu sehen ist.

Offen: Zeit auf der Grafikkarte bei 4K nicht gemessen; Ausbau und Einsturz als Ablauf nicht angesehen, nur die fertigen Stufen.
