# Sonderregeln für Bronzehorn, Tideshell und Dunefang: Versuch

Stand 24.12.2026, zweite Fassung. Nur Regeln, noch keine Figuren. Nichts davon steckt im laufenden Spiel.

**Ergebnis (04:45 UTC):** Die Regeln stecken jetzt mit eigenen Einheiten und Helden im Spiel, hinter dem Schalter `neueVoelker`. Alle sieben Völker sind gemeinsam ausgeglichen, siehe „Alle sieben Völker“. Der erste Versuch unten lief noch auf den Körpern der alten Völker.

## Alle sieben Völker (Fassung vom 24.12.2026, 12:40 UTC, Regelpaket 19)
Siege in Prozent mit Computergegnern, fair sind 25 %.

**Achtung, ältere Zahlen waren falsch:** Bis Paket 17 hatte das Messwerkzeug (`tools/sim/lab.mjs`) die Sonderregeln der drei neuen Völker abgeschaltet. Mit Sonderregeln gewann Tideshell 45 bis 48 %. Aufgefallen ist es durch die eigene Zählung des Probespiel-Threads. Alle Zahlen hier sind mit eingeschalteten Regeln und mit dem neuen Platz zwischen den Kämpfern (Paket 17) gemessen.

**Normale Arena, Normal** (je 168 Partien, Schwankung etwa 5 Punkte; danach nur noch kleine Änderungen):

| Spieler je Ecke | Dauer (Median) | Steelcrown | Greentusk | Silentwing | Nightsworn | Bronzehorn | Tideshell | Dunefang |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15,5 min | 18 | 32 | 27 | 21 | 13 | 30 | 35 |
| 2 | 18,0 min | 28 | 26 | 27 | 26 | 26 | 13 | 29 |
| 3 | 19,0 min | 35 | 21 | 26 | 21 | 25 | 23 | 24 |

Gegenzählung des Probespiel-Threads mit 3 je Ecke (Stand 23, 240 Partien, Schwankung 4 Punkte): 29, 24, 30, 16, 24, 22, 32. Nightsworn bekam deshalb in Paket 19 zwei Prozent mehr Kraft, Dunefang zwei Prozent weniger.

**Heimatkarten, Leicht und Schwer**, 3 je Ecke: zusammen 2.520 Partien (je Zeile 280), gemeinsam ausgewertet mit Gegner und gespielten Werten. Die Zahlen sind eine Schätzung für Paket 19, Schwankung etwa 3 Punkte.

| Karte | Steelcrown | Greentusk | Silentwing | Nightsworn | Bronzehorn | Tideshell | Dunefang |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hafen | 25 | 25 | 23 | 25 | 25 | 28 | 23 |
| Schlafender Hirsch | 26 | 26 | 22 | 22 | 27 | 28 | 24 |
| Amboss | 27 | 27 | 22 | 23 | 24 | 28 | 25 |
| Erster König | 23 | 27 | 24 | 23 | 24 | 28 | 25 |
| Kiefer | 24 | 28 | 24 | 24 | 26 | 27 | 22 |
| Schwinge | 25 | 25 | 23 | 24 | 26 | 29 | 23 |
| Wandernder Berg | 23 | 26 | 24 | 26 | 24 | 26 | 25 |
| Leicht (Arena) | 29 | 26 | 22 | 23 | 24 | 26 | 24 |
| Schwer (Arena) | 22 | 28 | 26 | 25 | 22 | 28 | 24 |

Die letzten 504 dieser Partien liefen mit fast den Werten aus Paket 19, über alle Karten und Stufen: 26, 29, 21, 24, 25, 29, 19.

Länge je Karte (Median, 280 Partien je Karte): Hafen 19,8; Schlafender Hirsch 22,8; Amboss 19,0; Erster König 18,9; Kiefer 22,9; Schwinge 19,8; Wandernder Berg 21,0; Leicht (Arena) 18,6; Schwer (Arena) 18,5 Minuten.

- **Nur die ersten vier Völker** (Zählung des Probespiel-Threads, Stand 23, 120 Partien je Stufe, Reihenfolge Steelcrown, Greentusk, Silentwing, Nightsworn): Leicht 25/21/25/29, Normal 31/21/25/23, Schwer 27/23/28/23. Auf sechs Heimatkarten (je 48 Partien) liegt jedes Volk zwischen 17 und 33 %, vorher waren es 6 bis 44 %.
- **Vier Völker auf Stand 26 mit Paket 19** (3 je Ecke, Normal, dieselbe Reihenfolge): normale Arena 25/23/21/31 (192 Partien), Hafen 19/31/29/21 (96). Vor der letzten kleinen Korrektur waren es auf der Arena 31/18/26/24 (576 Partien), deshalb hat Steelcrown jetzt 1,5 % weniger und Greentusk 2 % mehr Kraft. In der Tabelle mit sieben Völkern oben ist das noch nicht enthalten, es verschiebt beide dort um rund 2 bis 4 Punkte.
- **Zweiter Held früher gewählt (Stand 26, speicher.patch):** Regel und Zufall sind dieselben, nur der Zeitpunkt der Entscheidung liegt früher. Je 288 Partien auf der Arena: vorher 31/20/26/23, nachher 32/17/26/26. Kein Unterschied außerhalb der Schwankung.
- **Offener Boden** macht Greentusk und Dunefang stärker und Tideshell schwächer. Das gleicht `raceByMap` aus.
- **Aufstellung zählt:** Wer wem gegenübersitzt, verschiebt die Siege stark. 56 Partien enthalten nur 14 verschiedene Aufstellungen und führten zweimal in die Irre. Deshalb werden jetzt alle Partien gemeinsam ausgewertet, mit Gegner und gespielten Werten.
- **Platz zwischen Kämpfern:** sichtbar ineinander stehen 1,4 statt 50 %.
- **Offen:** Kein Mensch hat es gespielt.

