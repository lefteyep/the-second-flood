# Dünenfang in 3D: Skelett, Fell, Gedränge (Plan, 24.12.2026)
Noch keine Figur gebaut. Gemessen ist nur, was als gemessen bezeichnet ist. Werte mit * sind Startwerte.

## 1. Ein Skelett für alle Vierbeiner (35 Gelenke)
Bild `gangarten-probe.jpg`, Skript `skripte/vierbeiner.py`: Hyäne, Wolf und Bär laufen mit derselben Rechnung Schritt, Trab und Galopp, nur mit anderen Maßen.
Die ersten 24 Plätze liegen wie in `../bewegungen/SKELETT.md`, haben hier aber die Aufgabe eines Tiers. Blick nach +X, links +Y, Z oben, Meter, höchstens 3 Gelenke je Punkt.

| Nr. | Gelenk | beim Zweibeiner | Elternteil |
|---|---|---|---|
| 0 1 2 3 | root, hips (Becken), spine (Lende), chest (Widerrist) | gleich | - 0 1 2 |
| 4 5 | head, jaw | gleich | neck2, head |
| 6 7 | sailA, sailB: Segeltuch über Rücken und hinten | capeA, capeB | 3 6 |
| 8 9 | flapL, flapR: Tuch an den Flanken | skirtF, skirtB | 2 2 |
| 10 11 12 13 | armL, foreL, pawL, **bladeL (Schulterblatt)** | armL, foreL, handL, itemL | 13 10 11 3 |
| 14 15 16 | thighL, shinL, hockL (Mittelfuß) | thighL, shinL, footL | 1 14 15 |
| 17 bis 20 | armR, foreR, pawR, bladeR | gleich | wie links |
| 21 bis 23 | thighR, shinR, hockR | gleich | wie links |
| 24 25 | neck1, neck2 | neck | 3 24 |
| 26 bis 29 | toesFL, toesFR, toesHL, toesHR | | Pfoten |
| 30 31 | tail1, tail2 | | 1 30 |
| 32 33 34 | earL, earR, mouth (starr, trägt Rauks Knochen) | | head |

- **Achtung:** armL hängt an bladeL (13), der Elternteil hat also eine höhere Nummer. Schreiber, die Eltern vor Kindern erwarten, müssen vorher sortieren. In der Spieldatei liegen die Gelenke flach, dort stört es nicht.
- Der Knochenkragen sitzt starr auf bladeL und bladeR. Bei jedem Schritt gleiten die Blätter abwechselnd vor und zurück. Das ist die typische Bewegung eines Raubtiers und kostet nichts zusätzlich.
- Mastodon: gleiche 35, dazu trunk1 bis trunk3 (35 bis 37). Stachelschwein: gleiche 35, quills auf 6 und 7.
- **Stand 24.12., 2 Uhr:** Der Animations-Thread hat je 24 Bewegungen für Hyäne, Wolf und Bär gebaut (`../bewegungen/duenenfang/LIESMICH.md`, Film dort). Mit biegsamem Rücken und gleitenden Schulterblättern fehlen den Beinen am Boden höchstens 0,2 cm. Gemeldet von dort, im Spiel nicht geprüft. Neue Maße nur in `skripte/masse.py` ändern, dann `beast.py`.
- Gangart nach Regeltempo: Hyäne 4,0 m/s kurzer Galopp, Wolf Galopp, Bär 3,8 m/s schneller Trab, Mastodon nur Schritt.
- Bewegungen zuerst: idle, idle2 (wittert), ready (tief, Kopf vor), walk, run, attack (Biss und Reißen), attack2 (Schulterstoß), attack3 (Biss nach unten), hit1, hit2, hithard, death, death2, victory (frisst). Namen wie beim Fußsoldaten.

## 2. Fell ohne durchsichtige Lagen
Das Alpha der Farbtextur ist im Spiel schon die Teammaske, und durchsichtige Fellschalen zeichnen jeden Bildpunkt mehrfach. Darum nur deckende Flächen:
1. **Körper:** Fellsträhnen als breite Büschel in Wuchsrichtung modelliert, ins Normalenbild gebacken. Farbe gemalt wie beim Fußsoldaten (`../methode/malerei-zurueck/`).
2. **Umriss:** 500 bis 900* echte Büschel als kleine gebogene Keile (12 bis 20 Dreiecke) nur an Kragen, Nacken, Rücken und Schwanzspitze. Kleine lose Büschel an Ellbogen und Bauch werden gemalt, weil sie sonst flimmern (`../../leistung/armee/neue-voelker-technik.md`). Das sind höchstens 18.000 von 96.000 Dreiecken.
3. **Ferne Stufen:** Büschel sind ein eigenes Teil. Mittlere Stufe jedes dritte, doppelt so breit; letzte Stufe keine, der Nacken wird Teil des Körpers. Sonst bleibt die kleinste Stufe über ihrem Ziel, wie beim Orc-Krieger (12.585 statt 8.000).
4. **Glanz:** Fell rau (0,85*), Knochen 0,45*. Metall nur am Ring von Rauk.

