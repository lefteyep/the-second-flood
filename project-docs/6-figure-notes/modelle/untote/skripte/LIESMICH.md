# Untoten-Figuren: Baukasten (hochaufgelöste Skulpturen in Python)
Lies zuerst: `../stil/voelker-neu.md` (Abschnitt Untote, Tabus!), `../stil/stilregeln.md`, dann hier und die Musterfigur `fig_GraveGuard.py`. Alles liegt unter /mnt/project-files/footmen/ bzw. ~/un/skripte.
Ziel: AAA, Blizzard-Niveau, eigene Entwürfe. Der Grabwächter ist der Maßstab für Dichte an Einzelheiten, Metall, Sargform, Siegel.

## Dateien
- sdfkit.py: Rauschen (noise, fbm, cells), Verknüpfung (smin, smax, U, SU), Körper (ell, box, cap, tube, cyl, torus, poly, slab, coffin, longbone), `mesh` (SDF -> Netz, rechnet nur nahe der Oberfläche), `shoot`, `shingle` (Schuppen auf Körper), `chain`, `sag`, `sheet` (Tuch aus Gitter), `drape` (Stoff rechnen, Kollision mit SDF), `baked`, `Fig`.
- untot.py: `skull(o,s,R,jaw)`, `vertebra`, `plate` (Sargplatte + Randbeschlag, Index 0/1), `crown2d` (Volkszeichen: Krone), `lid2d`, `rivets`, `walk`, `candles`/`wicks`/`flames`, `seal`, `strip_paper`, `fist` + `hand_frame` (Knochenhand um Griff; fat>1 = dicker), `rings` (Wickel), `profil`, `arm_bones`, `wraps`, `boot`, `rag`, `finish`, `cloth`, `g2`.
- studio.py: Materialien `MATS`, Licht, Kamera. pruef.py: baut und rendert.
Gemeinsame Dateien nicht ändern (andere arbeiten gleichzeitig damit). Neues kommt in deine eigene Datei; eigene Materialien als `MATS={...}` in deiner Datei. Echte Fehler im Baukasten melden.

## Aufbau von fig_<Name>.py
`H` (Höhe), `fig=Fig('Name')`, Teile mit `@fig.sdf(name, material, knochen, lo, hi, h)` (Funktion P[N,3] -> Abstand) oder `@fig.part(name, material, knochen)` (gibt (Punkte, Dreiecke)), `parts(only)` gibt [(name, material, knochen, netz)], `CLOSE` (Nahansichten), `JOINTS` (Gelenke), wahlweise `FORMAT=(breite,höhe)` der Ansichten.
Meter, Z oben, Blick nach +X, links = +Y, Ursprung am Boden zwischen den Füßen. Ruhehaltung: Stand, Arme leicht abgespreizt, Waffe so, dass Teile sich nicht durchdringen. Knochennamen: root hips spine chest head jaw capeA capeB skirtF skirtB armL/R foreL/R handL/R itemL/R thighL/R shinL/R footL/R; Schulterplatten 'clavL/R'; höchstens 45 Knochen, Zusatzknochen erlaubt (Ketten usw.).

## Prüfen
`cd ~/un && . v/bin/activate && DETAIL=2.2 BILD=.6 python skripte/pruef.py <Name> dreiviertel,vorn,hinten34 [nur,diese,Teile]` -> out/<Name>.jpg, mit Read ansehen. Ansichten: vorn dreiviertel links rechts hinten hinten34 spiel + eigene aus CLOSE. Teile werden zwischengespeichert: nach Änderungen nur die geänderten Teile nennen. `FRISCH=1` baut alles neu. Bei mehreren Bildern gleichzeitig `TAG=x` setzen.
Es gibt nur 4 Kerne und 15 GB für alle: höchstens 2 Läufe zugleich (Warteschlange ist eingebaut, "Platz nach x s"), nie eigene Schleifen daneben. Timeout 600 s setzen. Bereiche (lo, hi) eng setzen, h meist .0012 bis .002, bei großen Dingen .003 bis .006. Ziel bei DETAIL=1: 3 bis 8 Mio. Dreiecke.

## Urteil wie ein Art Director
Umriss von oben und von der Seite, Proportion (Kopf mit Helm höchstens 1/6 der Höhe), nichts schwebt oder steckt durch, keine glatten Plastikflächen, nichts Spielzeughaftes, Gewicht. Hell oben, dunkel unten. Teamfarbe (Material `cloth`, `paint`) 15 bis 25 % der Sicht von oben. Zeichen: Krone unter Sargdeckel. Licht nur aus Kerzen (`flame`).

## Fallen
- Stoffstart außerhalb der Schuppen und Platten beginnen, Kollisionsabstand mindestens .024 über Schuppen, sonst verschwindet das Tuch.
- `basis(z, up)`: Spalte x zeigt bei Schulterplatten nach -X. Punkte auf gebogenen Platten mit dem Bogenradius umrechnen (`on_p` in fig_GraveGuard).
- Gespiegelte Hände: `hand_frame` darf spiegeln, das ist gewollt.
- Rauschen nicht in große Abstände geben (nur Millimeter addieren), sonst entstehen Löcher in den Blöcken.
