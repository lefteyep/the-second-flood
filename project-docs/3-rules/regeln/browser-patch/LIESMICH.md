# Regelpaket 24, Nachtrag 3: Ausgleich je Heimatkarte (25.12., endgültig 01:52 UTC)

`regelpaket-24-nachtrag-3.patch`, direkt nach `regelpaket-24-nachtrag-2.patch`. Ändert nur 42 Zahlen in `siebenDritte.raceByMap` in `browser_tuning.json`, wirkt also nur auf den Heimatkarten und nur mit `neueVoelker` und `dritteHelden` auf true.
Grund: Mit 148 Partien je Karte gewannen einzelne Völker klar zu oft oder zu selten (Steelcrown 37 bis 39 % auf Hafen und Nacht, Tideshell 10 % im Hafen, 11 % auf Glocke, 36 % auf Ochse, Nightsworn 15 % auf Schwinge). Hammer war in Ordnung und bleibt. **Endgültig seit 01:52 UTC**, die Fassung von 00:40 ist ersetzt (Ochse und Kiefer waren dort zu stark verändert: Greentusk 54 % auf Ochse, Dunefang 50 % auf Kiefer).

Siegquoten in %, Reihenfolge Steelcrown, Greentusk, Silentwing, Nightsworn, Bronzehorn, Tideshell, Dunefang. "Berechnet" ist aus allen 5.096 Partien geschätzt, "gezählt" sind nur frische Partien mit genau diesen Zahlen (Zufall je Zahl etwa 5 bis 6 Punkte bei 140, etwa 7 bei 84):

| Karte | berechnet | gezählt | Partien |
|---|---|---|---|
| hafen | 25 24 24 21 30 26 24 | 23 21 19 15 41 33 25 | 84 |
| nacht | 25 24 23 28 27 24 25 | 18 25 15 40 30 21 25 | 84 |
| hammer (unverändert) | 29 25 27 26 24 24 21 | 30 21 30 30 20 27 17 | 148 |
| glocke | 24 27 26 27 26 22 24 | 19 27 30 35 27 21 16 | 84 |
| kiefer | 29 24 21 25 26 25 25 | 35 24 15 25 28 25 24 | 140 |
| schwinge | 24 25 25 27 24 27 24 | 23 23 23 35 16 33 23 | 84 |
| ochse | 24 27 25 26 24 23 25 | 22 32 26 26 22 20 25 | 140 |

Alle 5.096 Partien endeten mit einem Sieger, die längste nach 26,8 Minuten.
Geprüft: 58 von 58 Regeltests, Safari und Chrome rechnen gleich.

# Zweiter Nachtrag zu Regelpaket 24 (24.12.2026): endgültiger Ausgleich

**`regelpaket-24-nachtrag-2.patch`** kommt nach `regelpaket-24-nachtrag.patch`. Er ändert nur Zahlen in `siebenDritte` (`game/data/browser_tuning.json`) und wirkt nur, wenn `neueVoelker` und `dritteHelden` an sind.

Frische Partien mit genau diesen Werten, ± ist die Schwankung durch Zufall:

| Siege in % | Partien | Steelcrown | Greentusk | Silentwing | Nightsworn | Bronzehorn | Tideshell | Dunefang |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Normal, Arena | 420 | 22 ± 3 | 25 ± 4 | 28 ± 4 | 25 ± 3 | 24 ± 3 | 25 ± 3 | 25 ± 3 |
| dazu 7 Heimatkarten, je 8 | 476 | 23 ± 3 | 26 ± 3 | 28 ± 3 | 26 ± 3 | 23 ± 3 | 24 ± 3 | 25 ± 3 |

Leicht und Schwer sind mit den Werten davor frisch gezählt (je 280 Partien in zwei Runden) und danach nur noch in kleinen Schritten geändert. Die Rechnung aus allen Partien ergibt dort und auf jeder Karte 23 bis 27 % je Volk.
**Stand 23:40 UTC neu eingespielt (drei Zahlen anders):** Auf Leicht Silentwing 2,5 % stärker (gewann 14 %) und Steelcrown 1 % schwächer (34 %), auf Schwer bei zwei je Ecke Tideshell 2,5 % stärker (9 %).
Alle 2.592 gezählten Partien liefen bis zu einem Sieger, die längste 26,4 Minuten, auf allen Stufen und Karten.

