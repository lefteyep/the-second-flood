# Patch 12: Ansagen und roten Rand hinter dem Ladebild einmal zeigen

`anzeige.patch`, Grundlage Stand 28, mit oder ohne einheiten-2.patch. Ändert nur main.js und ui/hud.js.

## Verdacht, auf dem PC noch nicht bewiesen
Die Lücke um Sekunde 27 bis 30 fällt in den ersten Zusammenstoß der Heere, mit alten wie mit neuen Völkern. „Beute“ ist nur eines von vielen Ereignissen dieser Sekunden. Neu im Bild sind dann aber Teile der Bedienoberfläche, die vorher unsichtbar waren:
- `.alarmrand`: ein innerer Schatten mit 14rem Weichheit über das ganze Bild, in 4K. Er kommt, wenn der eigene Held zur Beute wird, und beim ersten Treffer auf eine Kaserne des eigenen Teams.
- `.ansage`: große Schrift mit bis zu 5rem weichem Schatten.
- `.zuruf` und die Meldungen rechts.

Der Browser malt so etwas erst, wenn es zum ersten Mal zu sehen ist, auf der Grafikkarte und außerhalb des Spielcodes. Das passt zu einer Lücke mit nur 3 bis 4 ms eigener Arbeit, ohne Upload und ohne neues Shader-Programm. Dieselbe Ursache hatte der große Hänger bei Sekunde 7,5. Kasernen sind erst ab Sekunde 300 verwundbar, darum könnte auch die Lücke bei 342 bis 368 dazugehören.

## Was der Patch tut
Alle vier Teile stehen hinter dem Ladebild ein paar Bilder lang fertig da und sind wieder weg, bevor das Spiel zu sehen ist. Am Aussehen ändert sich nichts.

## Geprüft in der Cloud
Start auf der gebauten Fassung ohne Seitenfehler. Die Teile sind nur sichtbar, solange das Ladebild steht. Danach sind sie leer und versteckt wie zuvor. Die Zeit lässt sich ohne Grafikkarte nicht beurteilen.

## Messauftrag
1. Stand ohne Patch: gleich nach der Kamerafahrt am Anfang (vorher ist die Bedienung versteckt), also etwa bei Sekunde 9, `messen/anzeige.js` in die Seite geben, 34 Sekunden warten, `window.anzeige` lesen. Ist bei „rand“ oder „ansage“ die Lücke in Runde 1 deutlich größer als bei „nichts“ und in Runde 2 klein, stimmt der Verdacht. Eigene Ereignisse der Partie können hineinspielen, darum möglichst früh starten.
2. Mit Patch dasselbe, und dazu die gewohnte Partie mit Lückenprotokoll.
3. Ist auch Runde 2 groß, wirft der Browser das Gemalte wieder weg. Dann hilft Vorzeigen nicht, und ich baue den Rand aus billigen Verläufen.
