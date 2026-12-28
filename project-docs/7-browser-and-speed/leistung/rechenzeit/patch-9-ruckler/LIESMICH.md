# Patch 9: Hänger mitten in der Partie

Grundlage: **quellstand-22-zwischen**. Einspielen im Spielordner: `patch -p1 < ruckler.patch`. Geändert: `main.js`, `render/luft.js`, `kompakt.js`, `crowd.js`, `gltf.js`, `schattennetz.js`, `view.js`; neu ist der Test `tests/render/sanft.mjs`. Keine Bilder und Figuren ändern sich.

## Ursachen
1. **Reihe alle acht Sekunden zwischen Sekunde 40 und 98 (50 bis 184 ms auf dem PC).** `nachladen()` holt die Helden, die man ab Minute 5 als zweiten kaufen kann. Der Bau jeder Figur (Bewegungstafel, Hüllkasten über alle Stufen, Schattennetze) lief am Stück: in der Cloud 160 bis 174 ms. Danach kamen die Bilder in Streifen von 2 Millionen Punkten, auf dem PC 22 bis 31 ms je Streifen. Diese Reihe gab es schon vor Patch 8.
2. **Großer Hänger um Minute 7 (417 bis 460 ms auf dem PC).** Da tritt ein nachgeladener Held zum ersten Mal auf. Erst dann gingen alle Netzstufen und die Bewegungstafel auf die Karte (11 bis 17 MB). Vor allem entstand ein neuer Shader: `view.js` kleidet nur Figuren in das Zauberlicht der Umwelt ein, die beim Laden schon da sind. Nachgeladene blieben ohne und brauchten eine eigene Fassung. Sie bekamen deshalb auch kein Licht von Zaubern ab. Das traf auch die späten Einheiten aus Patch 8.

Dass genau das der Hänger bei Sekunde 436,6 war, schließe ich aus den Zahlen des PCs (133.363 Dreiecke ist genau Hadrek, HE_GraveKing) und aus dem Nachbau in der Cloud. Beweisen kann es nur die nächste Messung.

## Was der Patch macht
- Während einer Partie (`sanft(true)` in `luft.js`) läuft alle Ladearbeit in Stücken von etwa 3 ms, dazwischen liegt immer ein ganzes Bild.
- Bilder gehen in Streifen von einer halben Million Punkten hoch. Gepackt wird in Teilflächen, je Bild eine.
- Netzstufen und Bewegungstafel gehen vorab auf die Karte, eine Stufe je Bild, lange vor dem ersten Auftritt.
- Nachgeladene Figuren bekommen den Umwelt-Werkstoff und damit denselben Shader wie alle anderen.
- Ein Held braucht so einige Sekunden statt eines Augenblicks. Das Laden vor der Partie bleibt gleich schnell.

## Geprüft (Cloud, ohne Grafikkarte)
| | vorher | mit Patch |
|---|---|---|
| längstes Stück beim Nachladen eines Helden | 160 bis 174 ms | keines über 50 ms |
| neue Shader beim ersten Auftritt | bis 1 | 0 |
| Daten auf die Karte beim ersten Auftritt | 11 bis 17 MB | 0 |

- `tests/render/sanft.mjs`: In Stücken gepackte Bilder sind Punkt für Punkt gleich, auch wenn dazwischen gezeichnet wird. `tests/render/packen.mjs` besteht.
- Vier Vergleichsszenen mit vier Völkern: kein einziger Bildpunkt anders, Prüfsummen der Regeln gleich.

## Auf dem PC zu messen
1. Partie wie zuletzt (Stand 21, Saat 7, 4K High), 480 s: Lücken über 40 ms zwischen Sekunde 40 und 140 und beim ersten Auftritt der zweiten Helden.
2. Falls noch Lücken bleiben: Fallen sie in `packeTeile`, `ladeHoch`, `hochladen` oder in keine davon? Dann verkleinere ich genau dieses Stück.
