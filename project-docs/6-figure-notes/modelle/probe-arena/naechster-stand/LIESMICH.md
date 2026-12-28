# Nächster Stand der Arena, noch nicht freigegeben (24.12.2026)
Wartet auf die Schichten des Look-Threads. Bis dahin gilt browser/. Zum Ansehen: diese drei Dateien über eine Kopie von browser/ legen.
- Steinkante (Stoff `kante`, Texturen a/kante_c und a/kante_n): Radius 15,19 bis 15,91, 0,66 m hoch, an den Brücken offen, vier Mulden bis 0,92 m. Ersetzt die alte Brüstung an derselben Stelle.
- `U.belichtung` (1,34 vor der Umrechnung auf den Bildschirm) mit weicher Kurve in den hellen Stellen, `U.himmel` (1; 0 = aus): links kühl, rechts warm, kräftige Farben werden zu drei Vierteln ausgenommen, in den Höfen nur 35 %. Beides im letzten Bildschritt, keine Änderung an Bodenstoffen, Fels oder Wasser.
- Zahnräder glatter und dunkler, helle Kante an den Zähnen.
- Gemessen: Mittel Kampf 0,43, weit 0,39 (Schlachtbild 0,42); ausgebrannte Punkte unter 0,01 %. Rot zu Blau auf dem Boden, weite Ansicht: links 0,95, Mitte 1,18, rechts 1,25.

## Ecken von Menschen und Orcs (dazu, 24.12. 00:22 UTC)
- Menschen: Rasen aus einzelnen Halmen (nimmt die Farbe des Bodens an), zwei bis vier Kornfelder, Blattbüschel entfallen, Boden in großen Tonflächen. Weiter weg wird nur ein Teil der Büschel gezeichnet (`HALME`).
- Orcs: Schlackefelder, Glutrisse (neue Textur a/land_orcs_e, muss mitgeliefert werden), Ocker in drei Tönen. Wege und Hof bleiben frei.
- Alle Ecken: Felsen hinter dem Rand, am Südrand flach.
- Dreiecke: Kampf 3,24 Mio, weit 6,87 Mio (vorher 3,19 und 5,79).

## Schneller zeichnen (24.12. 00:30 UTC)
- `a/lod.json` (neu, muss mitgeliefert werden): zwei grobe Dreieckslisten je Netz, gleiche Punkte. `stufe(k)` tauscht sie nach Kameraabstand (`FESTE`, `LOD`).
- Feste Schatten: `festeSchatten()` zeichnet nur bei neuem Ausschnitt, Brückendrehung oder `arena.neu()`. Sonst kopiert `kopf` ihre Tiefe und nur Bewegliches wird gezeichnet. Fest ist alles unter `welt` und jede Gruppe mit `userData.fest = true` (z. B. Kasernen). Nach Ausbau oder Einsturz `arena.neu()` rufen.
- `ladeArena({ packen: t => kompakt(R, t) })` packt die Texturen beim Laden.
- Vorschläge aus browser/bausteine/arena-anpassen.mjs sind eingebaut (Dunst, Wolken halb, Farbformat, ZIEL, Boden zuletzt).

## Alle vier Ecken (24.12. 00:50 UTC)
- Nach browser/ kommt alles aus diesem Ordner, auch `kompakt.js` und alles in `a/` (dort liegt der ganze Satz, nicht nur das Geänderte; figur*.json gehört nur zur Probe).
- Untote: Aschefelder, eingefasste Grabbeete, Kaserne noch die alte. Elfen: Moos, Laub, lückiger Rasen.
- Hofpflaster ruhiger, Unterschiede von Stein zu Stein. Randfelsen in gemischten Größen, unten verbunden (`Randfels`, ein Aufruf je Form und Ecke).
- `fels_c`, `fels_n`: schwarze Backfehler geschlossen (skripte/felsloch.py). Dunst am äußeren Rand ohne harte Linie (`FOG`).
- Texturen: 309 MB gepackt statt 1.238 MB, gerechnet aus den Größen, dazu 49 MB ungepackte. Auf echter Grafikkarte nicht geprüft.
- Zahlen in Millionen Dreiecken / Zeichenaufrufen, mit Schatten und 25 Figuren. „Ruhig“ = fester Schatten liegt im Vorrat, „neu“ = er entsteht in diesem Bild neu.
  Kampf ruhig 1,78/344, neu 4,00/860. Weit 1,63/612, neu 4,36/1754. Untote 1,44/508, neu 3,68/1171. Elfen 1,32/429, neu 3,64/1236. Menschen 1,53/249, neu 3,99/1018. Orcs 1,01/253, neu 3,14/766.

