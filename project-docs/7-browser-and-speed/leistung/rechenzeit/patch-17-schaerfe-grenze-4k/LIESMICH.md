# Patch 17: oberste Schärfestufe auf 4K bei 0,84

Eine Zahl in `game/js/render/post.js`: `decke` in „high“ von 8,6 auf 5,9 Millionen Bildpunkte. `patch -p1 < schaerfe-grenze-4k.patch`, unabhängig von Patch 16.
Wirkt nur über rund 5,9 Millionen Bildpunkten, also auf 4K. Bei 2560x1440 und 1920x1080 bleibt die volle Stufe 1,0.

## Was es bringt
- 87 MB weniger, sobald die Schärfe sonst über 0,84 gestiegen wäre. Gezählt in der Cloud bei 4K: ohne Patch 2.743 MB, beim Aufstieg über 0,84 dann 2.862 und 2.832 MB (Bilder unverpackt, darum so hoch). Mit Patch kein Zuwachs beim Aufstieg.
- Keine Neuanlage der Bildpuffer mitten in der Partie.
- 30 % weniger Bildpunkte als bei 1,0, also mehr Luft, wenn ein schwerer Kampf beginnt.

## Was es kostet
`vergleich-100-092-084.png`: derselbe eingefrorene Kampf auf 4K, Ausschnitte in Originalgröße, links 1,0, Mitte 0,92, rechts 0,84. Nebeneinander sehe ich nur an einzelnen Haaren einen Hauch Unterschied.
Gemessen gegen 1,0: 0,92 weicht bei 4,6 % der Bildpunkte um mehr als 16 von 255 ab, 0,84 bei 5,3 %, 0,76 bei 6,3 %. Es sind feine Haare und Kanten.
Nicht geprüft: Flimmern an Haaren in Bewegung und das Bild am echten 4K-Schirm.

Zurücknehmen: die Zahl wieder auf 8.6e6 setzen.
