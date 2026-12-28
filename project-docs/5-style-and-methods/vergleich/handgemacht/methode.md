# Handgemacht statt berechnet: Ergänzung der Methode (23.12.2026)
Anlass: Paulos Urteil „still looks bad" mit vier Punkten: greifbare Oberfläche, handgemacht, glaubwürdig, genau wie das Original.
Vergleichsbild: `paar.jpg` (links `bilder/v3/schlacht-sonnenuhr.png`, rechts Probe-Arena `sonnenuhr/kampf.jpg`, gleicher Ausschnitt).

## Was den Unterschied macht
1. **Farben kommen aus Formeln.** Fels, Stahl, Haut und Leder sind Rauschen in einer oder zwei Größen. Man sieht wolkige Flecken statt Pinselstrichen, Kratzern und Schmutz an der richtigen Stelle. Gemessen am Boden bei gleicher Soldatengröße (100 px): feine Körnung im Schlachtbild 8 bis 13 %, in der Probe-Arena 2,6 bis 3,8 %, im Orc-Hof 1,6 bis 2 %. In Artwork 02 ist nur die mittlere Körnung vergleichbar (das Bild ist weich): 4,6 bis 11 % gegen 3,9 bis 5 % und 2,2 %. Wenige Messstellen, zeigt die Richtung.
2. **Kanten sind nicht gezeichnet.** Im Bild hat jedes Teil eine dunkle Fuge und eine hellere Oberkante. Im Spiel gehen Teile ineinander über.
3. **Stahl spiegelt wie Chrom.** Im Bild ist er mattgrau mit gemalten Strichen und wenigen kleinen Glanzpunkten.
4. **Haltung.** Im Bild breite Schritte, Ausholen, jeder anders. Im Spiel stehen alle gleich und steif.
5. **Blick.** Unser flacherer Blick im Bild zeigt Gesicht, Brust und Schild, im Spiel sieht man vor allem Helme.
6. **Helligkeit.** Besonnter Boden im Schlachtbild etwa 0,6, in der Probe-Arena etwa 0,34. Schatten im Bild etwa 0,33, im Spiel 0,20.

## Neuer Schritt: übermalen und zurückprojizieren
Form bleibt von Hand gebaut. Die Farbe wird künftig gemalt statt berechnet.
1. Modell fertig bauen, dann gleichmäßig beleuchtet (ohne Sonne, ohne Schlagschatten, ohne Glanz) aus 6 bis 8 festen Ansichten rendern: vorn, hinten, beide Seiten, schräg oben vorn und hinten, dazu die Spielkamera. Kameras speichern.
2. Das Bildmodell (ChatGPT, Konzept-Thread) übermalt genau diese Bilder. Auftrag: „Umriss, Lage und Größe jedes Teils unverändert, nur Oberfläche malen, gleichmäßiges Licht, keine Schlagschatten, keine Glanzlichter". Das Modellblatt liegt als Vorlage bei. Alle Ansichten auf einem Blatt, damit Farben zusammenpassen.
3. Zurück auf die Textur projizieren, je Punkt die Ansicht, die am geradesten draufschaut, Übergänge weich. Früher deckte die Projektion nur ein Viertel ab, weil die Vorlage eine andere Form hatte als unser Modell. Hier ist es dieselbe Form.
4. Vor dem Projizieren prüfen, ob der Umriss passt (Überdeckung mindestens 97 %). Kleine Verschiebungen über Merkmale ausgleichen, sonst neu übermalen lassen.
5. Lücken aus den gemalten Materialplatten füllen, nicht mit Rauschen. Normalen und Rauheit aus der gebauten Form, Glanz sparsam.
6. Umgebungsschatten in Fugen und helle Oberkanten kräftig in die Farbe einrechnen.

**Noch nicht erprobt.** Größtes Risiko: Das Bildmodell verschiebt Teile oder malt doch Licht hinein. Darum je Thread genau ein Probestück, bevor irgendetwas in Serie geht.

## Materialplatten
Gemalte, kachelbare Platten ohne Licht in 2048: Pflasterstein-Oberfläche (ohne Fugen), Fels, abgenutzter Stahl, Schlacke-Eisen, Holz, Leder, Wolltuch, Orc-Haut, Ocker-Erde, Gras mit Reif. Teamfarbe grau malen, Farbe kommt im Spiel.

## Bestanden, wenn
Ausschnitt in Spielgröße neben dem Schlachtbild, Paulos vier Punkte einzeln:
- greifbar: feine Körnung am Boden mindestens 5 %, aber ruhiger als auf den Figuren
- handgemacht: nirgends wolkige Flecken oder sichtbare Wiederholung, keine zwei Nachbarn in gleicher Haltung
- glaubwürdig: Schmutz unten, Abrieb an Kanten, Stahl ohne Spiegelflächen
- genau wie das Original: Umriss, Farben und Helligkeit neben dem Blatt

## Köpfe: Farbe an das Portrait angleichen (24.12.2026)
Yrsas Haut wurde Bildpunkt für Bildpunkt an das Portrait angeglichen (`modelle/probe-gesicht/skripte/paint.py`). Bilder: `modelle/probe-gesicht/bilder/yrsa-gemalt-*.jpg`, alter Stand `yrsa-live-browser.jpg`.
- **Von vorn deutlich besser:** Ähnlichkeit und gemalte Haut stimmen (am Bild beurteilt).
- **Gedreht noch künstlich:** Das Licht des Portraits steckt in der Farbe und wirkt von der Seite wie Flecken. Darum zuerst großflächiges Licht herausrechnen, dann Seiten und Hinterkopf aus flach beleuchteten Ansichten übermalen (30 bis 45 Grad).
- **Offen:** Haaransatz, Scheitel, eckiger Haarumriss, Hals und Ohren, Bild in Spielgröße.
- **Regel:** Köpfe immer von vorn, aus 45 Grad und von der Seite unter gleichem Licht prüfen. Die Vorderansicht allein täuscht.
