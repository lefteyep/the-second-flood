# Pfützen auf Scheibe und Brückenarmen: echtes Wasser statt gemalter Flecken (24.12.2026)
1. Alles aus `a/` nach `game/assets/arena/` (4 Bilder geändert: disc_c, disc_n, arm_c, arm_n; 2 neu: disc_p, arm_p).
2. `python3 einbau_pfuetzen.py <arena-modul.js>`; bricht ohne Änderung ab, wenn eine Stelle nicht passt. **Erst nach** `einbau_erde.py` (andersherum passt dessen Stelle nicht mehr).

- Kein Himmel mehr in der Bodenfarbe: Grund nur noch dunkel und nass. Wasser läuft zuerst in die Fugen, Steinköpfe schauen heraus.
- disc_p/arm_p: 0 bis .46 feuchter Rand (Rauheit bis .42), ab .49 bis .60 Wasser (Rauheit .07, Normale glatt mit kleinen Wellen).
- Im Wasser: gerechneter Wolkenhimmel, der sich mit der Kamera verschiebt. Das ist kein echtes Spiegelbild von Figuren oder Mauern. Sonne und Feuer glänzen über die normale Lichtrechnung.
- Kosten: ein Bildzugriff je Bildpunkt auf Scheibe und Armen; Rauschen nur in den Pfützen (rund 4 % der Fläche). Grafikspeicher zusammen etwa 8 MB. Zeit nicht gemessen.
- Pfützen kleiner oder heller: Zahlen in der Zeile mit `F_*3.2` (Stärke) und `pf=smoothstep(.49,.60` (Rand).
- Neu rechnen: `python3 spuren.py <zielordner>`; braucht die Ausgangsbilder aus der Arbeitsumgebung des Arena-Threads.
