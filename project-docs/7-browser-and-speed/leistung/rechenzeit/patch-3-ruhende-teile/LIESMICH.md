# Patch 3: feste Teile der Arena ruhen lassen
Grundlage: quellstand-7 mit Patch 1, verträgt sich mit 1b und 2 (alle zusammen geprüft). `patch -p1 < ruhende-teile.patch`. Ändert view.js, arena/index.js, buildings.js.
three.js rechnete die Lage aller festen Steine, Bäume und Kasernenteile in jedem Bild neu. Jetzt nur noch, wenn sich etwas bewegt: Drehscheibe bei der Drehung, Kasernen beim Bauen, Treffen und Einstürzen. Lichter bleiben unverändert.
Wer später Teile der Arena bewegt, muss danach `updateMatrix()` aufrufen.

Bildvergleich: Start, Kampf, drehende Brücke und beschädigte Kaserne, alle Bildpunkte gleich.
Messung (Cloud, je 500 Bilder, zwei Läufe, ms Prozessor je Bild in three.js): 2,88 und 3,38 vorher, 2,74 und 3,13 nachher. Speichermüll 260 vorher, 215 KB je Bild nachher. Ein kleiner Gewinn, rund 5 bis 7 %, nahe an der Streuung der Messung. Eile hat er nicht.
