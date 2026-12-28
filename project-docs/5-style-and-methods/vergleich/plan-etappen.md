# Grafikplan in Etappen (Stand 24.12.2026)

Zuerst die Browser-Version. Unreal erst, wenn Paulo mit ihr ganz zufrieden ist.

1. **Arena, Licht, Kamera, Fußsoldat:** als 0.2 und 0.3 im Spiel. Offen aus dem Vergleich `v03-gegen-schlachtbild.png`: Ausfallschritt, wärmerer Stahl, kleinere Bodensteine.
2. **Orc-Krieger, Yrsa, Gorrak, Zauberlicht, Ecken:** danach Vergleichsbild für Paulo. Reihenfolge: Krieger und Yrsa, dann Gorrak. Yrsa nach `bilder/v3/menschen-yrsa-modellblatt.png`.
3. **Übrige Menschen und Orcs**, auch die alten Helden (Sigrun, Dragan und andere). Orcs: `voelker/orcs-v4-hinweise.md`.
4. **Elfen und Untote.**
5. **Vier neue Völker und zwei neue Karten** (von Paulo am 24.12. bestellt, angelehnt an Drownmark). Welt, Völker und neuer Spielname kommen aus dem Welt-Thread, danach ein eigener Thread je Volk. Beginnt, wenn die ersten vier Völker und 0.7 stehen.
6. **Oberfläche und Feinschliff** (Paulo hat die Oberfläche auf später gelegt).
   - Heldenporträts an die neuen Modellblätter angleichen. Yrsas Porträt zeigt noch einen Flügelhelm, der nicht zum Blatt passt.
7. **Unreal.**

**Neu von Paulo am 24.12. (gilt für alles, auch Vergleichsbilder und Modellblätter):**
- Keine Räder im Spiel, nirgends. Betrifft die Zahnräder am Arenarand, Wagen und Räder an Bauten.
- Das Zeichen der fünf Hände kommt aus Geschichte und Spiel heraus.
- Bei den vier neuen Völkern gefallen Paulo die bisherigen Entwürfe nicht. Vorbild sind die von GPT Astra (Drownmark), vor allem der Dünenfang.
- Vergleichsbilder mit Rädern oder Händen taugen dort nicht mehr als Maßstab, für Licht, Farbe und Figuren gelten sie weiter.

**Vergleichsbild ab 24.12.:** `bilder/v3/schlacht-sonnenuhr-v5.png` ersetzt `schlacht-sonnenuhr.png`. Paulo hat es noch nicht beurteilt. Bei Einzelheiten gelten immer die Modellblätter; der Amboss der Krieger ist im Schlachtbild kaum zu sehen.

---

# Budget für die Browser-Version (ab 24.12.2026)

**Anlass:** Laut Paulo kommt die Leistung auf der Stufe „hoch“ an ihre Grenzen. Der Hauptbildschirm ist 4K, die Karte eine RX 5700 XT mit 8 GB.

**Die Aufteilungen unten sind Startwerte.** Die Zeiten beruhen auf der ersten sauberen Messung von 0.5, Speicher und Dreiecke sind noch geschätzt. Fest sind nur die Gesamtgrenzen.

## Gesamtgrenzen, Stufe „hoch“
| | Grenze | Heute |
| --- | --- | --- |
| Zeit je Bild in der Schlacht | 13,9 ms, nie über 16,7 ms | Zeichnen allein bei 0,76: 12,4 ms ruhig, 14,5 ms mit drei großen Zaubern |
| Innere Auflösung auf 4K | möglichst mindestens 0,76 | 0.5 senkt sie selbst bis 0,56, hält 60 Bilder aber auch bei 0,76 |
| Grafikspeicher | 2,0 GB | 859 MB vom Spiel angefordert, mit dem Textur-Baustein (vorher 2.004 MB, beides in der Cloud gezählt). Auf dem PC kommt der Anteil von Browser und Treiber dazu, noch zu messen |
| Dreiecke mit Schatten, Schlacht nah | 6,5 Millionen | noch nicht zusammen gezählt |
| Dreiecke mit Schatten, weit | 8 Millionen | noch nicht zusammen gezählt |

