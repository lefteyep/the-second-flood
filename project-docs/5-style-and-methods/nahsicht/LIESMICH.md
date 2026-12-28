# Nahsicht: warme, tiefe Tore, scharfer Stein und Boden aus der Nähe, Sandschimmer (24.12.2026)

Einbau: `python3 einbau.py <Quellordner>`. Trägt 13 Schalter in `arena-modul.js` ein und kopiert die neuen Dateien. Geprüft auf Quellstand 29, auf 29 mit lichtkraft-nach-sparen und auf 29 mit paket-082b (die beiden Patches passten selbst nur teilweise auf 29, geprüft ist dort also Einfügen und Syntax, kein Spielbild). Fehlt eine Stelle, schreibt das Skript nichts und nennt sie. Danach wie immer `dist` und `enger.py`.

## Was sich ändert
- `render/arena/nah.js`: eine Kachel 512 x 512, beim Laden gerechnet (keine Datei, rund 1,4 MB auf der Karte). Körnung und Relief auf Kasernen, Felsen, Pflaster; blendet aus bei 9 bis 15 m (Bau) und 13 bis 24 m (Boden), die Spielansicht bleibt fast gleich
- Tore: hinter der dunklen Fläche liegt ein gerechneter Raum mit zwei Lampen (Steelcrown Stufe 3, Tideshell, Dunefang), Glut in der Greentusk-Schmiede, Kerzenwärme bei den Nightsworn. Kein echtes Licht. Die Flut löscht alles über `gluht`
- `render/arena/tore.js`: zusätzliche Flächen gegen Durchblicke am Dunefang-Bogen, hinter den Türen der Steelcrown 1 und 2, hinter dem Altar der Nightsworn. Das Tor der Tideshell war zugemauert und bekommt eine Öffnung. Greentusk ohne auffälligen Spalt; Silentwing und Bronzehorn werden zweiseitig gezeichnet, dort fällt kein Dreieck weg
- Bilder `*_c.webp` von sieben Kasernen und `tideshell_x.webp`: schwarze Risse und Fugen auf 42 % ihres Abstands zur Umgebung (`tools/risse.py`), jede Datei etwas kleiner als vorher
- Sand der Dunefang: warmer Schimmer und Rand, fest am Korn

## Schalter
`?ohnenah` beim Start; im Bild `__fw.view.arena.raw.U.nah.value = 0` oder `1` (dann auch keine Bildzugriffe). Niedrige Grafik: immer aus.

## Geprüft (Cloud, ohne Grafikkarte)
- Alle sieben anderen Karten und niedrige Grafik starten ohne kaputte Shader (`tools/kartentest.mjs`)
- Shaderzahl nach dem Laden gleich (133 vorher, 133 nach Fahrten nah und fern), höchstens 12 Bildfelder je Material (Grenze 16)
- Schwenk in Schritten von 2,6 mm: grelle Einzelpunkte je 1000 Bildpunkte nah 0,021 ohne, 0,023 mit; mittel 0,069 und 0,069 (`tools/nahpruef.mjs`)
- `python3 tools/loch.py bild.png`: jede Kaserne aus fünf Winkeln, Durchblicke rosa

## Offen
- **Zeit auf der RX 5700 XT nicht gemessen.** Bitte im selben Bild mit `U.nah.value` 0/1 abwechselnd messen: Spielansicht ganz herangezoomt (Boden formatfüllend) und ein Heldenauftritt. Kosten am ehesten beim Boden: zwei Zugriffe je Bildpunkt näher als 24 m, beim Sand drei
- Unter Windows nicht gestartet. Kein Zugriff auf Schattenbilder im Vertexshader
- Kasernenruinen bekommen Körnung und weichere Risse, aber keine neuen Flächen
