# Patch 5: sofort starten, ohne im Menü zu warten (für 0.7)
Grundlage `browser/quellstand-9-zwischen.tar.gz` (enthält Texturen-Baustein und Patch 4). Einbau im Wurzelordner: `patch -p1 < sofortstart.patch`.
Geändert: `render/kompakt.js`, `render/view.js` (eine Zeile), `render/vorwaermen.js` (zwei Zeilen). `sim/` und `net/` unberührt.
Ist die Hänger-Reparatur in `kompakt.js` schon eingebaut, passt der Patch dort nicht mehr: dann die beiliegende `kompakt.js` ganz übernehmen (sie enthält die Reparatur) und nur `view.js` und `vorwaermen.js` aus dem Patch nehmen.

## Worauf der Start gewartet hat
Auf einen einzigen Shader: den zum Packen der Bilder (Farbe mit zwei Verfahren und Normalen in einem Programm). Aus den Rohdaten in `../ladezeit/pc/patch-4/`:

| | erster Start | späterer Start |
|---|---|---|
| warten, bis der Browser ihn gebaut hat | bis 9,8 s | bis 7,2 s |
| warten auf den ersten Zug auf der Karte | bis 15,8 s | keine |
| danach alle Bilder packen | 3,4 s | 2,9 s |
| danach übrige Shader und Aufwärmen | 6,4 s | 3,2 s |

Beim frühen Klick (Lauf 4) endet dieselbe Wartezeit ebenfalls 7,0 s nach dem Titelbild. Der kleinere Pack-Shader aus 0.6.1 brauchte 1,4 s, beim zweiten Mal nichts. Dass der Bau an der Größe des Shaders liegt, ist daraus geschlossen und wird mit der Testseite unten geprüft.

## Was der Patch macht
1. **Drei kleine Shader statt eines großen**, nebeneinander gebaut. Gepackt wird zuerst, wofür der Shader schon steht. Modus 5 verfeinert nur einen Teil der Blöcke: Ist er 4 s nach Modus 6 noch nicht fertig, werden Farbbilder ohne ihn gepackt, bis er fertig ist (Güte wie in 0.6.1; `__fw.view.stats.bilder.ohne5` zählt sie).
2. **Übrige Shader bauen, während noch gepackt wird**, statt danach.
3. **Große Bilder in Streifen hochladen**, mit Luft dazwischen, damit das Menü beim Vorladen weniger hakt. Probe in der Cloud mit 4096 mal 4096 Punkten: 8 Stücke zu rund 4 ms statt 72 ms am Stück.

4. **Hänger beim Laden behoben** (Fehler aus Patch 4): Kam ein Bild an, während die letzte Packrunde endete, blieb es liegen und hielt einen der 8 Ladeplätze fest. Jetzt nimmt die Runde neue Bilder an, solange sie wartet, und beginnt danach neu, falls noch etwas da ist. Auch ein Fehler beim Füllen und ein Neustart der Grafikkarte geben ihre Plätze frei.
   Nachgestellt mit `nachzuegler.mjs`: vorher bleibt das Bild liegen, jetzt wird es gepackt. Am langsamen ersten Start hat der Fehler kaum Anteil: Die langen Wartezeiten liegen vor dem ersten gepackten Bild, danach folgen die Bilder dicht aufeinander.

## Geprüft (Cloud, ohne Grafikkarte)
- Neun Bilder gepackt, vorher gegen nachher, fünf Stufen: alle Bildpunkte gleich. Gleich lange Rechenzeit.
- Vier Spielszenen mit `?roh`: alle Bildpunkte gleich, Prüfsumme der Regeln gleich.
- Karte, die absichtlich falsch packt: alle Bilder erscheinen ungepackt.
- Voller Start mit Packen, Vorladen, Völkerwechsel, zweite Partie, beide Netztests: ohne Fehler.

## Nicht geprüft
Die Zeiten auf einer echten Karte. Rechnerisch bleiben bei sofortigem Klick rund 10 bis 12 s beim ersten Start und rund 6 s bei späteren. Meine letzte Schätzung lag daneben, weil sie den großen Shader nicht enthielt. Die Cloud kann den Shaderbau von Direct3D nicht nachstellen.

## Messauftrag für den PC
1. **`packshader-messen.html`** in Chrome öffnen, wenn sonst nichts die Karte nutzt. Nach höchstens einer Minute steht `"fertig": true` da; den Text unverändert ablegen. Er zeigt für den alten und die drei neuen Shader die Zeit zum Bauen und zum ersten Zeichnen.
2. Die **vier Starts** wie bei Patch 4 (`../patch-4-ladezeit/LIESMICH.md`): kalt sofort, warm sofort, warm nach dem Vorladen, warm mit Klick nach 3 s. Dazu wieder die Bildabstände im Menü über 50 ms und die ersten 12 s der Partie.
3. Nach Lauf 1 und 2 in der Konsole `__fw.view.stats.bilder` notieren. „Karte packt falsch“ darf nicht erscheinen.
Ablage: `../ladezeit/pc/patch-5/`.