Was darüber liegt, kommt in die Stufe „Ultra“. „Ultra“ ist nie voreingestellt.

## Zeit je Baustein (volle Schlacht, 4K bei 0,76)
Neu verteilt nach der bereinigten Messreihe vom 24.12. Diese Tabelle ersetzt die frühere.

| Baustein | gemessen in 0.5 | Budget in ms | Was das heißt |
| --- | --- | --- | --- |
| Arena, Boden, Wasser, Landschaft | 6,0 | 4,5 | größter Posten, hier wird zuerst gespart |
| Figuren samt Bewegung | 2,3 | 3,0 | darf wachsen: mehr Einheiten, neue Figuren |
| Raumlicht | 2,0 | 1,2 | kleiner rechnen, Kanten an Figuren sauber halten |
| Feuerlampen | 1,2 | 0,6 | weniger Lampen je Bildpunkt, Wirkung am Boden bleibt |
| Schatten | 0,8 | 1,2 | darf wachsen: dichtere Figuren |
| Zauber, Funken, Staub | ruhig 0,5, drei große Zauber 2,6 | 1,6 | Obergrenze für Überlagerung |
| Leuchten, Kantenglättung | nicht messbar | 0,5 | so lassen |
| Reserve | | 1,3 | |
| Zusammen | 12,4 ruhig, 14,5 mit drei Zaubern | 13,9 | |

Die Arbeit außerhalb des Zeichnens (Spielregeln, Bewegung, Vorbereiten der Zeichenaufrufe) läuft neben der Grafikkarte: höchstens 8 ms je Bild, auch in der vollen Schlacht.

### Grundlage und Grenzen der Messung
- Version 0.5, leichterer Kampf mit 136 Einheiten, Unterschiede unter 0,7 ms sind nicht sicher. Eine volle Schlacht mit 185 Einheiten ist noch nicht sauber gemessen.
- Innere Auflösung 0,88 = 14,9 ms, 0,76 = 12,4, 0,66 = 10,9, 0,56 = 10,2. Eigene Überschlagsrechnung: rund 7 ms sind fest, bei 0,76 kommen rund 5,5 bis 6 ms Bildpunktarbeit dazu. Unter 0,66 bringt weniger Auflösung kaum noch Tempo, kostet aber sichtbar Schärfe. Sie sollte deshalb nicht unter 0,66 fallen.
- Das laufende Spiel (0.5, 4K) hält bei 0,56 und 0,76 saubere 60 Bilder pro Sekunde, bei 1,00 sind es 57,1. Damit ist Luft da: Für Tempo wird kein Aussehen geopfert. Gespart wird, um Platz für vollere Schlachten und bessere Figuren zu schaffen.
- Die erste Reihe (42 ms bei voller Auflösung) entstand mit überlagerten großen Zaubern und gilt nicht mehr als Grundlage.

Regeln zur Bildqualität beim Schnellermachen: `leistung/bildqualitaet.md`.

## Grafikspeicher je Baustein
Annahme: alle Texturen gepackt ( auf dieser Karte ein Viertel von unkomprimiert). Ein Satz = Farbe, Normalen, Rauheit/Metall/Schatten. Ein Satz 2048 ≈ 17 MB, ein Satz 4096 ≈ 67 MB, jeweils mit Verkleinerungsstufen.

