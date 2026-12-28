# Eine Figur bauen, die dem Modellblatt gleicht

Der Weg der zweiten Fassung des Armbrustschützen (24.12.2026). Alle Skripte liegen in `modelle/methode/malerei-zurueck/`, ein fertiges Beispiel mit allen Dateien in `modelle/menschen/armbrustschuetze/`. Rechenzeiten gelten für die Cloud-Maschine mit 4 Kernen.

## Grundgedanke
Die Figur entsteht **in der Haltung des Blatts** und in dessen Maßstab. Nur so liegen Front, Seite und Rücken deckungsgleich auf dem Gemälde, und nur dann darf die gemalte Farbe direkt auf die Form. Erst danach kommt sie in die Ruhehaltung des Spielskeletts.

## Reihenfolge
| Schritt | Skript | Dauer |
|---|---|---|
| 1. Maßstab festlegen: Bodenlinie, Mittelachse jeder Ansicht, Bildpunkte in Meter | `arm.py`, `P3(vorn, links, Blatthöhe)` | einmalig |
| 2. Breite vorn, Tiefe vorn und hinten in etwa 10 Höhen messen und als Kurven eintragen | `arm.py`, z. B. `JY/JW/JF/JB` für die Jacke | Handarbeit |
| 3. Jedes Teil einzeln als dichtes Gitter bauen (Jacke, Gurt, Tasche, jede Feder) | `arm.py`, Bausteine in `ek.py` | 25 s in Prüfgröße |
| 4. Kopf: freies Kopfnetz ICT-FaceKit (MIT-Lizenz) an Messpunkte im Gesicht des Blatts anpassen | `kopf.py` | wenige Sekunden |
| 5. Farbe vom Blatt auf die Figur legen | `blau.py`, `project` | im Bau enthalten |
| 6. Feines Relief aus der gemalten Helligkeit | `blau.py`, `relief` | im Bau enthalten |
| 7. Werkstoffe ordnen: Helligkeit, Farbton, Rauheit je Gruppe | `arm.py`, `fertig` | im Bau enthalten |
| 8. **Prüfen**: Front, Seite, Rücken ohne Perspektive neben das Blatt, Umriss messen | `ortho.py .3` | 80 bis 90 s |
| 9. In die Ruhehaltung drehen, backen, Texturen schreiben | `game_arm.py` | 9 bis 12 min |
| 10. Farben für das laufende Spiel anpassen | `spielfarbe.py` | 10 s |
| 11. Im echten Spiellicht ansehen, vier Teamfarben, drei Kamerahöhen | `spielreihe.html/.mjs` (nach `game/dev/` und `tools/`) | 80 bis 110 s |
| 12. Stufen mit Bewegungen packen | `xb_ship.sh` beim Armbrustschützen | 2 min |

Schritte 2 bis 8 wiederholen, bis das Vergleichsbild stimmt. Erst dann backen. Von der Kritik bis zur neuen Spieldatei dauerte es rund 45 Minuten mit vier Runden von Schritt 8.

## Wie die Umrisse auf rund 90 % kamen
- `ortho.py` legt beide Umrisse übereinander: Rot fehlt bei uns, Grün ist zu viel. Dazu druckt es je Ansicht den Deckungswert.
- Armbrustschütze: vorn 88,7 %, Seite 90,9 %, Rücken 90,5 %. Erste Messung der Vorfassung: 89,1 / 91,1 / 88,4 %.
- Der Wert hat sich in den vier Runden also kaum bewegt, obwohl die Figur dem Blatt viel näher kam. Den Sprung brachten Farbe und Werkstoff, nicht der Umriss. Der Wert zeigt grobe Fehler, das Auge entscheidet.
- Ein Rest ist gewollt: Unsere Fäuste sind geschlossen, auf dem Blatt sind die Hände offen.

## Wie die Farbe vom Blatt auf die Figur kommt
1. Jeder Punkt nimmt die Farbe aus der Ansicht, der er am meisten zugewandt ist. Ein Tiefenbild verhindert, dass ein verdeckter Punkt die Farbe des Teils davor bekommt.
2. Vorher wird das Blatt in Klassen zerlegt (blauer Stoff, Rest). Ein Punkt nimmt nur Farbe seiner Klasse. Sonst landet Federstahl auf dem Ärmel.
3. Wo keine Ansicht hinsieht, wird vom Nachbarn aufgefüllt.
4. Blauer Stoff wird als graue Helligkeit plus Teammaske gespeichert, damit jede Teamfarbe geht.
5. Danach je Gruppe beruhigen: Leder warm und rötlich, Rauheit etwa 0,41. Stoff und gesteppte Teile dunkler, Rauheit etwa 0,81. Wolle etwa 0,86.

## Was nicht geklappt hat
- **Eigenes Bild übermalen lassen und zurücklegen**: brauchbar, aber weiter weg vom Blatt als das Blatt selbst.
- **Farbe legen, bevor die Form stimmt**: Federn wurden zottelig, weil gemalte Kanten neben den gebauten lagen. Jede Feder ist jetzt dieselbe Form mit Mittelrippe, mit wenig gemalter Schwankung.
- **Zu starkes Relief aus der Malerei**: Armschienen und Köcher wurden wellig. Dort nur 18 bis 25 % der Stärke.
- **Eigenes Prüflicht mit erfundenem Teamblau**: verdeckte eine ganze Runde lang, dass der Stoff viel zu hell war. Immer die Formel aus `js/render/materials.js` nehmen.
- **Blattgenaue Farben direkt ins Spiel**: dunkler Stahl wurde weiß, die Kapuze blass. Halbe Teammaske auf Stoff wird fast weiß, also Maske voll setzen.
- **Verdeckte Flächen löschen**: ergibt Löcher, sobald sich die Figur bewegt. Ärmel, Hose, Jacke und Stoff davon ausnehmen (`egame.NOCULL`).
- **Ungültige UV-Werte (NaN)** beenden das Packen in Blender ohne Meldung mit Code 139.

## Noch offen beim Armbrustschützen
Hände zu glatt, Augen zu hell und starr, dunkle Lücken innen am Oberschenkel, gestickte Borte zu breit und zu grau, Naht hinten an der Kapuze und Schulterlasche mit Niete nicht genau getroffen.

## Added 2026-12-24, after Halberdier, Rune Guard and cannon
- `texkarte.py`: place, normal and joint of every texel of a finished figure (28 s). `ritter_nach.py` shows how to paint weave, dirt or strands with it, without a new bake.
- `ship.sh <folder> <Name> <bank> <out>`: all game files with 7 levels in under 2 minutes. `bankneu.sh <Name> <bank> <out>`: swaps only the movements, 9 s.
- `spielfarbe.py`: `SCHWARZ` lifts pitch-black linings, `FUTTER=1` gives linings the team colour.
- `egame.py` now frees the fine model before the bake. Without that, about 13 million fine points ended in a killed process on 15 GB.
- `kanone_m.py`: several bodies in one mesh with one skeleton (joint names with a prefix per man); the second body is built in a fresh interpreter because the body files change shared measures.
