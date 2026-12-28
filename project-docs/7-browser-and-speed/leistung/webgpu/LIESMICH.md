# WebGPU gegen WebGL 2: Messpaket und Ergebnis

Stand 24.12.2026, Spielstand: quellstand-6 mit dem Fußsoldaten aus polygone-paket-2. Am laufenden Spiel ist nichts geändert.

## Ergebnis: bei WebGL 2 bleiben

Gemessen auf der RX 5700 XT, Kurzfassung, jeder Wert ein einzelner Lauf. Rohdaten: `/mnt/project-files/footmen/webgpu/ergebnis/webgpu-2026-12-24-0301.md` und `.json`.

| 4K bei 0,76 (2918x1642) | Karte nah | ganzes Bild nah | Rechner nah | Karte fern | Rechner fern |
|---|---|---|---|---|---|
| WebGL 2 wie im Spiel | 10,8 ms | 16,8 ms | 3,2 ms | 14,8 ms | 3,5 ms |
| WebGPU direkt | 13,7 ms | 16,3 ms | 6,7 ms | 18,5 ms | 8,2 ms |
| WebGPU mit Bündel | 20,0 ms | 21,7 ms | 15,1 ms | 24,3 ms | 27,5 ms |
| neuer Code über Rückfall auf WebGL 2 | 11,4 ms | 11,4 ms | 6,3 ms | nicht gemessen | nicht gemessen |

WebGPU erreicht die vorgeschlagene Schwelle (3 ms weniger je Bild) nirgends. Version 0.7 bleibt deshalb auf WebGL 2 (Entscheidung der Koordination).

**Wie sicher ist das?** Die Richtung ist auf der Karte in allen Größen gleich, die genaue Höhe nicht. Die Läufe waren unruhig: Der langsamste Teil der Bilder brauchte oft doppelt so lange wie der mittlere, nur der Rückfall-Lauf am Ende war ruhig. Beim ganzen Bild liegen WebGL 2 und WebGPU direkt bei 0,76 fast gleichauf. Der Lauf „WebGPU direkt“ bei 320x180 gab keine Antwort. Die Zeilen in Full HD und die Geraden für festen Anteil und Bildpunkte im Bericht sind darum nicht brauchbar, diese Frage bleibt offen.

### Was den Rückstand erklärt

Geprüft im Quelltext von three.js r188 und durch Zählen in der Cloud. Wie viele ms jeder Punkt kostet, ist nicht gemessen.

1. **Die Bündel sind ein Fehler im Versuchsaufbau, kein Urteil über WebGPU.** three.js lässt in einem Bündel nichts weg, was außerhalb des Bildes liegt. Mein Bündel umfasst die ganze Arena: 1.167 Teile mit 3,6 Mio. Dreiecken in jedem Bild, dazu im Schattenbild. Außerdem prüft three.js jedes dieser Teile einzeln, das passt zur hohen Rechnerzeit. Sinnvoll wären nur kleine Bündel je Ort.
2. **Die umgeschriebenen Stoffe sind wahrscheinlich nicht schuld.** Derselbe Code braucht über WebGL 2 11,4 ms auf der Karte, das Original 10,8 ms. Der Rest des Abstands entsteht erst auf dem WebGPU-Weg.
3. **Teurere Tiefe in der Nachbearbeitung.** In WebGL liest sie eine fertig zusammengefasste Tiefe. In WebGPU lesen zwei Durchgänge (Raumlicht und Endbild) direkt die vierfach geglättete Tiefe, und das viele Male je Bildpunkt. Das ist mein stärkster Verdacht.
4. **Unnötiges Speichern.** Das vierfach geglättete Farbbild wird in WebGPU zusätzlich zum fertigen Bild gespeichert (`storeMultisampledColorBuffer` steht auf an). Eine Zeile würde das abschalten.
5. **Die Uhren messen nicht genau dasselbe.** Bei WebGPU zählt die Spanne vom ersten bis zum letzten Durchgang, samt Pausen dazwischen. three.js schickt jeden der 14 bis 15 Durchgänge einzeln ab. Ein Teil der 2,9 ms kann also Wartezeit sein.
6. **Mehr Rechnerzeit durch den neuen Zeichner.** Er braucht 6,3 bis 6,7 statt 3,2 ms, auch über WebGL 2. Das liegt also an three.js und nicht an WebGPU.

