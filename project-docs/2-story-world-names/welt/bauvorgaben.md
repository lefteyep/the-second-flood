# Der stehende Tag: Bauvorgaben für Mitte, Ecken und Licht (23.12.2026)
Ergänzt richtung.md. Längen in Metern (Unreal x100). Regeln und Zahlen in ../regeln/ ändern sich nicht. Werte mit * sind Startwerte und noch nicht im Spiel getestet. Reihenfolge nach Paulos Vorgabe: zuerst der Browser, Unreal später.

## 1. Mitte: die Sonnenuhr
Grundlage ist das Probestück (Scheibe mit Halbmesser 16, zählende Mitte laut match.json 14).
| Teil | Vorgabe |
| --- | --- |
| Nadel | dunkle Bronze, schlank und kantig, ersetzt den Kristall im Becken. Höhe 5,5*, Fuß 0,7 breit, um 10 Grad* geneigt. Figuren dahinter müssen sichtbar bleiben, sonst kürzen |
| Nadelschatten | echter Schatten der Sonne, kein aufgemalter |
| Wasser | fast farblos, helle Spiegelung, kein Blau (Teamfarbe). Der blaue Kristallschein entfällt, dafür schwaches Licht #FFF0CC* |
| Stundenmarken | acht, alle 45 Grad, mattes helles Metall, bündig im Pflaster. Vier lange unter den Brückenarmen, vier kurze dazwischen. Bei der Brückenwarnung leuchten sie |
| Mulden | vier flache Steinschalen am Rand der Scheibe, je Halbmesser 0,9*, zwischen den Brückenarmen außerhalb der Laufwege. Sie haben keine Kollision und keine Spielwirkung |
| Mulde leuchtet | erst wenn das ganze Team ausgeschieden ist, nicht je Kaserne. Licht im Ton der Stunde, dazu ein schmaler Ring in Teamfarbe |
| Brücke dreht | Marken, Mulden und Scheibe drehen wie bisher mit. Sonne schwenkt um 45 Grad mit, kostet laut Arena-Thread nur während der Drehung etwas mehr. Lesbarkeit in beiden Stellungen prüfen |

## 2. Wem gehört die Stunde?
Neu seit 24.12.2026 nach Paulos Vorgabe „pro Ecke nur eine Rasse“: Alle Kasernen einer Ecke gehören demselben Volk. Boden, Wahrzeichen, Dunst und Kleinteile der ganzen Ecke richten sich nach ihm. Übergänge zwischen zwei Böden in einer Ecke entfallen.
- Ob dasselbe Volk in mehreren Ecken stehen darf, entscheiden die Regeln, nicht diese Datei. Gebaut wird so, dass es geht.
- Ecken der drei neuen Völker: neue-voelker.md. Wasser in der Schlucht: flut-im-spiel.md.

## 3. Die vier Ecken
Laufwege und Hof bleiben ruhig und leer. Das Wahrzeichen steht hinter der Kaserne am äußeren Rand, nie zwischen Kamera und Hof.
| | Menschen, Morgen | Orcs, Mittag | Elfen, Abend | Untote, Mitternacht |
| --- | --- | --- | --- | --- |
| Bild | bilder/ecke-morgen.jpg | bilder/ecke-mittag.jpg | bilder/ecke-abend.jpg | bilder/ecke-mitternacht.jpg |
| Wahrzeichen | Falkenhorst: Mast 14*, Nest 7 breit* aus langen Stahlfedern, leer | runde Schmiede 12 breit*, Schlote 10 hoch*, Rauch als flaches Dach dahinter | Birke 16 hoch*, weiße Rinde, Kupferblätter | Kerze 14 hoch*, 3 breit*, Ringe als Stunden, Wachs über Terrassen |
| Boden | blasses Gras #8E9A86*, Reif, unreifes Korn | Ocker #8A5A3C*, Risse, Schlacke | Moos #4A4A30*, Kupferlaub #9A5A2E* | Schiefer #565D6B*, kahle Beete |
| Hof | grauer Stein | dunkle Platten | bemooster Stein, Birkenholz | Schieferplatten, mittelhell |
| Kleines Zeichen am Platz | Stahlfedern an Pfosten, Ähren | Eisenplatte mit Sternlöchern | Bernsteinlaterne mit Samen | Stundenkerze, Wachtafel |
| Bewegung | Federn zittern, Bodennebel | Rauch zieht, Glut flackert | einzelne Blätter fallen, selten gleitet eine Eule lautlos vorbei | Flammen stehen fast still |
| Dunst am Rand | #C9D4D2* | #E4D2B4* | #D99A5B* | #6E7C98* |

