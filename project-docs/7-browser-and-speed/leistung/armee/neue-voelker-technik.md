# Neue Völker: was die Darstellung braucht
Planung, noch nichts davon gebaut außer dem Umkreis (in armee.patch). Mengen sind gerechnet, nicht gemessen.

## Dünenfang (Vierbeiner)
- **Umkreis:** richtet sich jetzt nach der Körperlänge in der Grundhaltung. Reicht eine Bewegung weit darüber hinaus (Sprung), muss das Modell das melden.
- **Nachgeben bei Treffern:** Der Shader kippt alles oberhalb der Hüfte (36 % der Höhe). Das passt für Zweibeiner, einen langen Tierkörper verzerrt es. Vierbeiner brauchen eine eigene Einstellung in der .json (schwächer oder aus) und dafür echte Trefferbewegungen.
- **Fleck unter der Figur:** ist rund. Für lange Körper ein Oval entlang der Blickrichtung, die Form kann das schon.
- **Fell:** keine durchsichtigen Haarstreifen für ganze Trupps. Fell malen und nur Kragen und Rücken mit festen Büscheln formen, sonst flimmert es und kostet viel je Bildpunkt.
- **Gelenke:** eigenes Skelett ist möglich, höchstens 3 Gelenke je Punkt.

## Trossfeuer und Kielwende (Mäntel, Rümpfe)
- Große Flächen sind kein Nachteil: Sie werden zuerst gezeichnet und verdecken Boden.
- **Nichts Verdecktes bauen:** keine Beine unter dem geschlossenen Mantel, kein Innenleben im Rumpf, das man nie sieht. Diese Punkte würden trotzdem bewegt.
- Mantel und Rumpf als geschlossene Körper mit Dicke bauen, damit nur Vorderseiten gezeichnet werden müssen.
- Glut über die Leuchttextur, kein eigenes Licht je Figur.

## Eidlose (Salzsäulen)
- Bis zu 12 je Spieler, bei drei Spielern je Volk also 36.
- Beim Laden je Todesbewegung ein starres Netz aus einem festen Bild der Bewegung ausrechnen, eine Bildstufe (12.000 bis 20.000 Dreiecke) und ein Schattennetz. Danach liest die Grafikkarte dafür keine Gelenkdaten mehr. Alle Säulen einer Haltung sind ein Zeichenaufruf.
- 2 bis 3 feste Haltungen je Truppentyp reichen, Drehung und Größe sind je Säule frei. Mehr Haltungen kosten nur Speicher und Aufrufe.
- Dreiecke gesamt bei 36 Säulen: etwa 0,4 bis 0,7 Millionen im Bild, dazu 0,3 Millionen Schatten. Das muss ins Figurenbudget von 2,5 Millionen.
- **Vom Völker-Thread nötig:** eine Bewegung `death`, die stehend endet, und das Bild, in dem die Figur erstarrt.
- **Von den Regeln nötig:** Ereignisse „Säule entsteht“ (Art, Ort, Richtung, Nummer) und „Säule zerbricht“.

## Laden
Nur Völker der Partie laden, höchstens vier. Nicht benutzte Truppen kosten sonst Grafikspeicher, auch ohne im Bild zu sein.
