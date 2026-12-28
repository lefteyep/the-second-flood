# Große Harpunenkrabbe der Tideshell

## Newest state (24 December, 23:00 UTC): points of the Gemini critique
Picture: `bilder/giant-crab-painting-before-now.jpg`, movements: `bilder/bewegungen-neu.jpg`. State before (saddle frame, complete): `vor-gemini/`.
- Both claws stand open and are turned towards the 50 degree camera; the small one no longer looks like a roll. Gunners lean 22 degrees forward and hold the launcher. Harpoon head long and narrow with short barbs. More seaweed, darker gaps, chalkier barnacles.
- Claws never go into the ground any more (before up to 80 cm in the claw strike, brace and death): `bau.py` lifts the arm, `huelle.py` writes the points it needs. Order: `Q=1 krabbe.py`, `huelle.py`, `bau.py` (13 min, alone on the machine), `packen.sh`.
- Clearance (`frei.py`): big claw at least 44 cm from the harpoon, 28 cm from the saddle, 11 cm from the eyes in every movement.
- Levels 151,999 / 89,974 / 49,985 / 27,938 / 14,914, shadow 5,000; error 8 / 13 / 21 / 33 mm. Replace .glb, .json and the full model together (movements changed). Seen in state 29 + addenda, blue, front and side; no full match, no other team colour.


## Neuester Stand: Sattelgestell unter der Mannschaft (24.12.2026, 21:05 UTC)
Beide Kanoniere knien auf einem niedrigen Gestell aus dunklem Holz und Eisen mit Rückenlehne, 16 cm höher als vorher, damit sie sich von der blauen Decke abheben (Funktion sattel() und HOCH in krabbe.py, Gelenk hips). Alles neu gerechnet, gleiche Dateinamen, Gelenke und Bewegungen.
Schlacht: 152.000 / 89.984 / 49.954 / 27.965 / 14.986 Dreiecke, Schatten 4.999, fehlerMm 0 / 7,7 / 12,5 / 20,0 / 32,7 / 1000, 7,2 MB. Voll: 380.000 Dreiecke, 8,7 MB. Die Fassung davor liegt ganz in vor-sattel/.
Geprüft: im Spielstand 29 mit Nachtrag 2 von vorn, seitlich und hinten, blaues Team; Scheren bleiben in allen Bewegungen mindestens 19 cm vom Gestell weg; Standbilder Tod, Panik, Schuss (bilder/sattel-bewegungen.jpg). Kein ganzes Spiel, keine anderen Teamfarben. Vergleich: bilder/giant-crab-saddle-before-after.jpg. Fotos: skripte/krabbe-foto.mjs (nach tools/ legen).
Packen: stufen.mjs (aus modelle/methode), ruhig.mjs, kleiner.mjs, pack.mjs.

Von Hand in Blender (Python) gebaut nach ../../bilder/v4/keel/krieger/entwuerfe/harpunenkrabbe-final.png. Stand 24.12.2026. Paulos Urteil auf der Übersichtsseite laut deren Thread: "Good" (Bild im-spiel-nah). Noch nicht im laufenden Spiel.

| Datei | Inhalt |
| --- | --- |
| spiel/TS_HarpoonCrab.glb + .json | Schlacht: 151.998 / 89.998 / 49.967 / 27.956 / 14.974 Dreiecke und Schattenform 4.999, jede Stufe mit fehlerMm (0 / 7,5 / 12,4 / 19,4 / 31,9 / 1000), Texturen 2048, meshopt-gepackt, 6,8 MB |
| spiel/TS_HarpoonCrab_voll.glb + .json | Porträt und Auftritt: 380.000 Dreiecke, Texturen 4096, meshopt-gepackt, 11 MB |
| roh/ | .fig mit allen Stufen, Texturen 4096 als PNG |
| bilder/ | Modell, Spielkamera, Bewegungen |

**Maße:** 4,5 m hoch mit Banner, rund 6,5 m lang und 6,8 m breit. Gelenke flach b0.., Teammaske im Alpha der Farbtextur, 30 Bilder/s.
**Bewegungen:** idle, ready, walk (Schleifen), attack (Harpunenschuss, Treffer bei 33 %), attack2 (Riesenschere, Treffer bei 47 %), hit1, death. Für die Flut: awe (3 s), panic (1,6 s, 5,11 m/s, `speed.panic` in der .json), brace, swept, swept2 (alles Schleifen am Ort). Der Bolzen fliegt nicht weg, er schnellt nur vor. Das Geschoss muss das Spiel am Punkt "muzzle" starten.

**Geprüft:** Beinspitzen bleiben am Boden (höchstens 5 cm Abweichung beim Gehen, 8 cm beim Fallen), Schleifen schließen genau, die Riesenschere berührt weder Mannschaft noch Geschütz (abstand.py, 13 Zeitpunkte je Bewegung). In einer privaten Kopie von quellstand-8 an Stelle von OR_WarBeast geladen, blaues und rotes Team, Standbilder.
**Nicht geprüft:** Leistung auf der echten Grafikkarte, Bewegung im laufenden Spiel, gelbes und violettes Team.

**Im Heer (Regel-Thread):** Größe bleibt, Radius 2,0 m, Mitte mindestens 1,7 m vom Rand der Schlucht und der Brücke.
**Flut:** swept reicht bis 1,7 m, swept2 bis 1,0 m unter den Ursprung. Den Ursprung mit dem Wasser anheben. Die Mannschaft bleibt beim Treiben auf der Krabbe. Bilder: bilder/flut-im-spiel.jpg.

**Offen**
- Die Mannschaft ist eine einfache Fassung. Später den Körper des Soldaten nehmen.

**Neu bauen:** in skripte/ `Q=1 python3 krabbe.py` (Teile, 40 s), `python3 bau.py` (Netz und Texturen, 9 min), `python3 paket.py` (GLB), danach aus dem Spielordner `node stufen.mjs EIN.glb AUS.glb 90000,50000,28000,15000 5000` und `node tools/blender/kit/pack.mjs DATEI.glb`. bau.py und orcglb.py enthalten feste Pfade nach /root/k. Nur Bewegungen geändert: paket.py genügt. Bilder: zeig.py, film.py (braucht teile_klein.pkl: krabbe.py mit Q=.4 und anderem Dateinamen), krabbe.html und krabbe.mjs gehören nach game/dev und tools.

**Fallen:** Seile auf der Decke laufen längs und quer, nie strahlenförmig (wirkt sonst von oben wie ein Rad). Muschelfarbe grauer malen als auf dem Blatt, das tiefe Spiellicht färbt sie orange. Die Ebene der Riesenschere muss zur Kamera zeigen, sonst sieht sie von oben wie eine Wurst aus.

**Stufen neu (24.12., 05:55 UTC):** mit dem reparierten modelle/methode/stufen.mjs gebaut. Fläche mit falscher Farbe gegen die feinste Stufe: 0,0 / 0,1 / 0,5 / 2,2 %. Vorher lagen in der leichtesten Stufe 17 % der Dreiecke über Bildstückgrenzen. Im Spiel (Stand 15 und Patch 7) steckte noch die allererste Datei: 7 statt 12 Bewegungen, Stufen bis 5.951 Dreiecke mit fehlerMm 99, dort 11,8 % falsche Farbe. Danach ruhig.mjs (Schlüssel ausdünnen), kleiner.mjs, pack.mjs. In dieser Reihenfolge, sonst wird die Datei 11 MB groß.
