# Was der Spielkern heute wirklich tut

Stand 23.12.2026, Regeln v0.3, gelesen aus dem Code. `Core` = `Source/FootmenGame/Core/FootmenCore.cpp`, `.h` = `FootmenCore.h`, Tabellen = `Content/Data`. Hinter jedem Punkt stehen Datei und Zeile.

**[R]** steht in Regeln oder Tabellen. **[A]** Annahme im Code, in Regeln und Tabellen nicht festgelegt. **[–]** gibt es noch nicht.

## a) Stufen der Fähigkeiten
| Punkt | Wert | | Quelle |
| --- | --- | --- | --- |
| Q, W, E | höchstens Stufe 5, ab Heldenstufe 1, 3, 5, 7, 9 | A | Core:1667 |
| R | höchstens Stufe 3, ab Heldenstufe 6, 12, 18 | A | Core:1667 |
| Punkte | 1 zu Beginn, 1 je Aufstieg, zusammen 18 | A | .h:182, Core:545 |
| Höchste Heldenstufe | 18 | R | match.json:7 |

**Lücke:** Sammelruf, Kriegsschrei, Heilige Zuflucht und Trugbild haben keinen Zuwachs je Stufe (abilities.csv:3, 13, 15, 19). Weitere Punkte darin bewirken heute nichts.

## b) Schadensarten
| Quelle | Art | | Quelle |
| --- | --- | --- | --- |
| Normaler Angriff aller Helden, auch Fernkampf | Normal | A | Core:712, 734–741 |
| Alle Fähigkeiten, auch Feuertotem | Magic | A | Core:870, 731 |
| Kasernenturm (60 Schaden, 14 m) | Pierce | A | Core:1406–1414, .h:200 |
| Dornen | Art des Angreifers, Anteil vom Schaden vor Abzug der Rüstung | A | Core:457–462 |

Elfensoldaten können auch Turmschüsse ausweichen, weil der Turm als normaler Angriff zählt (A, .h:201, Core:793).

## c) Helden: Rüstung, Erholung, Wachstum
| Punkt | Wert | | Quelle |
| --- | --- | --- | --- |
| Grundrüstung | 0, eine Spalte dafür gibt es nicht | – | Core:489, heroes.csv:1 |
| Rüstungsart Hero | Normal 0,90, Pierce 0,60, Magic 0,75, Siege 0,50 | R | damage_table.csv:2–5 |
| Rüstung durch Standhaft | 1 je Stufe; Schaden / (1 + 0,06 × Rüstung) | R | Core:511, abilities.csv:4 |
| Leben | 4 pro Sekunde; näher als 16 m an der eigenen stehenden Kaserne 5 % pro Sekunde | A | Core:1423–1424 |
| Mana | 2 + 1,2 % des vollen Manas pro Sekunde; an der Kaserne zusätzlich 5 % | A | Core:1427 |
| Mana in der Mitte | +35 % auf den Grundwert | R | match.json:3, Core:1427 |
| Normaler Angriff | +8 % des Startwerts je Heldenstufe (Stufe 18: +136 %) | A | Core:16, 736 |
| Heldengegenstand | +20 % je Stück auf Leben, Angriff und Fähigkeitswerte, nicht auf Sekunden, Prozente, Anzahl und passive E | R / A | upgrades.csv:13, Core:396, 868–869 |

## d) Erfahrung
| Quelle | Wert | | Quelle |
| --- | --- | --- | --- |
| Soldat | 45 % des XP-Werts aus units.csv; jeder lebende Held des Siegerteams im Umkreis von 25 m bekommt ihn voll | A (45 %, 25 m) | Core:12–13, 610–614 |
| Held | 60 + 10 × Stufe des Opfers; voll für jeden im Siegerteam, egal wo, auch wenn der eigene Held gerade tot ist | A | Core:629–631 |
| Kaserne | keine Erfahrung, nur 600 Gold für das Team | – | Core:640–646 |
| Bedarf | 60 × L × (L + 1) insgesamt für den Aufstieg von L auf L + 1 | R | Core:542, match.json:7 |

Es wird nie geteilt. Beschworene und Wiedergekehrte (zweiter Tod) geben nichts (R, Core:606).

## e) Feste Werte der Fähigkeiten
Umkreis heißt immer: bis zum Rand der Einheit gemessen (Core:275). Sofern nicht anders gesagt, sind Kasernen nie betroffen (Core:871).

