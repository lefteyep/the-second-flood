# Regelung der Auflösung, Stand 4: flüssig vor scharf

**Einbau:** nur `game/js/render/regler.js` durch die Datei aus diesem Ordner ersetzen. Gleiche Aufrufe wie Stand 2 und 3. Ersetzt Stand 3.

**Warum Stand 3 oben blieb:** Er zählte ein Fenster (60 Bilder, etwa eine Sekunde) erst ab mehr als 12 % verspäteten Bildern als schlecht, also ab 8 Bildern, und brauchte zwei solche Fenster direkt hintereinander.
Auf dem PC kamen meist 2 bis 8 je Sekunde zu spät. Die Kartenzeit über 15,3 ms allein löste nichts aus. Ein Versuch nach oben galt sogar noch mit 10 % verspäteten Bildern als gelungen.

**Stand 4 senkt um eine Stufe, sobald eines davon gilt (60 Hz):**
- 2 verspätete Bilder in einem Fenster und Karte über 15,3 ms
- 4 verspätete Bilder in vier Fenstern und Karte über 13 ms
- Karte drei Fenster lang über 14,5 ms, auch ohne Verspätung

Verglichen wird die Zeit der schweren Bilder (`uhr.hoch`). Ein Versuch nach oben endet nach 3 verspäteten Bildern oder über 14,5 ms, frühestens nach 15 Bildern.
Jede Stufe, die nicht hält, bekommt eine wachsende Pause (15 bis 90 s). Kommt fast jedes Bild zu spät, obwohl die Karte in den Takt passt, bremst der Prozessor, und die Auflösung bleibt.

**Geprüft (nachgestellt, ohne echte Karte):** `node regler.test.mjs`. Die Messreihe vom PC ist als Last eingebaut:
Stand 3 kommt darin auf 4,1 % verspätete Bilder, Stand 4 auf 0,05 % (vier Zufallsfolgen: 3 bis 5 von rund 10800). Die Nachbildung ist strenger als der PC: Mit den gemessenen Stufen ergibt sie 9,5 % statt 2,7 %.
Hänger, die nicht von der Karte kommen, sind in dieser Reihe nicht enthalten.

**Preis:** Das Bild ist im Mittel weicher. In der Nachbildung liegt die Stufe in ruhigen Abschnitten bei 0,84 bis 0,93 und im Kampf bei 0,74 bis 0,77.
Zwei Erwartungen im Test wurden dafür gesenkt: 72 Hz darf bis 0,60 fallen (vorher 0,70), ein sehr schwerer Fall bis 0,56 (vorher 0,60). Im Spiel endet "Hoch" weiterhin bei 0,66.

**Auf dem PC zu messen:** derselbe Lauf über 3 Minuten. Ziel: unter 0,5 % verspätet.
