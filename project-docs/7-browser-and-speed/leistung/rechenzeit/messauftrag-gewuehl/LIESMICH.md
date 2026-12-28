# Messauftrag: Was kostet ein dichtes Gefecht?

`gewuehl.js` hält eine laufende Partie im dichtesten Gefecht an und misst auf der Grafikkarte, wie viel Zeit jeder Teil des Bildes braucht: Schatten, Boden, Raumlicht, Feuerlampen, Figuren, Effekte, Hochrechnen. Das Spiel selbst wird nicht verändert, danach läuft die Partie normal weiter.

## So wird gemessen
1. Stand 28 mit `patch-11-einheiten-beim-ausbau/einheiten-2.patch`, 4K, Grafik Hoch, Fenster im Vordergrund, sonst nichts auf der Karte.
2. Partie starten, am besten immer dieselbe: `__fwStart({ auto: true, seed: 7, race: 'Human', hero: 'HE_Captain', teamSize: 3, difficulty: 'normal', races: ['Human','Orc','Elf','Undead'].flatMap(v => [v, v, v]) }).then(() => 1)`
3. Inhalt von `gewuehl.js` in die Seite geben und nichts mehr anfassen. Das Skript spult selbst bis etwa Sekunde 140 vor, wartet auf fehlende Figuren, sucht das Gefecht und misst.
4. `gewuehl.stand` sagt, was gerade läuft. Bei `gewuehl.fertig === true` bitte `gewuehl.text` und `JSON.stringify(gewuehl.daten)` schicken.
5. In derselben Partie ein zweites Mal mit weiter entfernter Kamera: vorher `gewuehlWahl = { spul: 0, hoehe: 22 }` setzen, dann das Skript noch einmal hineingeben.
6. Wenn Zeit ist, Punkt 2 bis 4 mit den neuen Völkern: `races: ['Tideshell','Bronzehorn','Dunefang','Undead'].flatMap(v => [v, v, v])`, `race` und `hero` dazu passend.

## So ist das Ergebnis zu lesen
- **Tabelle A** schaltet je einen Teil ab, immer im Wechsel mit dem vollen Bild. Der Unterschied ist das, was man höchstens gewinnen kann. „±“ ist die Streuung zwischen den Runden, kleinere Unterschiede als das zählen nicht.
- Fehlen Figuren, muss der Boden dahinter berechnet werden. Die Figuren selbst kosten also mehr, als Tabelle A sagt. Tabelle B zeigt ihre eigene Zeit.
- Bei „Schatten ablesen“ fehlen auch die Schatten in den Sonnenstrahlen, der Wert ist etwas zu hoch.
- „Raumlicht samt Feuerlampen“ enthält die Feuerlampen, sie hängen im Spiel am selben Schalter.
- **Tabelle B** ist ein einziges schweres Bild, in Abschnitte zerlegt. **Tabelle C** ist dasselbe feiner.
- Die Karte ist beim Messen voll beschäftigt und hat vollen Takt. Darum sind die Zeiten kleiner als im laufenden Spiel, die Anteile stimmen.
- Gerechnet wird fest bei 0,76 der Leinwand, damit Messungen vergleichbar bleiben. Lässt der Bildpuffer weniger zu, steht die wirkliche Größe in der ersten Zeile.

## Geprüft
In der Cloud ohne Grafikkarte dreimal bis zum Ende gelaufen, ohne Seitenfehler. Danach lief die Partie weiter, und die geprüften Einstellungen (Auflösung, Feuerlampen) standen wieder wie vorher. Die Zeiten aus der Cloud sagen nichts über die echte Karte.
