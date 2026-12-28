# Bewegungen des Fußsoldaten (Menschen)

26 Bewegungen, 46 Sekunden, 30 Bilder je Sekunde, auf den 24 Knochen des Fußsoldaten (Namen, Reihenfolge und Ruhehaltung unverändert). Passt auf jede Fassung der Figur mit diesem Skelett.

| Gruppe | Namen | wozu |
|---|---|---|
| Ruhe | idle, idle2, idle3 | aufrecht, Blick umher, Gewicht verlagern |
| Kampfhaltung | ready, ready2, ready3 | tief, Schild vorn und nach oben geneigt (Teamfarbe aus 50 Grad sichtbar), nach bilder/v3/schlacht-sonnenuhr.png |
| Gehen, Rennen | walk, walk2, run, run2 | 1,3 und 4,4 / 3,4 m/s |
| Angriffe | attack (von oben), attack2 (von unten), attack3 (Stich), attack4 (Rückhand), attack5 (Schildstoß), attack6 (schwerer Hieb) | Treffer bei etwa 41 % |
| Getroffen, Block | hit1, hit2, hithard, block1, block2 | |
| Tod | death (rückwärts), death2 (nach vorn), death3 (halbe Drehung) | |
| Sieg | victory, victory2 | |

## Einbauen
1. `spiel/HU_Footman.glb` und `.json` nach `game/assets/units/`. Form und Farben sind die von Spielversion 0.2 (quellstand-3).
2. `spiel/crowd.js` ersetzt `game/js/render/crowd.js` aus quellstand-3; `spiel/crowd.patch` zeigt nur die Änderungen. Alte Figuren ohne die neuen Namen laufen unverändert weiter.
3. Kommt eine neue Figurdatei (andere Farben, mehr Dreiecke), Bewegungen neu einsetzen: `node skripte/einbau.mjs <Quellordner> <Figur.glb> <Ziel.glb>`. Die alten Bewegungen in der Datei werden ersetzt.

## Was crowd.js Neues kann
- Findet Spielarten von selbst: attack, attack2 ... idle, idle2 ... Jeder Soldat hat eigene Gangart, eigenen Takt und wechselt die Haltung alle 2,5 bis 7,5 Sekunden. Nie zweimal derselbe Angriff hintereinander.
- Kampfhaltung, sobald ein Gegner näher als 7 m ist, und noch 4 Sekunden danach.
- Rennen statt Gehen ab etwa 2,9 m/s, Schrittphase bleibt beim Wechsel erhalten.
- `crowd.react(id, 'hit1' | 'hit2' | 'hithard' | 'block1' | 'block2')` für das Treffer-Modul. Bis dahin wählt die Menge selbst; `crowd.autoReact = false` schaltet das ab.
- Sieger jubeln, wenn `sim.over` gesetzt ist.
- JSON: `speed`, `hit` (Anteil je Angriff), `deathLand` (Sekunden bis zum Aufschlag).

## Herkunft
Gerüst vieler Bewegungen: Quaternius, Universal Animation Library 1 und 2, CC0. Haltungen, Stiche, Schildstoß, Block, Tod nach vorn, Jubel, Schild, Klinge und Stoff sind eigene Arbeit in `skripte/clips.py` und `skripte/motion.py`.
Neu rechnen: `python skripte/clips.py` (numpy, scipy; etwa 10 Sekunden).

## Gemalter Fußsoldat (24.12.)
`spiel/HU_Footman.glb` ist jetzt der gemalte Fußsoldat mit denselben 26 Bewegungen und drei Detailstufen (95.999 / 31.999 / 8.319 Dreiecke) in einer Datei.
`skripte/lodbau.mjs SPIEL LOD0.glb LOD1.glb LOD2.glb AUS.glb` baut die Datei aus den drei web/-Dateien des Figuren-Threads: Es legt die Teammaske in den Alphakanal der Farbtextur (dort liest das Spiel sie, sonst wird die ganze Figur blau) und bindet lose Nieten an die Fläche darunter. Danach `einbau.mjs`.

## Aufrechtere Haltung (24.12., 2. Fassung)
Nach den fünf Soldaten links in bilder/v3/schlacht-sonnenuhr-v5.png: ready, ready2, ready3 stehen fast aufrecht (5 bis 9 statt 14 bis 21 Grad Neigung), breiter Ausfallschritt, Schild weiter vor dem Körper (Platz für dickere Arme), Schwert tief nach vorn. Alle sechs Angriffe und walk2 laufen durch `upright()` in clips.py: Neigung über 12 Grad wird größtenteils herausgenommen, das Gesicht bleibt beim Gegner. Namen, Längen und Trefferzeiten sind unverändert.
Bilder: bilder/aufrecht-im-spiel.jpg, bilder/aufrecht-haltungen.jpg
