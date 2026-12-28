# Umwelt: die Arena reagiert auf Kampf und Zauber
Grundlage: quellstand-4 (Version 0.3). Ab quellstand-5 (Version 0.4) ist er schon im Spiel, dort nichts mehr einbauen. Eigener Ordner, `arena-modul.js` bleibt unverändert.

## Einbauen
1. `umwelt/` nach `game/js/render/umwelt/` kopieren (6 Dateien, keine Bilder, keine Ladezeit außer dem Skript). Falls die Seite eine Dateiliste hat, dort eintragen.
2. Im Wurzelordner `patch -p1 < umwelt.patch` (ändert nur `view.js` und `vfx.js`).
3. Wahlweise `dev/umwelt.html` nach `game/dev/`: gestellte Szene, `?x=&z=&q=`.
Fehlt der Baustein oder wirft er beim Laden, läuft das Spiel ohne ihn weiter.

## Was er macht
- Zauberlicht auf Stein, Wasser, Kasernen, Figuren, Dunst und Teilchen: hoch 8, mittel 6, niedrig 3 Lichter, die schwächsten fallen weg. Hängt an jedem `a.light(...)` in vfx.js. Die drei `lamps` dort werden dadurch nicht mehr gebraucht.
- Spurenkarte (Draufsicht der Arena, 2048², niedrig 1024²): Ruß rund 50 s, Glut in den Fugen 5 s, Reif 13 s, Nässe 25 s. Dreht mit der Brücke mit.
- Becken: Wellenrechnung auf 160² Punkten, läuft nur, wenn das Becken in der Nähe des Bildes und in Bewegung ist.
- Druckwellen biegen Gras, Büsche, Banner, Fahnen und Flammen und schieben Luftteilchen und Bodennebel (6 gleichzeitig).
- Loses je Ecke, Glut und Eissplitter fliegen, springen, bleiben liegen. Luft und Bodennebel je Volk, niedrig aus.

## Schnittstelle: `view.umwelt`
- `stoss({ art, x, z, dx, dz, kraft 0..1, radius, element, nach, sanft })`, dieselben Felder wie bei `wucht.on`. element: feuer, blut, geist, sturm, frost, licht, natur, schatten, gift, staub.
- `licht(x, z, reichweite, [r,g,b], stärke, dauer, nach, höhe)`
- Ohne Weiteres leitet er alles aus den Spielereignissen ab. Mit dem Wucht-Baustein: auf quellstand-5 `../wucht/wucht.patch` anwenden. Er schließt beide zusammen und ändert eine Zeile in `umwelt/index.js`, damit Zauber, Brücke und Heldentod weiter von hier kommen. Nur `extern = true` von Hand zu setzen reicht nicht, dann bleiben Zauber ohne Reaktion.

## Geprüft
Software-Darstellung: gestellte Szene mit vier Zaubern, Wechsel niedrig, mittel, hoch und Laden anderer Ecken, ohne Fehlermeldungen (Version 0.3). Echte Partie mit 137 Einheiten hoch und niedrig (noch auf quellstand-3). Eigene Rechenzeit rund 0,1 ms je Bild ohne Zauber, 4 bis 8 zusätzliche Zeichenaufrufe.
Nicht geprüft: Bildrate auf einer Grafikkarte, Online-Partie.

## Fallen
- Neue Bodenstoffe werden beim Laden automatisch angebunden, wenn sie MeshStandardMaterial sind und in `arena.raw.welt` hängen. Stoffe, die später dazukommen: `umwelt.stoffe(objekt, 'bau' | 'figur')`.
- Wer den Wasserstoff umbaut, muss `float welle(vec2 x)`, `vec3 nn=normalize(` und `gl_FragColor=vec4(k,1.);` behalten, sonst fehlen die Wellen.
- `HELL` in `index.js` ist auf Sonnenstärke 8,6 eingestellt.
