# Dunefang, Bronzehorn und Tideshell: Einheiten, Helden, Fähigkeiten

Stand 24.12.2026, 08:15 UTC. Werte und Regeln laufen im Browser-Spiel mit Computergegnern. Einbau: `browser-patch/regelpaket-17.patch` auf quellstand-18-zwischen. **Schalter:** `neueVoelker` in `game/data/browser_tuning.json`, steht auf `false`. Dann bleiben die drei Völker verborgen.

Einheitennamen, Heldennamen und Fähigkeitsnamen sind Vorschläge. Seit Regelpaket 24 hat jedes der drei Völker einen dritten Helden: **Haldor** (Tideshell), **Batur** (Bronzehorn) und **Varga** (Dunefang), siehe Ende der Datei. Paulo hat sie noch nicht beurteilt, `dritteHelden: false` nimmt sie heraus. Der frühere Ankermann heißt **Bram Haltfest** (HE_Anchor), seine Werte sind gleich.

Die Sonderregeln stehen in `../simulation/neue-voelker/ergebnisse.md`. Sie hängen jetzt fest am Volk: Bronzehorn hat Lagerochse und Ochsensturm, Tideshell hat Gezeiten und Schildwall, Dunefang die Beutejagd.

## Körpergrößen (seit Regelpaket 17)
Der Radius ist so breit wie die Figur in Stand 18, ohne ausgestreckte Waffen. Nahkämpfer mit größerem Körper reichen entsprechend weiter. Gültig sind die Werte in `browser_tuning.json` (`units`, `heroes`), sie gehen den Tabellen unten und `units.csv` vor. An Schlucht und Brücke hält die Mitte der größten Tiere 1,7 m Abstand vom Rand, die Brücke ist 12 m breit.

| Einheit | Radius |
| --- | --- |
| Harpunenkrabbe | 2,42 m |
| Kriegsmastodon | 2,20 m |
| Rammochse | 2,10 m |
| Widder der Silentwing, Kriegsbestie der Greentusk | 2,09 m |
| Krabbenreiter | 1,87 m |
| Moschusreiter, Eberreiter, Oger, Gruftkoloss | 1,25 m |
| Nara | 1,4 m |
| Varga | 1,05 m |
| Ritter, Hirschreiter, Gorrak | 1,16 m |
| Rauk, Hadrek | 1,10 m |
| Tarek, Hekka | 1,04 m |
| Wolfsklinge | 0,97 m |
| Orc-Krieger 0,88, Berserker 0,86, übrige Helden | 0,83 m |
| Hyänenkrieger | 0,78 m |
| Alle übrigen Soldaten | 0,66 bis 0,75 m |

Neue oder größere Figuren brauchen einen passenden Radius, sonst stehen sie sichtbar in ihren Nachbarn. Bitte Länge und Breite an den Regel-Thread schicken. Der **Rammochse** ist der Belagerer. Er trägt kein Zelt, sonst verwechselt man ihn mit dem Lagerochsen.

## Neue Effektarten für die Darstellung
- `leap` (Rauk R, Ende von Hekka R): Sprung zum Ziel, der Held fliegt über `u.dash.fly`. Bei der Landung kommt ein zweites `effect` mit Ort und Umkreis. Erst dort trifft es.
- `stamp` (Nara R, Hekka R): mehrere Schläge um den Helden, je Schlag ein `effect`.

## Dunefang

| Stufe | Einheit | Kennung | Leben | Rüstung | Schaden | Schlag alle | Reichweite | Tempo | Radius |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Hyänenkrieger | DF_HyenaWarrior | 460 | 1 | 29 | 1.4 s | 1.9 m | 4.2 m/s | 0.5 m |
| 1 | Stoßzahnwerfer | DF_TuskThrower | 350 | 0 | 34 | 1.8 s | 8.5 m | 4.2 m/s | 0.5 m |
| 2 | Kieferhyäne | DF_JawHyena | 580 | 1 | 46 | 1.25 s | 1.7 m | 4.8 m/s | 0.5 m |
| 3 | Salzrufer | DF_SaltCaller | 660 | 1 | 55 | 1.75 s | 7.5 m | 4.2 m/s | 0.5 m |
| 4 | Wolfsklinge | DF_WolfBlade | 1140 | 3 | 95 | 1.75 s | 2.5 m | 4.5 m/s | 0.8 m |
| 5 | Kriegsmastodon | DF_WarMastodon | 1740 | 4 | 185 | 3.6 s | 3.8 m | 3.1 m/s | 1.9 m |

