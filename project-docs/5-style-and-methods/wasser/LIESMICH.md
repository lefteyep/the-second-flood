# Fließendes Wasser für die Flut (Stand 4, 24.12.2026)
Gerechnete Strömung auf der Grafikkarte (Flachwassergleichungen, 384 x 384 Zellen zu 0,57 m, WebGL 2), darüber Schaum, Nässe, Gischt. Noch kein Zeitwert von der RX 5700 XT.
- `fluss.js` Rechnung. `const F = createFluss(renderer, bodenTextur)`: Höhenbild aus `flut/boden.js` direkt hineingeben (R = Meter, -30 = nichts; Schlucht und Umland behandelt fluss.js selbst). `F.neuerGrund(textur)` vor jeder Flut.
- `F.bis(s, max)` einmal je Bild vor dem Zeichnen, s = Sekunden seit dem ersten Zeichen. Feste Takte von 1/60 s, also gleicher Verlauf bei jeder Bildrate. Erst ab s = 54,6 nötig. Einstieg mitten in der Flut: rechnet nach, `max` begrenzt die Takte je Bild (z. B. 40), Rückgabe false = noch nicht da. Der Aufruf ändert renderer.setRenderTarget und stellt es zurück.
- `bild.js` Aussehen. `createWasserbild(F, createKacheln(), licht)` gibt `flaeche` und `gischt` (in die Szene hängen), `licht` = { sonne, sonnenfarbe, oben, horizont } als Uniforms. Deckt auch das Meer nördlich der Karte bis z = -520 ab, schon ab Sekunde 45.
- `F.uni.zeig.value`: Textur über -110..110 (u = x, v = z): R Oberfläche y, G Tiefe (negativ = trocken), B/A Geschwindigkeit x/z. `F.uni.schaum.value`: R Schaum, G Nässe (für nassen Boden, trocknet in rund 14 s), B Luft im Wasser, A Brechen. Beide Uniform-Objekte teilen, nicht die Textur kopieren: sie wechselt je Takt.
- `F.blick` (x, z, halbe Breite, halbe Tiefe): Bereich, in dem Gischt entsteht; auf den sichtbaren Teil der Karte setzen.
- `F.stand()` und `F.laden()` nur für Prüfungen (Zwischenstände).
- `probe.js`, `index.html`: Probeseite mit grobem Boden aus dem Höhenbild (nicht das Aussehen des Spiels).
- Ab Stand 3 muss der Vertexteil in bild.js `LESEN + LAUF + FLACH +` heißen. `wasser-messen.html`: Zeitmessung für die Grafikkarte (öffnen, warten bis "done").

## Stand 5 (24.12.2026, 04:35 UTC): Bauten sind Wände
Aufgebaut auf den beiden Dateien aus `flut/neues-wasser/` (04:10); `bild.js` ist unverändert.
- Boden höher als `WAND` = 3,4 m (Bauten, Baumgruppen, Felsen) ist Wand: dort steht kein Wasser, es teilt sich davor.
- An der Wand läuft der Spiegel waagrecht zwei Zellen in das Gebäude hinein, der Schnitt mit der Mauer ist dadurch eine glatte Linie.
- Hinter Bauten füllen Wirbel das trockene Loch flach auf (nur bis Sekunde 71,5).
- Erhebungen über dem Mittel sind im Bild begrenzt (0,8 m im ruhigen Wasser, 3,2 m an der Front).
Gemessen: Sekunde 84,5 noch 2 m³, Sekunde 86 trocken, keine ungültigen Werte. Bilder: `stand-5-*.jpg`. Im echten Spiel nicht geprüft.

## Stand 6 (24.12.2026, 04:57 UTC): Schaum in Bahnen, Wirbel im Stillwasser, Schaumsaum an Mauern
Beide Dateien gehören zusammen (`fluss.uni` hat neu `nahe`: r Wand, g Nähe zur Wand, b Umgebung der Bauten). Keine neuen Aufrufe.
- Saum an der Wand: abgerissener Schaum, dünne Wasserreste auf dem Mauerfuß zählen nicht mehr. Die weißen Stufen und die weiße Linie in `stand-5-kaserne.jpg` gehörten zum Ersatzhaus der Probe, nicht zum Wasser.
- Schaum hängt in Bahnen und Büscheln zusammen (`bahn`, `stueck` in bild.js), dazwischen klares Wasser.
- Langsame Wirbel um Bauten (`wirbel` in ZEIGEN, Stärke 17): sie bewegen Schaum und Wellenbild, nicht die Wassermenge.
- Ohne Grafikkarte verglichen: Zeichnen des Wassers 7 bis 8 % länger als Stand 5, Rechnung etwa gleich. Auf der RX 5700 XT nicht gemessen.
- Sekunde 84,5 noch 2 m³, Sekunde 86 trocken.

## Stand 7 (24.12.2026, 05:55 UTC): Ordner `stand-7/`, gültig für das Spiel
Aus den Spieldateien `flut/neues-wasser/` (05:07) weiterentwickelt, nicht aus Stand 6. `stand-7/unterschied.diff` zeigt nur die Änderungen.
- Neu: Schaumsaum an Kasernenmauern, langsame Wirbel und Schauminseln im Stillwasser bis 12 m um Kasernen. Wand ist nur Boden über 8 m (so markiert `boden.js` die Kasernen), keine Bäume.
- In bild.js entfällt `if(wand>.3&&c.y<.9)discard;`: fluss.js führt den Spiegel jetzt drei Zellen weit in das Gebäude hinein, sonst bliebe an der Mauer ein trockener Streifen.
- Geprüft in der Probe mit nachgebautem `boden.js`-Höhenbild, Sekunden 63 bis 76, trocken bei 86. Nicht im echten Spiel.