Der erste Nachtrag allein war nicht ausgeglichen: Dunefang gewann bei drei Spielern je Ecke 42 %.
Geprüft: 58 von 58 Regeltests, Safari und Chrome gleich (4 Partien).

# Nachtrag zu Regelpaket 24 (24.12.2026): Ausgleich nachgezählt, mehr Abstand

**`regelpaket-24-nachtrag.patch`** kommt auf Stand 29 mit Nachtrag 1 (dort ist Paket 24 schon drin) und passt ohne Rest. `dritteHelden` bleibt auf false.
- **`siebenDritte`** in `browser_tuning.json`: Ausgleich der sieben Völker, wenn `neueVoelker` und `dritteHelden` an sind. Sind die dritten Helden aus, gilt weiter `sieben`. Dazu eine Zeile in `js/sim/data.js`.
- **Batur** stärker (`heldBySize` 1,07 / 1,0 / 1,06 bei ein, zwei, drei Spielern je Ecke), weil er als erster Held bei zwei und drei je Ecke zu selten gewann.
- **Abstand:** Varga Radius 0,9 auf 1,05 m, Nara 1,25 auf 1,4 m. Nara gilt auch ohne die dritten Helden; der Ausgleich ohne sie ist damit nicht neu gezählt.
- Tests angepasst.

**Wie oft stehen Helden sichtbar ineinander?** 27 Partien, Körper aus den 3D-Figuren ohne Waffe, gezählt ab 15 cm Überschneidung mit einem anderen Helden, in % der Zeit. In Klammern ab 40 cm.

| | Varga | Rauk | Nara | Hekka | Tarek | Batur | Bram | Haldor | Iva |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vorher | 6,4 (1,0) | 4,3 (0,5) | 4,1 (1,1) | 2,3 (0,3) | 1,4 (0,1) | 1,3 (0,2) | 0,2 (0,0) | 0,1 (0,0) | 0,0 (0,0) |
| nachher | 2,1 (0,3) | 2,1 (0,3) | 1,7 (0,5) | 1,2 (0,2) | 0,5 (0,1) | 0,6 (0,1) | 0,1 (0,0) | 0,1 (0,0) | 0,0 (0,0) |

Fast immer waren es zwei eigene Helden nebeneinander, am häufigsten Rauk und Varga. Neben großen Tieren stehen vor allem Bram (6,3 %) und Haldor (3,5 %) unter den Beinen der Harpunenkrabbe: Ihre Beine reichen 3,4 m weit, der Radius ist 2,0 m. Das ist nicht geändert.

**Gezählt:** 2.344 neue Partien mit den dritten Helden, zusammen mit den älteren 8.560. Geschätzte Siegquote je Volk mit den endgültigen Werten: 23 bis 27 % auf Leicht, Normal, Schwer und allen Karten, Unsicherheit etwa 3 Punkte. In den letzten 224 frischen Partien allein (Normal, Arena) schwankt es noch stärker: Steelcrown 26, Greentusk 18, Silentwing 33, Nightsworn 16, Bronzehorn 24, Tideshell 23, Dunefang 35 %, Unsicherheit dort 5 bis 6 Punkte je Volk. Leicht, Schwer und die Heimatkarten sind mit den endgültigen Werten nicht noch einmal eigens gespielt.
Geprüft: 58 von 58 Regeltests, Netztests in Ordnung, Safari und Chrome gleich (4 Partien). Kein Bild im Browser, Firefox nicht.

# Regelpaket 24 (24.12.2026): dritte Helden Haldor, Batur und Varga

**Reihenfolge: erst Paket 22 und 23, dann diese zwei Dateien.** Beide passen ohne Rest auf 0.8.3 mit Paket 22 und 23 (nur Regeln und Texte geprüft, kein Bild).
1. **`regelpaket-24.patch`**: Regeln, Werte, Computergegner, Tests.
2. **`regelpaket-24-texte.patch`**: Namen und Fähigkeitstexte deutsch und englisch, geliehene Figuren, bis die echten da sind (`render/ersatz.js`).

**Wieder herausnehmen:** `"dritteHelden": false` in `game/data/browser_tuning.json`. Dann sind die drei überall weg. Sie erscheinen ohnehin nur mit `neueVoelker`. Oder beide Dateien mit `patch -R` zurücknehmen.
**Paulo hat die drei Helden und ihre Fähigkeiten noch nicht beurteilt.** Der Ankermann heißt jetzt Bram Haltfest / Bram Holdfast, seine Werte sind gleich.
Fähigkeiten und Werte: `../neue-voelker.md`.

