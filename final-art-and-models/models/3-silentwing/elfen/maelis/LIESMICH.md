# Maelis, queen of the Silentwing (HE_MothSeer): mage and healer
Sheet: bilder/v5/elfen/blaetter/ergebnis/silentwing-a-2-maelis-magierin.png. Silver and hair follow Paulo's choice for the Elf soldiers ("Bright silver, pale hair"), not the darker sheet.
State 2026-12-24, 04:20 UTC: body, clothes, crown, staff and movements done. Head is a stand-in (bare shape, blank eyes, smooth hair cap) until kopf/ is finished. Painting over is ordered (flachblaetter/).

| Path | Content |
|---|---|
| spiel/HE_MothSeer.glb + .json | game file: 165,000 / 92,400 / 49,500 / 28,000 / 14,800 triangles with measured fehlerMm, plus a 3,100 shadow level (100); 31 movements; textures 2048 |
| flachblaetter/ | four evenly lit sheets for painting over, with masks and cameras (skripte/mflach.py) |
| bilder/ | model next to the sheet, movements in the game |
| skripte/ | everything below |

## Build
Paths in the scripts are /root/m (scripts), /root/q11 (game source 11), /root/bew (copy of modelle/bewegungen/maelis).
1. maelis.py: all parts as dense grids in pixel units of the first sheet (K = 0.002735 m per pixel, ground at y 768, P3(forward, side, y)). make(q) = quality. sheetview.py shows four views and the staff below the sheet (about 60 s), show.py single parts, stab.py the staff.
2. rigm.py: skeleton, 51 joints -> fig_maelis.json. Metres, Z up, facing +X.
3. mexport.py OUT (TRIS=330000 SIZE=4096 QH=.32 QL=.2, about 8.5 minutes): unwrapped mesh, baked textures, weights.
4. bau.sh OUT "views" names: mpaket.py (levels, colours for the game sun), schatten.mjs (shadow level), einbau.mjs (movements), picture in the real game (about 60 s). maelis-clips.mjs photographs single movements.
Do not run a sheet render and an export at once: together they exceed 15 GB and one is killed.

## Colours in the game (mpaket.py)
Cloth is stored as grey with team mask .90, median linear .24 (CLOTH). Silver x .80, hair and white wood x .34: brighter values burn out to white in the game sun.

## Joints
0 to 23 usual, 24 neck, 25 to 36 split coat, 37 to 40 cape sides, 41 and 42 back hair, 43 to 48 braids, 49 and 50 wide sleeves. The staff is rigid on 20 (itemR); "stab" in the game json is the light in the bud.

## Stand 3 (04:45 UTC): Kopf und Haar
- Kopf aus dem Gesichter-Thread (skripte/kopf2/, Haut und Augen aus der gemalten Textur je Punkt gelesen, `queenhead()` in maelis.py), 0,086 m hoch und 0,027 m zurueck, unterer Hals 0,014 m nach vorn in den Kragen. Haut im Modell mit 1,17/1,22/1,26 aufgehellt, weil sie im Spiellicht zu dunkel war.
- Haar auf dem Kopf: `headhair()`. `kopf/stand-3/` (Haar des Gesichter-Threads) ist die zweite Wahl und nicht eingebaut.
- json: "stab" mit "hand" (Gelenk 13 fuer attack3, cast, castw) fuer die Zaubereffekte, "hit" je Bewegung.
- Bilder: bilder/stand-3-neben-blatt.jpg, bilder/stand-3-gesicht.jpg.

## Stand 4 (05:20 UTC): Oberflaeche und Spielfarben
- Silber mit dunklen Rillen, schwerer Samt mit abgewetzten Faltenkanten, Zoepfe mit Einzelhaaren, weiches Licht im Stab.
- Spielfarben in mpaket.py: Stoff .16, Silber .62, helles Haar/Holz .25, Haut .62 (Gesicht ueber seine Lage am Modell gefunden, weil blasse Haut und helles Haar dieselbe Farbe haben).
- Gemalte Blaetter zuruecklegen: `GEMALT=<Ordner flachblaetter> TRIS=330000 SIZE=4096 QH=.32 QL=.2 python3 mexport.py ZIEL` (mgemalt.py; braucht *-gemalt.png neben den ungemalten Blaettern). Form bis dahin nicht aendern.
- voll/: volles Modell ohne Bewegungen, 4096er Texturen. spiel/: Spieldatei.

