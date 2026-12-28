# Probestück der Arena (Mitte, Drehbrücke, Schlucht, Waldrand)

- `browser/`: fertige Seite, 15 MB, three.js 188. Start: beliebiger Webserver auf den Ordner.
- `unreal/`: feine Netze (`bausatz.glb`, `boden_*.glb`), `texturen/`, `aufstellung.json` (cm, Unreal-Achsen), `unreal_aufbau.py`.
- `skripte/`: alles zum Nachbauen (Blender als `bpy`). Pfade zeigen fest auf `/root/w`.
- `bilder/vergleich.jpg`: Artwork, bisher, neu.

## Methode
1. `ground.py`: Boden aus einzelnen Steinen (Höhe, Neigung, Kante, Riss, Fuge), daraus Farbe, Normalen, Höhe. `RUHE` und `DUNKEL` stellen Unruhe und Helligkeit ein.
2. `geo.py`: Steine und Felsen werden mit zufälligen Ebenen zugeschnitten und dann verwittert. Grob und fein kommen aus derselben Formel, deshalb passt eine Textur auf beide.
3. `scene.py`: Bausatz (57 Teile) und Aufstellung. Vorschau: `scene.py haupt 960 16`.
4. `bake.py`, danach `bakec.py`: Details in Texturen. `web.py licht` (Schattierung und Feuerschein, nach jeder Änderung der Aufstellung neu), danach `web.py netz` und `packen.py <Ordner der Seite>`.
5. `unreal.py`: Unreal-Paket.

## Maße
Aus regeln/ und shared/map.js: Scheibe 16 m, Schlucht bis 45 m, Arme 12 m breit. Alles in der Gruppe `dreh` dreht um die Mitte. Im Spiel 10 s Warnung und 8 s Drehung, auf der Probeseite ist die Warnung auf 4 s gekürzt.

## Licht und Kamera
Sonne, Neigung 52 Grad wie in `licht-probe/`. Bodenhelligkeit in der Spielansicht 0,33 (Artwork 02: 0,32), Streuung 0,077 (Artwork 0,109). Rot zu Blau im ganzen Bild 1,11 (Artwork 1,21). `PLATTEN` in `ground.py` stellt den Unterschied zwischen ganzen Steinen ein. In `T_disc_E` steht Rot für die Warnlinie, Grün für die Runen, Blau für feuchte Platten.

## Nicht geprüft
- Unreal: weder Einlesen noch `unreal_aufbau.py`. Die Werkstoffe müssen dort noch angelegt werden, Texturen heißen `T_<Werkstoff>_C` und so weiter. Die `_N`-Texturen von stein, fels und metall gelten nur für die leichten Browser-Netze; die feinen Netze brauchen sie nicht.
- Bildrate auf einer echten Grafikkarte. Je Bild etwa 5 Millionen Dreiecke einschließlich Schatten, rund 380 Zeichenaufrufe.
- Lauffähigkeit im echten Spiel; die Seite ist noch nicht mit dem Spiel verbunden.

## Fehlt noch gegenüber der Karte
Marktstände, Kasernen, rote Orc-Landschaft und Ecken der anderen Völker. Alle vier Ecken sind Kopien derselben Waldecke, alle Banner blau.

## Lichteffekte im Browser (arena.js, Knopf „Neues Licht“ schaltet alle ab)
Gemessen mit `skripte/mess.mjs`: gleiches Bild mit und ohne Effekt, mittlere Änderung in Spielnähe / Brückenansicht. Erste Einstellung, danach Strahlen am Boden zurückgenommen.
- Sonnenstrahlen im Dunst: 3,4 % / 5,4 %, stärkste Wirkung, vor allem in der Schlucht.
- Wolkenschatten: 1,2 % / 0,9 %. Eckenschatten: 0,6 % / 1,0 %. Kristallschein: 0,8 % / 0,1 %. Feuerlicht (6 Punktlichter): 0,6 % / 0,2 %, nahe am Feuer deutlich.
- Funken und Staub: erst unsichtbar, dann vergrößert und nicht neu gemessen.
- Zusätzliche Zeichenaufrufe: 5. Zeit auf echter Grafikkarte nicht gemessen; die Seite zeigt oben links Bilder pro Sekunde.
- Indirektes Licht ist nicht vorberechnet, nur Eckenschatten und Feuerschein der Böden.
- Figuren und Boden danach: Mittel 0,345 / 0,336, hellste Stellen 0,74 / 0,46.

