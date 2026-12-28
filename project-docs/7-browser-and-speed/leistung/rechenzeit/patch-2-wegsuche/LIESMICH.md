# Patch 2: Wegsuche ohne Spitzen
Grundlage: browser/quellstand-7 (veröffentlichte 0.6). `patch -p1 < wegsuche.patch`, nur sim/nav.js und drei Stellen in sim/sim.js. Unabhängig von Patch 1. Keine neuen Dateien.

## Was sich ändert
- Ein Wegfeld wird nur noch so weit berechnet, wie ein Soldat es braucht, und später bei Bedarf fortgesetzt.
- Begehbare Nachbarn je Feld stehen fest im Speicher, statt jedes Mal geprüft zu werden. Alte Felder werden wiederverwendet.
- In den 4 Sekunden vor der Brückenwarnung entsteht je Rechenschritt ein Feld für die neue Stellung. Vorher fielen rund 20 in einem Schritt an.
- Das Ausweichen legt keine Zwischenlisten mehr an.

## Ergebnisse gleich
Prüfsumme und Ereignisse nach jedem Schritt gegen quellstand-7 verglichen: 8 Partien (Seeds 1 bis 8) bis 1200 s, alle gleich.
Nachprüfen: `node gleichheit-pruefen.mjs <alt> golden 1,2 1200 summen.json`, dann dasselbe mit `<neu>`; Ausgabe "ALLE GLEICH".

## Messung (Cloud, quellstand-7, rund 200 Einheiten, ms je Schritt)
| Seed 3, 600 s | Mittel | 95 % | 99 % | 99,9 % |
| --- | --- | --- | --- | --- |
| vorher | 0,53 | 1,55 | 4,77 | 9,05 |
| nachher | 0,44 | 1,05 | 2,36 | 4,38 |

Moment der Brückenwarnung (Seed 5, 170 s): vorher 24,3 ms, nachher unter 5,7 ms (nicht mehr unter den fünf schlechtesten). Der allererste Schritt (rund 21 ms) liegt hinter dem Ladebildschirm.
Ein eigener Rechenfaden (Worker) lohnt sich nicht: Die Regeln kosten im Mittel unter 0,2 ms je Bild, das Hin- und Herreichen der Daten brächte neue Verzögerung.
