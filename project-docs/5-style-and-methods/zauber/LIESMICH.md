# Zauber: gemalt und mit fester Kostengrenze
Stand 24.12.2026, 03:21 UTC. Neu: die Elfen (Silentwing) im Stil "Evening Court" (bilder/v5/elfen/entwuerfe/runde3-a-verfeinert.png): silberne Weide, schlanke Blätter, silberner Speer, kühles Abendlicht. Keine Eule, keine Motte. Die Simulation wird nicht berührt.
Zauber der drei neuen Völker: voelker/LIESMICH.md (Grundlage quellstand-15-zwischen).

## Einbauen: erst in 0.8, zusammen mit den neuen Elfen-Figuren (0.7 ist geschlossen)
Ordner `abendhof/`. Grundlage: browser/quellstand-10 plus regeln/browser-patch/voelker-10.patch (dort ist Maelis Heilerin). quellstand-10 enthält noch die vorige Fassung mit Eule.
1. `abendhof/neu/game/assets/fx/zauber.webp` über die alte Datei kopieren. Bild und Patch gehören zusammen, nie einzeln einbauen.
2. `patch -p1 < abendhof/abendhof-0.8.patch`.
Geprüft auf dieser Grundlage: Patch geht ohne Rest auf, js/sim unverändert, alle 39 Regeltests bestehen, Maelis Q und W im Kampf angesehen. Weide und Fernschuss in quellstand-10 ohne voelker-10 angesehen; Vorhang und Krone nur in quellstand-8.
abendhof/alt/: frühere Patches ohne Maelis' neue Zauber.
Neuer Stand 24.12., 04:25 UTC: abendhof-0.8.patch enthält Elfenzauber, Stab und Hand, neue Treffer. Geht auf quellstand-10 mit voelker-10, quellstand-12 und quellstand-13 auf. Wer die Fassung von 03:57 schon drin hat, spielt nur abendhof/treffer-2.patch ein (crowd.js, wucht/wucht.js, wucht/teilchen.js). Regeltests 40 von 40 und 27 von 27, js/sim unverändert.

Stab und Hand: render/crowd.js liest aus der .json der Figur
`"stab": {"joint": 20, "punkt": [-0.4052, 0.982, 0.670], "hand": {"joint": 13, "clips": ["attack3", "cast", "castw"]}}`
(Bauhaltung, Modellmeter, Y oben, Blick nach +Z; ohne punkt gilt der Knochen selbst). Maelis' Zauber und Schuss beginnen am Licht des Stabs, in den genannten Bewegungen an der offenen linken Hand. Ohne Eintrag gilt eine Schätzung. An der fertigen Figur noch zu prüfen.

Treffer (render/wucht/): kein runder Funkenstern mehr. Metall auf Metall: weißer Kern für etwa drei Bilder, dünne heiße Streifen fächern in Schlagrichtung auf (vom Schild zurück), fallen und springen einmal. Haut und Tuch: Staub, Fetzen in Teamfarbe, kurzer dunkelroter bis brauner Spritzer. Untote: Knochensplitter. Holz: Späne. Welche Figur wie oft Metall zeigt, steht in METALL, STUMPF, HOLZ und FLEISCH in wucht.js; neue Figuren dort eintragen. Leichte Treffer leuchten kurz auf Nachbarn (höchstens alle 0,09 s, nur bei Hoch), schwere Treffer haben etwa doppelt bis dreifach so viele Funken und mehr Licht.
Kosten, gleiche Schlacht über 30 Bilder: 92 statt 32 Teilchen, aber sehr dünn, Fläche 36 statt 33 m² bei etwa 243 m² Bild (geschätzt). Sechs große Zauber zugleich, Menschen und Orcs: Hoch 9,43 Bildschirme (vorher 8,67), Mittel 7,74, Niedrig 6,3. Zeit auf der echten Karte ist nicht gemessen.
Bild: bilder/nahkampf-vorher-nachher.jpg. Messung: messen/nahkampf.mjs und messen/schwere-treffer.mjs <quellordner> <zielname> <kamerahöhe>. Die Kamera mindestens 1,5 s vorher hinstellen: außerhalb des Bildes entstehen keine Treffereffekte.
`zauberbogen.py <ordner effekte> <ziel.webp>` baut den Bogen neu, Vorlagen: bilder/v3/effekte/ (neu: silentwing-licht.png, silentwing-weide.png). Vorige Fassung: alt/eule/ (nicht mehr einbauen).

## Regeln, die hier eingehalten sind
Keine Motten, Räder, Zahnkränze, Scheiben mit Speichen oder Strahlen, keine Handzeichen. Alle Zauberkreise, Heldenringe und Reichweitenringe sind stille Pinselringe; der Gefahrenrand ist ein glühender, ausgefranster Riss.

