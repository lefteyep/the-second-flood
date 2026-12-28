# Bronzehorn-Leute in 3D (Stand 2026-12-24, 08:30 UTC)

Handgebaut in Blender (bpy) nach den Modellblättern in bilder/v4/ember/paulo-entwuerfe/.

| Figur | Spieldatei | im Spiel | Dreiecke je Stufe (dazu 3.000 nur für Schatten) | Bewegungen |
|---|---|---|---|---|
| Häuptling | haeuptling/spiel/BH_Chief.glb | HE_Tarek | 137.527 / 64.000 / 32.000 / 14.000 / 7.000 | 17 |
| Heldin auf Ochse | heldin/spiel/HE_Nara.glb | HE_Nara | 247.055 / 120.000 / 67.999 / 33.999 / 17.000 / 8.000 | 29 |
| Reiter auf Ochse | reiter/spiel/BH_Rider_auf_Ochse.glb | BH_OxRider | 239.087 / 119.999 / 68.000 / 33.999 / 17.000 / 7.999 | 29 |
| Maskenkrieger | maskenkrieger/spiel/BH_MaskWarrior.glb | BH_MaskWarrior | 86.632 / 46.000 / 19.999 / 8.000 | 17 |
| Axtträger | axttraeger/spiel/BH_Axeman.glb | BH_Axeman | 83.362 / 46.000 / 20.000 / 8.000 | 17 |
| Bogenschütze | bogenschuetze/spiel/BH_HornArcher.glb | BH_HornArcher | 99.220 / 46.000 / 20.000 / 8.000 | 17 |
| Batur (dritter Held, 24.12. abends, Einzelheiten: batur/LIESMICH.md) | batur/spiel/HE_Batur.glb | HE_Batur | 134.370 / 63.999 / 31.995 / 13.996 / 6.999 | 17 |
| Bernsteinruferin | bernsteinruferin/spiel/BH_AmberCaller.glb | BH_AmberCaller | 91.291 / 45.999 / 20.000 / 8.000 | 17 |

Volle Modelle (je über 1 Mio. Dreiecke) in voll/. Bei Reiter und Heldin liegt dort die Person ohne Ochse. Der Ochse unter Nara ist reitochse/BH_Ox_ohne_Decke.glb (md5 705a1a53), unter dem Reiter BH_Ox.glb (md5 2621be37).
Jede Figur braucht die .json neben ihrer Spieldatei. Darin steht jetzt bei allen `doppelseitig: true`; ohne das zeigt das Spiel einseitige Teile von hinten nicht.
Bogenschütze: Pfeil fliegt bei 0,52 des Angriffs los. Der eigene Pfeil wartet danach 6 m unter dem Boden, den fliegenden zeichnet das Spiel. Die Sehne ist das Gelenk capeR.

## Ins Spiel bringen
`node tools/voelker.mjs <quelle.glb> game/assets/units/<Name>.glb` im Browser-Quellstand packt die Netze, ergänzt zwei grobe Stufen und misst fehlerMm neu. Namen und Längen der Bewegungen sind gleich geblieben, die .json dort passt weiter.
fehlerMm in den Lieferdateien ist die Abweichung aus stufen.mjs (Ruhehaltung); die Werte von voelker.mjs sind gemessen und gelten.
Geprüft in einer Kopie von Spielstand 17: 120 Figuren in der Arena (bilder/schlacht-*.jpg, Werkzeug skripte/bhschlacht.mjs). Nicht geprüft: Bildrate auf dem PC.

