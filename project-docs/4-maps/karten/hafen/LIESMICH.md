# The Harbour of the Tide King (Tideshell), zweite Fassung nach Paulos Durchsicht
Stand 24.12.2026, geprüft auf quellstand-8 mit flut.patch, quellstand-9 und quellstand-10 (enthält die Flut schon), jeweils nach der Ambosskarte. Die zweite Fassung ist auf quellstand-10 und quellstand-13 geprüft (13: Amboss, Hafen, Hirsch nacheinander, tests/sim ohne Fehler, Prüfsumme ohne Karte nach 700 s gleich dem unveränderten Stand). Vorlage: ../heimat/6-meervolk-hafen-c.png, Plan: ../heimat/bauplan.md. Bilder: bilder/vorher-nachher-2.jpg (vier Momente, alt und neu; Zwischenstand vorher-nachher.jpg), alte Fassung: bilder/uebersicht.jpg.

## Einbau (im Hauptordner des Spiels, nach flut.patch und karten/amboss/)
1. `neu/` über das Spiel kopieren (sim/hafen.js, ui/karte-hafen.js, render/arena/hafen.js mit wandbruch.js und wasserkacheln.js).
2. `python3 einbau_regel.py`, `python3 einbau_bild.py`, `python3 einbau_karte.py`. Jedes prüft alle Stellen und schreibt nichts, wenn eine nicht passt. Auf einer frischen Kopie geprüft.
3. Aufruf: `index.html?karte=hafen`. Fest an: `match.hafen.an: true` in data/browser_tuning.json. Ohne beides bleibt das Spiel, wie es ist (tests/sim: 20 von 20 bestanden).

## Regel (js/sim/hafen.js)
Offener Boden ohne Schlucht, Brunnen und Brücke. Nach 150 s, dann alle 140 s: 10 s Warnung, dann reißt der Krebs die Seemauer auf, und ein 18 m breiter Strom schießt 12 s durch die Mitte bis zur anderen Seite. Wer die Perle in der Mitte hält, bestimmt das Tor: es liegt neben der eigenen Ecke. Hält sie niemand, wechseln die Tore der Reihe nach. Im Wasser wird nicht gekämpft, alle treiben mit 16 m/s mit, Helden können seitlich hinausschwimmen. Der Strom läuft an allen Kasernen 23,7 m vorbei. Während der großen Flut ruht er.

Gemessen mit Computergegnern, 144 Partien je Fassung, 3 je Team, vier alte Völker: 18,7 min, erste Kaserne 8,0 min, Ecken 24 bis 26 %, Elfen 15, Menschen 23, Orcs 33, Untote 29 %, 7,4 Ströme und rund 172 mitgerissene Einheiten je Partie. Ohne Strom (48 Partien): 18,9 min.

## Bild (js/render/arena/hafen.js)
Von der alten Arena bleiben nur die vier Ecken mit den Kasernen; Schlucht, Wege, Bäume, Felder und Feuer außerhalb werden ausgeblendet. Neu: Boden mit unregelmäßigen Platten, glasierte Wellenbänder in einer Richtung, Wellenmosaik in der Mitte mit bündiger Perle, Seemauer mit höher stehendem Meer und Wasserfäden, Schere, Trümmer, Strom, Gischt, Krebs im Norden (nur für Anflug und Schluss). Das Bild hängt nur an sim.time und sim.hafen. Alles entsteht beim Laden. Zeichenaufrufe in den Prüfbildern: 45 bis 135.

### Zweite Fassung: was neu ist (Regel und Rechnung unverändert)
- Wasser: Wellen-, Schaum- und Tropfenkacheln aus dem Flutwasser (footmen/wasser/bild.js, hier wasserkacheln.js). Drei Schaumlagen verschiedener Größe, längs der Strömung gestreckt, in zwei überblendeten Takten gezogen; Schaum am Kopf, am Ufer, wo das Wasser dünn wird, und um jede Einheit im Wasser (`fuesse`, bis 96). Fall mit Längsrippen in der Form und einer zweiten Lage Strähnen (`straehnen`).
- Mauer: beim Laden in 34 dicke, unregelmäßige Steinblöcke mit bestoßenen Kanten zerlegt (wandbruch.js, Voronoi, raue Innenflächen), nicht in Blender. Ein Netz, ein Zeichenaufruf. Die Blöcke fliegen vor dem Wasser. Dazu 170 kleine Splitter (`splitter`, ein Aufruf, ohne Schatten), Staub (`staub`) und Gischt am Aufprall.
- Warnung: nachtblauer Grund unter dem hellen Strich, scharfe Pfeile, leuchtende Risse in der Mauer in den letzten 3 s, Schere größer, runder, mit Dornen und weiter im Bild.
- Fluss in der Mitte klar und ruhig: breite Strömungslinien, Spiegelung, am Rand scheint der Boden durch; Schaum mit Bläschen nur vorne, am Ufer, am Fall und an Füßen.
- Boden und Licht: nasse Zonen, Algen und Sand in den Fugen, Platten verschieden hell; Schattenseite der Einheiten heller (setEnv .85 nur auf dieser Karte); Fugen und Körnung mit Relief aus einer Neigungskachel (dFdx-Relief gab Treppen in den Fugen), wärmere Sonne, kühlerer Himmel, zweiter weicher Schatten unter jeder Einheit (view.js, nur auf dieser Karte).
- Ab quellstand-11 stellt view.js alle Arenateile nach dem Laden still. karten/amboss/einbau_bild.py nimmt die Gruppen von Amboss, Hafen und Hirsch davon aus, sonst stünden Hammer, Schere und Hirsch.

