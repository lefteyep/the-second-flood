# Namen, Lebensbalken und Bodenringe (24.12.2026)
Gegen quellstand-29 mit nachtrag-1 und nachtrag-2 gebaut: `patch -p1 < schilder-und-ringe.patch`. Nur Code, eine neue Datei (game/js/render/bild/sanft.js). Die ersatz.js aus browser/sieben-voelker ist nicht enthalten und nicht berührt.

- Schilder: Name und Balken der Helden sitzen 0,14 m statt 0,42 m über der Figur, Balken der Truppen 0,10 statt 0,16 m. `SCHILD` in crowd.js gibt 14 Figuren eine eigene Höhe: tiefer, wo Banner, Waffe oder Geweih über den Kopf ragen (etwa Batur 2,45 statt 3,21 m), höher, wo ein langer Rücken den Balken verdeckte (Mammut, Ochse, Kriegstier). Alle anderen nehmen ihre Gesamthöhe. Ändert sich eine dieser Figuren in der Größe, hier nachziehen.
- Ringe: Auswahlringe, Heldenringe, Zielkreise, der goldene Schutzring der Kaserne sowie Aura- und Schildringe laufen weich aus, wo etwas den Boden verdeckt. bild.js rechnet dafür aus der vorhandenen Tiefe ein Bild in einem Achtel je Seite (drei kleine Durchgänge), die Ringe des nächsten Bildes lesen es einmal je Bildpunkt. Bei abgeschalteten Bildeffekten bleiben die Ringe wie bisher.
- Shader: zwei neue kleine (mSicht, mSichtW), beide in der Liste `stoffe`, also beim Laden gebaut. Zwei neue Bildpuffer (R8, ein Achtel), entstehen mit den anderen in `groesse`.

Geprüft in der Cloud ohne Grafikkarte: alle sieben Völker in Bildern, ein Match bis 1:01 mit 102 Einheiten bei 960x540, 144 Shader vorher und nachher, keine Seitenfehler.
Offen: Zeit auf der RX 5700 XT, Windows (ANGLE), Blick bei schneller Kamerafahrt (die Ringe lesen das vorige Bild, mit dessen Kamera umgerechnet), Karten mit Meer und Nacht.
