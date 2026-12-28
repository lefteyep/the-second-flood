# Tideshell, Bronzehorn, Dunefang spielbar (sichtbare Seite und Regeln)
Stand 24.12.2026, passt auf **quellstand-13** (enthält regeln/browser-patch/voelker-10.patch schon, also nicht noch einmal anwenden).

## Einbauen
Im Ordner des Quellstands: `git apply voelker-sichtbar-13.patch`, danach `tar xf voelker-dateien.tar`.
Geprüft an einem frisch entpackten quellstand-13: Ergebnis gleich meiner Arbeitskopie.

## Schalter
`"neueVoelker": false` oben in game/data/browser_tuning.json. Aus: Auswahl zeigt nur die alten Völker, keine Bild-, Figuren- oder Gebäudedatei der neuen wird geladen. tools/dist.mjs lässt ihre Dateien (rund 95 MB) dann ganz weg. Zum Testen aus dem Quellstand: `index.html?voelker=neu`.

## Wo etwas liegt
- Platzhalter: js/render/ersatz.js. Echte Figur einbauen: `assets/units/<Einheit>.glb` + `.json` hinlegen, Zeile in ERSATZ löschen. Zweiseitige Tücher und Fell brauchen `"doppelseitig": true` in der .json.
- Kaserne: assets/buildings/index.json, `"platzhalter": true` nur noch bei Dunefang.
- Volkstasten T und C: js/input.js, js/ui/hud.js, Texte SONDERTEXT in js/ui/texts.js. Zaubereffekte: js/render/vfx/voelker.js.
- Beide Sprachen vollständig in js/texte (779 Texte, 0 fehlen).
- js/sim ist die Fassung des Regel-Threads; einzige Zutat: `ready2` wird aus sonder.js mit zurückgegeben (nur zum Ablesen).
- Bilder prüfen: tools/voelkerschau.mjs (Aufstellung), tools/voelkerwahl.mjs (Auswahl). `NEU=1 node tests/net/real.mjs 4 14` spielt online mit den neuen Völkern.

## Geprüft
- 39 Regeltests und tests/net/run.mjs bestanden.
- Online: 4 Spieler 14 Minuten, 6 Spieler 12 Minuten mit Absturz, neue Völker und zufällige Volksbefehle: auf allen Rechnern gleich.
- Zwei ganze Partien mit Darstellung (1 und 3 Spieler je Ecke), alle Völker, Computer nutzt Lager, Ansturm, Flut, Schildwall und Beute: keine Fehler, keine fehlende Figur.
- Schalter aus gegen quellstand-13: Völkerauswahl Bildpunkt für Bildpunkt gleich, Partie Menschen/Orcs über 5 Minuten Schritt für Schritt gleich.

## Nicht geprüft oder offen
- Zeit pro Bild auf dem PC (hier keine Grafikkarte). 116 bis 126 Zeichenaufrufe zum Partieende.
- In einer der zwei Partien wurde ein Shader erst im Spiel gebaut (100 auf 101), Ursache nicht gesucht; kann einmal kurz haken.
- Der Entwurf js/ui2 (`?ui=neu`) kennt die Volkstasten nicht. Die Karte unten links zeigt für die neuen Ecken noch das Bild der Menschen-Ecke.
- Untote haben im Quellstand weiter keine Figuren.
- Was an Bildern und Figuren fehlt: MISSING-ARTWORK.md

## Nachtrag 24.12.2026: neuere Teile, die dieses Paket überholen
Dieses Paket nicht noch einmal über einen neueren Stand legen. Danach gelten:
- Kaserne der Tideshell: modelle/tideshell-kaserne-2/ (ersetzt die GLB-Fassung)
- Kaserne der Dunefang: modelle/duenenfang-kaserne/ (ersetzt den Platzhalter)
- Böden und Ecken: modelle/probe-arena/ecken-neue-voelker/
- Zauber: zauber/voelker/
- Regelwerte: regeln/browser-patch/regelpaket-14.patch
- Kleine Karte: voelker-sichtbar/kleine-karte/