Neu im Regelkern: Richtung nach Gezeiten (`tide`), Viereck als Fläche (`square`), `netz`, `ruecken`, `stoesse`, Schaden für Nachbarn (`rund`, `anteil`), `sim.heldBySize` (Heldenstärke bei 2 und 3 Spielern je Ecke).

Für die Darstellung:
- Ohne eigene Einträge greifen die allgemeinen Effekte. Haldors R und Batur/Varga-Fähigkeiten brauchen eigene, wenn sie gut aussehen sollen.
- Baturs W wirkt im **Viereck** (10 x 10 m, ausgerichtet nach `dx`, `dz` der Fläche), der allgemeine Effekt zeichnet einen Kreis.
- Bei Haldors Q und R steht die Richtung in `sim.sonder.tide[team].flood` (true stößt weg). R schickt je Welle ein `effect`.
- Neues Ereignis `bereit` (`id`, `key`): Vargas R ist nach einem gefallenen Helden sofort wieder bereit.
- Die Radien (Haldor 0,83, Batur 1,04, Varga 0,9 m) sind geschätzt. Bitte melden, wenn die fertigen Figuren breiter sind.

Gezählt, Normal, Arena. 25 % ist gerecht, die Schwankung liegt bei etwa 4 bis 6 Punkten je Volk und 5 bis 9 je Held:

| Siege in % | Partien | Steelcrown | Greentusk | Silentwing | Nightsworn | Bronzehorn | Tideshell | Dunefang | Haldor | Batur | Varga |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| allein | 240 | 30 | 26 | 21 | 24 | 27 | 24 | 24 | 26 | 30 | 21 |
| zwei je Ecke | 140 | 33 | 29 | 24 | 19 | 19 | 28 | 25 | 23 | 17 | 35 |
| drei je Ecke | 140 | 21 | 15 | 26 | 33 | 30 | 26 | 24 | 27 | 41 | 17 |

Danach noch kleine Korrekturen, **nicht nachgezählt**: Varga trifft Nachbarn etwas stärker (nach der Zählung „allein“), Batur bei zwei etwas stärker und bei drei etwas schwächer, Varga bei zwei etwas schwächer und bei drei etwas stärker. Leicht, Schwer und die Heimatkarten sind mit den neuen Helden nicht gezählt.
Geprüft: 58 von 58 Regeltests, Online-Tests in Ordnung, Safari und Chrome rechnen gleich (5 Partien mit neuen Völkern), mit `neueVoelker` aus enden vier Partien genau wie vorher. Firefox nicht geprüft.

---

# Regelpaket 23 (24.12.2026): kleine Endkorrektur für alle sieben Völker

**Datei: `regelpaket-23.patch`**, kommt auf Paket 22 obendrauf. Ändert nur Zahlen unter `sieben` in `browser_tuning.json`, höchstens 2,5 %. Mit `neueVoelker` aus ändert sich nichts.

Nachgezählt mit den Werten aus Paket 22, 1.624 Partien mit neuen Aufstellungen:

| Siege in % | Partien | Steelcrown | Greentusk | Silentwing | Nightsworn | Bronzehorn | Tideshell | Dunefang |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alles zusammen | 1.624 | 22 | 23 | 28 | 24 | 26 | 24 | 28 |
| Normal, sechs Heimatkarten | 336 | 21 | 17 | 32 | 20 | 21 | 29 | 32 |
| Schwer, alle sieben Heimatkarten | 392 | 21 | 19 | 27 | 24 | 23 | 26 | 32 |

Einzelne Karten hatten auf Schwer nur je 56 Partien und schwanken stark (6 bis 50 %), sagen also allein wenig. Schwer verhält sich auf den Karten insgesamt wie Normal, eigene Werte dafür sind nicht nötig.
Leicht war mit Paket 22 schief (Silentwing 46 %). Mit Paket 23 nachgezählt, 112 Partien: 35/19/29/30/18/21/23. Die übrigen Endwerte sind mit Paket 23 nicht noch einmal gezählt.
Geprüft: 44 von 44 Regeltests auf Quelltext 0.8.2 mit Paket 22.

---

# Regelpaket 22 (24.12.2026): Ausgleich für alle sieben Völker, wirkt nur mit `neueVoelker`

