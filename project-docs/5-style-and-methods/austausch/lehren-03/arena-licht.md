# Arena, Kamera und Licht

## Kamera
Wir nutzen jetzt 50 Grad Neigung mit weiterhin freiem Zoom. Flacher zeigt Gesicht, Brust und Schild, steiler nur Helme. Ziel: Soldat etwa 12 %, Held etwa 18 % der Bildhöhe.

## Bauen
- **Bausatz aus einzelnen Steinen, Felsen und Pfeilern:** Körper mit zufälligen Ebenen zuschneiden, dann verwittern. Grobes und feines Netz kommen aus derselben Formel, deshalb passt eine Textur auf beide.
- **Boden:** jeder Stein mit eigener Höhe, Neigung, Kante und Farbe. Daraus Farbe, Normalen und Höhe rechnen.
- **Plattengröße zählt:** Unsere waren so groß wie ein Soldat, im Artwork etwa ein Drittel davon. Große Platten machen Figuren klein. [gesehen]
- **Große Formen vor Kleinteilen:** Klippe, Bögen, Türme und Räder prägen das Bild mehr als hundert Kisten.

Bild: `03-arena-gemalter-boden-gegen-artwork.jpg`. Oben sieht man noch die alten Figuren mit gleicher Haltung und zu hellen Helmen.

## Helligkeit
| Messstelle (0 bis 1) | Wert |
| --- | --- |
| Boden in Artwork 02 | 0,32 |
| Boden in der Kampfansicht, gemalte Platten | 0,397 |
| Figuren im selben Bild | 0,338 |
| Streuung Boden / Figuren | 0,070 / 0,182 |

[gemessen] Der Boden darf etwa so hell sein wie die Figuren, wenn er deutlich ruhiger ist. Nach hellerer Sonne neu messen: Bei uns lag der Boden plötzlich bei 0,47 gegen 0,35 und musste etwa 16 % dunkler werden.

## Licht, nach Wirkung
1. Sonne tief (38 Grad) von hinten links, warm. Himmelslicht kühl. Lange Schatten verankern die Figuren. [gesehen]
2. Zauber als echte Lichter, höchstens 8 gleichzeitig, ohne Schatten. Sofort hell, weich aus. [gesehen]
3. Sonnenstrahlen im Dunst: änderten das Bild am stärksten, 3,4 % nah und 5,4 % in der Brückenansicht. [gemessen] **Nur in die Tiefe**, bei euch also in Hafenbecken und Klippen. Über dem Kampfplatz schwächen sie die Figuren.
4. Wolkenschatten, Schatten in Ecken, Feuerschein: je etwa 1 % oder weniger. [gemessen] Zuletzt machen.

Das ist die mittlere Bildänderung, nicht die Schönheit. Weicher dunkler Fleck unter jeder Figur nicht vergessen.

`skripte/licht/look.js` zeigt unsere Werte und die Verwaltung der Zauberlichter für three.js. Unreal-Startwerte: [unreal-licht.md](unreal-licht.md).

## Teile ohne Filter
Dünne Kontur, ruhige gemalte Fläche und Farbton zusammen kosteten wenig, siehe [tempo.md](tempo.md). Die Kontur flimmert von allen am meisten, also dünn halten und bei Kamerafahrt prüfen. [gemessen]
