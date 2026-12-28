# Großer, schmaler Körper mit Skelett und sich öffnendem Mantel (geparkt)
Stand 24.12.2026, 02:20 UTC. **Kein Entwurf und nicht im Spiel.** Neutrale Technikprobe. Paulo hat danach die Eulen-Fassungen abgelehnt, das Aussehen des Volkes (Silentwing) ist wieder offen. Den Federmantel deshalb nicht übernehmen, bevor ein Bild gewählt ist.

## Was ohne den Mantel weiter gilt
- Körper 2,02 m, 37 Knochen: die 24 festen aus bewegungen/SKELETT.md in ihrer Reihenfolge, dahinter `neck` und zwölf Mantelknochen. Der Mantel ist im Skript ein eigener Teil (`mantel`) und lässt sich weglassen.
- Bewegungen: ruhiges Stehen, Gehen, Laufen, Bereitschaft, zwei Speerstöße, Zauber, Tod. Schleifen schließen sauber.
- Ein Speer in der Hand rutscht im Kampf 42 cm nach vorn, damit das Ende nicht durch den Umhang sticht.

## Mantelmechanik, für jeden langen Umhang brauchbar
Je Seite drei Sektoren (vorn, Seite, hinten) mit je zwei Knochen. `auf` schwingt sie nach hinten, `heb` fächert sie hoch. Das Spiel öffnet ihn von selbst: ohne Feind im Umkreis von 7 m läuft `idle`, sonst `ready`.

## Gemessen und gesehen
- Spielstufen 87.181 / 30.000 / 8.999 Dreiecke. Die Regel (mindestens 300.000 von Hand) ist damit nicht erfüllt, es ist nur eine Probe.
- Sehr helle Flächen: Farbe #c9cac9 brennt im Spiellicht zu reinem Weiß aus, bei #8f9191 bleibt die Zeichnung sichtbar.
- Geschlossen und von oben wirkt die Figur wie ein glattes Ei mit Kopf. Ein bodenlanger, geschlossener Mantel braucht einen Umriss, der das bricht.
- Bekannte Mängel: Beim Tod liegt der vordere Mantelteil bis 36 cm unter dem Boden (im Bild verdeckt), bei Stößen Füße bis 7 cm. Leistung auf einer Grafikkarte nicht gemessen.

## Dateien
`probe.mp4` und `filmstreifen.jpg` aus dem echten Spielbild, `koerper-dateien.tar.gz` (Modell, Texturen, Laufbewegung), `skripte/koerper.py` baut alles in Sekunden (braucht kit.py und die Platzhalter für bpy, siehe Umgebungsvariablen am Anfang).