**Datei: `regelpaket-22.patch`**, passt ohne Rest auf den Quelltext 0.8.2 (`quelltext-082-0d285c3`). Regeln und Werte in 0.8.3 sind dieselben. Paket 21 muss drin sein.

- Neuer Eintrag `sieben` in `browser_tuning.json` mit eigenen Tabellen `raceBySize`, `raceByMap`, `raceByAi`. Ist `neueVoelker` an (oder `?voelker=neu`), ersetzen sie die Tabellen der ersten vier Völker. Dafür eine Zeile in `game/js/sim/data.js`, dazu ein Test.
- **Ist `neueVoelker` aus, ändert sich nichts:** Vier Partien über 5 Minuten (Normal und Schwer, allein und zu dritt) enden mit genau demselben Spielstand wie ohne das Paket.
- Wer später die sieben Völker nachstellt, ändert die Zahlen unter `sieben`. `tools/sim/tune.mjs` und `balance.mjs` schreiben nur die Tabellen der ersten vier.

Grundlage: 4.592 Partien mit allen sieben Völkern, gemeinsam ausgewertet. Danach nachgezählt mit neuen Aufstellungen, je 112 Partien, Schwankung etwa 5 bis 6 Punkte:

| Siege in % | Steelcrown | Greentusk | Silentwing | Nightsworn | Bronzehorn | Tideshell | Dunefang |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Arena, allein | 27 | 23 | 28 | 22 | 28 | 20 | 26 |
| Arena, drei je Ecke | 19 | 23 | 30 | 31 | 30 | 22 | 21 |
| Schlafender Hirsch | 28 | 22 | 16 | 32 | 33 | 20 | 24 |

Alles andere (zwei je Ecke, Schwer, Leicht, die sechs übrigen Karten) ist mit diesen Endwerten nur geschätzt, jeweils nahe 25 %. **Schwer auf den Heimatkarten ist gar nicht gezählt**, dort werden beide Ausgleiche malgenommen. Heldenwerte sind für vier und sieben Völker dieselben.

Geprüft: 44 von 44 Regeltests, Safari und Chrome rechnen gleich (2 Partien), Firefox und Online nicht geprüft.

---

# Regelpaket 21 (24.12.2026) für 0.8.1, ersetzt Paket 20

- **`regelpaket-21.patch`**: für quellstand-28, enthält Paket 20 schon.
- **`regelpaket-21-auf-20.patch`**: nur wenn Paket 20 bereits eingespielt ist.

Neu gegenüber Paket 20:
1. **Schwer hat eigene Werte für zwei und drei Spieler je Ecke** (`raceByAi.hard2`, `hard3`). Dafür ändert sich eine Zeile in `game/js/sim/sim.js` (`karteVolk`): Ein Eintrag mit Spielerzahl geht vor. Test dazu in `tests/sim/neuevoelker.test.mjs`.
2. **Erster König** und kleine Schritte auf Amboss, Hirsch, Kiefer und Schwinge.

Grundlage: alle eigenen Zählungen und die des Probespiel-Threads gemeinsam ausgewertet (rund 3.300 Partien mit den ersten vier Völkern). Geschätzt liegt danach jedes Volk nahe 25 %. Nachgezählt mit neuen Aufstellungen, je 96 Partien, Schwankung 4,5 Punkte, Reihenfolge Steelcrown/Greentusk/Silentwing/Nightsworn:

| | Siege in % |
| --- | --- |
| Schwer, zwei je Ecke | 24/32/26/18 |
| Schwer, drei je Ecke | 24/26/27/23 |
| Erster König | 17/28/34/21 |

Nicht nachgezählt: Schwer allein (kleine Schritte) und die vier anderen Karten. Normal und Leicht auf der normalen Arena sind unverändert.
Online-Partien: Alle Mitspieler brauchen denselben Stand, wie bei jeder Regeländerung.
Geprüft auf Stand 28: 43 von 43 Regeltests, Online-Tests in Ordnung, Safari und Chrome rechnen gleich (3 Partien), Firefox nicht geprüft.

---

# Regelpaket 20 (24.12.2026) für 0.8.1: Schwer und Karten

**Datei: `alt/regelpaket-20.patch`**, passt ohne Rest auf quellstand-28. Ändert nur `game/data/browser_tuning.json`.

Anlass: Der Probespiel-Thread fand Schwer und einige Karten schief. Paket 19 war dort für das Gemisch aus allen sieben Völkern angeglichen, im Spiel sind nur die ersten vier an. Normal und Leicht auf der normalen Arena bleiben für diese vier unverändert.