## Die zwölf großen Zauber
Falkensturm: zwei Flügel aus Stahlfedern. Himmelszorn: Riesenblitze im Wolkenring. Heilige Zuflucht: goldener Pinselring mit Stahlfedern. Erdspalter: gemalte Schlackeplatten brechen aus glühender Erde. Tanz der tausend Schnitte: rote Pinselhiebe. Aschesturm: Aschewirbel mit brüllendem Ahnengesicht.
Elfen: Herz des Waldes: große Silberweide hinter dem Helden, Weidenkranz am Boden, junge Weiden im Kreis. Mal der Jägerin (R): silberner Speer fällt aufs Ziel, danach schwebt eine silberne Weidenkrone, solange das Mal hält. Herbstschlaf: Vorhang aus Weidenzweigen. Fernschuss (Q): silberner Speer fliegt die Bahn entlang. Sunnive allein hat Pfeil und Speer. Maelis, Magierin und Heilerin mit Stab: Dämmersturm (Q): Lichtfaden vom Stab zum Ziel, dort winden sich Licht und Weidenblätter. Silberband (W): ein Band aus Mondlicht läuft vom Stab von einem geheilten Verbündeten zum nächsten (`points` im Ereignis), bei jedem ein Weidenkranz und ein Lichtfaden nach oben. Mondblende (E): ein paar Blätter kreisen still um sie. Herbstschlaf (R): Weidenvorhang. Treffer von Elfen sprühen silbern statt orange (`kalt` in wucht/). Totenzug, Lebendig begraben, Ruf der Gruft: wie bisher.
Untote bleiben Weiß mit Violett. Bilder: bilder/abendhof-elfenzauber.jpg.
Noch alt: Kennung HE_MothSeer, die Texte "Mottenmal"/"Mottenschwarm" in den Spieltexten und die braunen Blätter am Boden (umwelt/) gehören nicht zu diesem Paket.

## Kosten, schlimmster Fall
`node tools/zauberkosten.mjs high|medium|low` (mit VOLK=neu für Elfen und Untote): sechs große Zauber gleichzeitig auf einem Fleck, Kamera nah. "Fläche" = Summe aller durchsichtigen Flächen in ganzen Bildschirmen, ohne Verdeckung gerechnet, also Obergrenze. Nur Effekte und Treffer, ohne umwelt/ und die Geldzahlen.

| | Teilchen | Zeichenaufrufe | Fläche |
| --- | --- | --- | --- |
| 0.5 hoch | 432 | 11 | 20,6 |
| neu hoch | 462 | 9 | 8,3 |
| 0.5 mittel | 387 | 14 | 20,8 |
| neu mittel | 374 | 11 | 7,5 |
| neu niedrig | 269 | 12 | 6,1 |
| Elfen und Untote, 0.5 hoch | 303 | 8 | 17,5 |
| Elfen und Untote, neu hoch | 247 | 7 | 6,1 |
| Elfen und Untote, neu mittel / niedrig | 153 / 135 | 9 / 12 | 4,3 / 3,9 |
| Elfen und Untote, neu hoch, dreißig gleichzeitig | 707 | 9 | 11,9 |
| 0.5 hoch, dreißig Zauber gleichzeitig | 1666 | 14 | 101,8 |
| Stand 0.6.1, neu hoch (Menschen, Orcs / Elfen, Untote) | 492 / 271 | 11 / 7 | 8,3 / 5,9 |
| Abendhof, neu hoch (Menschen, Orcs / Elfen, Untote) | 518 / 209 | 11 / 6 | 8,3 / 5,6 |
| Silberband vierfach gleichzeitig, je 5 Geheilte, hoch | 431 | 14 | 1,6 |
| neu hoch, dreißig Zauber gleichzeitig | 1694 | 13 | 26,3 |

Die Werte schwanken je Lauf um etwa 10 %. Zeit auf einer Grafikkarte ist hier NICHT gemessen.

Gespart durch: Lichtscheiben am Boden entfallen (umwelt/ beleuchtet schon), dünne Ringe werden als Ring statt als volle Scheibe gezeichnet, leere Ränder von Staub, Hieben und Blitzen werden abgeschnitten, brennender Boden ohne teures Rauschen.
Grenzen (`Konto` in vfx/core.js), hoch / mittel / niedrig: große Rauch- und Wolkenlagen 8 / 4 / 2, Bodenzeichen 420 / 260 / 140 m², Staub 110 / 82 / 50 m², Hiebe 34 / 20 / 10. Ist die Grenze erreicht, fällt Neues weg. Ränder der Gefahrenflächen fallen nie weg. Keine neuen Lichter.
Mittel lässt außerdem die zweite Wolkenlage, die Hälfte der losen Federn und den zweiten Blitzstrahl weg.

## Grafikspeicher
Der Bogen hat dieselbe Größe wie bisher (1920 x 3520); quellstand-10 packt ihn beim Laden (kompakt.js).

Haldor, Batur und Varga: `dritte-helden/LIESMICH.md`
