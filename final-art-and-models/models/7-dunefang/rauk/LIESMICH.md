# Rauk, Wolfsheld der Dünenfang (3D, von Hand gebaut, 24.12.2026)
Vorlage Form: bilder/v4/dune/paulo/entwuerfe/20-rauk-real-f.png (erste Ansicht), Oberflächen: 20-rauk-foto-d.png.

- `spiel/DU_Rauk.glb` + `.json`: Stufen für den Kampf (Zahlen in der .json). `voll/DU_Rauk_voll_4096.glb`: volles Modell.
- `spiel/HE_Rauk.glb` + `voll/HE_Rauk.glb`: fertig fürs Browserspiel (game/assets/units/ und game/assets/units/voll/): kleiner gepackt, mit fehlerMm und dunklem, rauem Hammer. Beide gehören zusammen. Gemacht mit `nach.sh` aus den DU-Dateien.
- `gelenke.json`: Gelenkmitten in Ruhehaltung (Meter, Z oben, Blick +X, links +Y, Sohlen auf 0), Eltern, Größe, Griff, Schaftrichtung, Hammerkopf.
- 33 Gelenke nach ../duenenfang/SKELETT-AUFRECHT.md. Hammer starr an itemL. Finger der linken Hand (clawL) umschließen den Schaft und sollen mit handL starr bleiben.
- Die 34 Bewegungen kommen aus modelle/bewegungen/duenenfang-aufrecht/fertig/rauk.json; `kiefer.py` setzt darin den Kiefer für den neuen Kopf neu (0 Grad = Maul wie gemalt) und hebt den Kopf um 13 Grad (Tabelle `UP`, in Siegesbewegungen senkt sie ihn für die Filmkamera), damit die Spielkamera die Augen sieht.
- Kopf nach bilder/v4/dune/paulo/koepfe-rauk.png; Vergleich daneben: `kopf.py`. Tonbilder ohne Texturen: `ton.py`.

## Ablauf (skripte/)
`rauk.py` formt die Teile in Bildpunkten des Blatts (1 px = 4,1 mm), `pelz.py` die Strähnen, `neu.sh` baut alles parallel (V = Rasterweite: 1.8 Vorschau, 1.1 fertig), `sicht.py`/`b.sh` rendern neben dem Blatt, `posen.py` prüft Haltungen, `game_rauk.py` Netz + Texturen + Gelenke (etwa 8 Minuten), `schloss.py` + `rglb.py` setzen die Strähnen auf und schreiben das GLB, `chk.py` rendert das fertige GLB.
`fertig.sh` macht aus dem Export alle fertigen Dateien (voll, vier Kampfstufen, 34 Bewegungen, gepackt). `GAME=1` dunkelt dabei die Farben für die Spielsonne ab (`grade` in schloss.py). Vor dem Export müssen die Zwischenstände für V=1.1 und V=1.8 aktuell sein: `fern.py` liest 1.8.

## Fallen
- Offener Stoff und Strähnen zerreißen beim Verkleinern: die fernen Stufen (24.000 und 8.000) sind deshalb eine geschlossene Voxelhaut aus den Formteilen, je bewegliche Gruppe getrennt (`fern.py`).
- Abnutzung aus der Krümmung wird auf feinen Netzen fleckig; Kanten und Rost des Hammers sind gerechnete Masken.
- Kurzes Fell mitten auf Nase und Stirn nimmt dem Gesicht den Ausdruck und wirkt wie ein Bär; dort ist es nur gemalt.
- Die Testseite im Spiel zeigt grüne Platzhalter, wenn der Held nicht in der Liste `heroes` steht.

## Fell
Bemalter Körper plus feste Strähnen nach fell/LIESMICH.md. Je Stufe weniger und breitere Strähnen (`LEV` in schloss.py). Eine Strähne hängt ganz an den Gelenken unter ihrer Wurzel. Ihre Farben liegen als Palette im unteren Sechzehntel der Textur; ihre Normalen kommen vom Körper und dürfen beim Packen nicht neu berechnet werden.
Unter dem Lendentuch liegen kurze, flache Strähnen, damit beim Gehen nichts kahl ist.