Siege in Prozent, vier Völker, Reihenfolge Steelcrown/Greentusk/Silentwing/Nightsworn. „Vorher“ ist beide Zählungen zusammen (eigene und Probespiel):

| | vorher | nachher, neue Aufstellungen |
| --- | --- | --- |
| Schwer, 1 bis 3 je Ecke | 19/22/33/26 (708 Partien) | 29/27/20/24 (320) |
| Heulender Kiefer | 25/37/17/21 (144) | 21/27/27/26 (128) |
| Schlafender Hirsch | 37/26/13/25 (144) | 19/25/23/33 (96) |
| Amboss | 34/21/19/26 (144) | 19/27/33/21 (96) |
| Erster König | 25/31/20/24 (144) | klein geändert, nicht nachgezählt |
| Schwinge | 22/30/28/20 (144) | klein geändert, nicht nachgezählt |
| Wandernder Berg | 20/28/23/29 (144) | unverändert |

Nach dem Nachzählen von Schwer, Hirsch und Amboss habe ich die Werte noch ein Stück zurück zwischen beide Messungen gesetzt. Diese Endwerte selbst sind nicht noch einmal gezählt.
Neue Völker (ausgeschaltet): Bronzehorn allein stärker, Dunefang schwächer, Tideshell zu zweit etwas stärker, ebenfalls nicht nachgezählt.
Geprüft auf Stand 28: 42 von 42 Regeltests. Online und Safari nicht wiederholt, nur Zahlen.

---

# Regelpaket 19 (24.12.2026): letzte Zahlen

**Datei: `alt/regelpaket-19.patch`**, passt ohne Rest auf quellstand-26 (ebenso 21 bis 25, wenn Paket 18 drin ist). Ändert nur `game/data/browser_tuning.json`.

- Ausgleich für alle sieben Heimatkarten (auch `ochse` jetzt selbst gemessen), Leicht und Schwer, aus 2.520 Partien.
- Kleine Korrektur in `raceBySize` für 3 je Ecke: Steelcrown und Dunefang etwas schwächer, Greentusk und Nightsworn etwas stärker.
- Die frühere Wahl des zweiten Helden in Stand 26 ist geprüft und ändert die Siege nicht messbar (576 Partien auf der Arena, 192 im Hafen).

Geprüft auf Stand 26: 42 von 42 Regeltests. Vier Völker, 3 je Ecke, Normal: Arena 25/23/21/31 % (192 Partien), Hafen 19/31/29/21 % (96). Zahlen: `simulation/neue-voelker/ergebnisse.md`.
Nicht wiederholt: Online- und Safari-Test, weil sich nur Zahlen ändern.

---

# Regelpaket 18 (24.12.2026): nur Zahlen

**Datei: `alt/regelpaket-18.patch`**, passt ohne Rest auf quellstand-21-zwischen (Paket 17 steckt dort schon drin). Ändert nur `game/data/browser_tuning.json` und das Messwerkzeug `tools/sim/lab.mjs`.

1. **Tideshell, Bronzehorn, Dunefang neu angeglichen.** Das Messwerkzeug hatte ihre Sonderregeln (Gezeiten, Lagerochse, Beutejagd) abgeschaltet, im Spiel sind sie an. Tideshell gewann dadurch 45 bis 48 %. Fehler behoben, Werte aus 1.036 neuen Partien mit Sonderregeln.
2. **Leicht und Schwer** haben einen eigenen Ausgleich (`raceByAi`), aus 1.344 Partien.
3. **Heimatkarten** haben einen eigenen Ausgleich (`raceByMap`): hafen, nacht, hammer, glocke, kiefer, schwinge aus je 168 Partien. `ochse` hat vorerst die Werte von `kiefer`.

Geprüft auf Stand 21: 42 von 42 Regeltests. Eine Nachmessung aller Karten und Stufen mit den Endwerten läuft noch, das Ergebnis kommt in `simulation/neue-voelker/ergebnisse.md`.

---

# Regelpaket 17 (24.12.2026): Platz zwischen den Kämpfern

**Datei: `alt/regelpaket-17.patch`**, passt ohne Rest auf quellstand-18-zwischen (dort steckt Paket 14 schon drin). Einspielen: `git apply regelpaket-17.patch`. Danach passen die Karten Amboss, Hafen, Hirsch, Glocke und Kiefer (ihre einbau-Skripte laufen durch). `neueVoelker` bleibt `false`. Es ändert nur Regeln, Werte, Tests und Messwerkzeuge.