Verbesserung „Hunger“: +3% Tempo und +4% Angriffstempo. unter 50% Leben greifen sie 15% schneller an

### Rauk (HE_Rauk), Rudelführer (Front)
1244 Leben, 78 Schaden, Reichweite 2.5 m, Tempo 4.9 m/s

| Taste | Name | Was passiert | Bewegung | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Ruf des Rudels | Geheul: Verbündete +15% Tempo und so viel mehr Schaden für 6 s (Prozent) | den Kopf in den Nacken, Geheul | 12 | +2 | 10 | - | 16 s | 0.3 s |
| W | Schulterramme | rammt sich durch die Reihe; Schaden und stößt Gegner 2 m weg | Schulter vor, Lauf durch die Reihe | 95 | +27 | 1.8 | 7 | 9 s | 0.2 s |
| E | Blutspur | passiv: mehr Schaden gegen Helden unter 50% Leben (Prozent) | passiv, keine | 12 | +5 | - | - | - | - |
| R | Der Boden bricht | Sprung bis 10 m; bei der Landung Schaden im Kreis und 1.2 s Betäubung | Sprung, Hammer schlägt bei der Landung in den Boden | 260 | +115 | 5.5 | 10 | 80 s | 0.4 s |

### Hekka (HE_Hekka), Brecherin (Fläche)
864 Leben, 56 Schaden, Reichweite 2.8 m, Tempo 4.7 m/s

| Taste | Name | Was passiert | Bewegung | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Geworfene Kugel | die Kugel fliegt an der Kette in einer Linie; Schaden und 0.5 s Betäubung | Kugel an der Kette nach vorn geworfen und zurückgerissen | 95 | +27 | 1.1 | 9 | 9 s | 0.4 s |
| W | Volle Drehung | Schaden rundum und stößt Gegner 1 m weg | eine volle Drehung mit der Kette | 90 | +26 | 4.6 | - | 9 s | 0.3 s |
| E | Rostige Wunden | passiv: getroffene Ziele werden 3 s lang schlechter geheilt (Prozent) | passiv, keine | 20 | +8 | - | - | - | - |
| R | Drei Drehungen | drei rundschläge mit je 30% Schaden; dann Sprung bis 7 m und voller Schaden bei der Landung | drei Drehungen, Sprung, beide Fäuste in den Boden | 240 | +105 | 5 | 7 | 82 s | 0.4 s |

## Bronzehorn

| Stufe | Einheit | Kennung | Leben | Rüstung | Schaden | Schlag alle | Reichweite | Tempo | Radius |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Maskenkrieger | BH_MaskWarrior | 410 | 2 | 23 | 1.45 s | 2.4 m | 3.8 m/s | 0.5 m |
| 1 | Hornbogenschütze | BH_HornArcher | 300 | 0 | 28 | 1.8 s | 9 m | 3.9 m/s | 0.5 m |
| 2 | Bronzeaxt | BH_Axeman | 560 | 3 | 48 | 1.7 s | 2 m | 3.8 m/s | 0.5 m |
| 3 | Bernsteinruferin | BH_AmberCaller | 590 | 1 | 51 | 1.9 s | 7.5 m | 3.9 m/s | 0.5 m |
| 4 | Moschusreiter | BH_OxRider | 1000 | 4 | 72 | 1.75 s | 2.4 m | 4.6 m/s | 1.1 m |
| 5 | Rammochse | BH_TentOx | 1530 | 5 | 160 | 3.8 s | 3.5 m | 2.9 m/s | 1.9 m |

Verbesserung „Winterwolle“: +4% Leben und +2% Schaden. Grundsoldaten nehmen 10% weniger Fernkampfschaden

### Tarek (HE_Tarek), Häuptling (Front)
1030 Leben, 61 Schaden, Reichweite 2.4 m, Tempo 4.5 m/s

| Taste | Name | Was passiert | Bewegung | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Weiter Rundschlag | Schaden in einem breiten Kegel; Gegner 1.5 s langsamer | weiter Rundschlag mit der Axt | 100 | +28 | 4.8 | 4.8 | 9 s | 0.35 s |
| W | Ruf der Ochsen | Brüllen: Verbündete tragen 6 s einen Bernsteinschild | Brüllen, Atemdampf | 90 | +26 | 9 | - | 18 s | 0.25 s |
| E | Winterfell | passiv: weniger Schaden (Prozent) | passiv, keine | 4 | +2.5 | - | - | - | - |
| R | Bergspalter | Axt kracht in den Boden; Riss in einer Linie; Schaden und 1.2 s Betäubung | Schlag von oben in den Boden, Riss läuft nach vorn | 270 | +118 | 1.6 | 15 | 78 s | 0.55 s |

