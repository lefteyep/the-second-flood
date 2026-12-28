# Halle des Abendhofs (Kaserne der Silentwing)

Von Hand in Blender gebaut nach `bilder/v5/elfen/blaetter/ergebnis/8-kaserne-korrektur.png`. Zweite Fassung nach Paulos eigenen vier Punkten zur ersten (Wände 13,5 % höher, warmes Fensterlicht, Blätter warm silbergrau mit Adern als Relief, ruhige verjüngte Stämme mit feinen Wurzeln, längere schlanke Turmspitzen im Ton der Wände). Dritte Fassung näher am Blatt: Spitzbogenfenster mit Steinmaßwerk, runde Blätter mit geschwungenen Adern, Astwerk an Wand und Torbogen, dickere Wurzeln, offene Krone, Werkstein ohne gemalte Risse, schwereres Tuch. Vierte Fassung: Krone als offener Kelch aus dünnen Zweigen mit Knospen, gedrehte Eckstämme mit dickem Fuß, Schattenseite im Spiel warm statt blau (nur im Einbau, arena-modul.js). Die Malblätter sind seit der dritten Fassung unverändert. **Fünfte Fassung (24. Dezember, nach dem Probespiel von Stand 18):** Teamfarbe ist auch von hinten zu sehen (gesticktes Tuch über der hinteren Traufe statt des schmalen Banners), und die Stufen unterscheiden sich im Umriss. Stufe 2 bekommt zwei freistehende Türme neben dem Tor, mit Bogenast, Segel und Banner an die Halle gebunden, dazu Tücher an den Langseiten; Stufe 3 höhere Tortürme und zwei weitere Türme hinten. Die Ruine hat vier Turmstümpfe. Bilder (Texturen) unverändert, `blaetter/ganze-halle.png` zeigt noch die vierte Fassung. Zweite bis fünfte Fassung hat Paulo noch nicht beurteilt. Über die vierte Fassung (Stände 17 bis 19) lässt sich einfach einbauen; steckt eine ältere im Quellstand, bricht einbauen.mjs mit einer Meldung ab.

- `spiel/einbauen.mjs`: `node einbauen.mjs <Quellstand>` ersetzt die drei Ausbaustufen und die Ruine der Elfen, trägt grobe Fassungen in lod.json ein und passt arena-modul.js an (Farbe je Punkt, warmes goldenes Fensterlicht, ruhigere Teamfarbe nur an dieser Halle). Bricht ab, wenn eine Stelle nicht genau einmal vorkommt; zweimal starten schadet nicht. Geprüft mit quellstand-9-zwischen und quellstand-15-zwischen (dort auch zusammen mit der Dünenfang-Kaserne; die Bronzehorn-Kaserne behält ihre Eckenschatten). Mit `--alte-bilder-weg` werden die neun nicht mehr gebrauchten Bilder elf1..3_* gelöscht. Elfen als wählbares Volk schaltet das nicht frei.
- `voll/`: volle Modelle (.glb, echtes Relief). `blaetter/`: Blätter zum Übermalen, Auftrag in AUFTRAG.md.
- `bilder/`: Vergleich mit dem Blatt, Stufen im echten Spiel.
- `skripte/`: tex.py (gemeinsamer Atlas, 75 s; einzelne Teile mit Namen, z. B. `tex.py blatt`), netz.py, halle.py (Form), ruine.py, ao.py, rend.py (Bilder), ausgabe.py (Spieldateien), voll.py, blaetter.py, test/ (Fotos, Ausbau und Einsturz im echten Spiel; Pfad zu playwright-core in lib.mjs anpassen). tex.py legt out/atlas.npz neu an.

| | nah | mittel | fern | Höhe | volles Modell |
|---|---|---|---|---|---|
| Stufe 1 | 53.112 | 16.962 | 7.048 | 11,0 m | 802.700 |
| Stufe 2 | 69.166 | 21.742 | 8.708 | 12,9 m | 977.334 |
| Stufe 3 | 74.704 | 23.608 | 9.334 | 14,6 m | 1.112.236 |
| Ruine | 31.148 | 10.388 | 4.658 | 4,6 m | 449.670 |

Breite x Tiefe: Stufe 1 8,2 x 10,2 m, Stufe 2 11,1 x 10,6 m, Stufe 3 11,1 x 10,9 m. Fünfte Fassung geprüft mit quellstand-19-zwischen: drei Stufen von vorn und hinten, Ausbau, Einsturz.

Dreiecke. Jede Fassung ist ein einziges Netz mit einem Stoff, alle vier teilen sich drei Bilder zu 2048. Zeit auf der Grafikkarte nicht gemessen.

`skripte/wache.py` legt den fertigen Silentwing-Krieger in Ruhehaltung ab (out/wache.blend); rend.py stellt ihn als Maßstab neben das Tor. `skripte/stufen.json`: Liste der Teile je Stufe und Plätze für Wachen. `test/kas.mjs` stellt einen Krieger neben die Treppe, dafür muss EL_BarkGuard im Prüfstand liegen.
