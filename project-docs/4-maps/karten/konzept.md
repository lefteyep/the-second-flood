# Zwei neue Karten: Entwurf (24.12.2026)
**Status: Entwurf. Paulo hat ihn noch nicht freigegeben, in 3D wird erst danach gebaut.** Die Sonnenuhr bleibt, vor der Partie wählt man eine von drei Karten. Grundriss und Regeln als Code: karten.js. Werte mit * sind Startwerte.

| | Sonnenuhr (bleibt) | Die Salztreppe / The Salt Stair | Die gefrorene Flotte / The Frozen Fleet |
| --- | --- | --- | --- |
| Das Eine | Brücke dreht, der Weg zur Mitte wandert | Meer steigt und fällt, die Flanken gehen auf und zu | die Mitte wandert: Wer das Feuer hält, zieht es zu sich |
| Wer löst es aus | die Uhr | die Uhr | die Spieler |
| Wege | Schlucht, vier Brücken, Randwege | Ebbe: alles offen. Flut: nur vier Dämme | offenes Eis, acht Schiffe als Wände, keine Engstelle |
| Boden | Pflaster | heller Basalt mit Salzkante, dazwischen dunkles Watt | altes Eis in Grauelfenbein |
| Licht | Sonnenuhr | Sturm, tiefe Sonne durch ein Wolkenloch | Stunde vor Tag, ein warmer Lichtkreis |

Für alle: Kasernenplätze, Ecken und Mitte-Halbmesser 14 wie in shared/map.js, Abstand Ecke zur Mitte 73 m, Dämme 12 breit wie die Brückenarme.

## 1. Die Salztreppe
**Geschichte (Vorschlag für welt/geschichte.md):** Der letzte trockene Tempelberg. Die Eidlosen hielten hier das Tor, bis das Meer kam. Seit der Mittag der Orcs das alte Eis schmilzt, kommt die zweite Flut, und jedes Mal steht sie eine Stufe höher. Die gesprungene Glocke hat keinen Klöppel mehr. Sie läutet nur, wenn das Wasser sie bewegt.

**Regel:** Takt 120 s*: 80 Ebbe, 10 Warnung (Glocke, Schaum läuft vom Rand herein), 24 Flut, 6 Ablauf. Bei Ebbe ist der Meeresboden begehbar. Bei Flut nur Tempelrund, vier Dämme, vier Landspitzen.
- Wer im Watt steht, wenn die Flut kommt, wird an das nächste trockene Ufer gespült und ist 3 s* langsam (60 % Tempo). **Niemand ertrinkt.**
- Soldaten laufen bei der Warnung selbst aus dem Watt und betreten es nicht mehr. Helden entscheidet der Spieler.
- Zehn Bronzemarken am Tempelrand: Jede Flut macht eine nass. Die zehnte steht bei Minute 20, wenn die Kasernen zerfallen. Man liest die Spielzeit am Boden ab.

**Was es ändert:** Flut heißt Kampf auf den Dämmen und Ruhe an den Flanken, Ebbe heißt Überfall. Weg zur Nachbarecke 125 m bei Ebbe, 158 m durch die Mitte bei Flut.

| | |
| --- | --- |
| Wahrzeichen Mitte | Bronzeglocke, liegt halb versunken in der Quelle, höchstens 3,5 m hoch, verdeckt nichts. Ersetzt den Brunnen (Radius 3,4) |
| Im Watt | je Seite vier Stümpfe versunkener Bögen, ein Wrack, Basaltbündel; höchstens 4 m hoch |
| Boden | Dämme heller sechseckiger Basalt, matt, weiße Salzkante als Grenze. Watt 1,6 m tiefer, nass, dunkler. Helligkeit im Kampf 0,33 bis 0,40 |
| Licht | tiefe warme Sonne von links hinten, kühler Dunst. Wasser schiefergrau mit Schaum, **nie blau, nie leuchtend grün** |
| Bewegung | Wasserstand, Schaumkante, Gischt an den Dämmen, Quelle, Glocke zittert vor der Flut |

## 2. Die gefrorene Flotte
**Geschichte (Vorschlag):** Als der warme Strom starb, fror der Hafen in einer Nacht zu, die Segel noch voll. Hier liegt Ivas Schiff, und hier ließ das Trossfeuer die Mutterglut zurück, aus der jeder Tontopf stammt. Wer sie heimbringt, hat für eine Weile keinen Winter.

**Regel:** Die zählende Mitte (Gold, Mana, Halbmesser 14) ist ein Lichtkreis um den Feuerschlitten. Hält ein Team ihn nach den heutigen Regeln (mindestens 4 Einheiten und 55 %), rollt er mit 0,8 m/s* auf dessen Ecke zu. Umkämpft steht er still.
- Vier Schienen in den Diagonalen, alle Ketten laufen durch einen Eisenring in der Mitte. Wechselt der Halter, geht es erst zurück zur Mitte, dann hinaus. Bis zum Anleger 50 m, also gut 62 s ohne Gegenwehr.
- Am Anleger: 450 Gold* für das Team, geteilt. Dann ziehen die anderen drei Ketten den Schlitten in 20 s zurück, in der Zeit bringt er nichts Neues ein.
- Der Anleger liegt 37 m vor der ersten Kaserne, außerhalb der Türme (14 m).
- Der Schlitten schiebt Einheiten zur Seite, er verletzt niemanden.