- **Paket 20 (13:50 UTC):** Schwer und fünf Karten sind jetzt auf die ersten vier Völker abgestimmt. Für alle sieben zusammen gibt es eigene Werte in Paket 22, sie gelten nur mit `neueVoelker`. Zahlen: `regeln/browser-patch/LIESMICH.md`.

## Was der Spieler tut

| Volk | Regel | Entscheidung |
| --- | --- | --- |
| **Bronzehorn** | Ein riesiger Moschusochse trägt das Lager hinter dem Heer her und heilt es langsam. Baut der Spieler es auf, kommen die Wellen dort heraus. | Wann bleibe ich stehen? Aufgebaut kann es angegriffen werden, und zu Hause fehlt der Nachschub. |
| | **Ochsensturm:** Nahkämpfer rennen 3 s los, der erste Treffer ist doppelt so stark und stößt zurück (alle 35 s). | Wann stürme ich? |
| **Tideshell** | Bei Ebbe ziehen Treffer Feinde heran, bei Flut schieben Fernkämpfer und Heldin sie weg. Wechsel alle 30 s, alle 45 s darf der Spieler selbst umkehren. | Heranziehen oder auf Abstand halten? |
| | **Schildwall:** Nahkämpfer nehmen 5 s lang 20 % weniger Schaden, laufen aber langsamer (alle 40 s). | Halten oder zurückweichen? |
| **Dunefang** | Der Spieler markiert eine Beute. Je mehr Seiten umstellt sind, desto mehr Schaden, bis 24 %. Fällt sie, heilt das Rudel leicht. Sonst wird es kurz langsamer. | Wen jagen wir, und schaffen wir es in 12 s? |

## Gemessen
Partien mit Computergegnern, drei Spieler je Ecke, alle auf demselben alten Volk. Nur die Sonderregel unterscheidet die Ecken, fair sind also 25 %. Die Werte schwanken um 4 bis 6 Punkte.

| Alle drei gegeneinander und gegen eine Ecke ohne Regel | Normal (96 Partien) | Schwer (96) |
| --- | --- | --- |
| Tideshell | 34 % | 38 % |
| Dunefang | 31 % | 25 % |
| Bronzehorn | 18 % | 18 % |
| ohne Sonderregel | 17 % | 20 % |

- **Laufendes statt festes Lager:** Ein festes Lager nahe der Mitte ließ das Volk nur 10 % gewinnen, weil die Wellen einzeln ankamen und zu Hause fehlten. Der Ochse allein kam gegen drei Ecken ohne Regel auf 33 %, mit Ochsensturm auf 24 %. Beides liegt im Bereich der Schwankung um 25 %.
- **Ochsensturm:** Der Computer nutzt ihn nur 2- bis 3-mal je Partie. Ein Mensch wird mehr daraus machen, das ist aber nicht gemessen.
- **Schildwall:** Mit 35 % weniger Schaden gewann Tideshell 46 %, deshalb jetzt 20 %.
- **Dunefang auf Schwer:** Der Computer markierte sofort das beste Ziel und gewann 42 %. Jetzt überlegt er 2,5 bis 5,5 s wie ein Mensch, und eine Markierung geht nur alle 6 s: 25 bis 28 %.
- Beim Schieben fällt niemand von der Brücke. Das prüft ein eigener Test.

## Offen
- Kein Mensch hat es gespielt. Ob es Spaß macht, zeigt erst ein Probespiel.

## Zurückgelegt: Salzsäulen
Die Eidlosen sind gestrichen. Die Regel „Gefallene werden zu Säulen, der Held zersprengt sie“ funktionierte gut und bleibt abgeschaltet im Code, falls sie später zu einem anderen Volk passt. Messwerte: alt/ergebnisse-erste-fassung.md.

## Für Entwickler
- Grundlage: quellstand-8-zwischen mit eingeschalteten drei Regeln (`regeln/browser-patch/`), darauf `sonderregeln.patch`. Ohne `players[].sonder` ändert sich nichts.
- `players[].sonder`: `lager` (Bronzehorn), `flut` (Tideshell), `beute` (Dunefang), `saeulen` (zurückgelegt). Werte: `browser_tuning.json`, Eintrag `sonder`.
- Befehle: `{t:'camp', x, z}` (aufbauen, wo der Ochse steht), `{t:'camp', off:true}`, `{t:'stampede'}`, `{t:'tide'}`, `{t:'wall'}`, `{t:'prey', target}`.
- Ereignisse: `campPitch`, `campPack`, `stampede` (ids), `tide` (team, flood), `shieldwall` (ids, until), `prey` (team, target, until). Der Ochse ist eine Einheit vom Typ `SU_Zeltochse`, `pitched` zeigt, ob er steht.
- `flut` hier ist der Strom der Tideshell, nicht das große Flutereignis (`match.flut`).
