# Tideshell: Kaserne (Browserspiel)
Stand 24.12.2026. Vorlage: bilder/v4/keel/krieger/entwuerfe/festung-final.png. Paulo hat sie noch nicht beurteilt.

## Einbauen
1. `spiel/Tideshell_1|2|3|ruin.glb` und `Tideshell_flags.webp` nach `game/assets/buildings/`.
2. In `game/assets/buildings/index.json` eintragen (oder `python flags.py` laufen lassen):
   `"Tideshell": {"stages": ["1","2","3","ruin"], "flags": true, "emblem": [0.84,0.78,0.62], "rubble": [0.40,0.39,0.38]}`
3. Der Volksname im Spiel muss `Tideshell` heißen. Sonst ist im Code nichts zu ändern: `arena.halle` liefert für ein Volk ohne eigene Ecke nichts, dann nimmt buildings.js diese Dateien.

| Datei | Dreiecke | Größe |
|---|---|---|
| Stufe 1, Hafenturm | 3.484 | 0,9 MB |
| Stufe 2, dazu Austernturm | 5.600 | 1,1 MB |
| Stufe 3, dazu Leuchtturm | 7.607 | 1,2 MB |
| Ruine | rund 3.000 | 0,4 MB |

Knoten: Fahnen `flag_*`, Feuer `fire_*` (Tor, ab Stufe 2), `muzzle_1` (Harpunengeschütz auf Stufe 3).

## Bewusst anders als das Bild
- Fächermuscheln am Tor sind ersetzt: gestachelter Krabbenpanzer (wie der Soldatenhelm) und Austernschalen mit Wuchsringen. Rippen im Fächer wirken von oben wie Strahlen oder eine Hand.
- Ein Segel in Teamfarbe deckt den halben Hof: bringt Teamfarbe von oben und bricht den Kreis. Zinnen stehen ungleich, die Galerie am Leuchtturm gibt es nur vorn.
- Tücher sind Teamfarbe, nicht fest türkis.

## Geprüft
Standbilder auf der Prüfseite mit dem echten Licht des Spiels (Kopie von quellstand-8), 50 Grad, neben Menschen und Orcs, alle vier Teamfarben, Schaden, Ruine und senkrecht von oben.
Nicht geprüft: Aufbau- und Einsturzbewegung, ein ganzes Spiel, Zeit pro Bild auf dem PC. Gelbe Tücher wirken braun wie bei den anderen Völkern (bekannte Sache in materials.js).

## Neu bauen
`skripte/tideshell.py` nach `tools/blender/buildings/`, dort `baukasten.patch` anwenden (neue Materialien PEARL, SHELL, WEED, BRASS und das Wellenwappen). Dann `python build.py Tideshell_3` (rund 2 Minuten je Stufe). Bilder: `node tools/tideshell-kaserne.mjs ORDNER stufen vergleich nah3 oben`.
