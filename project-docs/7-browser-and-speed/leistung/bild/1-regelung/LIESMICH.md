# Regelung der inneren Auflösung (kleiner Vorab-Patch, 24.12.2026)
Grundlage: `browser/quellstand-7-zwischen.tar.gz`. Einbau im Quellordner: `patch -p1 < regelung.patch`.
Stand 2: Obergrenze von 0,84 auf 1,0 angehoben (eine Zahl, `decke` in `post.js`).

Betrifft `render/regler.js` (neu), `render/uhr.js`, `render/arena/index.js` (nur Stufen, Start und `adapt`), `render/post.js` (nur `QUALITY`-Zahlen und `adapt`).

## Was sich ändert
- Einzelne Hänger zählen nicht: entschieden wird je 60 Bilder nach dem **Anteil** verspäteter Bilder (über 12 %), nicht nach dem Durchschnitt. Die ersten 2,5 s nach Laden oder Größenwechsel zählen gar nicht.
- Herunter nur, wenn die gemessene Zeit der Grafikkarte zu hoch ist **und** zum Bildabstand passt. Bremst der Prozessor, bleibt die Auflösung oben.
- Hinauf nach etwa 3,5 s, sobald die Karte Luft hat, auch wenn das Spiel aus anderem Grund ruckelt. Beim Hin und Her wächst die Wartezeit bis 20 s und sinkt danach von selbst.
- Der Bildtakt (60, 72, 144 Hz) wird erkannt.
- `uhr.js` misst zusätzlich `hoch`, die schweren Bilder: Schatten entstehen nur in jedem zweiten, und genau diese verpassen den Takt, während das Mittel noch passt.
- Wie viel eine Stufe bringt, wird nach jedem Wechsel nachgemessen (Startwert aus der Messung auf der RX 5700 XT).
- Start auf „Hoch“ in 4K bei 0,76, Obergrenze 1,0 (`decke` in `post.js`), solange die Karte es schafft. In Full HD bleibt 1,0.
- Ohne Zeitmessung der Karte (z. B. Firefox): eine Stufe probieren, Wirkung prüfen, sonst zurücknehmen und 45 s Ruhe.

## Geprüft
- `node regler.test.mjs`: 15 nachgebildete Verläufe, alle bestanden. Die Karte ist darin nachgebildet, nicht echt.
- Dieselbe Nachbildung mit den Hängern vom PC (217, 167, 117 ms): 0.5 fällt von 1,0 auf 0,66 und braucht rund 60 s zurück auf 0,76. Neu bleibt sie bei 0,76 und steigt auf 0,84.
- Im Spiel mit 3840x2160 gestartet (Software-Grafik): Start 2918x1642, Hänger ohne Wirkung, Stufenwechsel und alle drei Qualitätsstufen laufen.

## Noch nicht geprüft
- Auf Paulos PC. Bitte messen: 4K, „Hoch“, 3 Minuten echtes Spiel ab Start. Jede Sekunde notieren: `view.arena.scale`, `view.arena.gpu`, `view.arena.regler.anteil`, Bildabstand. Erwartet: Start 0,76, kein Absturz durch Hänger.
- Ein Wechsel legt die Bildpuffer weiter neu an. Das kommt mit dem zweiten Patch weg, bis dahin sind Wechsel selten.

## Achtung
- Es darf immer nur eine Zeitmessung (`TIME_ELAPSED`) laufen. Wer selbst mit dieser Abfrage misst, liest besser `view.arena.gpu`.
- Feste Auflösung zum Messen: `view.arena.dynamic = false`.
- `crowd.update` wählt die Detailstufe der Figuren nach der inneren Bildhöhe. Ein Stufenwechsel tauscht deshalb auch Figurenstufen.
