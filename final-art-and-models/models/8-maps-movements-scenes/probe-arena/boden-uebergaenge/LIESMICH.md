# Weiche Übergänge in den vier Ländern (24.12., für 0.8)
- `a/land_*_c.webp`, `a/land_*_n.webp` über `game/assets/arena/` kopieren. Namen, Größen, Wege und Laufregeln unverändert, `land_orcs_e` bleibt. Keine neuen Stoffe, keine neuen Netze, kein Mehraufwand im Bild.
- Statt des gleichmäßigen Randsteins: Trampelerde, Kies, Staub, Bewuchs in den Fugen, einzelne Reste des Randsteins; streckenweise wächst Gras (Untote: Asche) direkt über die Platten.
- Naht vor den Brücken: beide Seiten laufen auf 1 bis 4 m in denselben, gespiegelten Streifen aus Pflaster und Trampelpfad. Passt darum bei jeder Paarung der Völker.
- Beete der Untoten bleiben frei. Neu erzeugen: `python3 uebergang.py <volk> <quellordner> <zielordner>` (braucht ground.py und die Höhenbilder der Arena).

## Zweite Runde (24.12., 04:42 UTC): scharf aus der Nähe
- Alle Dateien aus `a/` nach `game/assets/arena/` kopieren: acht Bodenbilder neu, dazu `land_*_m.webp` (wo blanke Erde liegt, 1024) und `erde_d.webp` (nahtlose Feinkachel 3 m, 1024: R,G Neigung, B Helligkeit).
- `python3 einbau_erde.py <game/js/render/arena/arena-modul.js>` setzt beides in den Bodenstoff ein. Läuft auf quellstand-13 und auf der Fassung aus naechster-stand; bricht ohne Änderung ab, wenn eine Stelle fehlt.
- Kosten: zwei Bildlesungen je Bildpunkt auf den vier Ländern, gepackt etwa 1,3 MB je Bild auf der Karte (zusammen höchstens etwa 7 MB). Zeit nicht gemessen.
- Staub und Bewuchs reichen nur noch gut 1 m ins Pflaster, Fugen bleiben dunkel. Dahinter ist das Pflaster wie in quellstand-13.
- Bilder neu machen: `uebergang.py` (Länder, Masken), `erdkorn.py` (Feinkachel).
