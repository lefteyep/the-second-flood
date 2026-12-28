# Kleine Karte: jede Ecke zeigt ihr eigenes Volk (24.12.2026)
Vorher: nur Menschen und Orcs hatten ein eigenes Bild, die anderen fünf Völker zeigten die Menschenecke.
1. `game/` über den Quellstand kopieren (sieben Bilder, ersetzt auch Menschen und Orcs).
2. `git apply kleine-karte-15.patch` (passt auf quellstand-15-zwischen; ändert ui/minimap.js, ui2/karte.js, tools/karte.mjs, tools/karte.py, tools/dist.mjs).

- Geladen werden nur die Bilder der Völker in der Partie, je 200 bis 250 KB. Fehlt eins, erscheint die Menschenecke.
- Die Bilder zeigen die neuen Böden aus modelle/probe-arena/ecken-neue-voelker/.
- Solange neueVoelker aus ist, lässt tools/dist.mjs die Bilder der drei neuen Völker weg.
- Neu aufnehmen nach geänderten Böden: `node tools/karte.mjs 45 [Volk ...]`, dann `python3 tools/karte.py [Volk ...]`.
- Angesehen in zwei laufenden Partien (alle sieben Völker) in beiden Oberflächen, ohne Fehler: vergleich.jpg.