Punkt 3 und 4 ließen sich ändern. Ob WebGPU danach vorn liegt, ist offen; wegen Punkt 6 und der vielen noch umzuschreibenden Stoffe lohnt sich der Versuch derzeit nicht.

## Messen (auf dem PC mit der RX 5700 XT)

    tar xzf webgpu-test.tar.gz && cd webgpu && node messen.mjs

- Braucht nur Node ab 18 und Chrome oder Edge. Lädt nichts aus dem Netz und benutzt ein eigenes, danach gelöschtes Browserprofil.
- 28 Läufe, grob 10 bis 15 Minuten (geschätzt). `node messen.mjs kurz` macht jeden Lauf nur einmal, etwa 6 bis 9 Minuten.
- Das Fenster öffnet sich je Lauf neu. Sichtbar lassen, nichts anderes auf der Karte rechnen, vorher wie üblich `karte-belegt.txt` setzen. Für belastbare Zahlen die volle Messung nehmen, nicht `kurz`.
- Ergebnis: `ergebnis/messung-….md` und `.json`. Bitte beide nach `/mnt/project-files/footmen/leistung/webgpu/ergebnis/` legen.
- Danach `node messen.mjs bilder`: Bildpaare in 3840x2160 (nah 8 m, normal 13,5 m, fern 48 m) und acht Bilder in Folge.

## Was gemessen wird

| Fassung | Bedeutung |
|---|---|
| gl | WebGL 2 wie im Spiel, mit den Originalmodulen |
| gpu | WebGPU, Stoffe und Nachbearbeitung Zeile für Zeile umgeschrieben |
| gpub | wie gpu, die feste Arena zusätzlich als vorbereitetes Bündel von Zeichenaufrufen |
| gpu-gl2 | derselbe neue Code über den Rückfall auf WebGL 2 |

Szene: Arena mit vier Ecken (Menschen, Orcs), zwölf Kasernen, 150 Fußsoldaten im Kampf, Schatten jedes zweite Bild, volle Nachbearbeitung, feste Auflösung, Kamera 50 Grad. Alle Fassungen zeichnen dieselbe Bildfolge.

Größen: 320x180 zeigt fast nur den festen Anteil, dazu 1920x1080, 2918x1642 (4K bei 0,76) und 3840x2160. Durch die vier Größen legt das Skript eine Gerade: fester Anteil in ms und ms je Million Bildpunkte. Genau diese beiden Zahlen beantworten die Frage.

„ms je Bild“ ist die Gesamtzeit bis zum letzten wirklich fertigen Bild, geteilt durch die Zahl der Bilder, höchstens drei Bilder gleichzeitig unterwegs. „ms Karte“ kommt von der Uhr der Grafikkarte (eigener Lauf mit 60 Bildern) und umfasst bei WebGPU die Spanne vom ersten bis zum letzten Durchgang.

## Geprüft, in der Cloud ohne Grafikkarte

- WebGPU und WebGL 2 zeigen dieselbe Szene. Mittlere Abweichung bei 640x360: normal 1,2, fern 2,9, Menschenecke 1,3, Orcecke 0,9 von 255 Stufen. Sie sitzt an Kanten und in feinen Streifen auf dem Boden der Fernsicht.
- Fehlt WebGPU, schaltet three.js von selbst auf WebGL 2 um. Das Bild weicht dann 0,2 von 255 Stufen vom Original ab.
- Mit den nachgestellten Sicherheitsregeln der Artefaktseite (`FW_CSP=1`) laufen gl, gpu und gpub.
- Bei gpub zählen Aufrufe und Dreiecke nur, was außerhalb des Bündels liegt.
- Zeiten der Software-Darstellung sagen über die echte Karte nichts aus.