## Feinschliff (24.12. 01:12 UTC), Zahlen oben sind überholt
- Fester Schatten aus zusammengelegten Netzen: Name `Werfer`, `userData.festerSchatten`, Ebene 1, die Räder unter `dreh`. Kerzen, Büsche und kleine Steine fehlen darin. Neu gebaut wird nur, was sich geändert hat (`werferNetze`). Figuren zählen nie als fest; andere bewegte Dinge unter `welt` mit `userData.fest = false` ausnehmen.
- `kant` und `moos` hingen an der falschen Stelle und wirkten nie, jetzt an `lights_physical_fragment`; Oberkanten höchstens 1,02 hell, Moos schwächer.
- Neu mitzuliefern: `a/fels_d.webp` (gemaltes Felsmuster aus drei Richtungen, `MAT.felsRand`), `a/elfu1_{c,n,x}.webp` (Kaserne der Untoten Stufe 1 und Ruine), geändertes `bau_untote.json` und `lod.json`.
- Kerzenschein in `land_untote_c` gemalt (skripte/kerzenschein.py nach ablegen.py), Nebel zwischen den Gräbern `Grabnebel`.
- `arm_c`, `arm_n`, `ao_arm` um 1 bis 2 Bildpunkte vergrößert, damit sie sich packen lassen. Texturen: 330 MB gepackt, 4 MB ungepackt (gerechnet).
- Millionen Dreiecke / Zeichenaufrufe, 25 Figuren, „ruhig“ ohne den Schatten der Figuren (weitere 0,8/25):
  Kampf ruhig 1,76/282, neu 3,95/362. Weit 1,61/496, neu 4,44/631. Untote 1,50/450, neu 3,90/567. Elfen 1,38/379, neu 3,80/481. Menschen 1,46/216, neu 4,10/341. Orcs 1,03/224, neu 3,40/360.

- 01:17 UTC: Normalen, die nach innen zeigten (stein_n, elf1_n bis elf3_n, elfu1_n), mit `skripte/normal_rand.py` geschlossen. Nach jedem neuen Backen laufen lassen. arm_c/arm_n sind schon durch 4 teilbar.

## Ohne Räder (01:45 UTC)
Zahnräder sind ganz weg (Teile, Orte, Stoff `zahn`, `zahn_c`, `zahn_n`). Neu, nach `bilder/v5/schlacht-sonnenuhr-v6.png`, alles im Modul gerechnet, ohne neue Dateien: unter `dreh` die Netze `Kette`, `Ankerstein`, `Traeger`, `Gewicht`, `Gewichtband` (drehen als Ganzes mit), unter `fest` `Basalt` (Köpfe unter 5,9 m Tiefe, die Brücke schwenkt darüber) und `Wasserfall` (durchsichtig, ohne Schatten, renderOrder 1). Stoffe `MAT.kette`, `MAT.gewicht`, `MAT.fall`. `winkel()` dreht keine einzelnen Teile mehr.
Nasse Platten der Scheibe rauer (.82 statt .62): bei ganz gedrehter Brücke glänzten sie weiß.
Kosten mit neuem Schatten, 25 Figuren: Schlacht 3,92 Mio Dreiecke / 367 Aufrufe (vorher 3,95 / 362), weit 4,46 / 636 (vorher 4,44 / 631). Nicht auf echter Grafikkarte gemessen.

