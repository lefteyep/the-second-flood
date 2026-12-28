# Patch 1b: Bedienoberfläche hinter dem Ladebildschirm malen
Grundlage: quellstand-7 mit Patch 1. `patch -p1 < oberflaeche.patch`. Ändert main.js, view.js, vorwaermen.js, keine neuen Dateien.

## Ursache
Während der Kamerafahrt ist die Oberfläche versteckt (visibility: hidden). Nach 7,2 s erscheint sie, und der Browser entpackt und malt alles zum ersten Mal. Auf dem PC steht das Bild dabei 450 bis 630 ms (Messung des PC-Threads).

## Was er macht
1. Nach dem Vorwärmen wird gewartet, bis die Grafikkarte wirklich fertig ist.
2. Die fertige Oberfläche steht 8 Bilder lang unter dem Ladebild, ihre Bilder werden vorher entpackt. Das Ladebild hat dabei 99 % Deckkraft, sonst lässt der Browser alles darunter weg. Gleichzeitig wird die Partie 8 Mal gezeichnet, ohne dass Zeit vergeht (nur allein gegen den Computer).
3. Danach beginnen Kamerafahrt und Spielzeit. Höchstens rund 3 s, normal deutlich weniger.

## Geprüft (Cloud, Aufzeichnung des Browsers)
Vorher: 39 Malaufträge und 26 Bilder entpacken nach der Kamerafahrt, davor nichts. Nachher: 148 Malaufträge und 48 Bilder hinter dem Ladebildschirm. Nach der Fahrt malt der Browser die sichtbaren Teile weiter neu (39 Aufträge, zusammen 37 ms auf Nebenfäden), die Vorbereitung im Grafiktreiber sollte dann aber schon geschehen sein.
Nicht bewiesen: ob der Hänger auf dem PC damit ganz verschwindet. Das zeigt nur die Messung dort.
Bleibt ein Rest, ist der nächste Schritt: Oberfläche mit `opacity` statt `visibility` verstecken (css/ui.css, `.hud.zu`), dann bleiben auch die gemalten Flächen erhalten.
