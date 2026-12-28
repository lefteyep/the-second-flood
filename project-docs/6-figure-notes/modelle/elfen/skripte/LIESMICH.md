# Hilfsskripte Elfen (Arbeitsstand, wird noch geändert)
Einrichten: `python3 -m venv v && . v/bin/activate && pip install bpy scipy scikit-image pillow` (bpy 5.3.1, Python 3.13).
- ek.py: Formen aus numpy. `sheet` (Platte mit Relief), `tube` (Schlauch entlang Kurve), `G` (weiche Volumenformen/SDF -> marching cubes), `sign`/`samp` (Zeichen als Relief), `Part` (Netz + Farbe, Rauheit, Metall, Teamfarbe, Leuchten, Knochen), `wear`, `mott`, `dirt`.
- rend.py: alles in ein Netz, Studio, Licht, Kamera. view.py: `python view.py fig_barkguard 0.6 f,bq,face [nur diese Teile]`. Erste Zahl = Feinheit.
- fig_barkguard.py: Beispielfigur. Meter, Blick +X, links +Y.
## Fallen
- Neue Netze über `foreach_set` anlegen. `primitive_uv_sphere_add` mit sehr vielen Teilen hängt minutenlang.
- Ein neues Licht hat in 5.3 einen Knotenbaum ohne Verbindung und leuchtet dann nicht. `fixn` in rend.py verbindet ihn.
- cos/sin am Pol vor einer Potenz auf > 0 begrenzen, sonst NaN und Löcher.
- Schmale Risse mit kleinen Knochenabständen brauchen Feinheit 1, bei 0,5 wirken sie wie geschmolzen.
- Backen in der Cloud: `kit._bake` stellt das Gerät auf HIP/GPU. Ohne Grafikkarte wird das sehr langsam (über 60 s je Schritt statt unter 1 s). `bake` in egame.py nutzt den Prozessor und rechnet Schatten vorher je Punkt aus.
- Material mit Emission auf sehr feinen Netzen: `material.cycles.emission_sampling = 'NONE'` setzen.
- egame.py: macht aus elfkit-Teilen .fig, Texturen, .txt und Prüfbilder im Format des Unreal-Threads (nutzt kit.py, in Unterordner ref/ legen). Beispiel mit Skelett und Bewegungen: game_barkguard.py [fast].

- Falle: Nach dem Reduzieren kann ein Netz ungültige Flächen haben. Dann hängt Blender ohne Meldung beim Wechsel in den Bearbeitungsmodus. Abhilfe: vorher `mesh.validate()` aufrufen (steht in egame.py).
- `poses.py game_<figur> 64,72,...` zeigt Bewegungen in etwa 20 Sekunden ohne Backen.
- elfparts.py und bones.py enthalten Klingen, Bänder, Flügelstoffe, Skelett und Gewichte für alle Elfen.

## Nachtrag 23.12., abends

- `ref/` enthält die korrigierte Fassung 2 der Unreal-Methode, `ref_v1/` die alte. `egame.py` nutzt `kit.unfold` mit eigener Dichte.
- `egame.tuck()` lässt das Unterkleid unter harter Rüstung einsinken, auch in Bewegung. Harte Teile stehen in der Liste `HARD`.
- `gain` hellt die Farbtextur auf (Standard 1,22; Rindenwache 1,35; Kaserne 1,05).
- `fig_barracks.py` und `game_barracks.py -s 1|2|3` bauen die drei Kasernenstufen, `view_bar.py <Stufe> <Q> f,t,g,b` macht Ansichten.
- `fig2glb.py <Name|all> [Stufe] [Texturgröße]` macht aus `.fig` eine `.glb` für den Browser. Es liest nur das `.fig`-Format und geht daher auch für andere Völker. Umgebungsvariablen: `FIG_OUT` (Quelle), `WEB` (Ziel), `TINT` (feste Teamfarbe, nur für Bilder).
- `chkglb.py <Namen> <Clip> <Bild>` lädt die `.glb` wieder in Blender und zeigt sie in Bewegung.
- `group.py <bild.jpg> [q]` macht das Gruppenbild aus `out/web0/`.
- Falle: PIL rechnet beim Verkleinern von RGBA die Farbe mit Alpha vor. Liegt die Teammaske im Alpha, wird die Textur schwarz. Kanäle deshalb einzeln verkleinern.

## Nachtrag 23.12., 23 Uhr: Überarbeitung nach den kleinen Konzeptansichten
- `elfnew.py` enthält die neuen gemeinsamen Teile (Kupferfedern, gerahmte Rindenplatten, zerrissene Stoffbahnen, Spitzschild, weiße Geweihe, Gesichtsmaske, gefasster Bernstein).
- Neu gebaut: RootRam, BarracksElf1 bis 3, Warden, Huntress, MothSeer, ThornWeaver, BladeRunner. `fig_twold.py` und `fig_brold.py` sind die alten Fassungen, die MothSeer und StagRider noch als Baustein brauchen.
- NICHT überarbeitet: BarkGuard, AntlerBow, StagRider (alter Entwurf). Alte Skripte liegen in `alt/`.
- `worker.sh` arbeitet `q4.txt` ab, `RS` und `SPP` als Umgebungsvariablen verkleinern Vorschaubilder.
