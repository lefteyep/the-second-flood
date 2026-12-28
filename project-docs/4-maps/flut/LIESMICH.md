# Die zweite Flut: Paket für das Browser-Spiel (24.12.2026)
**Altes Aussehen. Für das Spiel gilt jetzt `fuer-0.8/` (passend zu quellstand-21).** Regeln, Zahlen und Klänge unten gelten weiter.
Gilt für `browser/quellstand-9-zwischen.tar.gz`. Der Patch geht dort ohne Reste durch, die 20 Prüfungen in tests/sim/sim.test.mjs laufen danach durch, Standbilder der ganzen Flut sind geprüft. Deutsche und englische Texte sind drin. Die Zahlen zur Häufigkeit wurden auf quellstand-7 mit den drei Regeln gemessen.

1. Im Hauptordner: `patch -p1 < flut.patch`
2. `neu/game/` über `game/` kopieren (neun Klänge, davon sechs vom Ton-Thread aus CC0-Aufnahmen, Quellen in tools/audio/quellen/flut.json).
3. Die Einträge aus `neu/manifest-zusatz.json` in `game/assets/audio/manifest.json` unter `sfx` einfügen.
4. Nichts an den Figuren tun: Die Dateien von HE_Captain, HU_Footman und OR_Warrior in quellstand-9-zwischen haben die Bewegungen Staunen, Panik, Standhalten und Fortgespült schon. Die älteren Dateien aus `modelle/bewegungen/flut/spiel/` nicht mehr darüber kopieren.

**Schalter:** `match.flut.an` in `game/data/browser_tuning.json`. Falsch oder Eintrag weg: keine Flut. `chance` 0.11 heißt etwa eine von 15 Partien.
**Ansehen:** `index.html?flut=60` lässt die Zeichen nach 60 Sekunden beginnen (nur gegen Computer).
**Online:** Ob und wann die Flut kommt, folgt aus dem Startwert der Partie. Online gibt es keinen Kamerafilm, nur gegen Computer.
**Ablauf in Sekunden:** 0 Zeichen, 18 Hörner, 32 Linie am Horizont, 45 Waffen sinken, 50 alle fliehen, 57 bis 67 läuft die Wand, 72 Wasser sinkt, 86 alle kommen zurück.
**Klänge neu rechnen:** `python tools/audio/flut.py` (Zeichen, Eis, Ablauf; überschreibt auch die anderen, danach `flut_echt.py`).
**Film rendern:** `node tools/flut-film.mjs <ordner> 0 1 960 540 "40-90"`

**Arena mit dem Stein an Ketten** (probe-arena/naechster-stand): nicht zusammen getestet, sie ist noch nicht im Spiel. Die Flut hängt nur an `arena.flut()` in render/arena/index.js, an Netzen mit „feuer“ oder „LaternenLicht“ im Namen und an der Schluchtgröße (16 bis 45 m). Zeigt der Einbau etwas Falsches, bitte melden.

**Gemessen auf der RX 5700 XT** (4K, Hoch, Schärfe 0,76, alte Figuren, je ein Lauf, messstand-flut-2, Schnitt in ms): Spiel davor 13,0, Welle kommt 15,5, Höhepunkt 13,0, überflutet 11,7, Ablauf 14,0. Grenze ist 16,7. Mit den großen neuen Figuren und auf quellstand-9-zwischen noch nicht gemessen.

**Stand 24.12., 02:50 UTC:** `flut.patch` enthält auch `kamm-und-gischt/` (Kamm mit Strähnen, zugeschnittene Gischt, günstigere Wasserfläche vom three.js-Thread). Jenen Patch nicht noch einmal einspielen.

**Nicht geprüft:** eine echte Online-Partie mit Flut, mittlere und niedrige Grafikstufe.