### Standorte (Ecke +x/+z, die anderen drei gespiegelt)
Kamera schaut mit 52 Grad von Süden. Hohe Dinge verdecken nördlich dahinter etwa Höhe / 1,28.
| Ding | Standort x / z | Höhe |
| --- | --- | --- |
| Kasernen (unverändert, map.js) | 68/68, 54/68, 68/54, Halbmesser 5,5 | 6 bis 11 je Stufe* |
| Wahrzeichen | 88/64*, also seitlich **außerhalb** der Spielfläche (Rand bei 80) auf einem Felsvorsprung. In allen vier Ecken seitlich, nie an der Südkante: dort stünde es vor dem Hof | siehe Tabelle |
| Rauch der Orcs | zieht vom Spielfeld weg nach außen | über 10* |
| Kleines Zeichen | am Rand des Kasernenplatzes, auf der Seite weg vom Weg, 7 bis 8 vom Mittelpunkt der Kaserne* | höchstens 2,5* |
| Büsche, Steine, Laubhaufen, Grabsteine | mindestens 9 neben der Mittellinie des Wegs, nicht zwischen den drei Kasernenplätzen | höchstens 1,5* |
- **Auf dem Weg** (10 bis 13 breit) liegt nichts mit Höhe. Erlaubt sind flache Spuren: wenige Blätter, Staub, Reif an den Fugen.
- Plätze ohne Spieler bleiben leerer Hof im Boden der Ecke.

## 4. Licht und Lesbarkeit
- Eine Sonne für die ganze Karte. Die Stunde entsteht durch Bodenfarbe, Dunst und wenige kleine Lichter, nicht durch vier Sonnen.
- **Nur Boden, Kulisse und Dunst färben. Figuren, Teamfarben, Ringe und Zauber bleiben neutral.**
- Läuft der Farbton über das fertige Bild, dann Figuren, Ringe und Zauber ausnehmen. Geht das nicht, höchstens 5 % Farbverschiebung* auf Figuren.
- Verschieden lange Schatten je Ecke gibt es nicht. Abend: wenige lange, weiche Schatten im Boden andeuten, nur neben dem Weg. Mittag: Boden hart und kontrastreich, ohne weiche Flecken.
- Mitternacht heißt blaugrau, nicht dunkel. Helligkeit des Hofs in allen vier Ecken gleich, höchstens 10 % Abweichung*, Ziel 0,33 wie im Probestück.
- Kein Nebel und kein Rauch über Laufwegen.
- Dunkle Bilder der Ecken sind Stimmung; bei Helligkeit gilt dieser Text.

## 5. Ereignisse
| Wann | Bild |
| --- | --- |
| Start bis Minute 5 | schmaler heller Rand am Sockel jeder Kaserne, erlischt mit dem Ende des Schutzes |
| Kaserne fällt | kurzer Lichtfaden vom Trümmerhaufen zur Mitte, 2 s* |
| Team scheidet aus | seine Mulde füllt sich mit Licht |
| ab Minute 20 | Staub und kleine Steine ziehen von den Kasernen Richtung Mitte |
| Sieg | alle Mulden leuchten, das Licht der ganzen Karte wechselt in 4 s* zur Stunde des Siegers. |

## 6. Figuren
Menschen, Elfen, Untote und Orcs bleiben, wie sie gezeichnet und gebaut sind. Die Sehschlitze für Orcs aus dem ersten Vorschlag entfallen, weil Krieger und Gorrak schon mit offenem Gesicht gezeichnet sind (../bilder/v3/).

## 7. Reihenfolge
1. Mitte: Nadel, Marken, Mulden, Wasser, mitwandernde Sonne. 2. Ecke der Menschen (vom Arena-Thread schon eingeplant). 3. Orcs, für das Vergleichsbild Menschen gegen Orcs. 4. Untote (Lesbarkeit früh prüfen), dann Elfen. 5. Ereignisse. 

## 8. Eckenbilder: was gilt, was nicht
Alle zusammen in bilder/vier-ecken.jpg. Sie gelten für Boden, Wahrzeichen, Kleinteile und Stimmung.
- **Kasernen:** nur Material und Dachform als Anregung. Bei den Elfen gelten die gebauten Modelle in ../modelle/elfen/, bei den Menschen ../bilder/v2/menschen-kaserne.jpg.
- **Standort:** Die Wahrzeichen stehen in den Bildern näher am Hof als im Spiel. Es gilt die Tabelle in Abschnitt 3.
- **Mitternacht:** Hof im Bild zu blau. Im Spiel grauer, damit Team Blau sich abhebt.
- **Mittag:** Fels im Bild zu rot. Im Spiel mehr Ocker, damit Team Rot sich abhebt.
- **Mittag, Glut hinter den Lochplatten:** Löcher kleiner und runder, damit es wie Sterne wirkt.
- **Abend:** Die Birke ist im Bild abgeschnitten. Ganze Form: bilder/wahrzeichen.jpg unten links. Schattenflecken im Hof weglassen.
- **Morgen:** passt, die Banner sind in Teamfarbe.
- **Mitte:** Vorlage ist ../bilder/v3/schlacht-sonnenuhr.png. bilder/mitte-sonnennadel.jpg gilt nicht mehr (Vogelhelme und Sehschlitze sind falsch). Abweichend vom Bild bleibt die Nadel dunkle Bronze und 5,5* hoch (Abschnitt 1).
