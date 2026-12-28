# Fahrtenschreiber: was geschah kurz vor einer Lücke?

Läuft eine ganze Partie mit und ersetzt dabei `erstmals.js` und `luecken.js` im Spiel (nicht beim Start der Seite).

1. Partie normal starten, gleich danach den Inhalt von `fahrtenschreiber.js` in die Seite geben. Nicht zusammen mit `zauberprobe.js` oder `gewuehl.js`.
2. Am Ende `JSON.stringify(fahrt())` sichern, bitte vollständig nach `ergebnis/`. `fahrt(true)` hält den Schreiber an.
3. Grenze ändern: vorher `window.fahrtGrenze = 28` (Standard 35 ms).

Je Lücke stehen da: Spielzeit, Länge, Zeit des Spielcodes, längstes Skript, Änderung des Browserspeichers, Zeit der Karte, Schärfe, und für 12 Bilder davor: Zauber mit Zähler, Wirkungen, neue Arten, Tode, erstes Zeichnen, Shaderbau, hochgeladene Bilder und Netze, Ton entpacken, Figuren im Laden, Film.

So lesen:
- Skript oder Spielcode lang: der Prozessor hält an, die Stelle steht dabei.
- Speicher fällt deutlich (ab etwa -20 MB): Aufräumen des Browsers wahrscheinlich.
- Nichts davon, aber ein erstes Zeichnen im selben oder vorigen Bild: Grafiktreiber.
- Gar nichts: Ursache liegt außerhalb des Spiels oder in Dingen, die der Schreiber nicht sieht.

Cloud: 110 Sekunden Partie ohne Fehler, Zauber, Wirkungen und erstes Zeichnen werden erfasst. Lange Skripte kamen dort nicht vor, dieser Teil ist nicht geprüft.