**Einbau ins Spiel:** Der Entwurf enthält die Änderungen aus `tools/arena-anpassen.mjs` schon, also nicht noch einmal anwenden. Danach `arena-schnell.mjs`, dann `bild-anpassen.mjs`; beide laufen auf diesem Stand (nur Skripte und Syntax geprüft, nicht im Spiel gestartet). `nachbearbeitung.patch` passt auf das Modul nicht, dafür ist `bild-anpassen.mjs` da. Schattencode steht jetzt vor der Nachbearbeitung, weil `bild-anpassen.mjs` sonst alles zwischen den Überschriften „Nachbearbeitung“ und „Größe“ ohne Meldung löscht. In `arena-holen.sh` gibt es jetzt 5 statt 6 Stellen mit `ecken.slice(0, 4)`.

## Näher am Schlachtbild (01:58 UTC)
Basalt jetzt ein Netz aus einzeln gebrochenen Säulen (`MAT.basalt`, Name `Basalt` bleibt). Wasserfälle breiter, neu `Gischt` (renderOrder 2, durchsichtig). Neu `Reste` (Waffen und Schilde, unter `dreh`, `MAT.truemmer`). Boden Scheibe und Brücken: Wege, Pfützen, Schmutz, 17 % dunkler (`skripte/spuren.py`, Vorlagen in `skripte/basis/`). Acht Stundenstücke liegen entlang des Randes statt zur Mitte. Sonne wärmer, Himmel kühler.

## Mulden, Schwelle, Tücher (02:15 UTC)
- Mulden mit dunklem Wasser und je zwei Kettenringen gefüllt (Ringe gehören zu `Kette`).
- `Schwelle` (Stoff `stein`, unter `fest`): Steinreihe zwischen Brücke und Land an allen vier Ecken. Acht halb vergrabene Landplatten dort entfallen, Felsköpfe unter der Fuge liegen 0,9 m tiefer.
- `banner.webp`, `team_x.webp`: Kreis mit acht Strahlen ersetzt durch eine Nadel auf zwei Stufen (`nadelzeichen` in skripte/scene.py). Passen auch einzeln in ältere Stände.
- Millionen Dreiecke / Aufrufe mit neuem Schatten, 25 Figuren: Kampf 4,01/369, weit 4,51/636, Untote 3,96/575, Elfen 3,85/487, Menschen 4,16/345, Orcs 3,47/368. Texturen 327 MB gepackt, 4 MB ungepackt (gerechnet). Nicht auf echter Grafikkarte gemessen.
- Einbaukette auf quellstand-8-zwischen geprüft (Skripte und Syntax, nicht im Spiel gestartet).

## Nach 0.7 (24.12., 03:25 UTC)
Der Stand davor liegt unverändert in ../stand-0.7/.
- Lange Wasserfälle über die Felsstufen (`Wasserfall` ist jetzt ein gewöhnliches Netz, keine Instanzen), Gischt an jeder Stufe.
- Boden der Mitte aus großen Platten (disc_c/n/e), ungleiche Beckenränder mit Kette über den Rand, damit das Becken nicht als Rad gelesen wird. Dünnerer Umriss nah (leistung/kontur, schon enthalten).
- Neu `Beiwerk`: je Ecke ein Netz mit Feldmauern, Holz, Rippen, Spießen, Eisenzäunen, Steinen am Straßenrand (`MAT.beiwerk`, ein Aufruf je Ecke). Ersetzt den Entwurf in ../entwurf-nach-0.7/ (Garben und Holzzäune entfallen).
- Kaserne der Untoten Stufe 2 (`KaserneU2`, elfu2_c/n/x). Stufe 3 noch die alte.
- Gezählt im selben Lauf gegen 0.7 (Dreiecke in Mio / Aufrufe): Kampf 3,24/322 gegen 3,21/319, Brücke 4,16/437 gegen 4,13/435, weit 3,70/589 gegen 3,71/586. Keine Zeit auf einer Grafikkarte.
- **Einbau in quellstand-10 und 11:** `fuer-quellstand-10/js/render/arena/arena-modul.js` ist mit den Änderungen des Spiels schon zusammengeführt (Datei tauschen), dazu aus a/ nur disc_c, disc_n, disc_e, elfu1_n, elfu2_c, elfu2_n, elfu2_x, bau_untote.json, lod.json. Im Spiel gestartet und angesehen, ohne Fehler; 60 Sekunden Kampf. Kaserne Stufe 2 im Spiel auf quellstand-11 geprüft: Turm und Anbau stehen.
