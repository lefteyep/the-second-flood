# Armeen schneller zeichnen
Grundlage: `browser/quellstand-7-zwischen.tar.gz` plus `polygone-paket-3.tar.gz` (Paket 2 geht auch). Reine Anzeige, `sim/` bleibt unberührt.

## Einbauen
1. Polygon-Paket wie in dessen LIESMICH (Ordner `neu/`, dann `polygone.patch`). Passt auf quellstand-7-zwischen.
2. Im Wurzelordner `patch -p1 < armee.patch`. Ändert `crowd.js`, den Einheiten-Teil von `materials.js` und eine Zeile in `overlay.js`, neu ist `schattennetz.js` (alles in `game/js/render/`). Aus dem frischen Quellstand geprüft.

Neue Modelle brauchen nichts Besonderes, die Netze werden beim Laden angepasst.

## Was es macht
| Änderung | Wirkung |
|---|---|
| Figuren vor der Arena zeichnen, nahe zuerst (renderOrder -2 bis unter -1, mit „Arena und Gebäude schneller zeichnen“ abgesprochen) | Boden hinter Figuren wird nicht mehr berechnet |
| Feuerlichter außer Reichweite und Schattenabfragen auf der lichtabgewandten Seite überspringen | Ergebnis war dort immer null |
| Eigenes Schattennetz ohne doppelte Punkte | Fußsoldat 5.712 statt 8.699 Punkte, alte Figuren rund 35 bis 70 % weniger |
| Schatten nur, wenn er ins Bild fallen kann (Sonnenrichtung statt fester 5 m) | 49 auf 36 Schattenfiguren bei 9 m, 61 auf 57 bei 17 m |
| Runde statt eckige Flecken unter Figuren | rund ein Fünftel weniger Fläche je Fleck |
| Umkreis aus der echten Körperlänge statt nur aus der Höhe (Ritter 2,5 statt 2,1 m, Eberreiter 2,4 statt 1,8 m) | behebt einen alten Fehler: lange Figuren konnten am Bildrand zu früh verschwinden. Wichtig für Vierbeiner |
| 16-Bit-Punktnummern, wo sie reichen | weniger Grafikspeicher |

## Gemessen (Cloud, ohne Grafikkarte)
Mittel über 40 Bilder, rund 150 Einheiten. Punkte in der Schattenkarte:
| Kamera | vorher | nachher |
|---|---|---|
| 9 m | 354.000 | 214.000 |
| 17 m | 445.000 | 315.000 |
| 44 m | 606.000 | 440.000 |

Software-Darstellung, 1280x720, 9 m, ein Lauf: Anteil der Figuren am Bild (mit minus ohne Figuren) 930 auf 736 ms. Das zeigt nur die Richtung, nicht die Zeit auf der RX 5700 XT.

**Zeiten auf der RX 5700 XT fehlen noch.** Ausgangswert (vom Koordinator, 4K bei 0,76, ruhige Szene): 12,4 ms je Bild, davon Figuren 2,3 ms und Arena 6,0 ms. Eine ältere Angabe von 1 ms aus 42 war durch gestapelte Zauber verfälscht.

Prozessor (vor dem Patch, quellstand-6 mit Polygon-Paket): `crowd.update` 0,04 bis 0,09 ms, 13 bis 15 Zeichenaufrufe, 8 bis 13 KB je Bild. Hier ist nichts zu holen.

## Bitte auf Paulos PC messen
4K, innere Auflösung fest 1,0 und 0,76, gleiche Szene, jeweils nur Polygon-Paket gegen Polygon-Paket plus armee.patch: Kamera 10, 17 und 46 m, dazu einmal `view.crowd.group.visible = false`.

## Bilder
`bilder/`: 3840x2160, gemalter Fußsoldat und neuer Orc-Krieger, innere Auflösung 0,67 (Voreinstellung). Ausschnitte in Originalgröße, oben vorher, unten nachher.
Was man sieht: keinen Unterschied. Mehr als 12 von 255 Stufen Abweichung haben höchstens 0,005 % der Bildpunkte. Die nachgesehenen Stellen waren zufällige Staubkörner. `fahrt/`: acht Bilder mit springender Kamera, 640x360, ohne Staub; dort höchstens 0,006 %, einzelne Bildpunkte.

## Geprüft und nicht gemacht
- Weniger Bewegungsbilder in der Ferne: Die Bewegungen sind schon vorgerechnet, es würde weder Prozessor noch Karte entlasten.
- Überblendungen nur nah: betrifft im Mittel 5 bis 8 Figuren zugleich, würde als Ruck auffallen.
- Gefallene als Standbild: laufen schon in gröberen Stufen, bei 13 bis 18 Körpern kein messbarer Posten. Volle 72 Körper nicht gemessen.
- Punkte weiter packen: Punktreihenfolge ist durch das Polygon-Werkzeug schon gut.

Der Umkreis kam nach den Bildvergleichen und Punktzahlen dazu. Nachgeprüft: Patch passt auf den frischen Quellstand, Spiel läuft.

Planung für die neuen Völker: `neue-voelker-technik.md`.

## Hinweise
- Die Testseite `dev/crowd.html` (und `tests/render/check.mjs`) bricht schon in quellstand-7-zwischen ab: `BAU[name] is not iterable` in `buildings.js`. Geprüft wurde deshalb im echten Spiel.
- Der neue Orc-Krieger wird in der letzten Stufe übergangen (110 mm Abweichung), sein Schatten hat 12.000 Dreiecke.
- `pruefen/`: die Messskripte zum Nachlesen. Die Pfade (`/root/w/...`) sind fest eingetragen und müssen angepasst werden.
- Ändert jemand den three.js-Lichtbaustein, meldet die Konsole „Lichtbaustein geändert“, und die Figuren nehmen den normalen Weg.