## Neu
1. **Körper so breit wie die Figuren von Stand 18.** Bisher waren sie nur halb bis zwei Drittel so breit, Helden noch schmaler. Fußsoldaten jetzt Radius 0,66 (0,45 bis 0,50), Orc-Krieger 0,88 (0,70), Reiter 1,16 bis 1,25 (0,80 bis 1,10), Helden 0,83 bis 1,25 (0,60). Nahkämpfer reichen entsprechend weiter. Alle Werte in `browser_tuning.json` unter `units` und `heroes`.
2. **Ring ums Ziel:** 24 Richtungen, jeder Angreifer belegt so viel, wie er breit ist. Wer keinen Platz findet, wartet einen Schritt dahinter oder sucht ein anderes Ziel.
3. **Kein Drücken:** Kämpfende stehen fest, Gegner halten mehr Abstand (`gegnerAbstand` 1.2, `standfest` 0.25 in `sim.js`). Wer nicht durchkommt, wartet kurz, statt in die Vorderleute zu laufen.
4. **Neue Werte** für alle sieben Völker und alle Helden, 1 bis 3 Spieler je Ecke, aus 1.764 Partien auf Normal.
5. **`raceByAi`:** eigener Ausgleich für Leicht und Schwer. Die Zahlen sind noch vorläufig, ebenso `raceByMap`. Ein kleines Wertepaket folgt.
6. Kasernen haben bei 2 und 3 Spielern je Ecke etwas weniger Leben, weil Kämpfe mit mehr Platz länger dauern.

## Gemessen (8 ganze Partien, 3 je Ecke)
| | vorher | nachher |
| --- | --- | --- |
| Kämpfer, der sichtbar in einem Nachbarn steht | 50 % | 1,4 % |
| Held in eigenen Soldaten | 33 % | 1,3 % |
| Held in gegnerischen Soldaten | 15 % | 0,1 % |

Bild: `../bilder/room-before-after.jpg`. An Brücken, Toren und in der Mitte entsteht kein Stau, längster Halt eines Einzelnen 10 s.

Geprüft auf Stand 18: 42 Regeltests (neu `tests/sim/platz.test.mjs`), Online-Tests, Safari und Chrome rechnen gleich (5 Partien, alle sieben Völker). Rechenzeit je Schritt unverändert unter 1 ms.

**Für die Darstellung:** Der Ring unter dem Helden richtet sich nach dem Radius und ist dadurch größer.

---

# Regelpaket 14 (24.12.2026)

**Datei: `alt/regelpaket-14.patch`**, passt ohne Rest auf quellstand-14-zwischen, ebenso auf quellstand-13 mit `voelker-sichtbar-13.patch`. Einspielen: `git apply regelpaket-14.patch`. Danach passen die Karten: amboss/einbau.py, hafen/einbau_regel.py, hirsch/einbau_regel.py.
maelis-10 und voelker-10 sind darin aufgegangen und liegen mit den älteren Paketen in `alt/`.

## Neu
1. **Ein einzelner Held hält kein Heer mehr fest.** Stand ein gegnerischer Held länger in der Nähe der Kaserne, blieb das ganze Computerheer daheim (bis 351 s). Jetzt jagt ihn nach 10 s eine Wache, der Rest darf angreifen. Test: `tests/sim/festhalten.test.mjs`. Wert `pinned` in `sim.js` (0.35: Angriff trotz Störer erlaubt, wenn er höchstens 35 % der eigenen Stärke hat).
2. **Neue Werte** für alle sieben Völker und alle Helden, für 1, 2 und 3 Spieler je Ecke.
3. **Ausgleich je Karte:** `raceByMap` in `browser_tuning.json` für `hafen`, `nacht` (schlafender Hirsch) und `hammer` (Amboss). Bisher nur für die vier alten Völker gemessen, die drei neuen stehen dort auf 1.
4. **Krabbenreiter:** Radius 1,6 statt 1,1 m.
5. **Mehr Platz zwischen Orcs:** Krieger Radius 0,70 statt 0,60, Reichweite 1,9 statt 1,6 m, Leben 470 statt 455. Axtwerfer Radius 0,58 statt 0,50. Berserker Radius 0,60 statt 0,50, Reichweite 2,1 statt 1,8 m, Leben 560 statt 540. Der nächste eigene Nachbar im Kampf steht im Mittel 1,34 statt 1,15 m entfernt.
6. Test „Flut: ohne Los“ blieb hängen, wenn eine Partie vor Minute 11:40 endete. Behoben, die Regeln waren nicht schuld.

