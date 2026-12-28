# Bauschritte für Karten in dieser Qualität
Stand 24.12.2026, 01:58 UTC. Aus der mittleren Arena, gedacht für die Heimatkarten. Code: `naechster-stand/arena-modul.js`, Skripte: `skripte/`.

1. **Graue Fassung zuerst.** Wege, Kanten und Höhen festlegen. Blick mit 50 Grad, nah (Abstand 26) und weit (Abstand 60 und mehr) prüfen, bevor etwas gemalt wird.
2. **Boden als ein Bild rechnen** (`ground.py`): einzelne Steine, 4096 Bildpunkte auf 33 m für die Mitte, 84 m für eine Ecke. Nur einen Lauf zugleich, sonst reicht der Speicher nicht.
3. **Gebrauchsspuren in einem eigenen Schritt darüber** (`spuren.py`, 12 Sekunden): Wege dort heller und wärmer, wo wirklich gelaufen wird; abseits dunkler und kühler; Schmutz in Ecken und an Mauern; Pfützen nur neben den Wegen, dunkel mit wenig Himmel darin; feine Kratzer. Alles steckt im Bild und kostet im Spiel nichts. Helle Pfützen sehen aus wie Eis.
4. **Boden dunkler als die Figuren halten.** Mit `shot.mjs … k` messen, siehe unten.
5. **Tiefe neben der Kampffläche**: Fels, davor Säulen, dazwischen Dunst. Säulen nie als gleiche Bausteine: jede einzeln brechen (abgeschlagene Ecken, schräge Bruchfläche, Riss mit Versatz, Höhe in Gruppen plus Zufall), alle in ein einziges Netz legen. 800 Säulen sind so ein Zeichenaufruf und rund 33.000 Dreiecke.
6. **Farbe je Fläche statt neuer Bilder**: helle Bruchkante, dunkle nasse Seiten, Moos nur oben. Das trennt die Säulen von oben besser als jedes Muster.
7. **Wasserfall** = gebogenes Band vor dem Fels, oben und unten weich, dazu zwei Gischtwolken am Aufprall, die immer zur Kamera zeigen. Gedämpft halten, Weiß zieht den Blick von den Figuren weg.
8. **Schwere Dinge am Rand** (Ketten, Gewichte): Kettenglieder als Instanzen entlang einer durchhängenden Kurve, jedes zweite um 90 Grad gedreht.
9. **Reste und Kleinteile** in ein Netz, flach, am Rand, ohne Teamfarbe, damit niemand sie für Einheiten hält.
10. **Licht**: warme Sonne (1 / .80 / .555, Stärke 8,8) gegen kühlen Himmel (.38 / .53 / .84, Stärke 2,8).
11. **Prüfen**: Dreiecke und Aufrufe mit `zaehl2.mjs`; Bilder nah, Spielkamera, weit und mit gedrehter Brücke.

**Nie:** Räder, Zähne, Speichen, Strahlen um einen Mittelpunkt (auch nicht als Bodenmuster), Handzeichen, Motten. Runde Plätze immer aus der weiten Ansicht darauf prüfen.