## Tempo (23.12., Browser)
Schwere Teile sind in 20-Meter-Felder geteilt, gezeichnet wird nur, was Kamera oder Schatten brauchen. Dreiecke je Bild in Spielnähe mit Schatten: 5,2 auf 3,0 Millionen, Brücke 4,7 auf 3,4, Weit 5,4 auf 4,5. Zeichenaufrufe steigen dafür in Spielnähe von 434 auf 700. Das Bild bleibt gleich. Bildrate auf echter Karte offen.

## Einbau ins Browser-Spiel (arena-modul.js)

`browser/arena-modul.js` ist die ganze Arena ohne Seite, Kamera und Knöpfe. `browser/arena.js` ist die Probeseite und zeigt die Verwendung.
WebGLRenderer, three.js r188. Bild vor und nach dem Umbau zum Baustein: gleich (Abweichung 0).

    const arena = await ladeArena({ R: renderer, scene, basis: 'pfad/zu/a/', fortschritt: k => {} });
    arena.groesse(canvas.width, canvas.height, kamera.fov);   // nach jeder Größenänderung
    arena.winkel(ang); arena.warnung(0..1);                   // Brücke, Warnleuchten
    arena.bild(dt, kamera, { x, z, d });                      // zeichnet alles samt Figuren und Nachbearbeitung

- Drehrichtung und Nullstellung: `winkel(0)` = Arme in die Ecken (Stellung A, Start). Das Spiel zählt 0 als Himmelsrichtungen (Stellung B), also 45 Grad versetzt.
- Tonkurve und Farbraum macht die Arena selbst. `renderer.toneMapping` und `outputColorSpace` setzt sie passend, keine eigene Nachbearbeitung dahinter.
- Schalter: `arena.U.fx` (alle Raumeffekte), `arena.U.an` (x Ecken, y Strahlen, z Wolken, w Mitte), `arena.AN.feuer`, `arena.AN.funken`.
- Neue Lichter für Zauber: am Anfang fest anlegen und nur Stärke ändern, sonst übersetzt die Grafikkarte alle Stoffe neu.

## Stand „Der stehende Tag“ (Mitte und Morgen-Ecke)

Ersetzt weiter oben: Kristall, blaues Leuchten, Runenband, 64-m-Landschaft.
- Mitte: Bronzenadel 5,6 m, 16 Grad geneigt, acht Stundenmarken (leuchten bei `warnung`), vier Mulden: `arena.mulde(0..3, true, farbe, teamfarbe)`.
- Sonne schwenkt beim Drehen 45 Grad mit, abschaltbar mit `arena.AN.sonne = 0` vor der Drehung.
- Landschaft nach shared/map.js (Stand quellstand.tar.gz): Rand 80, Hügel wie `heightAt`, 56 Hindernisse, Randwege, Hof mit drei Kasernenplätzen. Dahinter Felskante.
- `ladeArena({ ecken: ['menschen', ...] })`, Reihenfolge der Teams Blau NW, Rot NO, Grün SO, Gelb SW. Es gibt `menschen` und `orcs` (Probeseite: Blau und Grün Menschen, Rot und Gelb Orcs; dort auch `?ecken=orcs,orcs,orcs,orcs`). Neues Volk: `land_<volk>_c/n.webp` (`ground.py land 4096 <volk>`), Bauten in `ecke.py`.
- `arena.baue('menschen_halle1')` = Kaserne der Menschen, Stufe 1, vorn = +z, Fuß bei y 0. `menschen_horst` = Falkenhorst, steht schon.
- `arena.baue('orcs_halle1')` = Kaserne der Orcs, Stufe 1, vorn = +z, Fuß bei y 0. `orcs_schmiede` = Schmiede, steht schon. Bauten eines Volks nur verfügbar, wenn das Volk in `ecken` vorkommt.
- Orc-Ecke gemessen: Hofboden 0,36 (Ziel 0,33, erlaubt 10 %). Kein Gras und Laub, nur tote Stämme; Schlacke liegt neben den Wegen.
- Banner sind neutral. Teamfarbe an den Kasernen fehlt noch.
- Boden Spielnähe 0,339, Figuren 0,337 im Mittel, Hof 0,336. Dreiecke: Spielnähe 2,6, Brücke 3,5, Weit 5,1 Millionen (mit den alten Probefiguren und zwölf Kasernen).
- Bildrate auf echter Grafikkarte weiter ungemessen.

