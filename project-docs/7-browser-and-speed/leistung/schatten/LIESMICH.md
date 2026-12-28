# Schatten und Licht günstiger
Stand 2, Grundlage: quellstand-8 (0.6.1). Reine Anzeige, `sim/` und `crowd.js` unberührt. quellstand-9-zwischen enthält schon Stand 1.

## Einbauen
- Auf quellstand-8: im Wurzelordner `patch -p1 < schatten.patch` (enthält lichtsparen.js). Passt er nicht: `neu/` hineinkopieren, dann `python3 pruefen/einbau.py <wurzelordner>`.
- Auf quellstand-9: nur `neu/game/js/render/lichtsparen.js` ersetzen.
- Neu in Stand 2: Ein gewöhnlicher Schattenstoff aus dem Vorwärmen macht ein Netz nicht mehr „beweglich“. Vorher ging der Gewinn dadurch fast verloren.
- Reihenfolge und Konflikte mit anderen Paketen: ../zusammen/LIESMICH.md

## Was es macht
| | vorher | nachher |
|---|---|---|
| Punktlichter je Bildpunkt | alle 10 voll gerechnet, egal wie weit weg | 7, voll gerechnet nur in Reichweite und auf zugewandten Flächen. 3 Zauberlampen waren immer dunkel und sind weg |
| Schattenabfragen je Bildpunkt | immer 16 | 8, nur an Schattenkanten 16, auf sonnenabgewandten Flächen keine |
| Schatten erneuern, normale Entfernung | 1,14 Mio. Dreiecke, 272 Aufrufe | 54.000 Dreiecke, 2 Aufrufe (Mitte), 123.000 und 5 (dichterer Kampf) |
| ganz weit | 2,1 Mio., 619 Aufrufe | 54.000, 2 Aufrufe |
| Speicher der Schattenkarten (gerechnet) | 128 MB | 54 MB |

- Feste Schatten liegen in einem Vorrat mit 9 % Rand. Beim Schwenken wird er verschoben und nur der neue Streifen gezeichnet: etwa alle 3 bis 4 m ein Bild mit rund 0,7 Mio. Dreiecken und 130 Aufrufen.
- Brücke, Räder, wachsende und einstürzende Kasernen erkennt der Baustein selbst und zeichnet sie getrennt, bis sie wieder still stehen.
- Beim Zoomen wird der Vorrat je Stufe (8 %) ganz neu gezeichnet, also so teuer wie früher jede Erneuerung.
- Figurenschatten werden weiter jedes zweite Bild erneuert.
- Grobe Ersatznetze: `castShadow = true`, `layers.set(1)`, `userData.festerSchatten = true`.

## Geprüft (Software-Darstellung, keine Grafikkarte)
- Vorrat gegen vollständiges Neuzeichnen: Brückendrehung und bewegte, verschwindende und wiederkehrende Kaserne gleich auf den Bildpunkt; Schwenken höchstens 2 von 255 Abweichung.
- Flimmern: Ausschnitt verschoben, Kamera steht. Vorher sprangen 32 bis 138 von 230.400 Bildpunkten sichtbar (mehr als 4 von 255), nachher keiner.
- Großer Zauber neben Figuren (Falkensturm, Himmelszorn, bilder/zauber-links-vorher-rechts-nachher.jpg): mittlere Helligkeit höchstens 1 von 255 anders. Blitze und Funken fallen zufällig anders.
- Menü mit Held, neue Partie mit vier Völkern: keine Fehler, praktisch gleich.
- `node pruefen/vorrat.mjs a|b|c` und `flimmer.mjs <wurzel>`; Pfade oben in den Dateien anpassen.

## Was man sieht
- Nah und normal: kein Unterschied außer minimal anderen weichen Kanten; feine Streifen im Schatten sind nah etwas glatter.
- Ganz weit: Die Felsen in der rechten oberen Ecke sind dunkler. Dort endete die alte Schattenkarte, die Felsen waren fälschlich in voller Sonne. Das ist der einzige deutliche Unterschied.
- `nah`: Die Minikarte im Paar unterscheidet sich, weil sie nach echter Zeit läuft. Sie hat nichts mit dem Patch zu tun.
- Innere Auflösung der 4K-Paare: 2573x1447 (0,67), vom Spiel so gewählt, vorher und nachher gleich. Paare bei 0,76 und 1,0 fehlen.

## Noch zu messen (RX 5700 XT, 4K, innere Auflösung fest 0,76 und 1,0)
Mit `S = __fw.view.arena.raw.schattenStand()`:
1. Zeit vorher und nachher, gleiche Szene: Kampf 17 m, 9 m, weit 46 m, je still und beim Schwenken. Auch die längsten Bilder notieren, nicht nur das Mittel.
2. Nutzen des Vorrats allein: `S.vorrat = false` gegen `true`.
3. **Unter Windows ansehen:** Schwenken quer über die Karte. Fehlen Schatten oder stehen sie versetzt, `S.rollen = false` setzen und melden. Das Verschieben läuft dort über einen anderen Weg der Grafikkarte und ist ungeprüft.

## Gemessen auf dem PC (24.12.2026, über den Koordinator)
quellstand-9 mit Patch 5, 4K, 130 bis 160 Kämpfer, 60 Hz: Zoomen längstes Bild 19,4 bis 21,8 ms, Schwenken 18,4 bis 19,6 ms. Ein voller Schattendurchgang kostet den Prozessor rund 0,1 ms, ohne Vorrat gleich viel. Fehlende oder versetzte Schatten: in drei Bildern keine gesehen.
