# Patch 22: Ladebremse für große Bilder
`ladebremse.patch`, `patch -p1`, nur `game/js/render/kompakt.js`. Unabhängig von Patch 18 bis 21.

Große Bilder gehen schon in Streifen von 8 MB zur Grafikkarte. Ist deren Prozess gerade beschäftigt, staut sich die Leitung, und der nächste Streifen hält die ganze Seite an. Jetzt sind höchstens zwei Streifen unterwegs; sonst wartet das Laden, die Seite läuft weiter.

Cloud, gepackte Seite, je ein Lauf ohne Grafikkarte: längster Halt durch ein Bild 24 statt 5.366 ms, alle Halte ab 4 ms zusammen 0,7 statt 62,7 s, Start 146 statt 143 s. Gleich viele Texturen und Shader, kein Grafikfehler.
Nicht gemessen: der PC. Bitte dort zählen: Pausen im Menü (bisher 118 ms bei 4,3 s) und Ladezeit, mit und ohne Patch.