## 3. Lange Körper im Gedränge (gemessen im Regelkern, Quellstand 7)
Der Regelkern kennt nur Kreise. 16 Hyänen (2,0 x 0,64 m) gegen 16 Fußsoldaten, je 6 Kämpfe, Skript `skripte/gedraenge.mjs`:

| | steckt im Kampf mehr als 15 cm in einem Freund | in einem Gegner | übrig am Ende |
|---|---|---|---|
| ein Kreis, Radius 0,45 (wie Fußsoldat) | 68 % | 26 % | 42 % |
| ein Kreis, Radius 0,80 (wie Ritter) | 20 % | 4 % | **-49 %**, also klare Niederlage |
| **zwei Kreise, 0,6 m vor und hinter der Mitte, je 0,50** | **18 %** | **0 %** | 30 % |

Positive Zahl: Überschuss der Hyänen, Anteil von 16. Das Tempo und die Werte des Fußsoldaten waren gleich gesetzt, die Zahl taugt nur zum Vergleich der Zeilen.
**Vorschlag:** neue Spalte `BodyLength`; Tiere mit Länge stoßen mit zwei Kreisen ab, gezielt und getroffen wird weiter die Mitte. Der Wolf (2,3 m) verhält sich ähnlich (22 % und 0 %). Bär und Mastodon sind mit dieser Fassung nicht gemessen; ein breiterer Körper (2,6 x 0,84 m) steckte in einem früheren Lauf mit zwei kleineren Kreisen noch zu 74 bis 83 % ineinander und braucht eigene Maße.
**Nicht gemessen:** Rechenzeit im Spiel, Brücke, volle Partien. Die Umsetzung gehört in den Browser-Thread, die Balance in den Regel-Thread.

Dazu im Spiel nötig:
- Aufstellung: Reihenabstand für lange Körper mindestens 2,1 m, heute 1,65 m bei Radius 0,5 (Abstand = 1,1 x Breite).
- `crowd.js` wählt die Detailstufe nach der Höhe. Eine lange, flache Figur bekäme zu früh die grobe Stufe. In der JSON darum `height` für die Stufe und die Körperlänge trennen.
- Der Treffer-Ruck in `materials.js` dreht alles über einer Hüfthöhe von 36 %. Beim Vierbeiner liegt dort der ganze Rumpf und die Hinterbeine würden gezerrt. Vierbeiner brauchen eine eigene Einstellung in der .json, zuerst **aus**, und dafür echte Trefferbewegungen (hit1, hit2, hithard).
- Drehen: höchstens etwa 6 rad/s* statt 11, sonst wirbelt ein 2 m langer Körper auf der Stelle. Im Instanzfeld `iE.w` ist ein Platz frei, damit könnte sich der Rücken in die Kurve legen.
- Der dunkle Fleck unter der Figur ist rund. Für lange Körper ein Oval in Blickrichtung, die Form kann das laut Armee-Thread schon.
- Der Umkreis fürs Ausblenden am Bildrand richtet sich im Armee-Patch schon nach der Körperlänge. Beim Sprung des Wolfs und bei Rauks Aufbäumen den größeren Wert in der .json melden.

## 4. Aufteilung
Bewegungen macht der Animations-Thread in `../bewegungen/duenenfang/`. Skelett, Maße und Körper bleiben hier. Die Maße oben sind vorläufig und werden nach den gemalten Modellblättern ersetzt.
- **Vorgaben an die Körper:** Sohlen genau auf Höhe 0. Seitlich abstehende Knochen kurz halten oder flach legen, denn der Kragen ist starr und sticht sonst beim Tod auf der Seite in den Boden (bei der Hyäne mit weiten Keilarmen eher eine Todesbewegung auf den Bauch wählen). Das Tuch liegt am Rücken an, das freie Ende hebt sich im Galopp.
