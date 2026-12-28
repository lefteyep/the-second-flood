# Zauber der drei neuen Völker (Tideshell, Bronzehorn, Dunefang)
Stand 24.12.2026. Nur Anzeige, js/sim unverändert. Schalter neueVoelker bleibt false. Bild: ../bilder/voelker-zauber.jpg

## Einbauen
Grundlage: browser/quellstand-15-zwischen (enthält schon abendhof-0.8).
1. `game/assets/fx/herde.webp` nach game/assets/fx/ kopieren.
2. `patch -p1 < voelker-zauber-15.patch`. Auf frischer Kopie geprüft: gleicher Baum, 40 von 40 Regeltests.

## Was neu ist
- vfx/natur.js: gerechnetes Wasser (Wellenfront, Ring, Krone), Krallen- und Hufspuren, Tiere aus Staub.
- Tideshell: Flut rein und raus als Wasserring; Iva Harpune am Seil, Wasserring, echte Welle; Anchor Man Ankerwurf, Ring, drei zusammenlaufende Ringe. Harpunen für Harpooner und HarpoonCrab.
- Bronzehorn: Stampede als Ochsenherde mit Hufspuren; Schildwall; Zauber von Tarek und Nara.
- Dunefang: Beute mit Krallenspur, hängendem Stoßzahn und je umstellter Seite einer kreisenden Hyäne; Rauk mit Rudel; Hekka mit Eisenkugel an der Kette. Stoßzahn als Geschoss.
- Trefferstreifen (wucht/teilchen.js) sind nah an der Kamera bis 24 % dünner und kürzer.
- Der Tierbogen wird erst geladen, wenn Bronzehorn oder Dunefang mitspielt: rund 14 MB Grafikspeicher.

## Kosten, zehn große Zauber auf einem Fleck (`VOLK=drei node tools/zauberkosten.mjs high|medium|low`)
| Stufe | Teilchen | Zeichenaufrufe | durchsichtige Fläche in Bildschirmen |
| --- | --- | --- | --- |
| Hoch | 696 | 8 | 12,3 |
| Mittel | 528 | 12 | 10,2 |
| Niedrig | 194 | 8 | 5,6 |
Obergrenze ohne Verdeckung. Zeit auf der echten Karte NICHT gemessen. Zuerst dort prüfen: mehrere Stampedes zugleich auf Hoch.

## Fallen
- core.js ersetzt pow(a,b) durch pow(max(a,0.),b): pow(negativ, 2.) wird 0. Für Quadrate x*x schreiben.
- Mit den neuen Völkern nur einen kopflosen Browser zugleich starten, sonst geht der Speicher aus.

## Werkzeug
geisterbogen.mjs <quellordner> <bild.png> zeichnet den Bogen aus BH_Ox und DF_JawHyena, schaerfe.py <png> <webp> schärft ihn. neu.mjs <quellordner> <ziel> <Held> "Q:750;stampede:300" macht Kampfbilder.

## Treffer 3: keine Funken in Form einer Hand (nach voelker-zauber-15.patch einspielen)
`patch -p1 < treffer-3.patch` ändert nur wucht/teilchen.js und wucht/wucht.js.
Ursache: alle Striche begannen an einem Punkt, wurden nach außen breiter und endeten stumpf. Jetzt höchstens drei lange, spitze Striche nacheinander in weit getrennte Richtungen; der Rest feine Glutpunkte, dazu Metallsplitter (Fetzen Sorte 3) und Staub. Dunkle Spritzer ebenso verteilt. Tuchfetzen haben Falten und einen ausgefransten Rand.
Prüfung: messen/finger.mjs <teilchen.js> zählt für 24.000 Zufallstreffer, ob vier oder mehr Striche fingerartig stehen (vorher 16 bis 100 % der Treffer, jetzt 0). messen/bildfolge.mjs macht echte Kampfbilder, eines je 33 ms.

## Hinweise vom Klang-Thread (24.12., 06:29 UTC, hier nicht nachgeprüft)
- Klänge zu diesen Zaubern: ton/volkston-16. Bei Rauk R, Hekka R und Nara R hängt der Klang an der Zahl der effect-Meldungen (Tabelle FOLGE in audio/sounds.js). Ändert sich diese Zahl, die Tabelle anpassen.
- Mit den vier Karten zusammen stößt voelker-zauber-15.patch in render/vfx.js an einem Abschnitt an (nat.begin, nat.update). Handkorrektur: ton/LIESMICH.md, Ende des neuen Abschnitts.
