# Alles nach dem Zeichnen der Szene (zweiter Patch, 24.12.2026)
**Stand 2:** Auf „Hoch“ sinkt die innere Auflösung nie unter 0,66 (`boden` in `post.js`), Wunsch aus der Abnahme (`leistung/abnahme.md`). Darunter spart es kaum Zeit und wird sichtbar weicher. „Mittel“ und „Niedrig“ dürfen weiter hinunter. Bilder und Zahlen unten ändern sich dadurch nicht.

Grundlage: `browser/quellstand-7-zwischen.tar.gz` **plus** `../1-regelung/regelung.patch` (Stand 2). Einbau im Quellordner: `patch -p1 < nachbearbeitung.patch`.
Beide Patches nacheinander auf einen frischen Zwischenstand 7 angewendet ergeben genau den geprüften Stand.

Neu: `render/bild/bild.js` (alle Schritte), `render/bild/hochrechnen.js`, `tools/bild-anpassen.mjs`. Geändert: `arena/arena-modul.js`, `arena/index.js`, `post.js` (eine Zahl), `regler.js` (untere Grenze).
Wird der Arena-Baustein neu geholt: `arena-holen.sh`, dann `arena-anpassen.mjs`, zuletzt `bild-anpassen.mjs`. Das Skript bricht ab, wenn eine Stelle nicht mehr passt.
`render/hochrechnen.js` wird danach nicht mehr gebraucht.

## Was billiger wird, bei gleichen Formeln
| Schritt | vorher | jetzt |
| --- | --- | --- |
| Eckenschatten | halbe Auflösung, 20 Proben aus der vollen Tiefe | halbe Auflösung, 12 Proben aus einer eigenen halben Tiefe |
| Sonnenstrahlen und Wolkenschatten | halbe Auflösung, 18 Schritte | Viertelauflösung, 14 Schritte, mit Tiefenfilter an den Figuren |
| Feine dunkle Linien | überall 17 Zugriffe | Flächen ohne Kante nach 9 fertig |
| Leuchten | 10 Durchgänge | 7, rechnerisch gleiches Ergebnis |
| Hochrechnen und Schärfen | 2 Durchgänge, dazu ein Puffer in voller 4K-Größe | 1 Durchgang, der Puffer (33 MB) entfällt |
| Stufenwechsel | alle Puffer neu | Puffer bleiben, nur der Ausschnitt ändert sich. Ausnahme: beim ersten Anstieg über 0,84 einmal neu |

- Schärfe richtet sich nach der Stufe, damit ein Wechsel nicht auffällt. Bei voller Auflösung läuft weder Hochrechnen noch Schärfen.
- Kantenglättung bleibt vierfach: Auf dem PC war sie nicht sicher messbar, und das Hochrechnen braucht glatte Kanten.
- Zeitliches Hochrechnen (wie FSR 2) ist bewusst nicht dabei: Es braucht Bewegungsdaten von jeder Figur und jedem Zauber, also Eingriffe in alle Shader, und Zauber ziehen leicht Schlieren.

## Geprüft (Software-Grafik, keine Grafikkarte)
- Rechenzeit der Schritte nach der Szene, 4K bei 0,76: 1588 auf 765 ms. Das sind Prozessorzeiten und zeigt nur das Verhältnis, nicht die Zeit auf der Karte.
- Nur die Nachbearbeitung, volle Auflösung, vorher gegen nachher: mittlere Abweichung 0,9 bis 1,1 von 255. 0,2 bis 0,3 % der Bildpunkte weichen um mehr als 8 ab.
- Abstand zum vollen 4K-Bild (PSNR, höher ist besser):

| Blick | 0.5 bei 0,56 | Zwischenstand 7 bei 0,76 | neu bei 0,76 |
| --- | --- | --- | --- |
| nah | 34,5 | 36,6 | 36,5 |
| normal | 34,2 | 36,0 | 36,0 |
| weit | 31,8 | 34,6 | 34,8 |

- Bewegung, acht Bilder mit laufenden Soldaten und bewegter Kamera: Abweichung der Bildänderung vom vollen 4K-Bild 3,2 (neu, 0,76) gegen 4,1 (0,56). Unruhe insgesamt 2 % über voller Auflösung. Keine Schlieren, weil kein altes Bild verwendet wird.
- Stufen „Hoch“, „Mittel“ und „Niedrig“, Stufenwechsel, 4K und Heldenmenü laufen ohne Fehler.

## Was man sieht
Bei 0,76 ist das Bild deutlich schärfer als heute, Kanten von Nadel, Schwertern und Beckenrand sind glatt statt gezackt. Gegen echtes 4K fehlt etwas feinste Körnung im Stein. Gegen Zwischenstand 7 bei gleicher Auflösung ist kaum ein Unterschied zu sehen, nur minimal weniger harte Körnung.

## Bilder
`bilder/`: nah, normal, weit in 3840x2160 und drei Ausschnittblätter in Originalgröße. `bewegung/`: je acht Bilder, Ausschnitt 1920x1080 aus dem 4K-Bild. „heute“ ist mit dem Zeichenweg von 0.5 (ohne Hochrechnen) auf Zwischenstand 7 erzeugt, nicht mit der alten Version selbst.

## Offen: Messung auf Paulos PC
1. 4K, `view.arena.dynamic = false`, feste Auflösung 0,76 und 1,0, gleiche Szene, `view.arena.gpu`: Stand 7 mit Patch 1 gegen Patch 1 und 2. Budget für diesen Teil: 1,5 ms.
2. Einzeln: `view.arena.raw.BILD.hoch.zeige()` (nur Hochrechnen, kostet bei jeder inneren Auflösung gleich viel).
3. Großer Kampf mit mehreren Zaubern: Zauber sind in den Bildpaaren hier nicht enthalten, bitte dort auf das Leuchten achten.
4. Aus der Abnahme, bitte mit ansehen: helle oder dunkle Säume um Figuren vor Dunst und Sonnenstrahlen, und ob ein Stufenwechsel beim Schwenken aufblitzt. Fällt etwas auf, nur diesen Schritt zurücknehmen.