## Aufbau
- skripte/<figur>.py formt die Teile, <figur>_spiel.py enthält Skelett, Gewichte, Bewegungen, Stufen.
- `V=1.2 N=2 python3 <figur>.py [gruppe]` baut, `python3 spiel.py <figur>_spiel backen` rechnet Texturen (3 Minuten), `... locken` nur Haar und Pelz, `... glb|voll ziel.glb 2048` schreibt.
- farbe.py legt gemaltes Hell und Dunkel vom Modellblatt auf die Teile.
- reiter_glb.py setzt den Reiter auf moschusochse/reitochse/BH_Ox.glb (Gelenk 35).
- Haar in der Spieldatei braucht doppelt so breite Strähnen wie im vollen Modell, sonst scheint der Pelz durch.
- fertig.sh baut die leichten Stufen mit modelle/methode/stufen.mjs, packt die Figur ins Spiel und legt sie hier ab. Die Stufen von spiel.py selbst verlieren unter etwa 20.000 Dreiecken ganze Teile (Umhang, Fahne).
- kit.RMAX begrenzt die Größe eines Texturstücks; ohne das wird großer Faltenstoff verschmiert.
- Pelz: wolle.py malt die Locken des großen Modells flach in Farbe, Schatten und Relief der Grundfläche, darüber liegen wenige schmale Locken. Bernstein bekommt dort hellen Kern und dunklen Rand.
- Falle: die Pelzflächen waren nach innen gedreht. Im Studio fiel das nicht auf, im Spiel fehlten sie ganz und Haut und Gürtel schienen als dunkle Punkte durch. aussen() in spiel.py dreht solche Teile um.
- verdeckt.py lässt Haut und Stoff weg, die dicht unter dem Kragen liegen, das spart 8.000 bis 27.000 Dreiecke je Figur. stufen.mjs in skripte/ kann das lesen (HID=datei).
- blaetter.py macht gleichmäßig beleuchtete Vorlagenblätter zum Übermalen (blaetter-zum-uebermalen/), mit Maske und Kameradaten zum Zurücklegen der Farbe.
- Das Haar des Häuptlings kommt aus modelle/probe-gesicht/haeuptling-haar/ (haarteil() in spiel.py).

## Umrisse für die Spielkamera (24.12., vormittags)
- Axtträger: Kragen flacher, hinten kürzer, dunklere Wolle (WTON, GRUND, SCHMUTZ in axttraeger_spiel.py), zwei Lederriemen (geschirr() in axttraeger.py). Nara: Umhang endet am Sattel, Ochsenfell dunkler (OXDUNKEL in heldin_spiel.py), Beutel kleiner. Beides weicht von den gemalten Blättern ab.
- Die Fassungen davor (runder heller Kragen, langer Umhang) liegen mit ihren Skripten in frueher/.

## Gemalte Farbe (24.12., nachmittags)
- skripte/bemalt.py legt die gemalten Blätter (blaetter-zum-uebermalen/ergebnis/) direkt auf die fertigen .glb, ohne neues Backen, etwa 30 s je Figur. bemalen4.sh macht alle vier, danach fertig.sh. paare.py stellt Modell und Gemälde nebeneinander (bilder/gemalt-*.jpg).
- Bemalt: Axtträger, Nara mit Ochse, Bernsteinruferin, Hornbogenschütze, jeweils spiel/ und voll/. Der Ochse ist nur in der Spieldatei bemalt.
- Rotes Tuch bleibt Teamfarbe, vom Gemälde kommen dort nur Licht, Gewebe und Musterkanten. ENT hält die Wolle etwas kühler, weil die Spielsonne sie orange macht.
- Die Spieldateien davor liegen in frueher/vor-der-malerei/. Die Form ist unverändert.
- Zweite Runde: Die "Risse" im Mantel der Bernsteinruferin waren keine Risse. Zwei Falten teilten sich dieselbe Stelle im Farbbild; `uvfrei.py` findet solche Stellen und gibt ihnen eigenen Platz (danach `bemalt.py` mit FREI=1 NAH=61). Die Mähne des Ochsen lockt `locke.py` (nur Punkte verschoben, gleiche Dreieckszahl). Stand davor: `frueher/gemalt-1/`. Vergleich: `bilder/*-vorher-nachher.jpg`, `bilder/maehne-im-spiel.jpg`.
- Offen: einzelne graue Pünktchen in den Mantelfalten; Strähnen der Mähne gröber als im Gemälde; kleiner brauner Fleck am Rock des vollen Bogenschützen.

## Nara: dunkles Leder über dem Ochsenhals (24.12., etwa 21:00 UTC, nach Paulos Rückmeldung)
- Aus der Spielkamera war der helle Hals des Ochsen eine runde Kugel vor der Reiterin. Jetzt: dunkles Sattelvorderteil mit Halsriemen und Querriemen, Wolle darunter eingedrückt, dazwischen aufgebauscht, vier Helligkeiten statt einer.
- heldin/spiel/HE_Nara.glb ist die neue Quelle, heldin/fertig-gepackt/ die fertige Datei aus tools/voelker.mjs für game/assets/units/. Stand davor: frueher/nara-heller-hals/.
- 257.607 / 124.815 / 70.384 / 35.164 / 17.596 / 8.360 / 3.100 Dreiecke. Gelenke und Bewegungen gleich.
- skripte/nara_sattel.py arbeitet direkt auf der fertigen .glb (ohne neues Backen, etwa 1 Minute); Lederbild und Wolltöne liegen in der freien Ecke des Farbbilds (x 1216 bis 2044, y 0 bis 500).
- Geprüft in Standbildern in einer Kopie von Stand 29 mit Nachtrag 2: Stehen, Gehen, Rennen, Angriff, Zauber, Tod. Nicht geprüft: ganze Partie, PC.

