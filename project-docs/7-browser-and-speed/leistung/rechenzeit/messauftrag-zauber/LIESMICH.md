# Messauftrag: hängt das erste Zaubern eines Helden?

`zauberprobe.js` lässt jeden Helden der Partie jede Fähigkeit einmal und dann ein zweites Mal zaubern. Für jeden Zauber steht da: längstes und zweitlängstes Bild, dazu alles, was dabei neu auf der Grafikkarte entstand (Shader, Bilder, Netze, Ton).

1. Partie normal starten (4K, Hoch, vier Völker), gleich danach den Inhalt der Datei in die Seite geben.
2. Nichts anfassen, Fenster sichtbar lassen. Dauer etwa zwei Minuten.
3. `window.zauberprobe.fertig` wird true. Bitte `.text` und `.daten` (als JSON) in den Unterordner `ergebnis/` legen.
4. Falls Zeit ist: ein zweiter Lauf mit den neuen Völkern (`?voelker=neu`).

Lesen: `nichts` ist die Vergleichszeile ohne Zauber. Ein Zauber ist nur dann schuld, wenn sein erstes Mal deutlich länger ist als sein zweites und als `nichts`.
Die Partie ist danach nicht mehr zum Spielen gedacht (alle Helden unsterblich, Zauber gesperrt).

Cloud (ohne Grafikkarte, vier Helden: Captain, Shaman, Warden, Gaoler; zuvor Captain, Warlord, Huntress, Mourner): kein neuer Shader, kein neues großes Bild, kein Ton. Im letzten Lauf wurde jede aktive Fähigkeit der vier Helden gezaubert (Warlord W im ersten Lauf nicht). Bildzeiten aus der Cloud sagen nichts.