**Was es ändert:** Wer führt, zieht den Kampf vor die eigene Haustür und lässt die anderen in den Rücken der Gegner laufen. Offenes Feld ohne Engstelle: gut zum Umzingeln.

| | |
| --- | --- |
| Wahrzeichen Mitte | Schlitten 5,6 x 3,5 m, Feuerschale aus schwarzem Ton, blassgoldenes Feuer, Oberkante unter 4 m |
| Auf dem Eis | vier Schiffe im Ring um die Mitte, vier weiter außen, bis zum Deck eingefroren, Masten gebrochen; Presseis |
| Außerhalb | Schiffe mit vollen gefrorenen Segeln und Gletscherwand, nur Kulisse, nie an der Südkante |
| Boden | Eis in Grauelfenbein, höchstens 0,45 hell, wenige weiße Risse. Kein Blau, damit Team Blau sich abhebt |
| Licht | kühle Dämmerung, hell genug zum Kämpfen, dazu ein bewegtes warmes Licht. Figuren und Teamfarben bleiben neutral |
| Bewegung | Schlitten, Ketten und Winden, Feuer, Schneefahnen, Schmelzspur hinter dem Schlitten (nur Optik) |

## 3. Acht Völker in den Ecken
Beide Karten ändern nur die Mitte und das Feld dazwischen. Boden, Kasernen und Wahrzeichen der Ecke kommen weiter vom Volk (Wahrzeichenplatz 88/64 gespiegelt). Auf der Flotte zusätzlich Schnee am Rand.

| Sonderregel | Salztreppe | Gefrorene Flotte |
| --- | --- | --- |
| Lagerfeuer (Trossfeuer) | auf Dämmen und Watt erlaubt, im Watt löscht es die nächste Flut | überall auf dem Eis, aber mindestens 6 m* neben der Schiene |
| Schieben und Ziehen (Kielwende) | an der Wasserkante ist Schluss, niemand wird ins Wasser geschoben | keine Besonderheit; der Schlitten lässt sich nicht schieben |
| Beute umringen (Dünenfang) | stark bei Ebbe, schwach auf den Dämmen | stark, überall Platz |
| Salzsäulen (Eidlose) | Damm bleibt nie zu: Lücke mindestens 3 m*. Im Watt löst die Flut sie auf | der Schlitten bricht Säulen auf der Schiene |

## 4. Gemessen
Probe im echten Spielcode (quellstand-7), Computer gegen Computer, Dreierteams, **mit den alten vier Völkern**. Je Karte 42 Partien.

| | Sonnenuhr | Salztreppe | Gefrorene Flotte |
| --- | --- | --- | --- |
| Spiellänge | 20,0 min | 21,1 min | 18,9 min |
| erste Kaserne fällt | 9,3 min | 11,1 min | 8,4 min |
| Führender nach 10 min gewinnt | 55 % | 57 % | 55 % |
| Siege je Ecke (NW, NO, SO, SW) | 13, 9, 12, 8 | 7, 11, 13, 11 | 7, 15, 7, 13 |

- Unterschiede bei der Führung sind bei 42 Partien Zufall. Bei den Ecken auf der Flotte ist es wahrscheinlich auch Zufall, muss aber mit mehr Partien geprüft werden.
- Salztreppe: im Schnitt spült eine Flut rund 10 Einheiten an Land. Erste Fassung mit 60 s Ebbe und 42 s Flut war zu zäh (22,2 min, erste Kaserne erst nach 15,1 min, 14 Partien), darum mehr Ebbe.
- Flotte: rund 6 Heimfahrten je Partie, der Schlitten ist die Hälfte der Zeit weiter als 15 m von der Mitte weg. In 30 von 42 Partien hatte der Sieger die meisten oder gleich viele Heimfahrten. Ohne die 450 Gold (28 Partien) sieht es fast gleich aus: Es ist die Bewegung, die das Spiel ändert, nicht der Preis.
- **Nicht gemessen:** Spaß, Menschen am Spiel, die vier neuen Völker, Bildzeit. Die Computergegner planen Ebbe und Schlitten nicht voraus, sie reagieren nur.

## 5. Bau
- Grenze: etwa 6 ms für die Arena bei 4K auf der RX 5700 XT. Schätzung, nicht gemessen: Flotte unter der Sonnenuhr (keine Schlucht, keine Zahnräder, zwei Schiffsmodelle mehrfach). Salztreppe etwa gleich, wenn das Wasser ein einziger Stoff ohne Spiegelkamera bleibt.
- Änderungen am Spiel: Karte wählbar, `walkable`, Wegraster und Mitte je Karte statt fest. Muster in probe/patch.py. **Die Probe nutzt Math.cos beim Herausschieben und ist kein fertiger Spielcode**; für das Online-Spiel braucht es die feste Rechnung wie in detmath.js.
- Reihenfolge: Flotte zuerst (billiger, größter Unterschied zur Sonnenuhr), dann Salztreppe.