| Fähigkeit | Was fest im Code steht | | Core |
| --- | --- | --- | --- |
| Schildstoß | 60° nach jeder Seite (zusammen 120°), 0,8 s betäubt | A Winkel, R Dauer | 906–907 |
| Sammelruf | 6 s, +20 % Tempo, +10 % Schaden | R | 912 |
| Kriegsschrei | 6 s, Verbündete +15 %, Gegner −10 % Schaden | R | 970–971 |
| Falkensturm | mindestens 6 m, 3 m nach jeder Seite, alle Gegner einmal | A Breite | 916–918 |
| Erdspalter | volle 16 m, aber nur 1,5 m nach jeder Seite, 1,2 s betäubt | A Breite, R Dauer | 974, 878 |
| Kettenblitz | erstes Ziel bis 4 m neben dem Klick, dann je bis 6 m zum nächsten; 5 verschiedene Ziele, jedes voller Schaden | A Weiten, R Anzahl | 928–943 |
| Himmelszorn | 5 Einschläge, alle 0,8 s. Jeder sucht zufällig einen Gegner im 9-m-Kreis und trifft **alle** Gegner bis 4 m um ihn. Dieselbe Einheit kann fünfmal getroffen werden | R Anzahl, A Rest | 1018–1019, 1248–1262 |
| Tanz der tausend Schnitte | 8 Hiebe, alle 0,2 s. Jeder sucht zufällig einen Gegner im 6-m-Kreis und trifft alle bis 1,5 m um ihn. Shezra springt hin und ist 1,6 s unverwundbar | R Anzahl, A Rest | 1018–1021, 1253–1262 |
| Aschesturm | 6 Treffer im Abstand von 1 s, der erste sofort, alle im Kreis | R | 1018–1019, 1262 |
| Trugbild | 2 Doppelgänger, 10 s, 30 % Schaden. Leben wie Shezra in dem Moment, sie nehmen doppelten Schaden | R; A Leben, doppelter Schaden | 981–991, 739, 509 |
| Feuertotem | 8 s, ein Schuss alle 0,8 s auf ein Ziel bis 8 m; Leben 250 + 20 × Heldenstufe | R 8 s, A Rest | 731–733, 996–1001 |
| Blutrauschzauber | 8 s, +25 % Angriffstempo, +4 je Stufe | R | 1005 |
| Ahnengeist | nur Soldaten, einmal je Soldat: 35 % Leben, höchstens 5 s. Läuft die Zeit ab, bekommt niemand Gold oder Erfahrung | A | 524–529, 1374 |
| Heilige Zuflucht | nur Soldaten, 4 s unverwundbar | R | 964 |
| Grabnebel | 6 s, nur Gegner: Schussweite 3 m, 15 % langsamer (+3 je Stufe); wirkt 0,4 s nach | R; A 0,4 s | 1175–1177, 1224, 685 |

## f) Schlucht
Niemand fällt (R, kernregeln.md:20). Die Schlucht reicht von 14 m bis 46 m um die Mitte, die Brückenarme sind 12 m breit (R, match.json:2, 8).

| Bewegung | Verhalten | | Core |
| --- | --- | --- | --- |
| Sprünge (Falkensturm, Klingensprung, Tausend Schnitte, Laubschritt) | fliegen über die Schlucht. Liegt das Ziel darin, landet der Held am nächsten festen Rand, auch drüben | A | 895–899, 106–123, 1444–1446 |
| Wegstoßen (Grabsteinwurf) | stoppt am Rand | R | 427–439 |
| Heranziehen (Kettenwurf) | zieht über die Schlucht, Landung auf festem Boden vor Morrin | A | 1129–1132 |
| Lebendig begraben | weitester begehbarer Punkt bis 8 m, auch hinter einer Lücke | R Ziel begehbar, A Lücke | 1152–1160 |
| Gefesselte | eigene Sprünge gehen nicht und lösen den Fesselschaden aus | R | 897, 1376–1380 |
| Wer beim Drehen gerade springt | wird nicht mitgedreht | A | 1536 |

## g) Drehbrücke
| Punkt | Wert | | Quelle |
| --- | --- | --- | --- |
| Start | Stellung A, Arme zeigen in die vier Ecken | A | Core:315 |
| Erste Warnung, erste Drehung | bei 170 s, von 180 s bis 188 s | R | match.json:8, Core:1520–1527 |
| Weitere Drehungen | 180 s Ruhe **nach** dem Ende der Drehung, also alle 188 s (zweite ab 368 s) | A | Core:1545 |
| Wahl der Startstellung | gibt es nicht, nur Brücke an oder aus | – | .h:257 |

## Bitte in den Regeln festlegen
1. Zuwachs je Stufe für Sammelruf, Kriegsschrei, Heilige Zuflucht und Trugbild.
2. Breite von Falkensturm (6 m) und Erdspalter (3 m): Die Tabelle nennt bei beiden 3, der Code liest das verschieden.
3. Ob Turmschüssen ausgewichen werden darf und ob Kasernen Erfahrung geben sollen.
4. Ob „alle 180 s“ von Drehung zu Drehung oder als Ruhezeit gemeint ist.
