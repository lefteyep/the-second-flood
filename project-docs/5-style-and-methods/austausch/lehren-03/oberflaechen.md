# Oberflächen

## Grundgedanke
Form von Hand bauen, Farbe malen. Rauschformeln allein geben wolkige Flecken. Im Artwork sieht man Pinselstriche, Kratzer und Schmutz an der richtigen Stelle.

## Übermalen der eigenen Ansichten
1. **Flach rendern:** gerade Ansichten ohne Perspektive, gleichmäßiges weißes Licht, keine Sonne, kein Schlagschatten, kein Glanz, alles auf „nicht metallisch“, grauer Grund. Ein Maßstab für alle Ansichten. Maske und Kameradaten mitspeichern. Vorlage: `skripte/uebermalen/flach.py`.
2. **Drei Blätter je Figur** (1672 × 941): Körper von vier Seiten; Schild und Waffe einzeln; Körper schräg von oben aus vier Richtungen. Das dritte ist im Spiel das wichtigste.
3. **Auftrag ans Bildmodell:** `skripte/uebermalen/auftrag-vorlage.txt`, auf Englisch und wörtlich so benutzt. Entscheidend sind drei Teile: „nur Oberfläche ändern“, die Liste der Materialien, „flaches Licht“. Das Modellblatt geht nur als Stilvorlage mit. Mit Codex dauerte ein Bild etwa 70 Sekunden.
4. **Messen, bevor es weitergeht:** `python messen.py original.png gemalt.png maske.png ausgabe/`.

   | Blatt | Umriss gleich | sichere Innenstellen höchstens 2 px verschoben |
   | --- | --- | --- |
   | Körper gerade | 98 % | 91 % |
   | Schild und Schwert | 99 % | 68 % |
   | Körper schräg von oben | 99 % | 93 % |

   [gemessen] Auf Schild und Schwert ist die Zahl schwächer. Große glatte Flächen bieten kaum Merkmale, neue Kratzer stören die Messung. Dort das Bild zusätzlich von Hand prüfen. Kleine Teile wie Nieten und Finger werden teils neu gezeichnet.
5. **Mit der eigenen Maske ausschneiden**, nicht mit dem gemalten Rand.
6. **Zurücklegen:** für jeden Punkt die Ansichten mischen, die gerade draufschauen, nicht verdeckt sind und nicht am Rand liegen. Tiefensprünge zählen als Rand, denn gemalte Linien sitzen dort ein bis zwei Pixel daneben. Vorlage: `skripte/uebermalen/gemalt.py`.
7. **Lücken** mit der eigenen Farbe füllen, im Ton je Teil angeglichen, oder aus den Materialplatten.
8. **Farbe nachstellen:** Der Stahl kam bei uns etwa 20 % zu dunkel zurück. [gemessen]

Bilder: `01-uebermalen-vorher-nachher.jpg` und `02-farbe-zurueck-am-modell.jpg`. Das Zurücklegen klappt auf der ersten Probe, bei dieser Bildgröße ohne auffällige Nähte. Das Blau ist dort viel kräftiger als auf dem gemalten Blatt, die Teamfarbe muss also zurück. In Spielgröße und im Spiel ist das Ergebnis noch nicht abgenommen. [offen]

## Gemalte Materialplatten
Zehn kachelbare Platten in 2048, von oben und ohne Licht gemalt: Pflaster ohne Fugen, Fels, Stahl, Schlacke-Eisen, Holz, Leder, graues Wolltuch, Haut, Erde, Gras. Für Drownmark passen eher nasser Stein, Muschelkalk, Tau, Segeltuch, grün angelaufene Bronze, algiges Holz und Schindeln.

- **Fugen gehören in die Form**, nicht in die Platte.
- Je Stein ein anderer Ausschnitt mit anderer Drehung.
- Nur die **Abweichung vom Mittelwert** der Platte aufbringen und die eigene Steinfarbe behalten. Das beseitigte wiederkehrende Kringel. [gesehen]
- Auf dem Boden klar besser als der Pinselfilter, in der Kampfansicht ohne messbare Mehrkosten. An fernem Fels kaum ein Unterschied. [gemessen/gesehen] Also zuerst den Boden machen.

Beispielauftrag: „Seamless tileable texture, top-down, hand-painted, [Material], visible brush strokes, scratches and grime, completely flat even light, no shadows, no highlights, no joints, no single eye-catching feature.“ Diese Fassung ist sinngemäß, nicht unser wörtlicher Auftrag. Naht immer im 2×2-Muster prüfen.

Ersatz ohne Bildmodell: `skripte/malspur.py` holt Malspuren aus freien Bodenstellen eines eigenen Bildes und setzt sie nahtlos zusammen.

## Körnung
Feine Körnung des Bodens bei gleicher Soldatengröße: Schlachtbild 8 bis 13 %, unsere berechnete Arena 2,6 bis 3,8 %, unser Orc-Hof 1,6 bis 2 %. [gemessen, wenige Stellen] Ziel: mindestens 5 %, aber ruhiger als auf den Figuren.

## Stahl
- Größter Fehler war die zu helle Grundfarbe auf großen glatten Flächen. Bloom, Randlicht und Sonne im Spiegelbild änderten einzeln fast nichts. [gemessen]
- Helmhelligkeit von oben (0 bis 255): im Artwork Mitte 83 bis 97, hellste 10 % 103 bis 153. Unser erster Entwurf: 121 bis 135 und 191 bis 225.
- Mittelgrau, eher rau, gemalte Striche, wenige kleine Glanzpunkte. Danach die Schattenseite prüfen: Mit dunklerem Stahl braucht sie mehr Himmelslicht.
