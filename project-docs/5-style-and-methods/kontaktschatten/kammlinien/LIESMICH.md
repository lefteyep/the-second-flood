# Kammlinien an den Schattenkanten

**Ursache:** Unser Schattenfilter (materials.js, ersetzt durch lichtsparen.js) fragt die Karte in einem festen 4x4-Gitter mit 1,2 bis 1,8 Kartenpunkten Abstand ab. Jede Abfrage deckt aber nur einen Kartenpunkt. Die Lücken geben Stufen, und weil die Karte längs der Bildbreite liegt, stehen sie waagerecht. 0.8.4 hat denselben Filter und dieselben Linien (Bilder in ../kamm-pc/). Mit den Kontaktschatten hat das nichts zu tun, deren Stärke ist unverändert.

**Änderung:** nur `game/js/render/lichtsparen.js`. Die 16 Abfragen wandern jetzt mit der Lage im Kartenpunkt (Zelt über 7x7 Punkte nach Castaño), so bleibt keine Lücke. Weiter 8 Abfragen, an Kanten 16. Karte und Zahl der Shader bleiben gleich.

- `kammlinien-karten-1.patch`: `patch -p1` auf Marke test-karten-1 (mit Kachelprüfung). **Für die nächste Fassung diesen nehmen.**
- `kammlinien.patch`: nur für Stand 29 mit Nachträgen, ohne Kachelprüfung. `?altekante` zeigt zum Vergleich den alten Filter (Seite neu laden).
- `game-085a-kammlinien.js`: ersetzt game.js in messstand-085-a, sonst gleich, ohne Schalter. Zum Messen auf dem PC.
- `vorher-nachher.jpg`: 4K, Schärfe 0,84, Kamerahöhe 7, dreifach vergrößert.

**Geprüft in der Cloud:** Höhe 5, 8, 17 (1080p), 7 und 13,5 (4K, 0,84). Bei 7 und 13,5 unterscheiden sich alt und neu nur an Schattenkanten, mittlere Helligkeit gleich, keine Streifen auf Figuren. 144 Shader vor und nach 60 Spielschritten mit 32 Figuren, kein Grafikfehler. 59 von 59 Regeltests bestanden.

**PC (Bericht des Koordinators, 085-a):** keine Shader-Meldung, Linien weg, rund 0,15 ms. Live in 0.8.5.

**Nach der Veröffentlichung ansehen:** Heldenszenen (nicht angesehen; dort wird die Kante rechnerisch rund 10 % schmaler). `shadow.radius` wirkt mit dem neuen Filter nicht mehr. Weit herausgezoomt (Höhe 34) wird die Kante rechnerisch etwas weicher.

## Zusammen mit der Kachelprüfung (kammlinien-karten-1.patch)
Der neue Filter greift höchstens 4 Kartenpunkte weit, gerechnet über alle Lagen im Kartenpunkt. Die Prüfung deckt mit den acht Nachbarkacheln mindestens 8 ab, die Kacheln selbst bleiben also gleich. Geändert ist nur die Bedingung, die sie einschaltet: Sie hing am Radius des alten Filters und rechnet jetzt mit 4.

Geprüft mit der game.js aus messstand-karten-1 und diesem Filter, 1600x900: Höhe 7, 13,5, 17 und 30, Kachelprüfung an gegen aus, kein einziger Farbwert anders. Gegenprobe mit absichtlich zu knappem Rand (ohne Nachbarkacheln): 4.433 bis 8.742 Farbwerte anders, der Vergleich schlägt also an. Der Patch ist auf die Quelle aus Stand 29 plus licht-2.patch gebaut; Schatten- und Kachelteil sind bis auf Kommentare und Namensnummern gleich mit der gebauten game.js von karten-1. Danach dasselbe auf allen sieben Heimatkarten (Hafen, Amboss, Hirsch, Ochse, Glocke, Kiefer, Falke), je vier Stellen in Höhe 7, 13,5, 17 und 30: überall kein Farbwert anders, keine Shaderfehler. Nicht geprüft: die Regeltests auf diesem Stand (die Änderung betrifft nur das Bild), Windows mit genau diesem Patch.
