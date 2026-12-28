# The Anvil of Noon (Greentusk), graue Probefassung
Stand 24.12.2026, geprüft auf quellstand-8 mit flut.patch (Stand 02:15) auf quellstand-8-zwischen, quellstand-9 und quellstand-10 (enthält die Flut schon). Paulo hat diese Karte als erste gewählt. Vorlage: ../heimat/2-orcs-amboss-c.png, Plan: ../heimat/bauplan.md.

## Einbau (im Hauptordner des Spiels)
1. `neu/` über das Spiel kopieren (hammer.js, amboss.js, karte-amboss.js).
2. `python3 einbau.py` (Regel in sim.js), `python3 einbau_bild.py` (Arena, Ansicht, main.js, Meldungen beider Oberflächen). `python3 einbau_karte.py` (kleine Karte beider Oberflächen). Alle prüfen jede Stelle; passt eine nicht, schreiben sie nichts.
3. Aufruf: `index.html?karte=amboss`. Fest an: `match.hammer.an: true` in data/browser_tuning.json. Ohne beides bleibt das Spiel, wie es ist (tests/sim: alle bestanden).

## Regel (js/sim/hammer.js)
Erster Schlag nach 180 s, dann alle 180 s. 12 s Warnung mit wachsendem Schatten. Der Schlag tötet Soldaten bis 13 m, Helden verlieren 60 % ihres Höchstlebens. Danach Sterneisen: Das erste Team, das die Mitte hält, bekommt 40 s lang 1,5-fachen Schaden. 14 s nach dem Schlag schwenken Amboss und Brücken eine Stellung weiter.

Gemessen mit Computergegnern, 96 Partien je Zeile, 3 je Team, vier alte Völker:
| Fassung | Dauer | erste Kaserne | Tote je Schlag | Siege Untote |
|---|---|---|---|---|
| Sonnenuhr (heute) | 18,9 min | 8,1 min | | 23 % |
| Amboss, Brücken stehen fest | 20,8 bis 21,2 min | 10,9 bis 11,4 min | 6,6 bis 14,6 | 42 bis 43 % |
| **Amboss, Brücken schwenken (gilt)** | **18,6 min** | **8,2 min** | **3,2** | **26 %** |

Ecken in der geltenden Fassung 20 bis 31 %, Streuung je Wert 3 bis 5 Punkte. Mehr Tote je Schlag: `vorsicht: -1.0` ergibt 6,9 (18,8 min, Untote 33 %).

## Bild (js/render/arena/amboss.js)
Ersetzt nur die Mitte: quadratische Eisenbahn mit Horn und Breitende, Taille und Fuß, Schlackesee, Hammer (schwingt um das ferne Stielende im Norden), Schlagschatten und Gefahrenkante im Bodenstoff, Druckwelle, glühende Risse, Funken, Staub, Sterneisen auf dem Mittelblock. Das Bild hängt nur an sim.time und sim.hammer. Maße in `MASS`. Alles entsteht beim Laden.
Arme, Geländer, Fackeln, Wege und Ecken sind die vorhandenen Teile, die Arme mit grauem Stoff. Ausgeblendet: Boden, Becken und Nadel der Sonnenuhr, Banner, Gras auf den Armen, Felssockel in der Mitte, Dunst in der Schlucht.

## Was die Malfassung übernehmen soll
1. Stoffe in `M` (bahn, eisen, arm, hammer, holz, stern) durch gemalte ersetzen. Die Rechnung für Schatten, Kante und Hitze in `bahn` behalten.
2. Hammerkopf und Amboss mit Dellen, Fasen und Schmiedespuren. Der Kopf ist jetzt ein glattes Achteck.
3. Riesenketten nach dem Gemälde. Beim Schlag springen sie, danach schwenkt der Amboss.
4. Der Dunst an den Felswänden ist noch kühl blau (FOG in arena-modul.js), hier gehört heißer Rauch hin.
5. Horn und Breitende bleiben tiefer und dunkler als die Bahn, sonst wirken sie begehbar. Nichts darf als Rad lesbar sein, darum ist die Bahn quadratisch.
6. Minikarte: erledigt (karte-amboss.js).
7. Figuren im Schatten werden noch nicht dunkler. Ton für Warnung, Schlag und Sterneisen fehlt. Meldungen stehen seit 02:25 in sprache/ (de.js, en.js); in BUFFS (ui/texts.js) fehlt noch der Eintrag sterneisen.

## Geschwindigkeit auf dem PC (RX 5700 XT, 4K bei 0,76, messung-pc/amboss-messung.txt)
Grau 10,6 bis 13,3 ms, Sonnenuhr 12,6 bis 14,0 ms, gemalte Fassung 13,2 bis 18,3 ms im ersten und 13,2 bis 17,1 ms im zweiten Durchgang. Die graue Karte ist also billiger als die Sonnenuhr. Die gemalte ist rund 2 bis 3 ms teurer als die graue und lag im ersten Durchgang beim Aufprall (18,3) und im zweiten im Schatten (17,1) über der Grenze von 16,7 ms.

## Offen
- Hammer und Flut laufen zusammen: 24 Partien auf quellstand-8, Flut in 18 davon, keine Fehler. Während der Flut wartet der Hammer. Erst flut.patch, dann die drei Einbau-Skripte.
- Die neuen Völker sind auf dieser Karte nicht gemessen.
