# Kontaktschatten unter den Füßen

Weiche, dunkle Flecken direkt unter jedem Fuß, jeder Pfote und jedem Huf, für alle sieben Völker. Bild: `bilder/vorher-nachher.jpg`.

## Einbauen (im Ordner über `game/`, `patch -p1 < …`)
| Quelltext | Dateien |
| --- | --- |
| quellstand-29 mit Nachtrag 1 und 2, mit oder ohne `lichtkraft.patch` | `kontaktschatten.patch` |
| Zweig mit `paket-082b.patch` (084-b, 084-c) | `kontaktschatten-ohne-overlay.patch`, dann `overlay-082b.patch` |

Die erste Zeile ist auf beiden Ständen geprüft. Bei der zweiten ist nur `overlay-082b.patch` geprüft; `crowd.js` und `view.js` können dort von Hand nachzuziehen sein, weil mir der Zweig nicht vorlag. Der Zusammenbau dort ist nicht gelaufen.

## Wie es geht
- `render/standfuss.js` (neu) sucht beim Laden die Stellen, mit denen eine Figur im Stand den Boden berührt, und rechnet ihren Weg durch alle Bewegungen mit. Neue Figuren brauchen keine Handarbeit.
- `render/view.js` legt an jede Stelle einen Fleck. Er wird blasser, wenn der Fuß abhebt, ist im Sprung und im Fall weg, blendet beim Tod in 0,8 s aus und fehlt im Hafenstrom und in der großen Flut.
- `render/overlay.js`: neue Form 9 im vorhandenen Netz der Bodenringe. Kein eigener Zeichenaufruf, kein neues Programm, keine Textur.
- Schalter: `?ohnekontakt`, im laufenden Spiel `__fw.view.kontakt = false`.

## Geprüft (Cloud, ohne Grafikkarte)
- Alle 60 Figuren aus den Spieldaten mit Zahlen: Lage und Größe jedes Flecks im Stand. 59 von 59 Regel- und Reglertests.
- Gehen, Sprung, Tod, Hafenstrom, große Flut. Anzahl der Shader bleibt im Spiel gleich.
- Prozessor etwa 0,07 ms für 160 Figuren. Laden: zusammen etwa 0,19 s für 33 Figuren, in kleinen Stücken.
Gehen bis Flut, Shaderzahl und Zeiten stammen von kurz vor der letzten Änderung in `standfuss.js`; die betraf nur, welche Stellen als Fuß zählen.

## Abgenommen (Paulo, 24.12.2026)
Die Stärke (`.88` in overlay.js, Rand `.27` in view.js) bleibt genau so, nicht dunkler. Auswahlringe müssen über dem Schatten liegen: alle Bodenmarken sind ein Netz und werden in der Reihenfolge der `ground.add`-Aufrufe gezeichnet, deshalb die Zeile mit `crowd.recs.forEach(blob)` immer vor den Ringen lassen.

## Offen
- Zeit auf der Grafikkarte bei 4K (Ziel höchstens 0,1 ms), am besten mit `view.kontakt` an und aus im Wechsel. Rund 0,64 m² je Fleck.
- Windows und die gepackte Seite.
- In flachen Pfützen ist der Fleck noch zu sehen.
- `tests/render/check.mjs` (Browsertest) hat in der Cloud kein Ergebnis geliefert: zu langsam oder Speicher voll. Der Lauf mit `?ohnekontakt` wurde in über neun Minuten ebenfalls nicht fertig. Bitte auf einem Rechner mit Grafikkarte laufen lassen.