Geprüft: 41 Regeltests, Online-Tests, Chrome und Safari rechnen gleich (7 Partien, alle sieben Völker). Messwerte: `simulation/neue-voelker/ergebnisse.md`.

---

# Ältere Pakete: Regelpaket für das Browser-Spiel (24.12.2026, 02:35 UTC)

**Für den Stand 0.7 (quellstand-9-zwischen): `regelpaket-9.patch`**, gleicher Inhalt, passt ohne Rest, 24 von 24 Regeltests laufen durch.

**Für 0.6.1:** `regelpaket-8.patch`, gilt für quellstand-8 (0.6.1). Sie ersetzt regeln.patch und drei-regeln.patch, die liegen in `alt/`.
Einspielen im Hauptordner: `patch -p1 < regelpaket-8.patch`. Danach passen online.patch und karten/amboss/einbau.py (geprüft). flut/flut.patch passt schon ohne dieses Paket nicht auf quellstand-8.
Prüfen: `node --test tests/sim/sim.test.mjs tests/sim/aufstellung.test.mjs` (21 von 21) und `node tests/net/run.mjs` (alles in Ordnung).

## Was Paulo beim Spielen merkt
1. **Schlachten entscheiden sich durch Kampf.** Ab Minute 10 heilen Kasernen nicht mehr, und Schaden an ihnen steigt schnell (110 % je Minute). Das Feuer kommt erst ab Minute 20 statt 18. Gemessen, drei Spieler je Ecke: Vorher erreichten 58 % der Partien das Feuer, jetzt 14 %. Nur 4 % enden dadurch. Eine Partie dauert im Mittel 15 statt 19 Minuten.
2. **Zweiter Held** ab Minute 5 für 2500 Gold, einmal je Spieler mit Held.
3. **Soldaten bleiben nicht mehr am Rand der Schlucht hängen**, und sie warten vor der Drehung nur noch 10 s statt 20.
4. **Drei Regeln** aus drei-regeln.patch sind an: Heilung in der Mitte, schnellere Schläge, Brücke warnt 20 s vorher. Schalter: `game/data/browser_tuning.json`, Eintrag `regeln`.
5. Die vier Völker sind neu ausgeglichen, für 1, 2 und 3 Spieler je Ecke.

## Zweiter Held: Anzeige und Tasten
- Kauf `{t:'buy', item:'Hero2', hero:'HE_…'}`. Preis immer aus `p.costs.Hero2` (null = nicht kaufbar). Nach dem ersten Kauf ist dasselbe Feld der Rückkauf, dann ohne `hero`.
- Ablehnung `early` vor `sim.T.hero2At` (300 s), `target` bei falschem Helden.
- `p.heroIds`: beide ids, der erste zuerst. `p.h2`: null oder { hero, heroId, heroAlive, heroRespawnAt, heroLevel, heroXp }.
- `{t:'cast', key, id}` mit der id des Helden. Ohne `id` zaubert der erste.
- Online: `js/net/codec.js` kennt beides schon.
- Er beginnt mit 60 % der Stufe des ersten. Computergegner auf Normal und Schwer kaufen ihn, auf Leicht nicht. Aus: `sim.hero2: false`.

## Texte
- Die Meldung „Die letzte Schlacht“ kommt jetzt bei Minute 10 statt 14. Passend wäre: „Kasernen heilen nicht mehr und fallen immer schneller.“
- Völkernamen: Steelcrown, Greentusk, Silentwing, Nightsworn. Die Kennungen in den Daten bleiben.

## Noch offen aus dem ersten Paket
1. **Weg auf der Minikarte:** `sim.route(slot)` liefert Punkte {x, z}. Bei `sim.bridge.state === 'warn'` zusätzlich `sim.route(slot, true)` gestrichelt.
2. **Warnton der Brücke** überall gleich laut, in den letzten drei Sekunden mit Takt.
3. Sanftes Leuchten um Einheiten in der Mitte.

## Messen
`tools/sim/lab.mjs`, Ergebnisse in `simulation/browser-regeln/ergebnisse.md`.
