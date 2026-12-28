# The Anvil of Noon, gemalte Fassung (Entwurf, noch nicht in `neu/`)

Wartet auf die Messung bei 4K auf der RX 5700 XT. Bis dahin bleibt `../neu/` unverändert grau.

## Einsetzen
1. Karte wie in `../LIESMICH.md` einbauen (grau, `../neu/` und die zwei Einbauskripte).
2. Den Ordner `game/` von hier darüberkopieren: `js/render/arena/amboss.js`, `js/render/arena/index.js` (zwei geänderte Stellen: `ladeAmboss` importieren und vor `createAmboss` abwarten) und `assets/amboss/` (Formen und elf Bilder, 7 MB).
   Hat sich `index.js` inzwischen geändert, nur die zwei Stellen übernehmen.

## Zweite Fassung (24.12., nach Rückmeldung des Koordinators)
- Hammer: kommt schräg von hinten, untere Fläche glüht, trifft genau bei `sim.hammer.schlag`, wird in 0,14 s durchscheinend und ist 0,82 s nach dem Schlag weg. Regel, Radius, Warnzeit und Gefahrenkante unverändert. Der Schatten ist heller (0,70 statt 0,90), damit Figuren darin lesbar bleiben.
- Eisen: genietete Platten mit Nähten, Rost und blanken Kanten (`skripte/kacheln.py`), Bahn als kühles genietetes Eisen (`skripte/flaechen.py`).
- Schlacke: Kruste mit Höhe, Glut dazwischen, langsamer Fluss, Flimmern.
- Eigene Orc-Teile: Wehrgang mit Zinnen, Türme mit Eisenhauern, drei Schmiedefestungen mit Schornsteinen und Rauch (Nord, West, Ost; Süden frei wegen der Sicht). Alte Baluster, Pfeiler, Laternen sind auf dieser Karte ausgeblendet.
- `amboss.js` jetzt direkt ändern. Das frühere Umbauskript liegt in `skripte/erste-fassung/` und erzeugt nur die alte Fassung.
- `amboss.teile.rauch` schaltet Rauch ab (zum Messen).

- Dritter Schliff: Bahn in der Mitte dunkler, Nieten nur auf jeder dritten Platte; der Hammer blendet weich aus (Transparenz statt Punktmuster, nur rund 0,8 s im Bild); Funken in ungleichen Büscheln, die einmal abprallen; Druckwelle ausgefranst. Danach nicht neu gegen grau gezählt, die Zahl der Teile ist gleich geblieben.

## Aufwand, gezählt im selben Stand, gleiche Blicke (Aufrufe / Dreiecke)
| Blick | grau | gemalt |
|---|---|---|
| Mitte | 885 / 3,63 Mio | 336 / 1,71 Mio |
| weit | 1160 / 4,62 Mio | 434 / 2,06 Mio |
| Westrand | 768 / 2,97 Mio | 322 / 1,44 Mio |
| Schlag | 1170 / 4,94 Mio | 442 / 2,36 Mio |

Bildrechnung (Schlacke, Rauch, durchscheinender Hammer) ist darin nicht enthalten: Zeit auf der echten Karte ist nicht gemessen.

## Geprüft
Läuft auf quellstand-8-zwischen ohne Grafikkarte, mit Kampf und zwei Schlägen samt Schwenk, ohne Shaderfehler.

## Vierte Fassung: billiger, mit Magma (24.12., 04:03 UTC), für quellstand-11
**Messen:** `messung-2/` ist das ganze Spiel (quellstand-11 mit der Karte). `index.html?karte=amboss` = gemalt, `index.html?karte=amboss&fassung=grau` = grau, gleicher Stand. In der Konsole `messen/amboss-messen.js` einfügen: misst jetzt auch 0,15 s nach dem Schlag und das Magma (+2 s, +6 s, nah, +25 s), jeweils auch ohne Magma.
**Einbau:** wie oben, die drei Einbauskripte laufen auf quellstand-11; `game/js/render/arena/index.js` hier passt zu quellstand-11.
- Bahn im Ruhezustand: zwei Bildlesungen statt sechs, kein Rauschen; Schatten, Kante, Hitze, Druckwelle und Schein werden nur rund um den Schlag gerechnet. Abdunklung der Mitte liegt im Bild. Platten eine Lesung weniger, Ketten und Holz eine Achse statt zwei, Dunst aus dem Bild statt gerechnet, Anisotropie 4 statt 8.
- Hammer: bis zum Aufprall deckend und zuerst gezeichnet, danach zwei einfache durchsichtige Netze ohne Lichtrechnung, 0,55 s nach dem Schlag weg. Schatten weiter als Rechnung in der Bahn, nur während der Warnung. Staub 24 statt 34 Wolken.
- Runde Deckel der vier Mauerblöcke: Schmiedeglut (`amboss-glut`). Wasserfälle und Gischt sind auf dieser Karte aus.
- **Magma** (`amboss-magma`, abschaltbar mit `amboss.teile.magma`): zäher Strom, vorausberechnet mit `skripte/magma.py` (dünne Schicht mit Fließgrenze, Zähigkeit steigt beim Abkühlen; Mittelblock und Bodenfugen als Hindernis; 28 Zeitpunkte über 42 s, 128 x 128). Im Spiel nur Bild ablesen: Höhe im Eckpunkt, Kruste und Risse wandern mit dem Strom, Blasen wölben sich und platzen, warmer Schein auf dem Boden aus demselben Strom. Reicht rund 6 m weit, nach etwa 25 s dunkler Stein, ab 46 s sinkt er weg, bei 72 s aus. Nur Bild, keine neue Regel. Das Sterneisen liegt darin und glüht wie bisher nur in seiner Phase.
- **Ab quellstand-11 nötig:** `einbau_bild.py` vom 24.12., 03:59 UTC oder neuer. Ältere Fassungen lassen den Hammer stillstehen, weil view.js die Arenateile nach dem Laden einfriert. `messung-2/` ist seit 04:07 UTC damit gepackt.
- Ohne Grafikkarte geprüft: Hammerfall, Schlag, Magma bis +45 s, Schwenk, keine Shaderfehler. Zeit auf der echten Karte ist NICHT gemessen.

## Fünfte Fassung: Magma dicker, Sparstufen (24.12., 04:30 UTC)
- Magma: hoher runder Rand mit dunkler Kruste und Schattenkante auf dem Boden, langsame Zungen in den Bodenfugen (bis etwa 24 s). Licht der Quelle liegt solange unter dem Magma und trifft Figuren warm von unten (kein zusätzliches Licht). Figuren im heißen Magma lassen kleine Rauchwolken an den Füßen aufsteigen (`amboss-qualm`, höchstens 60, kein eigener Schaden).
- **Sparstufen** `view.arena.amboss.sparen(n)`, jede enthält die vorigen: 0 alles, 1 ohne Nachbild des Hammers nach dem Aufprall, 2 halber Staub, 3 ohne Rauchfahnen, 4 ein Drittel der Funken, 5 ohne Rauch an den Füßen, 6 ohne Magma. Schatten und Gefahrenkante bleiben immer, weil die Regel sie braucht. `messen/amboss-messen.js` misst alle Stufen 0,15 s und 4 s nach einem Schlag.
