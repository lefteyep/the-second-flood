# Patch 16: Menü ohne Stocken, weniger Speicher, Knöpfe, Schärfe-Regler

Passt auf den Messstand 084-b (Zweig neu-084, also 084-c mit Patch 14 und 15): `patch -p1 < menue-ohne-stocken.patch`
Eine neue Datei: `game/js/render/shader.js`. Sonst nur geänderte Zeilen, keine neuen Bilder.

## 1. Menü hing beim Vorbereiten der Arena (PC: 380, 2.200 und 500 ms)
Ursache: Shader wurden gezeichnet, bevor der Treiber sie fertig hatte. Jetzt werden erst alle angestoßen, dann wird auf sie gewartet (`isReady`), dann gezeichnet. Kachelbilder der Flut entstehen in Stücken.
Cloud, mit nachgestellter KHR_parallel_shader_compile (`warteprog.mjs`): 49 Shader, auf die die Seite warten musste, jetzt 10, alle winzig. Wie lange der Treiber auf dem PC braucht, zeigt nur der PC.
`createFlutbild` ist jetzt async, `flut.vorwaermen()` auch. Der alte Weg in einem Zug heißt `rechneEinmal()`.

## 2. Flutfelder erst bei Flut im Speicher
44 MB weniger am Start (gezählt bei 4K in der Cloud: 1.153 gegen 1.109 MB; die Heldenbesetzung wechselt etwas). Sie entstehen ab dem ersten Zeichen, ein Feld je Bild, 46 s vor der Welle, und gehen nach der Flut wieder.

## 3. Knopf „bereit“
Zwei vorgezeigte Knöpfe wechseln jetzt an Ort und Stelle von „läuft“ auf „bereit“ wie in der Partie, vorher standen sie gleich fertig da. Ob die 42 ms damit weg sind, ist offen.

## 4. Schärfe-Regler greift früher ein
Verspätete Bilder dicht hintereinander zählen sofort, nicht erst nach einem vollen Fenster. Bis 0,76 hinauf geht es nach einer Verspätung nur, wenn die Karte klar Luft hat. Nachbildung eines 12-s-Großkampfs (`regler-stoss.mjs`), späte Bilder im Mittel:
| Zeit des Browsers nach unserer Uhr | vorher | jetzt |
|---|---|---|
| 0 ms | 5,3 | 4,0 |
| 1,5 ms | 25 | 15 |
| 2,5 ms | 81 | 34 |
| 3,2 ms | 133 | 48 |
Das ist ein Modell, keine Messung. In sehr schweren Kämpfen ist das Bild dafür etwas früher weicher.

## Geprüft (Cloud)
- Regeltests und `tests/render/regler.test.mjs` ohne Fehler, Bau und Start einer Partie ohne Seitenfehler.
- Flut mit gleichem Startwert vor und nach dem Patch (`flutgleich.mjs`), Bilder bei Flutsekunde 1, 10, 47, 55, 64, 70 und 80: kein Bildpunkt weicht um mehr als 15 von 255 ab. Verglichen wurde ein Bau mit Punkt 1 und 2, noch ohne 3 und 4.
- Nach der Flut (Sekunde 104) sind die Felder wieder frei: 163 statt 182 Texturen.
- 148 statt 145 Shader (drei weitere Fassungen vorab), kein Zuwachs während der Partie.

## Offen, nur auf dem PC
1. `klick84.mjs`: lange Aufgaben im Menü (vorher 380 / 2.200 / 500 ms) und Zeit, bis die Arena bereit ist.
2. `gpuspur` über Sekunde 26 bis 31: sind die 42 ms bei 29,9 s weg?
3. Speicher am Start, nach der Flut und am Ende.
4. Schwerer Kampf (634 bis 639 s): Zahl der 33-ms-Bilder, Verlauf der Schärfe.
