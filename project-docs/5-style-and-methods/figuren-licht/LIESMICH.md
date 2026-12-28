# Licht und Schatten auf Figuren und Kasernen
Patch gegen quellstand-28: `patch -p1 < figuren-licht.patch` im Ordner, der `game/` enthält. Für die Fassung nach 0.8.

- Neu: `game/js/render/figurenlicht.js` (alle Werte). Je eine kleine Stelle in `materials.js`, `overlay.js` (Fleck unter Figuren, Art 2) und `arena/arena-modul.js` (Himmelslicht, Ende von `patch()`).
- Figuren: Falten halten die Sonne ab, Verlauf hell nach dunkel, zu den Füßen dunkler, warmer Schein vom Boden, warme Kante nur auf der Sonnenseite. Nah vor der Kamera (Heldenszenen) wird der Verlauf ausgeblendet, sonst werden Gesichter zu dunkel.
- Kasernen: am Fuß dunkler, gleicher Verlauf, warme Kante, warmer Schein vom Boden.
- Himmelslicht (.44, .485, .60) x 2.85 statt (.38, .53, .84) x 2.8: Schatten dunkel und fast neutral statt marineblau, nie schwarz. Karten mit eigener Himmelsfarbe behalten ihre.
- Zwei Stärken in derselben Datei, gleiche Rechenarbeit: `normal` (VORGABE) und `stark` (Sonne 10.4 statt 8.8, mehr Unterschied zwischen hell und dunkel). `?licht=stark` zeigt die zweite.
- Kein neues Licht, keine neue Textur, kein neuer Durchgang, kein zusätzlicher Schattenzugriff. Mehr Rechnen je Pixel.

Schalter zum Messen: `?ohnelicht` (alles wie Stand 28), `?ohnelicht=figur` (Figuren und Fleck), `?ohnelicht=bau` (Kasernen). Nur das Ganze ohne Angabe schaltet auch das Himmelslicht zurück.

RX 5700 XT, 4K High, 0.76 (Messung über den Koordinator, vor der Aufhellung der dunkelsten Töne, seither nur Zahlen geändert): ganzes Bild nah 0.3 ms, Figuren nah 0.31, bei Höhe 22 0.15, Kasernen 0.05 bis 0.08 ms.
Geprüft ohne Grafikkarte: Hauptkarte High, Hafen Low mit Tideshell, Bronzehorn, Dunefang, sechs Heimatkarten Medium, gepackte Fassung mit Seitenregeln, Auftritte von Captain, GraveKing, Rauk, 43 Regeltests bestanden.
Offen: Zusammenspiel mit den Patches der Schatten- und Arena-Threads; Heldenszenen mit `stark`.
Fallen: Füllflächen in Toren haben Normalen der Länge 0, ohne Abfrage leuchten sie braun. Eine Kante auf dünnen Strähnen zerfällt in weiße Punkte.
