# Wucht: Treffer, die man spürt
Grundlage: quellstand-5 (Version 0.4, mit Bewegungen und `umwelt/`). Reine Anzeige, `sim/` bleibt unberührt.

## Einbauen
1. Inhalt von `neu/` in den Wurzelordner kopieren: `game/assets/fx/wucht.webp` (1,1 MB), `game/js/render/wucht/` (3 Dateien), `game/dev/wucht.js`, `tools/duell.mjs`, `tools/streifen.mjs`. Falls die Seite eine Dateiliste hat, die ersten beiden Posten dort eintragen.
2. Im Wurzelordner `patch -p1 < wucht.patch`. Ändert `crowd.js`, `materials.js`, `view.js`, `vfx.js`, `vfx/combat.js` und eine Zeile in `umwelt/index.js`.
Fehlt der Ordner `wucht/`, läuft das Spiel mit den alten Funken weiter.

## Was es macht
- Gemalte Funken, Staub, Steinsplitter und gesprungenes Pflaster (Vorlagen: bilder/v3/effekte), zwei Zeichenaufrufe.
- Kurzer Halt von Schläger und Getroffenem (40 bis 170 ms), danach holt die Bewegung auf. Der Oberkörper gibt in Schlagrichtung nach, auch im Gehen und Schlagen.
- Schwere Schläge: Schwungbogen, Krater, Trümmer, kleiner Kamerastoß. Der Tote fliegt in Schlagrichtung, landet mit Staub, fällt am Rand in die Schlucht.
- Körper bleiben bis 26 s liegen, höchstens 72 / 44 / 22 je nach Qualität.

## Schnittstelle: `view.wucht`
- `on(fn)`: meldet starke Wirkungen { art: schlag, einschlag, aufprall, sturz, huf, einsturz; x, y, z, dx, dz, kraft, radius, farbe, licht, dauer, element }. Das Objekt wird wiederverwendet. `umwelt.stoss` hängt schon daran.
- Zauber meldet weiterhin `umwelt` selbst aus dem Ereignis `effect`. Dafür die eine Zeile dort: `extern` schaltet nur noch impact, Kasernensturz und Soldatentod ab.
- Für den Ton: nach `wucht.events` hängt an jedem `hit` und `impact` `e.wucht = { kraft 0..1, stoff: 'schild' | 'stahl' | 'leder' | 'stein', schwer }`.

## Für die Figuren (crowd.js, materials.js)
- Neues Instanzfeld `iE` = (Neigung x, Neigung z, Drehung, frei), Schrittweite 20 statt 16. Wer crowd.js oder materials.js umbaut, muss es in Farb- und Schattenstoff behalten.
- Trefferbewegungen laufen über `crowd.reactClip`, `crowd.autoReact` ist aus.

## Geprüft (Software-Darstellung)
- Gleiche Partie (Startwert 7, gleiche Aufstellung) 89 s lang mit und ohne Baustein: gleiche Prüfsumme der Simulation.
- 2600 Bilder mit rund 170 Einheiten, 4346 Treffer: keine Fehler, keine ungültigen Werte. Rechenzeit je Bild gleich (0,60 gegen 0,65 ms auf Version 0.3).
- Sturz in die Schlucht gestellt geprüft (8 Körper).
Nicht geprüft: Bildrate auf einer Grafikkarte, Online-Partie, Stufen niedrig und mittel im Bild.

## Werkzeuge
- `node tools/duell.mjs <ordner> <Angreifer> <Opfer> <ab ms> <Bilder> <ms je Bild> '{"tot":true}'`: gestellter Zweikampf.
- `node tools/streifen.mjs <ordner> '{}' <Spielzeit> <Bilder> <ms> '<js>'`: Bildfolge aus einer echten Partie.
- `malen.py <fels.png> <wucht.webp>` baut den Bilderbogen neu. Der Pfad zu `effekte/` ergibt sich aus dem Ort von fels.png (bilder/v3/material/).
