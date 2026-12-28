# Patch 10: weniger Grafikspeicher, gleiches Bild

Grundlage: **quellstand-25-zwischen**. Einspielen im Spielordner: `patch -p1 < speicher.patch`. Kein Netz und kein Figurenbild ändert sich.

## Was `speicher.patch` macht
1. **Zweite Helden laden erst, wenn ihr Kauf absehbar ist** (`main.js`, neu `vorausschau.js`). Bisher lud das Spiel ab Sekunde 40 alle übrigen Helden, auf dem PC 274 MB. Jetzt kommen vorab nur die Dateien in den Zwischenspeicher des Browsers. Die Figur entsteht, sobald ein Spieler den Kauf in höchstens 20 Sekunden bezahlen kann, wie bisher in kleinen Stücken. Bei Menschen laden dann beide möglichen Helden.
2. **Computerspieler legen ihren zweiten Helden früh fest** (`sim/ai.js`). Vorher würfelten sie erst beim Kauf. Die Auswahl bleibt gleich verteilt, aber der Zufall fällt an anderer Stelle. **Partien mit derselben Saat verlaufen darum anders als in Stand 25, auch die Prüfsummen.** Vergleiche mit alten Läufen sind also keine gleiche Partie mehr.
3. **Netzstufen kommen erst bei Bedarf auf die Karte** (`crowd.js`, `vorwaermen.js`). Eine Figur hat bis zu 14 Netze. Vorab liegen nur die Stufen der üblichen Spielkamera bereit. Fehlt eine, zeichnet die nächstliegende ein oder zwei Bilder lang mit. Das volle Netz bleibt und erscheint wie bisher. Das sollte auch den Mehrverbrauch von rund 120 MB durch Patch 9 beheben: Er legte alle Netze der acht Helden vorab auf die Karte.
4. **Farbteil der zwei Schattenkarten entfernt** (`lichtsparen.js`): 18 MB, die nie jemand liest. Verlangt eine Karte ihn doch, bleibt er.
5. **Abziehbilder gepackt** (`vfx.js`): 6 statt 24 MB.
6. **Schatten-Shader später Helden** entsteht gleich nach dem Laden und nicht erst im Gefecht. Alle Figurenschatten teilen sich nun eine Fassung. Das soll den Rest von 43 ms bei Sekunde 436 beheben. In der Cloud ließ er sich nicht nachstellen.

## Was bewusst fehlt
- **Spurenkarte (16 MB):** Alle vier Kanäle sind belegt und verblassen in kleinsten Schritten. Weniger Genauigkeit gäbe sichtbare Stufen, und ein Bild, in das laufend gemalt wird, lässt sich nicht packen.
- **Geglättete Flächen (253 MB):** Bei Schärfe 0,99 sind sie schon so groß wie das innere Bild. Verkleinern hilft nur, wenn die Schärfe sinkt.

## Wahl: `wahl-glanzbilder.patch` (eine Zeile, nach `speicher.patch`)
Rauheit und Metall der Figuren in halber Kantenlänge. Farbe und Normalen bleiben voll. Das spart zum Start rund 130 MB und etwa 4 MB je weiteren Helden. Gleiches Bild mit vollen und halben Glanzbildern, 3840x2160, innere Schärfe 0,76: um mehr als 8 von 255 weichen aus 8 m Kameraabstand 0,01 % der Bildpunkte ab, aus 14 m keine, aus 24 m 0,11 % (davon 0,05 % um mehr als 16; warum es dort mehr sind, ist nicht geklärt). Der Patch ist nicht Teil des ersten, weil Figurenbilder nicht verkleinert werden sollten.

## Geprüft (Cloud, ohne Grafikkarte)
- Vier Szenen mit vier Völkern in 1920x1080 gegen Stand 25 (mit gleicher `ai.js`): kein einziger Bildpunkt anders. Dabei waren die Bilder ungepackt.
- Vier Szenen mit gepackten Bildern auf Stand 24, mit Punkt 3 und 5 und den halben Glanzbildern: höchstens 0,001 % der Bildpunkte weichen um mehr als 8 ab.
- Punkt 3 und 5 und die Glanzbilder zusammen, auf Stand 22 gezählt: 1.335 statt 1.520 MB zum Start.
- `tests/sim/vorausschau.mjs`, sechs Partien über 15 Minuten: Jede Figur begann mindestens 10 Sekunden vor dem Kauf zu laden, im Mittel zwei je Partie, eine umsonst.
- Alle Regeltests in `tests/sim` bestehen. Eine echte Partie, vorgespult bis Sekunde 476, lief ohne Fehler. Weil das Vorspulen schneller war als das Laden, zeigte sie kurz geliehene Figuren, und der Tausch gelang.

**Nicht geprüft:** Zeiten und tatsächlicher Speicher auf dem PC, und die Siegquoten nach der Änderung an `ai.js`.

## Auf dem PC zu messen
1. Stand 25 mit `speicher.patch`, 480 s, 4K Hoch: Speicher nach dem Start, bei Sekunde 280 und am Ende.
2. Lücken über 40 ms, besonders kurz vor und beim Auftritt eines zweiten Helden und beim schnellen Heranzoomen (dann kommen die vollen Netze).
3. Steht jeder zweite Held sofort mit eigener Figur auf dem Feld?
4. Danach dasselbe mit `wahl-glanzbilder.patch`.
