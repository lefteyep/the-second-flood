# Messliste Polygone (Rest)
Stand 2026-12-24. 8 m und 17 m sind fertig, Kontrollwerte ruhig. Es fehlen nur diese Läufe.

**Aufruf:** `bash "C:\Users\(name)/Desktop/Spiele-Austausch/claude/polygone/werkzeug/reihe4.sh" > ergebnis.txt`
Holt und löscht `karte-belegt.txt` selbst. Vorher nicht selbst sperren, sonst wartet das Skript 10 Minuten je Reihe und lässt sie dann aus. Dauer ungefähr 5 bis 6 Minuten.

Testseite: Version 0.5, Kamera 50 Grad, 150 Soldaten, Qualität hoch, innere Auflösung fest (`arena.dynamic = false`). `gross` ist die Bildgröße gegenüber 1920x1080: 1 = Full HD, 1.52 = 4K bei 0,76, 2 = 4K voll.

| Nr. | Kamera | Bildgröße | Szene | Dreiecke der Figuren |
|---|---|---|---|---|
| 1 | 48 m | Full HD | Arena allein, Spiel wie es ist, Baustein | 5 Mio. |
| 2 | 48 m | 4K bei 0,76 | Arena allein, Spiel wie es ist, Baustein | 2,5 Mio. |
| 3 | 17 m und 8 m | 4K bei 0,76 | Baustein | 2,5 Mio. |
| 4 | 17 m | 4K voll | Arena allein, Baustein | 1,6 Mio. |
| 5 | 17 m | halbe Full-HD-Größe | Baustein | 5 Mio. |
| 6 | 17 m | Full HD | Baustein, Arena wirft keine Schatten | 5 Mio. |
| 7 | 17 m Full HD, 8 m 4K bei 0,76 | | 300 Bilder für die langsamsten 5 % und 1 % | 5 / 2,5 Mio. |
| 8 | 8 m und 17 m | Full HD | Bildvergleich: nur Vorderseiten gegen beide Seiten (keine Zeiten) | |

Vor und nach jeder Reihe 1 bis 7 steht eine Kontrolle: Arena allein, 17 m, Full HD. Sie lag bisher bei 4,4 bis 6,0 ms. Liegt sie darüber, zählt die Reihe nicht.

**Nr. 3 ist am wichtigsten**, danach Nr. 1 und 2.
