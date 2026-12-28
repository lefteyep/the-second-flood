# Arena, Boden und Pflanzen schneller zeichnen, Stufe 3

Grundlage: **quellstand-28-zwischen**. Im Spielordner (`game/`): `patch -p1 < arena-3.patch`, dann `assets/arena/*_k.webp` nach `game/assets/arena/` legen (neun Bilder, 2,8 MB).
Berührt: `render/arena/arena-modul.js`, `schnell.js`, `falke.js`, `render/overlay.js`, `render/umwelt/teilchen.js`, neu `render/arena/sicht.js`. Schatten und Licht (`lichtsparen.js`) sind unberührt.

**Zusammen mit `figuren-licht`** (Thread „Improve lighting and shadows on models“): erst diesen Patch, dann statt deren Datei `figuren-licht-auf-stufe-3.patch` von hier (gleicher Inhalt, an zwei Stellen angepasst). Stand deren Datei: 24.12., 14:59 UTC. Im Bild geprüft: sechs Blicke gegen den Lichtpatch allein, Mittel höchstens 0,02 von 255, keine Shaderfehler.

## Was sich ändert
| Schalter | Was |
| --- | --- |
| `sicht` | Steine, Felsen, Geländer, Ketten und Rasen stehen in Netzen, die sich über große Flächen ziehen. Bisher wurde jedes Netz ganz gezeichnet, sobald eine Ecke im Bild war. Jetzt nur die Stücke im Bild (Kugel je Stück oder je 8-m-Zelle, 0,4 m Luft). Schatten und Heimatkarten lesen weiter die unveränderten Netze. |
| `karten` | Erdmaske, Eckenschatten und Feuerschein des Bodens liegen in einem Bild statt in dreien. Feuchte und Feuerbild der Mitte werden einmal statt mehrfach gelesen, die Körner der Erde nur dort, wo Erde liegt (ein Fünftel des Bodens). |
| `dunst` | Rauschen des Schluchtdunstes auf Fels je Eckpunkt statt je Bildpunkt. |
| `muster` | Gemaltes Muster der Randfelsen und Basaltsäulen nur aus den Richtungen, die zählen, statt immer aus dreien. |
| `flecken` | Schattenfleck unter Figuren ohne Winkel- und Ringrechnung, 6 % weniger Fläche. |
| `nebel` | Hofnebel als Achteck statt Viereck, ein Viertel weniger leere Fläche. |

`?schnell=aus` alles alt, `?schnell=alt` nur Stufe 2, `?schnell=-sicht` alles ohne diesen Teil, `?schnell=messen` alles an und im Spiel umschaltbar.

## Gezählt (Cloud, ohne Grafikkarte, 4 Völker, etwa 150 Einheiten, mit Schatten und Figuren)
| Karte, Blick | Zeichenaufrufe vorher | nachher | Dreiecke vorher | nachher |
| --- | --- | --- | --- | --- |
| Sonnenuhr nah, 11 m | 236 | 132 | 2,45 Mio | 1,75 Mio |
| Sonnenuhr Spiel, 20 m | 269 | 177 | 3,14 Mio | 2,47 Mio |
| Sonnenuhr Mitte, 30 m | 333 | 222 | 4,02 Mio | 3,27 Mio |
| Sonnenuhr weit | 422 | 308 | 3,64 Mio | 3,29 Mio |
| Hof Menschen | 118 | 93 | 1,11 Mio | 0,67 Mio |
| Hof Elfen | 212 | 113 | 1,31 Mio | 0,43 Mio |
| Brücke | 228 | 185 | 1,34 Mio | 0,63 Mio |
| Amboss Spiel / Mitte | 232 / 283 | 122 / 163 | 3,08 / 3,85 Mio | 2,34 / 3,06 Mio |
| Glocke Spiel / Mitte | 235 / 298 | 95 / 135 | 3,31 / 3,93 Mio | 1,95 / 2,98 Mio |
| Falke Spiel / Mitte | 165 / 200 | 71 / 76 | 2,94 / 3,59 Mio | 2,33 / 2,88 Mio |
| Hafen, Hirsch, Kiefer, Ochse | 49 bis 65 | 42 bis 63 | | fast gleich |