### Nara (HE_Nara), Reiterin (Sturm)
1048 Leben, 65 Schaden, Reichweite 2.8 m, Tempo 5 m/s

| Taste | Name | Was passiert | Bewegung | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Gesenkte Lanze | Ansturm auf dem Ochsen; Schaden auf dem Weg | Ansturm mit gesenkter Lanze | 100 | +28 | 2 | 11 | 10 s | 0.3 s |
| W | Lanzenstoss | Stoss nach vorn; Schaden in einer Linie | Lanzenstoß aus dem Stand | 95 | +27 | 1.1 | 7 | 8 s | 0.25 s |
| E | Leitochse | passiv: Verbündete Soldaten laufen schneller (Prozent) | passiv, keine | 4 | +2 | 10 | - | - | - |
| R | Steigender Ochse | Der Ochse bäumt sich auf und stampft dreimal; Schaden je Stampfer und 0.5 s Betäubung | der Ochse bäumt sich auf und stampft dreimal | 120 | +50 | 6 | - | 82 s | 0.45 s |

## Tideshell

| Stufe | Einheit | Kennung | Leben | Rüstung | Schaden | Schlag alle | Reichweite | Tempo | Radius |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Schildsoldat | TS_ShieldSoldier | 450 | 3 | 20 | 1.45 s | 2.2 m | 3.7 m/s | 0.5 m |
| 1 | Harpunenschütze | TS_Harpooner | 320 | 1 | 39 | 2.3 s | 8.5 m | 3.8 m/s | 0.5 m |
| 2 | Scherenkämpfer | TS_ShearFighter | 480 | 1 | 39 | 1.2 s | 1.8 m | 4.4 m/s | 0.45 m |
| 3 | Gezeitenpriesterin | TS_TidePriestess | 580 | 1 | 50 | 1.8 s | 8 m | 4 m/s | 0.45 m |
| 4 | Krabbenreiter | TS_CrabRider | 1060 | 5 | 70 | 1.7 s | 2.2 m | 4.3 m/s | 1.6 m |
| 5 | Harpunenkrabbe | TS_HarpoonCrab | 1300 | 6 | 155 | 4 s | 11 m | 2.8 m/s | 2 m |

Verbesserung „Dicke Schale“: +1 Rüstung. Grundsoldaten nehmen 15% weniger Fernkampfschaden

### Iva Kern (HE_Iva), Harpunierin (Heldenjagd)
941 Leben, 63 Schaden, Reichweite 3 m, Tempo 4.7 m/s

| Taste | Name | Was passiert | Bewegung | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Harpune am Tau | trifft den ersten Gegner auf der Linie und zieht ihn heran; Schaden | Harpune werfen, am Tau zurückziehen | 110 | +34 | 0.7 | 12 | 10 s | 0.35 s |
| W | Weiter Schwung | Rundschlag; Schaden und stößt Gegner 1.5 m weg | weiter Schwung rundum | 85 | +25 | 4.2 | - | 10 s | 0.3 s |
| E | Schalenpanzer | passiv: nach 6 s ohne Treffer entsteht eine Schale; sie fängt so viel Schaden ab | passiv, keine | 75 | +36 | - | - | - | - |
| R | Stoss mit der Welle | eine Welle läuft 18 m geradeaus; Schaden an Gegnern; Verbündete auf dem Weg heilen etwas | Stoß nach vorn, eine Welle läuft los | 230 | +105 | 3.5 | 18 | 82 s | 0.6 s |

### Bram Haltfest (HE_Anchor), Ankerträger (Front und Schutz)
1033 Leben, 55 Schaden, Reichweite 2.4 m, Tempo 4.4 m/s