- Dritte Runde (bilder/vorher-nachher-3.jpg): Bruchflächen der Blöcke mit den Steintexturen der Arena (kante, quader), Splitter sind die Brocken der Arena (a.GEO.Brocken1 mit fels_c), Boden mit Quaderkörnung, auch im Schatten sichtbare Fugen und nasse Stellen, Wellenmosaik der Mitte aus einzelnen Steinen. Keine neuen Bilddateien.

## Was die Malfassung übernehmen soll
1. Stoffe in `M` (boden, mauer, krebs, schere) durch gemalte ersetzen. In `boden` die Rechnung für Bahn, Pfeile und Nässe behalten. Nichts im Boden darf zur Mitte laufen oder als Rad lesbar sein.
2. Schere und Krebs sind grobe Körper mit harten Kanten. Tor im Süden: Die Kamera sieht nicht über die Mauer, darum greift die Schere dort 13 m ins Feld (`vor`).
3. Die Mauer wirft absichtlich keinen Schatten, sonst lägen zwei Ecken immer im Dunkeln. Der Bodenstoff dunkelt den Rand ab.
4. Mauer, Schere und Meer lösen sich nah vor der Kamera auf (`NAH`).
5. Ton ist fertig (ton/, Paket volkston-9): Ereignis {type:'strom', state:'warn'|'bruch'|'zu', quelle}. Die Warnung ist auf genau 10 s geschnitten; ändert sich die Zeit, dem Ton-Thread Bescheid geben. Meldungen laufen seit 03:06 durch die Sprachliste (sprache/).
6. Der Strom muss gemalt wie echtes Wasser aussehen und nicht dunkel sein (Paulos Wort zur Flut, siehe STAND.md).
7. Ohne die Karte zieht hafen.js keine Zufallszahl mehr: das Spiel bleibt bitgleich.

## Geschwindigkeit: noch nicht gemessen
Auf dem PC bei 4K die Karte starten, `messen/hafen-messen.js` in die Konsole einfügen: fünf Momente, Teile einzeln abschaltbar. Grenze 16,7 ms je Bild, höchstens 1 ms je Moment. In der Cloud ohne Grafikkarte kostete ein Bild gegenüber der alten Fassung etwa das 1,2-fache (Warnung), 1,2-fache (Schere), 2-fache (Mauer bricht) und 1,4-fache (Strom); das zeigt nur die Richtung. Reicht es nicht: zuerst `straehnen`, `staub`, dann die dritte Schaumlage l3. Der Ablauf ist geprüft, Zeiten gibt es nur mit Grafikkarte.

## Offen
- Die große Flut läuft auf dieser Karte in Bild und Regel durch und gibt sie danach frei; geprüft in einer Partie, nicht in Reihe gemessen.
- Neue Völker und zweiter Held sind auf dieser Karte nicht gemessen.

## Nachtrag 24.12., 11:10 UTC: weiße Striche auf dem Strom
Auf dem PC standen kurze senkrechte weiße Striche auf dem Wasser. Ursache waren die nassen, glänzenden Fugen des Steinbodens, die durch das durchsichtige Wasser schienen, nicht das Wasser selbst. Die Fugen sind jetzt rau, unter dem Strom glänzt der Boden gar nicht mehr; das Sonnenglitzern ist weicher und liegt nicht auf dem Schaum. Nur `neu/game/js/render/arena/hafen.js` geändert. Bild: `bilder/strom-ohne-striche.jpg` (Zwischenstand 24, ohne Grafikkarte gerechnet). Bildzeit auf dem PC danach nicht neu gemessen.
