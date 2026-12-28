# Figuren

## Ablauf
1. **Ein gültiges Modellblatt je Figur** mit vorn, Seite, hinten in gleicher Höhe. Mehrere widersprüchliche Entwürfe derselben Figur waren bei uns eine Hauptursache für schlechte Ergebnisse. [gesehen]
2. **Maße ablesen.** Bodenlinie, Scheitel und Mittelachse je Ansicht festlegen, dann jedes Teil in Blattpixeln beschreiben (Höhe, Breite vorn, Tiefe aus der Seite). Ein Faktor rechnet Pixel in Meter um. Im Code stehen dadurch Blattmaße, und jeder Fehler lässt sich direkt am Blatt nachmessen.
3. **Große Formen zuerst:** Kopf, Schultern, Waffe, Stoffbahnen, Stiefel. Noch keine Nieten.
4. **Umriss messen:** Render und Blatt in gleicher Höhe übereinanderlegen. Unser Fußsoldat: vorn 89 %, Seite 90 %, hinten 87 %, ohne Schwert und Schild. [gemessen]
5. **In Spielgröße ansehen** (Soldat etwa 130 px hoch). Erst wenn die Figur dort stimmt, folgen Einzelheiten.
6. Einzelheiten als echte Form, wenn sie den Umriss verändern. Der Rest kommt in Normalen und Farbe.
7. Oberfläche malen, siehe [oberflaechen.md](oberflaechen.md).

## Umriss-Test zwischen Völkern
`python skripte/umriss.py aus.png figurA.png figurB.png --hoehe 130`

| Paar | Überdeckung |
| --- | --- |
| Mensch gegen alten, aufrechten Orc | knapp 80 % |
| Mensch gegen neuen, gebeugten Orc (drei Ansichten) | 40 bis 48 % |

[gemessen] Geholfen haben: gebeugter Rücken, Kopf vor statt über den Schultern, ungleich große Schultern, lange Arme, breiter Stand. Farbe half beim Umriss natürlich nicht, darum prüft man schwarz.

Danach der zweite Test: beide Völker in **derselben Teamfarbe**. Wer sie dann noch verwechselt, braucht andere Formen. Bei uns noch nicht im Spiel gemacht. [offen]

## Teamfarbe
- 15 bis 25 % der Fläche in der Sicht von oben, auf Stoff und Schild. [Richtwert]
- Teamfarbe nie dicht an der Hautfarbe: Gelb neben grüner Orc-Haut ging unter. [gesehen]
- Stoff grau malen und mit der Teamfarbe multiplizieren. Bei gemaltem Stoff muss die Maske sagen, wie stark ein Punkt gefärbt ist, sonst bleiben blaue Reste am roten Soldaten.

## Helligkeit
- Oben heller als unten: Schultern und Kopf hell, Stiefel etwa halb so hell.
- Dunkle Fuge, wo Teile sich überlappen, etwas hellere Oberkante. Das macht viel vom gemalten Eindruck aus. [gesehen]

## Haltung und Bewegung
- Kampfhaltung breit und tief, Schild und Waffe vom Körper weg. Ein Schild, den man von der Kante sieht, fehlt im Bild. [gesehen]
- Mehrere Angriffe, Tode und Standhaltungen, Startzeit je Figur versetzt. Keine zwei Nachbarn gleich.
- Schlag: ausholen, schnell zuschlagen, langsam zurück. Der Schaden fällt genau auf das Trefferbild.
- Füße dürfen nicht rutschen: Schrittlänge und Laufgeschwindigkeit koppeln.

## Treffer spürbar machen
- 7 cm Rückstoß waren in Spielgröße kaum zu sehen. Besser den Oberkörper kurz kräftig biegen, im Vertex-Shader sehr billig. [gesehen, Umsetzung offen]
- Kurzes Anhalten beim Treffer **nur in der Darstellung**, nie in den Spielregeln. Sonst laufen Online-Spiele auseinander.

## Dreiecke
Hohe Zahlen gehören dorthin, wo der Umriss rund sein muss: Kopf, Schultern, Hände, Waffe. Unsere Stufen für 320.000 Dreiecke sind etwa 96.000, 32.000 und 8.300. Kosten stehen in [tempo.md](tempo.md).
