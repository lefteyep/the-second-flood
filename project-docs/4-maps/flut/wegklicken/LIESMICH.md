# Wegklicken der Flut: dunkle Blende und Oberfläche ohne Neumalen

Abgelegter Entwurf, nicht einbauen (24.12., 19:16 UTC). Am PC bestätigt: Der Hänger kam vom Einschalten des Tons beim allerersten Klick auf der Seite. Mit einem Klick auf der Titelseite davor sind drei von drei Klicks im Flutfilm glatt.

`flut-wegklicken.patch` (js/main.js, css/ui.css) geht auf 0.8.3b mit messstand-084/auf-083b.patch und auch auf 0.8.3b allein auf.

1. Klick im Flutfilm: 0,12 s dunkel, dann Kamerasprung, zwei Bilder später die Oberfläche, die Blende geht auf, sobald drei Bilder gleichmäßig kommen (spätestens nach 1,5 s). Läuft der Film von selbst aus, gibt es keine Blende.
2. Oberfläche: `will-change: opacity` und keine Mausregel für alle Teile. Beim Zurückkommen malt der Browser 0 statt 24 bis 38 Stücke neu. Was will-change auf dem PC dauernd kostet, ist nicht gemessen.

Gemessen in der Cloud: Im Bild des Klicks legt das Spiel nichts an, gibt nichts frei, liest nichts zurück und baut keinen Shader (GL-Aufrufe je Bild gezählt). Zeichenaufrufe fallen von rund 1.140 auf 150.
Geprüft: Klick, Taste mit künstlichem Stocker von 0,7 s (bleibt hinter der Blende), Partie verlassen während der Blende, Film läuft von selbst aus. Nicht geprüft: Windows.
