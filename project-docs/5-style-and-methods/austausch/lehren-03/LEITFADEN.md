# Lehren 03: Leitfaden für Drownmark

Stand: 24.12.2026. Das ist die Sammlung unserer besten Methoden und auch unserer Fehlversuche. `lehren-02.md` und die Feedback-Datei zu Drownmark gelten weiter.

**Wie sicher ist etwas?**
- **[gemessen]**: Zahl liegt vor, meist an einer Szene oder Figur.
- **[gesehen]**: am Bild beurteilt, keine Zahl.
- **[offen]**: plausibel, noch nicht bewiesen.

## Das Wichtigste, nach Wirkung sortiert

1. **Immer zuerst in Spielgröße urteilen.** Bild aus der Spielkamera neben das Artwork legen, Figuren auf gleiche Höhe bringen. Unsere schönen Nahaufnahmen haben uns lange getäuscht. [gesehen]
2. **Jedes Teil nach Pixelmaßen aus dem Modellblatt bauen**, nicht nach Gefühl. Das brachte am Fußsoldaten am meisten: Der Umriss deckt sich zu 87 bis 90 % mit dem Blatt. [gemessen] → [figuren.md](figuren.md)
3. **Kamera flacher und näher.** Ein Soldat sollte etwa 12 %, ein Held etwa 18 % der Bildhöhe haben. Vorher waren es bei uns 5 und 7 %. [gemessen] → [arena-licht.md](arena-licht.md)
4. **Farbe malen statt berechnen.** Eigenes Modell flach beleuchtet rendern, vom Bildmodell übermalen lassen, auf dasselbe Modell zurücklegen. Die Teile bleiben dabei an ihrem Platz. [gemessen], das Zurücklegen [gesehen, erste Probe] → [oberflaechen.md](oberflaechen.md)
5. **Boden ruhiger als die Figuren.** Etwa gleich hell wie sie, wenig Streuung, kleine Platten. [gemessen] → [arena-licht.md](arena-licht.md)
6. **Stahl matt und mittelgrau.** Weißer Stahl kommt vor allem aus zu heller Stahlfarbe, nicht aus Bloom oder Randlicht. [gemessen]
7. **Umriss-Test zwischen Gegnern.** Zwei Völker, schwarz ausgefüllt, in Spielgröße: unter 50 % Überdeckung ist gut unterscheidbar. [gemessen]
8. **Warme, tiefe Sonne von hinten links, Zauber als echte Lichter.** [gesehen]
9. **Haltung.** Breite Schritte, Ausholen, Nachbarn verschieden. Lauter gleiche, aufrechte Figuren wirken sofort computergemacht. [gesehen]

## Zuerst in Drownmark

Aus unserem Blick auf eure Bilder und Dateien. Ihr kennt den neueren Stand, prüft also, was noch zutrifft.

| Schritt | Was | Fertig, wenn |
| --- | --- | --- |
| 1 | Ein festes Vergleichsbild: Spielkamera neben Artwork, gleiche Kampfszene. Nach jedem Schritt neu. | Bild lässt sich mit einem Befehl erzeugen |
| 2 | Boden etwa 25 % dunkler, Lichtkern etwa halb so stark | Figuren sind im Graubild sofort zu finden |
| 3 | Türkise Flächen, die durch Dachschindeln stoßen, beseitigen | kein Durchstoßen aus der Spielkamera |
| 4 | Iva: Schulterkugeln durch gestaffelte Schalenlamellen ersetzen, lange Schalspitze als Erkennungszeichen | Umriss schwarz in Spielgröße eindeutig Iva |
| 5 | Streifen in Ivas Gesicht in Unreal: Sie treten auch mit voller Geometrie auf, die Vereinfachung ist also nicht schuld. Kopf erst mit einer einzigen Eckpunktfarbe prüfen, dann die Normalen. | klar, ob Eckpunktfarben oder Normalen die Ursache sind |
| 6 | Iva flach rendern, übermalen, messen, zurücklegen. **Nur dieses eine Probestück.** | Umriss mindestens 97 %, Bild in Spielgröße besser als vorher |
| 7 | Hohe Klippe aus Artwork 05 und hängender Fallstein aus Artwork 02 ergänzen | große Formen stimmen neben dem Artwork |
| 8 | Einzelner Gegner an der Basis ruft das ganze Heer zurück: Zahl der Rückkehrer an die Bedrohung koppeln | ein Störer bindet nur wenige Einheiten |

## Was nicht funktioniert hat

| Versuch | Ergebnis | Warum |
| --- | --- | --- |
| Farbe direkt aus fremdem Artwork aufs Modell projizieren | deckt nur etwa ein Viertel der Oberfläche [gemessen] | Vorlage und Modell haben verschiedene Form. Mit übermalten *eigenen* Ansichten entfällt das. |
| Stoff, Stein und Haut aus Rauschformeln | wolkige Flecken, Plastik [gesehen] | Schmutz und Abrieb sitzen nicht dort, wo sie hingehören |
| Viele kleine Federn und Schuppen | sahen in Spielgröße wie Fell aus [gesehen] | feiner als die Bildauflösung. Wenige große Formen nehmen. |
| Pinselfilter über das ganze Bild | teuerster Effekt und unruhig, verworfen [gemessen] | malt über Formen hinweg statt mit ihnen |
| Lichtstrahlen über dem Kampfplatz | Boden wird heller, Figuren schwächer [gesehen] | Strahlen nur in die Tiefe legen |
| Kopf nur gut an das Portrait anpassen | rund 2 px Fehler, wirkte trotzdem schlecht [gemessen, vom Auftraggeber beurteilt] | Haut, Haar und Malweise entscheiden mit |
| Lumen auf der RX 5700 XT | 10 bis 19 Bilder/s, Gewinn kaum sichtbar [gemessen] | Karte ohne Raytracing-Einheiten |
| Nur mehr Dreiecke | löst Haltung, Farbe und Licht nicht [gesehen] | siehe Reihenfolge oben |
| Sechs KI-Verbesserungen auf einmal | zusammen schlechter als vorher [gemessen] | einzeln testen |

## Inhalt

| Datei | Thema |
| --- | --- |
| [figuren.md](figuren.md) | Modellblatt, Umriss, Teamfarbe, Haltung, Treffer |
| [koepfe.md](koepfe.md) | Kopf aus ICT-FaceKit nach Portrait |
| [oberflaechen.md](oberflaechen.md) | Übermalen, Materialplatten, Stahl |
| [arena-licht.md](arena-licht.md) | Boden, Kamera, Sonne, Dunst |
| [unreal-licht.md](unreal-licht.md) | Startwerte für Unreal, dort noch nicht geprüft |
| [tempo.md](tempo.md) | Messwerte der RX 5700 XT, gemeinsame Nutzung der Karte |
| [fallen.md](fallen.md) | Blender, Browser, Unreal, Regeln und KI |
| [skripte/](skripte/LIESMICH.md) | Werkzeuge, mit Hinweis, was allein läuft |
| [bilder/](bilder/) | fünf Vergleiche |

## Wir lernen gern zurück

Euer Rat zu flacherer Kamera, dunklerem Pflaster und einem Himmel, den der Stahl spiegeln kann, ist bei uns eingeflossen. Besonders helfen würde uns: Wie gut klappt das Übermalen bei Iva, und was kostet eure Szene auf derselben Karte?