| Baustein | Budget | Bedeutet etwa |
| --- | --- | --- |
| Mitte, Brücken, Bausatz | 150 MB | zwei Sätze 4096 und ein kleiner |
| Ecken, nur Völker im Spiel | 60 MB je Ecke | drei bis vier Sätze 2048 |
| Kasernen und Bauten | 34 MB je Volk | zwei Sätze 2048 für alle Stufen zusammen |
| Soldaten | 17 MB je Truppentyp | ein Satz 2048, höchstens sechs Typen je Volk |
| Helden | 17 MB je Held | ein Satz 2048 samt Kopf, nur Helden im Spiel laden |
| Zauber und Teilchen | 60 MB | ein gemeinsamer Atlas |
| Oberfläche | 60 MB | |
| Netze und Bewegungsdaten | 200 MB | |
| Bildpuffer, Schatten, Nachbearbeitung | 400 MB | |

Voll besetzt mit vier Völkern und zwölf Helden ergibt das rund 1,9 GB.

Je Partie sind höchstens vier Völker geladen, egal wie viele es im Spiel gibt, und nur die gewählte Karte. Neue Völker und Karten erhöhen also den Speicherbedarf einer Partie nicht, nur die Größe des Downloads. Jede neue Karte hält sich an dieselben 150 MB für die Mitte und 60 MB je Ecke.

## Dreiecke
| Figur | nah | mittel | weit | Schatten |
| --- | --- | --- | --- | --- |
| Soldat | 96.000 | 30.000 | 8.000 | auf „hoch“ fest 8.000 |
| Held | 150.000 | 50.000 | 15.000 | Stufe „weit“ |

- Soldaten bekommen dazu Zwischenstufen mit 64.000, 48.000, 20.000 und 12.000, damit das Bild sanft abstuft. Eine Stufe mit 3.000 gibt es nicht: Sie weicht am Fußsoldaten sichtbar ab (rund 5 Bildpunkte bei 48 m in Full HD, geprüft vom Polygon-Thread).
- Die nahe Stufe gilt für höchstens etwa zehn Figuren zugleich. Die 300.000er-Fassungen bleiben für Porträts, Menü, „Ultra“ und Unreal.
- Alle Figuren zusammen: 2,5 Millionen nah und weit, ohne Schatten.
- Arena mit Schatten: 3,2 Millionen in der Schlacht, höchstens 5 Millionen weit.
- Zeichenaufrufe der Arena, wenn der Schatten neu gezeichnet wird: höchstens 600. Stand 24.12. (Arena-Thread, gezählt): Schlacht 362, weit 631, Ecken 341 bis 567. Mit dem Schattenvorrat (`leistung/schatten/`) sinkt das weiter.
- Ruhige Schlacht mit 25 Figuren: rund 2,6 Millionen Dreiecke. Texturen der ganzen Arena mit vier Ecken: 334 MB von 390 MB.

## Regeln
1. Kein neuer Baustein geht heraus ohne: Zeit auf der RX 5700 XT in „hoch“, Dreiecke, Zeichenaufrufe, Speicher.
2. Die Messung je Baustein auf 4K macht der Look-Thread auf Paulos PC. Gemessen wird bei fester innerer Auflösung 0,76 auf 4K, sonst verdeckt die automatische Anpassung die Kosten.
3. Texturen werden beim Laden gepackt (Farbe BC7, Normalen BC5), siehe `leistung/texturen/LIESMICH.md`. KTX2 wird nicht verwendet: Der Entpacker startet auf der Seite nicht und die Dateien wären etwa zehnmal so groß. Figuren-Threads liefern normale Bilder, Breite und Höhe durch 4 teilbar, mindestens 512, Normalen mit `_n` am Ende des Namens.
4. Eigene Texturen für einen Truppentyp gibt es nur, wenn er im Spiel vorkommt. Nicht genutzte Völker und Helden werden nicht geladen.
5. Wer sein Budget überschreitet, spart im eigenen Baustein oder schiebt den Zusatz nach „Ultra“.

Pro Ecke gibt es nur noch ein Volk (Paulo, 24.12.). Das senkt auch den Speicher, weil je Team nur ein Truppensatz geladen wird.
