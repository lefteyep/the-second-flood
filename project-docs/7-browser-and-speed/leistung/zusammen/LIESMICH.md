# Alles für 0.7 zusammen: Probebau und Prüfung von quellstand-9
Stand 24.12.2026, 03:15 UTC. Alles in der Cloud ohne Grafikkarte: Fehler, Bilder und Aufrufe sind geprüft, Zeiten auf der Karte nicht.

## Womit weiterbauen
Mit `browser/quellstand-9-zwischen.tar.gz`. Er ist neuer als dieser Probebau (neue Arena, Texte, Orc-Krieger). `probestand-auf-0.6.1-nur-vergleich.tar.gz` ist nur zum Vergleichen, daraus nichts übernehmen.

## Prüfung von quellstand-9-zwischen
| | |
|---|---|
| Schatten-Vorrat | aktiv: 2 bis 6 Aufrufe je Erneuerung; gegen vollständiges Neuzeichnen kein Unterschied in vier Ansichten |
| Rauschtextur der Arena an der Nachbearbeitung | ja |
| Wappen des Fußsoldaten | geschlossener Flügel |
| Patch 3 (ruhende Teile) | **fehlt**: alle 1014 Teile der Arena rechnen ihre Lage in jedem Bild neu, im Probebau 10 von 1335. Der Patch passt in quellstand-9 an zwei Stellen nicht: `turn` in arena/index.js (Lösung: werkzeug/naht2.py) und die Zeile vor `onProgress(1, 'Bereit')` in view.js |
| lichtsparen.js | ältere Fassung. Stand 2 in ../schatten/ ist sicherer (siehe Konflikt 3), hier aber nur 1 Aufruf Unterschied |
| Ganze Partie, mehrere Partien | Partie bis zum Ende (1118,6 s, 22.370 Bilder, `?roh`) ohne Fehler, 0 Shader nach dem Start, Prozessor im Mittel 3,74 ms, längstes Bild 27,5 ms; 92 Puffer kamen erst im Spiel dazu (Probebau: 0). Vier Partien nacheinander: Speicher bleibt nach dem Aufräumen gleich. Prüfsumme 2658664526, anders als in 0.6.1, siehe unten |

### Warum die Prüfsumme anders ist
Nur wegen der vier neuen Steinbecken am Rand der Scheibe, um die Einheiten jetzt herumlaufen (shared/map.js, sim/nav.js). Ohne Anzeige nachgerechnet (werkzeug/regeln-vergleich.mjs), dieselbe Partie und acht Partien mit Zufallsbefehlen:
- quellstand-9 mit und ohne Anzeige: gleich (2658664526).
- quellstand-9 ohne die Becken: genau 0.6.1 (1209376312, Zufallspartien 837960242).
- Die Tabellen abilities.csv und heroes.csv unterscheiden sich nur in Namen und Texten, ohne Wirkung.
Die Partie geht dadurch anders aus (Sieger Ecke 3 statt 0). Ein einzelner Lauf sagt nichts über die Balance.

## Reihenfolge des Probebaus (Grundlage quellstand-8)
Schatten, Arena Stufe 2, Naht 1, Polygone, Naht 4, Armee, Zauber, Kontur, ruhende Teile mit Naht 2, Texturen, Ladezeit mit Naht 3. Skript: werkzeug/bauen.sh (Pfade oben anpassen). Regelung, Nachbearbeitung, Vorwärmen, Wegsuche und Punktlinien stecken schon in 0.6.1. Nicht eingebaut: patch-1b-oberflaeche, 5b-regelung-ruhiger-start, patch-5-sofortstart (später erschienen).

## Konflikte
1. schatten.patch und Nachbearbeitung passten nicht nacheinander. Gelöst: neuer schatten.patch gegen quellstand-8.
2. arena-schnell.mjs nennt Stoffe (`mBright` ...), die die Nachbearbeitung entfernt hat: Absturz beim Laden. Naht 1 nimmt `BILD.stoffe`.
3. Das Vorwärmen gibt festen Netzen einen gemeinsamen Schattenstoff. Der alte Schatten-Baustein hielt sie deshalb für beweglich, der Gewinn war fast weg (548 von 548 Aufrufen). Gelöst in lichtsparen.js Stand 2.
4. Das Polygon-Paket überschreibt HU_Footman.glb und bringt das alte Fächer-Wappen zurück, das wie eine Hand aussieht. Naht 4 behält das Farbbild aus 0.6.1.
5. ruhende-teile.patch: `turn` in arena/index.js, Naht 2.
6. ladezeit.patch findet drei Stellen nicht (view.js, vfx.js, arena-modul.js), Naht 3.

## Geprüft am Probebau, gegen 0.6.1
- Ganze Partie, 1083 s, 21.663 Bilder: keine Fehler, Prüfsumme der Regeln gleich (1209376312), 0 Shader nach dem Start. Prozessorzeit je Bild im Mittel 3,04 statt 3,57 ms (je ein Lauf, gleichzeitig).
- 4K nah, normal, weit: mittlere Abweichung 1,0 / 1,3 / 2,2 von 255, mit dem Auge kein Verlust. Ganz weit sind die Felsen oben rechts dunkler, das ist so abgenommen.
- Brückendrehung: Schatten gleich dem vollständigen Neuzeichnen.
- Vier Partien nacheinander: Speicher wächst nicht. Stufen hoch, mittel, niedrig ohne Fehler. Vorladen aus dem Menü mit `?roh`: 0 späte Shader.
- Naht 4 kam nach diesen Läufen dazu; danach nur Laden und Aussehen des Fußsoldaten geprüft.
- Großer Zauber neben Figuren: ../schatten/bilder/zauber-links-vorher-rechts-nachher.jpg, geprüft auf 0.6 mit den Schatten allein.

## Offen
Zeiten auf der RX 5700 XT, Schwenken unter Windows (verschobener Schatten).
