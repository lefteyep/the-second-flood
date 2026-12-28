# Ergebnisse der Simulation (Werte v0.3, vier Völker)
**Wichtig:** Hier haben nur Computerspieler gegeneinander gespielt, und zwar in einem vereinfachten Modell, nicht im echten Spiel. Die Zahlen zeigen, dass die Werte grob zusammenpassen. Ob es Menschen Spaß macht und fair vorkommt, zeigen erst echte Testspiele.

Aufruf: `g++ -O2 -fopenmp -o sim sim.cpp`, dann `./sim units.csv main 800 3 seed=90001` (800 Spiele, 3 Spieler pro Team, Startzahl für den Zufall). Alle Tabellen (units, heroes, upgrades, damage_table) müssen im selben Ordner liegen.

## Siegquote je Volk
Geprüft mit neuen Zufallszahlen, die beim Einstellen der Werte nicht benutzt wurden. Volk und Spielweise sind je Spieler zufällig. 25 % wäre genau gleich stark, Ziel war 23 bis 27 %.

| Test | Spiele | Mittlere Dauer (10 % / 90 %) | Menschen | Orcs | Elfen | Untote | Erste Kaserne fällt |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 pro Team, Lauf 1 | 800 | 24,2 min (19,7 / 29,0) | 25,6 % | 24,9 % | 25,1 % | 24,4 % | 8,2 min |
| 3 pro Team, Lauf 2 | 800 | 24,5 min (20,4 / 28,6) | 23,9 % | 26,3 % | 25,0 % | 24,7 % | 8,1 min |
| 3 pro Team, Lauf 3 | 800 | 24,4 min (19,9 / 28,6) | 24,3 % | 24,4 % | 26,0 % | 25,4 % | 8,4 min |
| 1 pro Team, Lauf 1 | 2500 | 23,8 min (18,4 / 28,4) | 25,4 % | 26,2 % | 23,3 % | 25,1 % | 19,4 min |
| 1 pro Team, Lauf 2 | 2500 | 24,0 min (18,0 / 28,7) | 24,2 % | 25,6 % | 23,9 % | 26,3 % | 19,4 min |

Das Ziel ist in allen fünf Läufen erreicht. **Zufallsschwankung:** Jede Quote schwankt von Lauf zu Lauf typisch um 0,8 Punkte, selten um mehr als 1,6. Unterschiede unter 2 Punkten sagen also nichts aus.

Zusatz, 2 pro Team (500 Spiele, nicht eingestellt): Menschen 23,4 %, Orcs 27,9 %, Elfen 24,3 %, Untote 24,5 % (Schwankung 1,2), Dauer 25,3 min. Orcs liegen hier knapp über dem Ziel.

## Strenger Test: jedes Team spielt nur ein Volk (Ziel nicht erreicht)
| Test | Spiele | Menschen | Orcs | Elfen | Untote | Schwankung |
| --- | --- | --- | --- | --- | --- | --- |
| 3 pro Team | 800 | **20,9 %** | 26,2 % | 26,2 % | 26,6 % | 1,6 |
| 1 pro Team | 1500 | 25,7 % | **30,1 %** | **21,9 %** | **22,3 %** | 1,2 |

Ein reines Menschen-Team ist zu dritt etwas zu schwach. Eins gegen eins gegen eins gegen eins sind Orcs etwas zu stark. In einem früheren Lauf mit anderen Zufallszahlen kamen reine Teams der Untoten zu dritt sogar auf 30,7 %. Im ersten Test fällt das nicht auf, weil die Völker dort gemischt sind.

## Wofür lohnt sich Gold? (jedes Team hat eine Spielweise)
„Vorher“ sind die alten Preise und Kasernenregeln im neuen Modell mit vier Völkern, damit der Vergleich fair ist.

| Spielweise | 3 pro Team vorher | 3 pro Team jetzt | 1 pro Team vorher | 1 pro Team jetzt |
| --- | --- | --- | --- | --- |
| Nur Held zuerst | 4,0 % | **20,1 %** | 20,1 % | 29,5 % |
| Gemischt | 64,8 % | **57,9 %** | 50,4 % | 44,0 % |
| Nur Kasernenstufen | 26,8 % | 16,4 % | 24,9 % | 12,7 % |
| Nur Waffen und Rüstung | 4,5 % | 5,6 % | 4,6 % | 13,8 % |

- **Verbessert:** Reiner Heldenausbau ist jetzt eine echte Wahl.
- **Nur teilweise verbessert:** Gemischte Ausgaben gewinnen zu dritt weiter zu oft (58 %).
- **Weiter schwach:** Wenn ein ganzes Dreierteam nur Waffen und Rüstung kauft, gewinnt es kaum (5,6 %).
- **Schlechter geworden:** Nur Kasernenstufen gewinnt seltener als vorher.

Wählt jeder Spieler die Spielweise einzeln, liegen zu dritt alle vier zwischen 19 und 30 %.

## Weitere Zahlen
- Führung nach 5 / 10 / 15 min gewinnt zu dritt etwa 30 / 46 / 54 % (Zufall 25 %). Rückstände sind also aufholbar.
- Höchstens 192 Soldaten gleichzeitig. Jedes Spiel endet; vorher blieb zu dritt etwa 1 % ohne Ende.
- Helden: Die zwölf Helden liegen je nach Lauf zwischen 20 und 28 % (Schwankung 1,5). Maelis und Urmok sind allein eher unten.
- Im Einzeltest 12 gegen 12 ohne Ausbau sind die Völker **nicht** gleich stark. Menschen gewinnen Stufe 1 fast immer, Orcs Stufe 3 fast immer. Untote verlieren die meisten dieser Duelle. Über ein ganzes Spiel gleicht sich das im Modell aus, im echten Spiel kann es sich trotzdem unfair anfühlen.

## Was das Modell nicht kann
- Helden haben ihre echten Werte aus heroes.csv, aber alle denselben einfachen Flächenzauber. **Die 24 neuen Fähigkeiten sind also nicht auf Stärke getestet**, die 24 alten auch nicht.
- Es fehlen Drehbrücke, Schlucht, Mana, Heilung durch Helden und kluge Entscheidungen von Menschen.

## Was am Modell geändert wurde
- Vier Völker, Blättertanz und Wiederkehr. Zahlen kommen jetzt direkt aus den Tabellen.
- Blutrausch-Stufen der Orcs wirken jetzt immer, wie es im Text steht. Vorher zählte das Angriffstempo nur unter 50 % Leben.
- Computerspieler schätzen die Stärke von Armeen genauer ein (Angriffstempo, Rüstung, Ausweichen, Wiederkehr). Helden zählen sie weiter nicht mit.
- Soldaten suchen ihr Ziel alle 0,75 s neu statt alle 0,25 s, damit der Test schneller läuft.
