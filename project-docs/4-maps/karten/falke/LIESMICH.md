# The Wings of Falkenmark (Steelcrown), gemalte Fassung
Stand 24.12.2026. Regel und Bild zusammen. Vorlage: ../heimat/1-menschen-schwingen-b.png. Bilder: bilder/uebersicht.jpg (Auftakt, gefaltet, offen, Hochschlagen), spielkamera.jpg, warnung.jpg, hochschlagen.jpg.

## Einbau (im Hauptordner des Spiels, nach Amboss, Hafen, Hirsch, Glocke, Kiefer)
1. `neu/` über das Spiel kopieren (sim/schwinge.js, render/arena/falke.js, falkenform.js, ui/karte-falke.js). Das Bild holt Muster aus hafen.js und hof.js.
2. `python3 einbau_regel.py`, `python3 einbau_bild.py`, `python3 einbau_karte.py`. Jedes prüft alle Stellen und schreibt nichts, wenn eine nicht passt.
3. Aufruf: `index.html?karte=falke`. Fest an: `match.schwinge.an: true` in data/browser_tuning.json. Ohne beides bleibt das Spiel bitgleich.

Geprüft auf quellstand-18-zwischen mit den fünf anderen Karten: alle Skripte eingebaut, tests/sim ohne Fehler, Prüfsumme ohne Karte nach 14.000 Takten gleich dem unveränderten Stand 18, im Bild gestartet ohne Shaderfehler. Nicht zusammen mit der Ochsen-Karte geprüft.

## Regel (js/sim/schwinge.js)
Mitte, Schlucht und drehende Brücke bleiben wie auf der Sonnenuhr. Ab 90 s, dann alle 180 s (also zwischen zwei Brückendrehungen) breitet der Stahlfalke 40 s lang die Schwingen aus:
- Die ganze Schlucht westlich und östlich der Mitte (|x| ab 13 m) wird begehbarer Boden, nur über Kopf und Schwanz bleibt sie offen. Heere kommen damit von der Seite in die Mitte und an der Brücke vorbei.
- Auf den Federn trägt Rückenwind: 1,2-faches Tempo.
- 6 s vorher ruft der Falke. 7 s vor dem Ende glühen und rasseln die Federn. Wer dann noch darauf steht, wird auf die Mitte oder den Rand geworfen: Soldaten verlieren 35 %, Helden 25 % des vollen Lebens.
- Computerheere gehen rechtzeitig, knapp und nicht alle gleichzeitig.

Computergegner, 3 je Team, vier alte Völker, Stand 18, Streuung je Volk 3 bis 5 Punkte:
| Fassung | Partien | Dauer | erste Kaserne | Elfen | Menschen | Orcs | Untote | Ecken |
|---|---|---|---|---|---|---|---|---|
| Sonnenuhr, gleiche Startwerte | 144 | 17,4 min | 8,3 | 31 | 32 | 18 | 19 | 22 bis 27 % |
| **Schwingen (gilt)** | 144 | **17,2** | **8,8** | **24** | **31** | **20** | **25** | 24 bis 27 % |

Je Partie öffnen sich die Schwingen knapp 6 Mal, etwa 7 Einheiten werden abgeworfen. Computergegner meiden das Hochschlagen also fast immer; gegen Menschen ist die Zahl unbekannt. Drei neue Völker nicht gemessen.
Falle: tools/sim/lab.mjs teilt gespeicherte Wege zwischen den Fassungen eines Plans; diese Karte braucht dort einen eigenen Schlüssel.

## Bild (js/render/arena/falke.js)
- Kopf (44.000 Dreiecke, 282 einzelne Stahlfedern) in der Schlucht im Norden, blickt auf das Feld. Bei gerader Brücke verdeckt der Nordarm den Schnabel, die Augen bleiben daneben sichtbar.
- Schwingen: viele gleich gerichtete Federn, geschindelt wie ein Dach. Kein Fächer, keine fünf Finger. Gefaltet liegen sie dunkel am Körper, offen bilden sie den Boden, am Ende stehen sie in 0,16 s auf und sinken zurück.
- Mitte aus Steinfedern statt Ringen und Speichen, aufrechte Stahlfeder statt Brunnen, blaue Banner an der Schluchtwand, Wolkenmeer darunter, tiefe Morgensonne.
- Eigener Auftakt (2,4 s länger), eigene kleine Karte mit Ruf, offen und Alarm, Meldungen deutsch und englisch.
- Teile zum Abschalten: kopf, schwingen, rumpf, wolken, boe.
- Ereignisse `{type:'schwinge', state}`: `'ruf'` (in: 6), `'auf'` (dauer: 40), `'rasseln'` (in: 7), `'schlag'`; dazu `{type:'schwingeWurf', id}` je abgeworfener Einheit.
- Form neu erzeugen: skripte/form.py; braucht kiefer_form_grundlage.py unter dem Namen form.py in einem eigenen Ordner, dessen Pfad als erstes Argument kommt.

## Offen
- Zeit bei 4K auf der RX 5700 XT: messen/falke-messen.js.
- Ton ist fertig: ton/volkston-19, die Karte muss nichts aufrufen. Flut bei offenen Schwingen ist mit Ton nicht geprüft.

## Nachtrag 24.12.: Feuerschalen am Rand
Alle acht Feuerschalen am Schluchtrand hatten Pfeiler und Schale verloren, nur Glut und Funken blieben am Boden. Pfeiler, Schale, Flamme und Banner bleiben jetzt stehen. Nur `neu/game/js/render/arena/falke.js` geändert, gegen Stand 25. Bild: `bilder/feuerschalen.jpg`.
