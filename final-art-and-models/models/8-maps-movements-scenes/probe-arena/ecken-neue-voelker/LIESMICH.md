# Ecken von Tideshell, Bronzehorn und Dunefang (24.12.2026)
1. `a/` nach `game/assets/arena/` (je Volk Farbe _c, Relief _n, Maske _m; Tideshell dazu land_see_p = Wasser der Gezeitenbecken). Ersetzt die drei vorläufigen Farbbilder.
2. `python3 einbau_ecken.py <arena-modul.js>` (ecken_neu.js.txt muss daneben liegen). Voraussetzung: Pfützen- und Glut-Einbau sind schon drin. Geprüft: lässt sich auf quellstand-15-zwischen direkt einbauen, auf arena-modul-0.8.js nach den beiden Einbauten. Im Spiel angesehen auf quellstand-14-zwischen.

- Tideshell: Watt mit echten Wasserbecken, Riesenkorallen statt Bäumen, Tang, Muscheln, Pfähle, Körbe, Anker; Leuchtturm mit Schneckenhausdach.
- Bronzehorn: goldenes Gras, Basaltplatten und -säulen statt Bäumen, Hornbogen mit Bernstein, Lampen; Basaltkrone mit zwei Riesenhörnern.
- Dunefang: Dünen mit Rippeln, Stoßzähne statt Tannen, tote Bäume, Gerippe, Schichtfelsen, Krüge; Sandsteinfeste.
- Korallen, Säulen und Stoßzähne stehen genau an den alten Baumstellen, die Hindernisse der Regeln bleiben also gleich.
- Dreiecke je Ecke (ein Netz): Tideshell 83.730, Bronzehorn 43.470, Dunefang 77.096 (zum Vergleich Steelcrown 16.528); dafür entfällt das Laub bei Tideshell und Bronzehorn. Höchstens ein Zeichenaufruf mehr je Ecke (kleines Netz `Eckenlicht`).
- Grafikspeicher zusätzlich je Ecke etwa 13 MB (eigenes Relief 3072 und Maske), gerechnet mit 1 Byte je Bildpunkt; Tideshell 1 MB mehr. Zeit nicht gemessen.
- Neu rechnen: skripte/ground.py land 4096 <see|bronzehorn|duene>, dann uebergang.py <volk> neu/q neu/z. Nur ein Lauf zugleich.
- Kaserne der Dunefang: modelle/duenenfang-kaserne/ (eigenes Paket, danach einbauen; beide zusammen auf quellstand-15-zwischen angesehen).
- Offen: die kleine Karte zeigt für die drei noch die Menschenecke.

## Zweite Fassung (24.12.2026, 06:05 UTC), ersetzt die erste vollständig
Auf ein frisches arena-modul.js einbauen, nicht auf eines, in dem die erste Fassung schon steckt.
- Becken: nasser Saum, Tiefe, Lichtnetz, Schaum am Ufer. land_see_p.webp: G = Wasser, neu R = Abstand zum Ufer.
- Korallen: Teller, dünnes Geäst, Knollen. Keine dicken Einzeläste mehr, die sahen von oben wie Hände aus. Basalt ungleich hoch, gebrochen, mit Flechten.
- Feste der Dunefang: Sandsteinblöcke, Zinnen, Tor mit Holzflügeln, zerrissenes Tuch.
- Boden weht weich aufs Pflaster (uebergang.py).
- Hohes (Stoßzähne, Hornbogen, Lampen, Gestelle, Felsstapel, Anker) steht jetzt an den vorhandenen Hindernissen. Frei im Weg stehen nur noch niedrige Dinge bis etwa 1,7 m, durch die Einheiten hindurchlaufen, wie bisher bei Mauerresten. Hindernisse im Spielcode unverändert.
- Dreiecke des Kleinteil-Netzes: Dunefang 91.184, Bronzehorn 45.102, Tideshell 106.118 (Steelcrown 16.528). Keine neuen Bilder, keine neuen Zeichenaufrufe gegenüber der ersten Fassung. Zeit nicht gemessen.
