# Patch 1: alles vor dem Start vorbereiten
Grundlage: browser/quellstand-7-zwischen. Kein Eingriff in die Spielregeln.

## Einbauen
`patch -p1 < vorwaermen.patch` im Wurzelordner. Neue Datei `game/js/render/vorwaermen.js` in die Dateiliste der Seite eintragen. Kleine Änderungen in main.js, view.js und umwelt/index.js.
Der Patch zauber/zauber.patch passt danach ohne Konflikt darauf (geprüft).

## Was er macht
1. Nach dem Laden wird die Partie aufgebaut, mit allen Kasernenstufen und Ruinen, noch hinter dem Ladebildschirm.
2. Alle Shader werden gemeinsam angestoßen, damit der Treiber sie nebeneinander übersetzt.
3. Jedes Netz wird einmal wirklich gezeichnet, 24 je Schritt, in 320x180, durch Schatten, Bild und Nachbearbeitung. Unsichtbares, Leeres und alles außerhalb des Bildes ist dabei. Neue Effekte in der Szene werden von selbst mitgenommen, ohne Liste.
4. Namen und Balken der Spieler sowie die Rechenbilder für Spuren und Wasser laufen einmal mit.
5. Schatten bekommen feste Stoffe je Art. Vorher hing es von der Zeichenreihenfolge ab, wann eine neue Fassung nötig wurde.

## Messung (Cloud, ohne Grafikkarte)
Ganze Partie, 420 s, 3 je Team, 8399 Bilder zu 50 ms, bewegte Kamera, Zeichenaufrufe nach dem Start leer. Nur Prozessorzeit.

| | vorher | nachher |
| --- | --- | --- |
| Shader nach dem Start | 24 | 0 |
| schlechtestes Bild | 348 ms | 24 ms |
| Bilder über 16 ms | 14 | 2 |
| Bilder über 8 ms | 458 | 92 |
| Mittel je Bild | 4,8 ms | 3,7 ms |
| Prüfsumme der Regeln | 3909262547 | 3909262547 |

Vorher sind die ersten 20 Bilder nicht mitgezählt, nachher schon.
Mit den neuen Zaubern (150 s): 0 späte Shader, schlechtestes Bild 14,5 ms. Zweite Partie mit Orcs nach abgebrochenem Laden: Programme 86 vorher und nachher, Netze und Texturen unverändert.
Bildvergleich: bei 45 s Spielzeit alle Bildpunkte gleich, bei 0,3 s weichen 0,45 % ab (Ursache nicht geklärt, vermutlich Staub und Dunst mit Zufall; mit dem Auge kein Unterschied).
Tests: sim 15 von 15, aufstellung 2 von 2. tests/net/run.mjs meldet einen Fehler ("lobby", erwartet Orc, bekommt Human). Er kommt genauso ohne den Patch.

Nicht gemessen: Zeiten auf einer echten Grafikkarte und wie viel länger das Laden auf dem PC dauert.

## Auf dem PC prüfen
- Bilder über 50 ms in den ersten 60 s und in einer ganzen Partie, vorher und nachher.
- `__fw.view.renderer.info.programs.length` gleich nach dem Start und am Ende: darf nicht wachsen.
- Ladezeit vorher und nachher. Dauert sie zu lang, `je` in vorwaermen.js erhöhen (24).
- Bleiben einzelne Hänger ohne neues Programm: die Wegsuche (Spitzen 20 ms in der Cloud) kommt mit Patch 2.