## Nara, zweite Runde nach der Prüfung mit Gemini (24.12., etwa 22:00 UTC)
- Riemen liegen jetzt in der Wolle: dunkler Kontaktschatten am Rand, einzelne Wollspitzen über dem Leder, Leder und Nieten dunkler und rauer. Weicherer Übergang vom hellen Hals zur dunklen Flanke, dünnere Haarspitzen, weicher Schatten am Haaransatz.
- Wimpel nachgesehen: beim Warten, Gehen und Zaubern aufrecht, in Kampfhaltung, Rennen und Angriff mit der Lanze gesenkt. Nichts geändert.
- 261.215 / 127.559 / 71.824 / 35.908 / 17.996 / 8.360 / 3.100 Dreiecke, 17,8 MB. Gelenke, Bewegungen und HE_Nara.json gleich. Ersetzt die erste Sattelfassung (md5 fa21e2aa), die in frueher/nara-sattel-runde-1/ liegt.
- skripte/nara_sattel.py startet weiter von der Quelle vor dem Sattel (frueher/nara-heller-hals/HE_Nara.glb), nicht von der neuen Datei.
- Geprüft in Standbildern in einer Kopie von Stand 29: Stehen, Gehen, Angriff, Tod. Nicht geprüft: ganze Partie, PC. Am Haaransatz bleibt ganz nah noch eine sichtbare Kante der Haarform.

## Kleine Korrekturen nach der Gemini-Kritik (24.12., 22:30 UTC)
- Fertig abgelegt: `axttraeger/spiel/BH_Axeman.glb` (Muster cremefarben, Arme weniger hell), `bogenschuetze/spiel/BH_HornArcher.glb` (Muster cremefarben). Vorher: `frueher/vor-gemini/`.
- Seit 24.12., 23:30 UTC auch in `haeuptling/spiel/` und `maskenkrieger/spiel/` (Entscheidung des Koordinators, Paulo hat die Bilder noch nicht beurteilt; Zurück: `frueher/vor-gemini/`): `vorschlag-gemini/BH_Chief.glb` (Axt um 38 Grad gedreht, Hornspitzen dunkel, Muster wärmer), `vorschlag-gemini/BH_MaskWarrior.glb` (Maske etwa 18 % länger und weiter vorn, Augen und Nasenlöcher dunkel, Haar dunkler).
- Bewusst gelassen: Horngröße (Paulos Wunsch: breiter), Rückenmuster über zwei Stofflagen, Zöpfe. Die vollen Modelle (`voll/`) haben diese Änderungen noch nicht.
- `skripte/nach.py FIGUR rein.glb raus.glb` ändert das fertige Modell ohne neues Backen, danach `fertig.sh`. Spielbilder: `bh5.mjs`, Vergleichstafel: `gvn.py`. Bilder: `bilder/gemini-before-after.jpg`, `bilder/gemini-battle.jpg`.

## Ochsenreiter: wärmere Farben (24.12., etwa 22:45 UTC, nach der Prüfung mit Gemini)
- Hörner warmes Elfenbein, Stirnplatte warme Bronze, Kopf und Beine mit den gemalten Farben von Naras Ochse (gleicher Ochse, gleiche Stellen im Bild), Mütze, Kragen und Säume wärmeres, dunkleres Creme. Form, Dreiecke, Gelenke und Bewegungen unverändert.
- skripte/reiter_warm.py: `python3 reiter_warm.py alt.glb nara-vor-dem-sattel.glb neu.glb`, etwa 1 Minute, kein Backen. Quellen: frueher/ochsenreiter-graue-hoerner/BH_Rider_auf_Ochse.glb und frueher/nara-heller-hals/HE_Nara.glb.
- reiter/spiel/ ist die neue Quelle, reiter/fertig-gepackt/BH_OxRider.glb die fertige Datei für game/assets/units/. Stand davor: frueher/ochsenreiter-graue-hoerner/.
- Gelockte Wolle wie bei Nara probiert und verworfen: aus der Spielkamera wurde der Hals wieder eine helle, runde Kugel.
- Geprüft in Standbildern in einer Kopie von Stand 29: Stehen, Gehen, Angriff, Tod. Nicht geprüft: ganze Partie, PC.
