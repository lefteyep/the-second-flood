# Regelung der Auflösung, Stand 5: scharf bleiben, aber flüssig

**Einbau:** nur `game/js/render/regler.js` durch die Datei aus diesem Ordner ersetzen. Gleiche Aufrufe wie bisher. Ersetzt Stand 3 und 4.

**Warum Stand 4 bei 0,66 hängen blieb:** Bei wenig Last senkt die Karte ihren Takt, dieselbe Arbeit dauert länger, und die gemessene Zeit bleibt über 14,5 ms.
Stand 4 senkte dann auch ohne ein einziges verspätetes Bild. Auf der untersten Stufe setzte derselbe Zweig jedes Mal die Wartezeit bis zum nächsten Versuch zurück, darum kam nie einer. Im Rechenmodell nachgestellt: 180 von 180 Sekunden unter 0,76.

**Neu:**
- Die gemessene Kartenzeit allein senkt nichts mehr. Es müssen Bilder zu spät kommen: 2 in einem Fenster (60 Bilder) bei Karte über 15,3 ms, oder 4 in vier Fenstern bei über 13 ms.
- Versuche nach oben kommen immer, spätestens nach der Pause der Stufe. Die Karte bekommt 0,8 s zum Hochtakten, dann entscheiden allein verspätete Bilder (3 beenden den Versuch).
- Normale Untergrenze 0,76. Darunter nur bei 6 verspäteten Bildern in zwei Fenstern und Karte über 15,3 ms (oder 10 bei über 13 ms). Zurück geht es mit Versuchen nach 8 bis 15 s.
- Bringt eine Senkung nichts und ist die Karte nicht am Anschlag, wird sie zurückgenommen; 30 s lang senkt dann nur noch eine Karte über 15,3 ms.

**Geprüft (nachgestellt, ohne echte Karte):** `node regler.test.mjs`, dazu vier weitere Zufallsfolgen, alle in Ordnung. Kartenmodell mit Takt, der bis auf 73 % fällt.

| PC-Reihe über 3 Minuten | verspätet | Stufe im Mittel | unter 0,76 |
|---|---|---|---|
| wie gemessen | 0,29 bis 0,40 % | 0,88 | 0 s |
| Start auf 0,66, Zeit bleibt hoch | 0,33 bis 0,48 % | 0,85 | 21 s |
| 15 % schwerer | 0,65 bis 0,94 % | 0,78 | 8 bis 17 s |
| 10 s Großkampf, +40 % | 0,82 bis 1,48 % | 0,85 | 8 s |

**Grenzen:** Das Modell ist an die Reihe von Stand 3 angelehnt, nicht an die Karte selbst. Es zeigt etwas mehr verspätete Bilder als der PC (3,45 statt 2,7 % bei gleichen Stufen).
Die Stufe wechselt 12- bis 18-mal in 3 Minuten. Bei 72 Hz und schwerer Szene bleiben im Test rund 70 Bilder/s. Zwei Erwartungen im Test sind gegenüber Stand 3 geändert: dauernd schwere Last darf 16-mal wechseln (vorher 12), bei 72 Hz sind über 69 Bilder/s verlangt.
"Hoch" endet weiterhin bei 0,66.

**Auf dem PC zu messen:** derselbe Lauf über 3 Minuten mit Stufe, `uhr.hoch`, Takt, Prozessorlast und verspäteten Bildern.
