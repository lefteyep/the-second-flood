# Patch 14: Zauberknöpfe und Meldungen hinter dem Ladebild einmal zeigen

`knoepfe-vorzeigen.patch`, Grundlage Messstand 084 (1829), passt auch auf 0.8.3b. Ändert main.js und ui/hud.js. Ersetzt patch-12-anzeige (dort nur Meldungen und Rand), nicht beide nehmen.

## Ursache (auf dem PC belegt, 0.8.2)
Pausen von 67 und 50 ms beim ersten Zusammenstoß, gleich nachdem der erste Heldenzauber zum ersten Mal wieder bereit ist. Der eigene Code braucht dabei 3 bis 5 ms, der Grafikprozess malt gerade die Seite.
Nicht getrennt: Bereit-Blitz (::after) oder Bild, das seinen Graufilter verliert. Der Patch deckt beides ab.

## Was er tut
Hinter dem Ladebild stehen ein paar Bilder lang sechs Kopien der Knöpfe (Pause mit Uhr und Zahl, zu wenig Mana, beides, nicht gelernt, Bereit-Blitz, zielt), dazu Ansage, Zuruf, Meldung und roter Rand. Danach sind sie weg. Die echten Knöpfe bleiben unberührt.

## Geprüft in der Cloud (1920x1080, gebaute Fassung)
Kopien sind nur da, solange das Ladebild steht (7 Bilder). Danach ist die Oberfläche im Aufbau und im Standbild genau wie vorher. Keine Fehler, 47 Regeltests ohne Fehler.

## Am PC offen
Verschwinden die 67 und 50 ms beim ersten Bereit-Moment? Die Cloud malt ohne Grafikkarte und zeigt die Pause nicht.