## Stand 5 (10:10 UTC): Malerei auf dem Modell
- Die vier *-gemalt.png liegen ueber mgemalt.py auf dem Modell. Stickerei behaelt das Muster des Modells, Stoff und Stickerei bekommen je einen eigenen Ton, abgewetzter Samt wird gedaempft (sonst graue Streifen auf dem Umhang).
- Spielfarben jetzt: Stoff .09 (CLOTH, dunkler Waldgruenton in quellstand-22), Silber .62, Haar und Holz .25, Haut .62. mpaket.py zaehlt das dunkle Futter zum Stoff, vorher blieb es beim Fallen als graue Flaeche sichtbar.
- json: "doppelseitig": true, damit die Innenseiten des Mantels gezeichnet werden.
- bau.sh ZIEL baut die Spieldatei, foto.sh "a:4:0" a fotografiert (Name:Kamerahoehe:Drehung), kopf.sh den Kopf. Im Testspiel nur die Elfen laden, alle Voelker aus quellstand-22 zusammen sprengen 15 GB.
- Bilder: bilder/stand-5-neben-blatt.jpg, bilder/stand-5-im-spiel.jpg. stand-3-neben-blatt.jpg zeigt schon eine Probe mit Malerei.

## Stand 6 (22:20 UTC): nach Geminis Kritik (kritik/gemini/maelis.md)
- Umhang: im grossen Zauber stand er als steifer Streifen ab. umhang.py begrenzt seinen Winkel in cast, castw, ult, victory, victory2 und gibt ihm eine langsame Welle. Neue Bewegungsbank: modelle/bewegungen/maelis/umhang-ruhig/ (die alte daneben ist unveraendert, die Spieldatei enthaelt die neue).
- Stab: Zweige 40 % schlanker und dunkler, Kern breiter und bernsteinfarben (Leuchten in mpaket.py eingefaerbt). Schulterblaetter liegen am Schulterhang. Beides nur mit maelis.NEU=True.
- nachform.py: die Malerei wird auf die Form von Stand 5 gelegt und Punkt fuer Punkt auf die neue Form getragen, neue gemalte Blaetter sind nicht noetig. mexport.py und sheetview.py laufen darueber.
- Haut kuehler (COOL .60, Lippen behalten Farbe), Stoff CLOTH .06, weil quellstand-29 heller zeichnet.
- Geprueft in quellstand-29 (nur Elfen geladen): Stehen, Ruecken, Laufen, Angriff, drei Zauber, Fallen, Gruen, Blau, Rot. Nicht geprueft: volles Match mit allen Voelkern, Bildzeit auf der Grafikkarte.
- kleid.sh "clip:anteil:drehung,..." fotografiert eine Reihe von Momenten. Bilder: bilder/stand-6-neben-blatt.jpg, bilder/stand-6-im-spiel.jpg (vorher/nachher).
- Vorige Fassung (Stand 5): spiel/alt-stand-5/. Offene Kleinigkeiten nach der zweiten Kritik: Gruen und Kettenhemd etwas heller als gemalt, Bernstein im Stab als breite Flaechen statt kleiner Lichter (kritik/gemini/maelis.md).
- voll/HE_MothSeer-voll.glb ist jetzt die fertige Szenendatei aus szenen/skripte/voll-bau.mjs (kampfDreiecke 164999, Bilder kommen vom Kampfmodell, im Spiel units/voll/HE_MothSeer.glb). Mit eigenen 4096er Bildern: voll/HE_MothSeer-voll-mit-bildern.glb. Nach jeder neuen Spieldatei neu bauen.
