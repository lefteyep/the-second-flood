# Wasser: Nachtrag und Einschalten der Flut (für die Version nach 0.8.2)

`wasser-nachtrag.patch` kommt auf 0.8.2 (Quelltext 0d285c3) mit `../../browser/version-0.8.3/nasser-stein-mit-korrektur.patch` und ändert sechs Dateien: css/ui.css, js/main.js, js/render/arena/hafen.js, js/sim/flut.js und neu js/render/flut/fluss.js, js/render/flut/index.js. Fassung vom 24.12., 17:47 UTC; frühere Fassungen mit vier oder drei Dateien sind überholt.

Reihenfolge, geprüft ohne Konflikt: 0.8.2, nasser Stein, dieser Nachtrag, dann entweder `lichtkraft.patch` oder `paket-082b.patch` und `lichtkraft-nach-sparen.patch`.

1. Lücke beim Überspringen des Flutfilms: Die Oberfläche bekommt im Flutfilm die Klasse `ruht` (fast durchsichtig, nicht anklickbar) statt `zu` (visibility). Sie bleibt so gemalt und muss beim Klick nicht neu gemalt werden. Das ist die vermutete Ursache, nicht bewiesen; ob die 50 bis 100 ms verschwinden, zeigt nur der PC.
2. Hafen: Die helle Scheibe unter dem Fluss war die Perle im Bodenbild. Sie verblasst, solange der Boden dort nass ist, und kommt mit dem Trocknen zurück.
3. Hafen: Pflaster und nasse Fugen sind rauer und blenden nicht mehr.
4. Regeln: Die Zahl "bis zur Rückkehr" stand in der Flut rund 15 Sekunden auf 0, weil Helden erst nach dem Wasser zurückkommen. Jetzt zählt sie bis dahin (`wartet()` in sim/flut.js). Am Ablauf ändert sich nichts, der Prüfwert online aber schon: beide Seiten brauchen dieselbe Version.

5. Schwache Rechner: Ein Wächter in render/flut/index.js misst den Rückstand gegen 28 Bilder je Sekunde, ab einer Sekunde nach dem Kameraschwenk (Sekunde 47 der Flut). Bei mehr als 0,7 s Rückstand und mindestens zwei langsamen Bildern schaltet er für den Rest dieser Flut auf Stufe 1 (halbes Raster, ein Rechenschritt je Takt) und wenn auch das nicht reicht auf Stufe 2 (keine Rechnung, Welle aus einer Formel). Einzelne Stocker, ein verdecktes Fenster und glatte 30 Bilder lösen nichts aus. Nur das Bild ändert sich, die Regeln stehen in sim/flut.js.
   - Zum Messen: `__fw.view.flut.sparstufe` (0 voll, 1, 2) und `__fw.view.flut.wacht = false` (hält die volle Rechnung). Auf der RX 5700 XT muss sparstufe 0 bleiben.
   - Rechenzeit je Bild in der Cloud: voll rund 400 ms, Stufe 1 38 ms, Stufe 2 28 ms.
   - Volle Rechnung gegen vorher: größte Abweichung 0,005 m in der Höhe (nur Rundung).

## Flut einschalten
- `game/data/browser_tuning.json`: `match.flut.an` auf `true`. Die übrigen Werte bleiben (chance 0.11, von 540, bis 740, teams 3, vorsprung 1.15, sturm true): gerechnet etwa jede 15. Partie.
- `flut?.vorwaermen()` muss beim Laden bleiben, sonst hakt es vor der Welle.
- Tests, die eine Brückendrehung erzwingen, brauchen `s.flut.soll = -1`, sonst scheitern sie, wenn ihr Startwert eine Flut zieht.
- Zum Ansehen: `?flut=60`.

## Geprüft (Cloud, Stand 28)
Flut auf Sonnenuhr in Hoch, Mittel, Niedrig; auf den sechs anderen Heimatkarten in Hoch, Hafen in Niedrig: keine Fehler. Hafenfluss vorher und nachher (bilder/). Klick im Film: Oberfläche vorher unsichtbar und nicht anklickbar, danach da.

Der Nachtrag passt sauber auf quelltext-082-0d285c3 mit version-0.8.3/nasser-stein-mit-korrektur.patch. Diese Fassung wurde gespielt: Flut bei Minute 10 mit Film, Klick, Abfluss und Rückkehr, keine Fehler. Der erste Patch ist in 0.8.2 schon enthalten, in der richtigen Fassung. tests/sim/sim und sonder: 29 von 29 bestanden.

Online, nur Regeln (`flut-online.mjs`, gehört nach tests/net/, `node tests/net/flut.mjs 2` oder `4`): alle neun Abschnitte der Flut bei allen im selben Schritt, Prüfwerte gleich (57 Vergleiche mit der jetzigen Fassung bei 2 Spielern; bei 4 Spielern 59 mit der Fassung davor).
Online, zwei echte Fenster des gepackten Spiels (net=local, 100 ms Verzögerung, 3 % Verlust, Flut für den Test auf Sekunde 60 gesetzt): gleicher Schritt, 91 bis 164 ms Abstand auf der Uhr, 31 von 31 Prüfwerten gleich, B überspringt den Film und A nicht, danach leben auf beiden Seiten alle Helden. Die Wasserrechnung war dabei abgeschaltet. Zweiter Lauf mit der neuen Fassung und echter Wasserrechnung, beide Fenster ohne Grafikkarte (die Arena wurde dabei nicht gezeichnet): beide schalten bis zur Welle von selbst auf Stufe 2, höchstens 154 ms Abstand, 31 von 31 Prüfwerten gleich, 100 Sekunden Flut in 112 Sekunden Uhrzeit.

Sparstufen allein, ohne Grafikkarte: Umschalten innerhalb einer Sekunde nach Beginn der Rechnung, danach die ganze Welle mit rund 30 Bildern je Sekunde. Mit nachgestellter Uhr: 60 und 30 Bilder je Sekunde, einzelne Stocker bis 600 ms und zwei Stocker von 300 ms bleiben auf Stufe 0; 20 und 8 Bilder je Sekunde schalten um.

Mit paket-082b und lichtkraft-nach-sparen: eine Flut mit Film, Klick und Abfluss auf der Sonnenuhr, Hoch, keine Shaderfehler, Welle und Wasser richtig. Falle: Fehlen die neun Bilder `paket-082b/seite/assets/arena/*_k.webp` in `game/assets/arena/`, kommt keine Absturzmeldung, aber der Boden wird zu glitzerndem Schotter, auch unter dem Wasser.

## Aufgefallen, nicht geändert
- Wasserlinie der Oberfläche: Sie sinkt vor der Flut nur um etwa 7 Bildpunkte bei 720 Zeilen (47 auf 40), das sieht niemand. Bei Sekunde 72 springt sie in einem Bild von voll auf den alten Stand (53 auf 47). Zuständig: Oberfläche. Bild: bilder/wasserlinie-zeichen-ebbe-flut-danach.jpg

## Nicht geprüft
Zeit und Lücke auf dem PC, die Änderungen unter Windows (auch die neuen Shader der Sparstufen), Firefox, Online-Partie über claude.ai selbst.