## Oberflächen aus dem Schlachtbild (23.12.2026)
- `skripte/malspur.py` holt die Malspuren aus freien Bodenstellen in `bilder/v3/schlacht-sonnenuhr.png`, rechnet das Licht heraus und setzt sie nahtlos zusammen. `ground.py` (`gemalt`) legt je Stein einen anderen Ausschnitt auf, dazu helle Bruchkante und dunkle Fuge. `uebermalen.py` macht dasselbe mit den Texturen der Bauteile.
- Farbe: Stein warm im Licht, kühl nur im Schatten durch das Himmelslicht. Helligkeit bewusst bei 0,35.
- Hof gemessen: Orcs 0,35, Untote 0,35, Menschen 0,34.
- Neu: Volk `untote` (`untote_halle1`, `untote_kerze`), `arena.weg()` gibt alles wieder frei. Teile aus `baue()` haben keine eigenen Lichter.
- Becken mit schmalem Ring und vierkantige Nadel auf rundem Sockel entstehen im Modul, nicht mehr in `scene.py`.
- 4096er Böden mit `ground.py` immer nacheinander rechnen, zwei zugleich sprengen den Speicher.

## Gemalte Platten, neues Licht, Schichten (23.12.2026, 23:35 UTC)
- Boden: `skripte/ground.py` mit den gemalten Platten aus `bilder/v3/material/` (über `platten.py`). Je Stein anderer Ausschnitt und andere Lage; Höfe mischen zwei Größen und Drehungen gegen Wiederholung. `ablegen.py` dunkelt den Boden ab und stellt Mitte und Brücke kühler, Messing ausgenommen.
- Bausatz: `uebermalen.py` legt Pflasterstein, Fels, Stahl, Schlacke und Holz auf Mauern, Fels, Metall, Balken und Dächer.
- Aus dem Look-Paket übernommen: Sonne 8,6, Himmel 2,8, dunklere Schlucht, Farbton, dünne Kontur, matterer Figurenstahl. Zurücknehmen: `U.kontur.value = 0` (Linien), `U.ton.value = 0` (Farbton); vorgegeben sind .8 und 1.
- Kamera der Probe-Arena: 50 Grad (vorher 52).
- Gemessen in der Kampfansicht (noch bei 52 Grad): Boden 0,397, Figuren 0,338, Streuung 0,070 gegen 0,182. Der Boden bleibt also etwas heller als die Figuren im Mittel, aber viel ruhiger. Bildrate auf echter Grafikkarte: nicht gemessen.
- `schichten/` ist Vorrat und wird vom Modul noch NICHT geladen:
  - `disc|arm|land_<volk>_masken.webp`, gleiche UV wie die Farbkarte: R Kantenabrieb, G Schmutz in den Fugen, B Höhe (0,5 = mittlere Umgebung, 0 bis 1 entspricht 16 cm).
  - `abzieh_<riss0|riss1|pfuetze|moos|russ|bruch>.webp` mit Alpha, dazu `_n` als Normalen; `abzieh_pfuetze_glatt.webp`: weiß, wo Wasser steht (sehr kleine Rauheit). Vorschlag: Risse und Ruß bei den Orcs, Moos bei den Menschen, Pfützen in der Mitte und bei den Untoten.

