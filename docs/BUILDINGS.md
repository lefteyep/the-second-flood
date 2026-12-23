# Kasernen: Baukasten und Darstellung

Alles entsteht aus Code. Keine fremden Modelle oder Bilder.

## Dateien
| Datei | Inhalt |
| --- | --- |
| `tools/blender/buildings/core.py` | Rauschen, Matrizen, Klassen `Soup` (Hochmodell), `Chart` (UV-Insel des Spielmodells), `Piece` (beides zusammen), `Asset` (ganzes Haus), Grundformen |
| `tools/blender/buildings/parts.py` | der Baukasten (Mauer, Turm, Dach, Pfahl, Hauer, Fell, Fels ...) |
| `tools/blender/buildings/human.py`, `orc.py` | je Volk `build_1`, `build_2`, `build_3`, `build_ruin` und die Tabelle `BUILD` |
| `tools/blender/buildings/bake.py` | verdeckte Flächen löschen, UV packen, in Cycles backen, GLB schreiben, Vorschau |
| `tools/blender/buildings/paint.py` | malt Farbe, Teammaske, Rauheit, Metall, feine Höhen je Material |
| `tools/blender/buildings/flags.py` | Fahnentuch je Volk und `index.json` |
| `tools/blender/buildings/shots.mjs` | Screenshots in three.js |
| `game/js/render/buildings.js` | Darstellung im Spiel, `game/dev/buildings.html` = Prüfseite |

## Befehle
```
PY=/root/fw/.venv/bin/python; cd tools/blender/buildings
$PY build.py Human_1 Human_2 Human_3 --preview /tmp/x.png [--back] [--low]   # Hochmodell ansehen, etwa 1 Minute, kein Backen
$PY build.py Human_2 --fast      # 1024er Texturen, 1-2 Minuten: zum Prüfen im Spiel
$PY build.py Human_2             # Endfassung: 4096 gebacken, auf 2048 verkleinert
$PY build.py Human_2 --repaint   # nur neu malen aus /tmp/fwbake (nach Änderungen in paint.py), auch mit --fast
$PY flags.py                     # Fahnen und index.json (index.json schreibt build.py auch selbst)
cd /root/fw && node tools/blender/buildings/shots.mjs human orc back schaden schild ruine ablauf nah_Human_2
```
Reihenfolge: Vorschau, dann `--fast` und Screenshot, erst danach die Endfassung.

## Ablauf
1. Jedes Bauteil erzeugt Hochmodell und Spielmodell in derselben Lage. `A.add(teil.at(T(..), R('y', 90)))` setzt es. `A.warp()` am Ende verzieht alles leicht gemeinsam.
2. `lowpoly()`: Strahlen von jeder Fläche nach oben und zur Seite. Was nie sichtbar ist, fällt weg. Kaum sichtbare Inseln bekommen weniger Texel.
3. Beim Backen stehen die Teile 24 m auseinander, damit kein Strahl das Nachbarteil trifft. Gebacken werden Daten (Position, Material, Kante, Maske), Normalen und Fugenschatten. Der große Umgebungsschatten kommt vom zusammengesetzten Haus.
4. `paint.py` malt daraus: Kanten hell, Fugen dunkel, Schmutz unten, Moos oben und im Schatten, Rost, Risse. Änderungen hier brauchen kein neues Backen.

## Ein neues Volk bauen
1. `tools/blender/buildings/<volk klein>.py` mit `BUILD = {'1':..., '2':..., '3':..., 'ruin':...}`. Der Dateiname ist der Name aus der Spalte Race in units.csv, klein geschrieben.
2. In `flags.py` ein Wappen zeichnen und in `RACES` eintragen (`emblem`, `color` = Wappenfarbe, `ragged` 0..1, `trim` = Borte, `rubble` = Farbe der Trümmer).
3. `build.py <Volk>_1 <Volk>_2 <Volk>_3 <Volk>_ruin`. `index.json` meldet das Volk an, im Spielcode ist nichts zu ändern.

Fehlt ein Volk oder eine Stufe, nimmt das Spiel die nächstniedrigere Stufe oder ein anderes Volk.

### Maße
x rechts, y oben, z vorn (Tor). Radius 5,5 m, Stufe 3 bis 6,5 m. Höhe etwa 6 / 9 / 12 m. Höchstens 14.000 Dreiecke. Die Kamera schaut steil von oben und sieht auch Rückseiten: Dächer, Höfe und Rückwand zählen so viel wie die Front. Gesichter und Statuen nach oben neigen. 15 bis 25 Prozent der Fläche in Teamfarbe.

