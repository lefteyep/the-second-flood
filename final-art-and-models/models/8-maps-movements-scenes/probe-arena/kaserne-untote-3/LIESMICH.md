# Nightsworn-Kaserne Stufe 3 und neue Ruine (24.12.2026)
1. `a/` nach `game/assets/arena/` (bau_untote.json und lod.json ersetzen, elfu3_c/n/x neu). bau_untote.json und lod.json gehören zusammen.
2. `python3 einbau_kaserne3.py <arena-modul.js>`
- Stufe 3: 45.960 Dreiecke, grob 20.646 / 7.443, aus modelle/untote/BarracksUndead3. 13 leuchtende Scheiben als eigenes Teil `Scheibe`.
- Ruine: aus Stufe 2 zerlegt, nutzt deren Bilder (elfu2). 20.000 Dreiecke, dazu 694 volle Bruchsteine zu je 44 und 113 Schindeln, zusammen rund 53.000. 4 Zeichenaufrufe.
- Grafikspeicher zusätzlich etwa 8 MB. Zeit nicht gemessen.
- Neu bauen: skripte/kaserne_untote.py 3, ruine_untote.py, scheiben_untote.py, dann lod.mjs.