## Ecke der Elfen (23.12.2026)
- `ladeArena({ ecken: [..., 'elfen', ...] })`. Neu: `land_elfen`, `bau_elfen.json`, `birke_*`, `kupfer`, `schnitt`, `elf1|2|3_c|n|x`.
- Kasernen: die fertigen Modelle aus `modelle/elfen/` (je rund 27.000 Dreiecke) in allen drei Stufen: `arena.baue('elfen_halle1'|'elfen_halle2'|'elfen_halle3', '#2f5fd0')`. Zweiter Wert = Teamfarbe. Ruine fehlt.
- Wahrzeichen: Birke (`elfen_birke`) mit rund 1.700 Blattbüscheln. Kleinteile: `elfen_laterne`, `elfen_haufen0|1`. Fallende Blätter ohne eigene Lichter.
- `elf<n>_x`: R Rauheit, G Metall, B unter 0,475 Teammaske (geteilt durch 0,45), über 0,5 Glut.
- Gemessen (neuer Stand): Höfe in der Sonne Menschen 0,42, Elfen 0,40, Untote 0,39, Orcs 0,39; Kampfansicht 2,62 Mio Dreiecke in 636 Aufrufen, Weitansicht 5,08 Mio in 1431. Bildrate auf echter Karte nicht gemessen.
- Bauen: `ecke_elfen.py texturen`, dann `ground.py land 4096 elfen`, `ablegen.py land_elfen`.

## Kleinere Steine, Teamfarben, Ausbaustufen, Ruinen (23.12.2026, 23:58 UTC)
- Bodensteine in Mitte, Brücken und Höfen etwa halb so breit und halb so lang (rund 0,5 x 0,65 m, nach Fläche ein Viertel). Fugen flach und in Steinfarbe, nur stellenweise tief. Pinselstriche und Abrieb laufen über die Fugen (`striche()` in ground.py). Ton kühler. Dateinamen, UV und Stoffnamen des Bodens sind unverändert; die Masken in schichten/ sind neu und passen nur zu diesem Boden.
- Graustufen, 50 Grad, Kampfansicht (Streuung geteilt durch Mittel): Boden 0,10 bis 0,14, Schlachtbild an zwei freien Stellen 0,16 und 0,19, Figuren 0,53 bis 0,64.
- `arena.baue('<volk>_halle1|2|3|ruine', '#teamfarbe')` für menschen, orcs, elfen, untote. Teile ohne eigene Lichter. Teamfarbe liegt auf Dachtüchern und Bannern (Stoffgruppe `team`, Textur a/team_x.webp: R Helligkeit, G Messing). Bei den Elfen wie bisher über elf1 bis elf3.
- Ruinen ansehen: Seite mit `?ruinen=1` öffnen. Bau: skripte/stufen.py, Elfenruine in ecke_elfen.py.

## Sonnennadel, Wasser, Zahnräder, Felsübergang (24.12.2026, 00:05 UTC)
- Nadel unten 1,05 m breit, 6,3 m lang, Messing (Stoff `messing`). Sockel im Becken höchstens 0,74 m Radius wie bisher, Becken unverändert.
- Wasser: Lichtnetz auf dem Grund, Glitzern, blauerer Himmel, alles gerechnet ohne zweite Kamera.
- Zahnräder: Stoffe `zahn` (Eisen) und `zahnHell` (Bronze) aus bilder/v3/material/schlacke-eisen, neue Texturen a/zahn_c und a/zahn_n (1024). Bronze, Quader und Zahnrad wiederholen ihre Textur jetzt; vorher wurden sie am Rand verschmiert.
- Fels hat nur noch einen Stoff `fels`; die Farbe kommt aus der Ecke und wird über etwa 14 m gemischt (`FELSTON`). Die Stoffe `fels_orcs`, `fels_untote`, `fels_elfen` gibt es nicht mehr.
- Probefigur ist der gemalte Fußsoldat, mittlere Stufe mit 30.000 Dreiecken (a/figur2.json, aus skripte/figklein.mjs).
- Gemessen: Kampf 3,22 Mio Dreiecke in 636 Aufrufen, Brücke 4,35 in 934, Weit 5,82 in 1438. Boden 0,41, Figuren 0,31. Zweimal laden und entladen: danach 2 Netze und 1 Textur übrig. Bildrate auf echter Karte nicht gemessen.