Die letzten vier Karten haben kaum Felsnetze der Sonnenuhr, dort bringt `sicht` fast nichts. Die Prüfung selbst kostet den Prozessor in der Cloud im Mittel 0,3 ms je Bild bei fahrender Kamera; die gesparten Aufrufe stehen dagegen. Ob das unter dem Strich gewinnt, zeigt nur der PC.

**Erwartung:** Am PC kostet die ganze Arena laut Messung vom 24.12. (Stand 27) noch 1,9 bis 2,3 ms von 7,4 bis 8,4. Mehr als ein Teil davon kann dieser Patch nicht sparen. Zeit auf der RX 5700 XT: **noch nicht gemessen.**

## Messen am PC
Seite mit `?schnell=messen` öffnen (4K, High), `messen.js` in die Konsole, `await arenaMessen()`; für eine Heimatkarte `await arenaMessen({ karte: 'glocke' })`. Schaltet `sicht`, `karten`, `dunst`, `muster`, alle zusammen und die ganze Arena je Blick sechsmal abwechselnd aus und an, bei innerer Auflösung 1,0 und 0,76. Ergebnis: Tabelle in der Konsole und `arenaErgebnis`. `flecken` und `nebel` werden beim Laden gebaut und lassen sich nur über die Adresse trennen (`?schnell=-flecken,-nebel`). Das Skript läuft in der gebauten Fassung mit den Sicherheitsregeln der Seite durch; die Zeiten selbst konnte ich ohne Grafikkarte nicht prüfen.
Ist `sicht` langsamer: einfach weglassen, die anderen Teile hängen nicht daran.

## Nach dem Messen
Die alten Bilder `ao_*`, `gl_*`, `land_*_m` (13 Stück, 0,6 MB) lädt das Spiel nur noch mit `?schnell=aus`, `-karten` oder `messen`. Wird der Schalter nicht mehr gebraucht, können sie aus der veröffentlichten Fassung.

## Bildvergleich
`bilder/`: 3840x2160, innere Auflösung 1,0, gleicher Startwert und Zeitpunkt: nah, Spiel, weit, je Ecke ein Blick, dazu drei Ausschnitte in Originalgröße. Mittlere Abweichung 0,00 bis 0,02 von 255, ganz weit 0,10 (dort 0,02 % der Bildpunkte über 8, im Dunst der Schlucht). **Ein Unterschied ist nicht zu sehen.**
- `sicht` allein: 14 Kamerastellungen, kein einziger Bildpunkt anders.
- Sieben Heimatkarten in je vier Blicken (1600x900): Felsen und Boden gleich, Reste nur bei Figuren und Funken, die zwischen den zwei Aufnahmen weiterlaufen.
- Niedrige Qualität, zweites Spiel ohne Neuladen und die gebaute Fassung laufen ohne Shaderfehler.
- Gepackt (BC7) weichen die neuen Bodenbilder im Mittel höchstens 0,5 von 255 ab, 0,14 % der Punkte über 8.
- Nicht gemacht: acht Bilder in Folge. Über die Zeit ändert sich nur der Dunst (`dunst`), mit derselben Formel wie vorher. Eine ganze Szene mit gepackten Bildern war in der Cloud zu langsam, auch mit Stand 28.
- Drehende Brücke (sechs Bilder) und sieben Kamerasprünge, `sicht` an gegen aus gleich nach einem einzigen Schritt: Von Brücke, Geländer und Fels fehlt nichts. Anders sind nur Figuren, die gerade ihre Feinheitsstufe wechseln. Bilder in `bilder/nachgeprueft/`.
- Seit der ersten Ablage bringt `sicht.js` die Lagen vor der Prüfung auf den Stand des Bildes (three.js macht das sonst erst beim Zeichnen). Das ist Vorsorge für schnelle Fahrten und kostet nichts zusätzlich, weil three.js es dafür auslässt.