### Knoten
`A.node(name, (x,y,z), yaw_grad, größe)`
- `fire_*` Flamme, Größe etwa 0,6 bis 1,9
- `flag_pennant_*` Wimpel am Mast (weht für alle Häuser in dieselbe Richtung)
- `flag_banner_*`, `flag_hang_*` hängendes Tuch, Oberkante am Knoten, Vorderseite = yaw. Größe 1 = 1,1 x 2,35 m
- `muzzle_*` Schusspunkt des Turms

### Materialien (`core.py`)
STONE heller Haustein, ROCK Fels, TILE Dachziegel (Team), WOOD, IRON, GOLD, SILVER, BONE, HIDE Fell, CLOTH Tuch (Team), ROPE, GLOW Glut (leuchtet), STATUE, VOID dunkle Öffnung, ASH verkohlt. Für weitere Völker fertig, aber noch ohne Prüfung im Spiel: CRYSTAL (leuchtet), LIVEWOOD, LEAF.
`mask=1` auf Holz, Eisen, Stein oder Knochen ergibt abgeblätterte Farbe in Teamfarbe. Neues Material: Nummer in `core.py`, Zweig in `paint_all`, Vorschaufarbe in `PAL` (bake.py).

### Teile (Auszug)
| Bereich | Funktionen |
| --- | --- |
| Stein | `block`, `wall`, `stone_house` (vier Wände, Ecksteine, Giebel), `round_tower`, `slab_ring`, `merlons_line`, `merlons_ring`, `corbels_ring`, `floor_disc`, `flags_floor`, `arch_door` (Füllung wood, iron, portcullis, dark), `window` |
| Dach | `roof_plane`, `gable_roof`, `pyramid_roof` (4 = eckig, 8 = rund) |
| Holz und Eisen | `beam`, `plank_panel`, `log`, `stake`, `band_ring`, `plate`, `rivets`, `rope_wrap`, `chain`, `ring_soup` |
| Orcs | `tusk`, `rag`, `palisade`, `rail`, `tent_rows`, `hide_hang`, `standard`, `tusk_gate`, `skull`, `lattice_tower`, `campfire`, `paint_band` |
| Menschen | `falcon`, `pedestal`, `buttress`, `battlement_tower`, `side_tower`, `curtain`, `fires`, `broken_wall`, `rubble` |
| Fels und Kleinkram | `rock`, `rock_pile`, `paving`, `lathe`, `cannon`, `fire_bowl`, `crate`, `barrel` |
| Skulptur | `sculpt(f, lo, hi, schritt, material, dreiecke, rng)` aus Abstandsfeldern: `ell`, `cap`, `bx`, `smin`, `smax` |

### Stolperfallen
- Teile, die sich im Hochmodell durchdringen, als getrennte `Piece` anlegen.
- `ext` = größter Abstand zwischen Hoch- und Spielmodell. Zu klein gibt Löcher, zu groß verzerrt Kanten.
- Tücher über `rag` haben zwei Seiten. Die Funktion `fn(u, v, off)` muss `off` nach außen verschieben, daran erkennt der Baukasten die Vorderseite.
- Die Maschine hat 15 GB Speicher: nur ein Haus zur Zeit backen.

## Im Spiel: `createBuildings({ scene, quality, renderer, camera })`
`load(races, onProgress)` oder `load({ races, onProgress })`, `update(sim, time, dt)`, `handle(event)`, `pickables` (`userData.barracksId`), `setMatch(sim)`, `setQuality(q)`, `muzzle(id, vec3, nr)`, `top(id)` = Höhe für den Lebensbalken.
- Ein Zeichenaufruf je Volk und Stufe (instanziert), dazu je Volk Fahnen, einmal Flammen, Teilchen, Trümmer, Bodenfleck.
- Stufe, Schaden, Schild und Einsturz liest `update` aus `sim.barracks`. Ein verpasstes Ereignis stört deshalb nicht.
- Unter 60 % Leben Rauch und ein Feuer, unter 30 % mehr, unter 15 % am meisten. Ruß wächst mit dem Schaden.
- Teilchen rechnet die Grafikkarte, die Puffer ändern sich nur bei neuen Quellen.
- Qualität low verkleinert Texturen auf 1024 und halbiert Rauch und Funken. Texturgröße gilt nur beim Laden.
