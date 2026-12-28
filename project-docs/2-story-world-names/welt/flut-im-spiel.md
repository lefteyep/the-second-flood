# Die Flut im Spiel: was man in einer Partie sieht (24.12.2026)
Gilt auch für die Sonnenuhr-Karte. **Das langsame Steigen (Tabelle) ist nur Bild, ohne Wirkung auf Regeln, Wege oder Werte.** Der seltene große Einschlag am Ende dieser Datei tötet alle Einheiten, das hat Paulo so gewünscht. Zahlen mit * sind ungetestete Startwerte.

**Die Idee:** Das Wasser in der Schlucht ist die Uhr der Partie. An den Brückenpfeilern stehen vier weiße Salzlinien. Wer hinunterschaut, weiß ohne Anzeige, wie spät es ist.

| Zeit | Wasser | Dazu |
| --- | --- | --- |
| 0 | tief unten, kaum zu sehen, ruhig | alle vier Salzlinien trocken |
| Minute 5, Schutz endet | erste Linie | erstes Treibholz |
| Minute 10 | zweite Linie | Eisschollen |
| Minute 15 | dritte Linie | ein Schiffsmast treibt vorbei, gerissene Ketten hängen ins Wasser |
| Minute 20, Kasernen zerfallen | vierte Linie, etwa 2 m* unter dem Rand | Gischt nur an den äußeren Randsteinen. Erklärt den Zerfall: Das Salzwasser frisst sich langsam in die Mauern |
| Team scheidet aus | sinkt kurz um 1 m*, steigt wieder | eine Stunde sitzt, der Stein ruckt im Schacht |
| Sieg | fällt in 4 s* | der Mittag ist vorbei, das Licht des Siegers kommt |

**Kosten klein halten:** eine einzige Wasserfläche in der Schlucht, deren Höhe sich langsam ändert, dazu ein Schaumstreifen um die Pfeiler. Treibgut höchstens 12 Teile*. Keine zusätzliche Spiegelung. Bei niedriger Grafik nur Fläche und Salzlinien.
**Farbe:** trübes Graugrün #4F5D58*, kein Blau und kein Türkis (Teamfarben). Kampffläche bleibt trocken, damit Figuren lesbar bleiben.
**Widerspruch, den der Arena-Thread prüfen soll:** In der Schlucht liegt bisher Dunst mit Sonnenstrahlen. Vorschlag: Der Dunst bleibt am Anfang und wird dünner, je höher das Wasser steht.

# Der Einschlag: Die zweite Flut kommt über den Rand
Regeln und Bau liegen beim Thread "Create the epic flood event", dessen Werte gelten. Hier steht nur, warum es in der Welt geschieht. Vorschlag, Paulo hat ihn noch nicht gesehen.

**Warum gerade jetzt:** Der Tagstein bewegt sich nur, wenn eine Seite stärker zieht. Ziehen alle gleich stark, steht der Stein still und niemand lenkt das Wasser. Dann geht das achte Tor auf, und das Meer kommt herein. Dann steht der Mittag am festesten und brennt am heißesten auf das alte Eis, bis die Wand im Norden bricht. Die Flut kommt also nur, wenn kein Team klar führt.
**Warum die Kasernen stehen bleiben:** Sie stehen auf Kettengliedern, die im Berg verankert sind. Das Wasser nimmt, was Beine hat. Nur Salz und Zeit bekommen die Mauern klein, das ist der Zerfall ab Minute 20.
**Warum das Spiel weitergeht:** Danach ist die Uhr nass, still und leer. Jede Stunde ruft noch einmal. Das ist der erste ehrliche Morgen des Krieges: alle fangen gleich an.
**Danach:** Das Wasser sinkt auf die Salzlinie zurück, die zur Minute gehört. Eine fünfte, frische weiße Linie bleibt weit über den Köpfen an den Türmen, bis die Partie endet.

**Die Zeichen, in dieser Reihenfolge:** 1. Alle Schatten auf der Uhr stehen still. 2. Das Wasser in der Schlucht sinkt weg, und die alten Schiffe liegen auf Grund. 3. Vögel fliegen von Norden nach Süden über die Karte. 4. Ein Ton wie reißendes Eis, dann nichts mehr. 5. Am Horizont steht eine weiße Linie. Sie ist kein Land.

**Was jedes Volk tut, wenn alle hinsehen** (nur Bewegung, keine Regel):
| Volk | Haltung | Verhältnis Fliehen zu Standhalten* |
| --- | --- | --- |
| Menschen | Schilde zusammen, der Rest rennt | 4 zu 1 |
| Orcs | brüllen das Wasser an | 1 zu 1 |
| Elfen | stehen still und sehen zu, laufen spät | 3 zu 1 |
| Untote | laufen nicht. Sie kennen das Gefühl, gestorben zu sein | 0 zu 1 |
| Bronzehorn | schließen die Reihen um die Moschusochsen | 1 zu 3 |
| Tideshell | ducken sich hinter die Muschelschilde, die Krabben graben sich ein | 1 zu 4 |
| Dünenfang | wittern es zuerst und rennen als Erste, auf zwei und auf vier Beinen | alle fliehen |

**So ist es im Browser-Spiel gebaut (24.12.2026):** Die Flut kommt nur zwischen Minute 9 und etwa 12:20, nur wenn noch mindestens drei Teams stehen und keines klar führt, und auch dann nur mit 11 % Wahrscheinlichkeit, also etwa in einer von 15 Partien. Ablauf in Sekunden: 0 erste Zeichen, 18 Hörner, 32 eine Linie am Horizont, 45 die Waffen sinken und es wird still, 50 alle fliehen, 57 bis 67 läuft die Wand über die Karte, 72 Wasser sinkt, 86 weiter. Code: game/js/sim/flut.js und game/js/render/flut/ im Paket footmen/flut/.