| Taste | Name | Was passiert | Bewegung | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Ankerwurf | Anker schlägt ein; Schaden und 40% langsamer für 2.5 s | Anker über Kopf geworfen | 95 | +27 | 3.5 | 10 | 10 s | 0.45 s |
| W | Tau halten | Verbündete im Umkreis nehmen 6 s weniger Schaden (Prozent) | Anker in den Boden gestemmt, Tau gespannt | 14 | +2.5 | 8 | - | 18 s | 0.25 s |
| E | Schwere See | passiv: Verbündete im Umkreis +1 Rüstung je Stufe | passiv, keine | 1 | +1 | 10 | - | - | - |
| R | Sog | Anker reisst Gegner im Kreis zu sich; Schaden und 1 s Betäubung | Anker eingeschlagen, Tau wird eingeholt | 230 | +100 | 7 | - | 85 s | 0.55 s |

## Dritte Helden (Regelpaket 24)
Bei zwei und drei Spielern je Ecke gelten eigene Stärken (`sim.heldBySize`), weil dort mehr Soldaten stehen und Flächenschaden mehr zählt.

### Haldor Tiefruf (HE_Haldor), Hornbläser (Fläche und Kontrolle)
797 Leben, 49 Schaden, Reichweite 3.08 m, Tempo 4.5 m/s, Radius 0.83 m, Stärke 0.82

| Taste | Name | Was passiert (Stufe 1) | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Mana | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Hornstoß | 95 Schaden vor dem Helden. Flut stößt Getroffene 3 m weg, Ebbe zieht sie heran. | 95 | +27 | 7 | 7 | 10 | 80 | 0.4 |
| W | Springflut | Wasser steigt 5 Sekunden lang im Kreis. 22 Schaden je Sekunde, Gegner darin sind 40 % langsamer. | 22 | +7 | 5 | 10 | 15 | 95 | 0.4 |
| E | Alte Seebeine | Nach jedem Wechsel von Ebbe und Flut macht der Held 8 Sekunden lang 12 % mehr Schaden. | 12 | +5 | - | - | - | - | - |
| R | Tiefer Ruf | Drei Wellen im Umkreis von 8 m, jede macht 95 Schaden. Flut stößt weg, Ebbe zieht heran. | 95 | +42 | 8 | - | 85 | 175 | 0.6 |

### Batur (HE_Batur), Lagermeister (Hilfe und Kontrolle)
1139 Leben, 65 Schaden, Reichweite 2.8 m, Tempo 4.5 m/s, Radius 1.04 m, Stärke 1.35

| Taste | Name | Was passiert (Stufe 1) | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Mana | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Pflock | Trifft den ersten Gegner bis 11 m weit. 95 Schaden und 1,5 Sekunden festgenagelt. Gegner daneben nehmen die Hälfte. | 95 | +28 | 0.7 | 11 | 11 | 75 | 0.35 |
| W | Lagerplatz | Vier Pflöcke stecken ein Viereck ab. Verbündete darin heilen in 6 Sekunden 190 Leben. | 190 | +55 | 5 | 8 | 13 | 90 | 0.3 |
| E | Dickes Zelt | Verbündete im Umkreis von 9 m nehmen 10 % weniger Schaden aus der Ferne. | 10 | +4 | 9 | - | - | - | - |
| R | Die Herde kommt | Moschusochsen rennen 22 m weit durch die Reihen. 230 Schaden und 0,6 Sekunden Betäubung. | 230 | +102 | 4.5 | 22 | 85 | 170 | 0.6 |

### Varga (HE_Varga), Netzjägerin (Heldenjagd)
981 Leben, 68 Schaden, Reichweite 3.3 m, Tempo 5.1 m/s, Radius 1.05 m, Stärke 1.3

| Taste | Name | Was passiert (Stufe 1) | Stufe 1 | je Stufe | Umkreis | Weite | Pause | Mana | Ausholen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q | Hakennetz | 85 Schaden. Das Netz hält einen Gegner 1,2 Sekunden fest, markierte Beute 2 Sekunden. | 85 | +26 | - | 8 | 11 | 75 | 0.3 |
| W | Sprung in den Rücken | Springt bis zu 9 m hinter einen Gegner und stößt zu. 115 Schaden, Gegner daneben nehmen 75 % davon. | 115 | +33 | - | 9 | 9 | 70 | 0.15 |
| E | Witterung | Läuft 12 % schneller auf Helden zu, die unter halbem Leben sind. | 12 | +4 | 18 | - | - | - | - |
| R | Beute erlegen | Fünf Stöße auf einen Helden, jeder macht 72 Schaden. Fällt er dabei, ist die Fähigkeit sofort wieder bereit. | 72 | +31 | - | 5 | 85 | 160 | 0.3 |