## Kopf direkt in den Bildpunkten des Kopfblatts (`schnauze.py`, Stand 7)
Der Kopf ist nicht mehr mit Messpunkten an das Blatt angepasst, sondern gleich in dessen Koordinaten geformt: `q(u,y,v)` macht aus Spalte und Zeile im Profil und dem Abstand von der Gesichtsmitte einen Punkt an der Figur, `back(P)` geht zurück, `vf(v)` übersetzt Zeilen des Profils in Zeilen der Vorderansicht. Damit liegen Farbe, Relief (`malen.py`), Strähnenfarbe und Fellwuchs (`pelz.py`) ohne Messpunkte richtig.
- Warum der alte Kopf wie eine Ratte wirkte: Maulwinkel weit hinter dem Auge, breites flaches Grinsen mit vielen senkrechten Zähnen, hängende Knollennase, schmale spitze Schnauze, zurückgesetztes Kinn. Im Blatt endet das Maul unter dem Auge, die Schnauze ist hoch und stumpf, vier Reißzähne stehen heraus, das Kinn ist kräftig.
- Vergleich neben dem Blatt in 30 Sekunden: `V=1.8 python3 rauk.py head`, `V=1.8 python3 rauk.py fur`, dann `python3 hv.py BILD.jpg [clay] [zoom] [q]` (clay = grau, q = dazu schräg und Spielkamera, HAIR=0 = ohne Strähnen).
- Stand 8: `LANG` streckt die Schnauze vor den Augen um 12 Prozent gegenüber dem Blatt, weil die Spielkamera sie verkürzt; flacher Scheitel mit freien Ohren, kurzes Fell am Kinn. Der größte Schritt weg vom Bären.
- Für einen anderen Kopf: `SHEET` in malen.py, `SC`, `TILT`, `EYE`, `vf` und die Kurven `vtop` bis `vsep` aus dem eigenen Blatt ablesen. Voraussetzung ist ein Blatt mit Vorderansicht und genauem Profil im gleichen Maßstab.
- `WARM` gleicht aus, dass der kühle Schatten im Spiel das gemalte Braun grau macht. Das Grau des Blattgrunds und die gemalten Zähne werden ausgespart, sonst gibt es helle Flecken an Ohrrändern und Lippen.

## Mähne, die mit dem Gewicht hängt (`pelz.py`, Stand 5)
`locks(..., grav=...)` biegt jede Strähne Reihe für Reihe nach unten, `collide()` legt sie dabei auf Körper, Schal und Schulterplatte, statt hindurch. Direkt unter der Schnauze sind die Schalpunkte aus der Prüfung genommen, sonst stehen die Strähnen dort ab.
Stand 6: Der Kopf hat hinter den Wangen zwei runde Massen (`head_sd`), darauf bis 84 Punkte lange Strähnen. So verdeckt die Mähne den Hals auch in den fernen Stufen. `locks` wirft Strähnen weg, die knicken oder mit der Spitze frei abstehen. Am Schnittrand hinten am Kopf und dort, wo der Körper in den Kopf reicht, wächst nichts: genau daher kamen die drahtigen Strähnen.

## Feines Fell in der fertigen Textur (`haut.py`)
Nach `game_rauk.py` und vor `fertig.sh` aufrufen (15 Sekunden): `OUTD=... V=1.1 python3 haut.py`. Es malt feine Haare in Wuchsrichtung auf Körper, Arme, Schwanz und Hinterkopf (Verfahren von modelle/duenenfang/skripte-aufrecht/fellfarbe.py, das es auch lädt). Die ungemalten Texturen bleiben als `*_roh.png` daneben; nach einem neuen Export diese vorher löschen.
Ändern sich nur Strähnen, reicht `V=1.8` und `V=1.1 python3 rauk.py fur` und danach `fertig.sh` (zusammen etwa 2 Minuten), ohne den langen Export.

## Vom Export zum Browserspiel (`nach.sh`)
`SPIEL=<ausgepackter Quellstand mit node_modules> bash nach.sh`: flicken, kleiner, fehlermm, Hammer dunkel und rau (`farbe-nach.py` metall .6, metallrau .9), danach das volle Modell für die Szenen mit szenen/skripte/voll-bau.mjs.