- Das abgelegte Paket wurde frisch entpackt und mit dem Messbefehl durchgespielt (nur Größe 320x180).

- Auf der echten Artefaktseite läuft WebGPU: Die private Probe meldet im Chrome auf dem PC den Adapter "amd rdna-1", die Uhr der Grafikkarte ist verfügbar (vom PC über die Koordination gemeldet, 24.12.2026).

Der ganze Spielaufbau lief auf der Artefaktseite noch nicht.

## Nicht in der Szene (auf beiden Seiten gleich)

Zauber und ihre Lichter, Spuren und Pfützen (`umwelt/`), Himmel, Lebensbalken, Elfen und Untote, die übrigen Einheitenarten. Der Umbau `arena/schnell.js` ist ebenfalls nicht enthalten. Er senkt die Kosten je Bildpunkt in WebGL 2.

## Was bei einem Umstieg umzuschreiben wäre

`onBeforeCompile`, `ShaderMaterial` und EffectComposer laufen auf dem WebGPU-Zeichner nicht.

| Datei | Eigene Stoffe | Im Test schon erledigt |
|---|---|---|
| arena/arena-modul.js | 1 Umbaufunktion für etwa 37 Stoffe, 9 ShaderMaterials, Nachbearbeitung | ja, außer Elfen und Untoten |
| materials.js (Figuren) | 3 | ja |
| arena/index.js (Himmel) | 1 | nein |
| buildings.js | 4 und 2 Umbauten | nein |
| overlay.js | 2 | nein |
| post.js (Menü, ohne Arena) | 5 Durchgänge | nein |
| umwelt/ | 5 und 2 Umbauten | nein |
| vfx/core.js (alle Zauber) | 1 | nein |
| view.js, lighting.js, world/ | 3, 1, 1 und 1 | nein |

`werkzeug/bauen.mjs` erzeugt `gpu/formeln.js` und `gpu/arena.js` aus dem Spielcode, die Formeln werden also nicht von Hand übertragen. Aufruf aus einem Ordner mit installiertem `three@0.188.0`: `node werkzeug/bauen.mjs <quellstand> gpu`.

## Sicherer Rückfall

1. Beim Start `navigator.gpu.requestAdapter()` fragen. Ohne Antwort nimmt `WebGPURenderer` selbst WebGL 2 mit demselben Stoffcode (`gpu-gl2`). Zwei getrennte Stoffsätze sind nicht nötig.
2. Eine Einstellung „WebGL 2 erzwingen“ (`forceWebGL: true`) für Karten mit fehlerhaften Treibern.
3. Geht das Gerät verloren (`device.lost`), die Seite einmal mit WebGL 2 neu starten und das im Browser merken. Das ist hier beschrieben, aber nicht gebaut.
4. Vor einem Umstieg muss `gpu-gl2` auf dem PC ungefähr so schnell sein wie `gl`, sonst verlieren alle ohne WebGPU.

## Fallen

- `fenceSync` meldet sich in Chrome zu früh; das Paket liest deshalb zum Warten einen Bildpunkt zurück.
- Punkte sind in WebGPU immer 1 Bildpunkt groß, Staub und Funken sind deshalb kleine Vierecke.
- Ein Bündel (`BundleGroup`) schaltet das Weglassen unsichtbarer Teile ab.
- `kant` und `moos` in arena-modul.js ändern die Farbe erst, nachdem three.js r188 sie an die Beleuchtung übergeben hat. Nach dem Quelltext haben sie im heutigen Spiel keine Wirkung (nicht am Bild geprüft). Im neuen Code fehlen sie, die Bilder stimmen trotzdem überein.
