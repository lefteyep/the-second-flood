# Bewegungen von Yrsa Falkenhall (HE_Captain)

29 eigene Bewegungen, 57 Sekunden, 30 Bilder je Sekunde, auf ihren 32 Knochen (Liste: ../SKELETT.md). Langschwert in beiden Händen, Umhang, Zopf, Federschultern und Rock schwingen mit. Keine fremde Quelle.

| Gruppe | Namen |
|---|---|
| Ruhe | idle, idle2 (Schwert über der Schulter), idle3 |
| Kampfhaltung | ready (Pflug), ready2 (Dach), ready3 (Schwanzhut) |
| Gehen, Rennen | walk 1,03, walk2 0,97, run 4,73, run2 4,55 m/s |
| Angriffe | attack (Zornhau), attack2 (von unten), attack3 (Stich), attack4 (Querhau), attack5 (Scheitelhau), attack6 (ganze Drehung) |
| Fähigkeiten | cast (Q, Schildstoß: Schulter und Knauf), castw (W, Sammelruf: Schwert zum Himmel), ult (R, Falkensturm: tiefer Sprung hinter der Spitze) |
| Rest | hit1, hit2, hithard, block1, block2, death (nach vorn), death2 (auf den Rücken), death3 (auf ein Knie, zur Seite), victory, victory2 |

## Einbauen
1. Bewegungen in eine neue Figurdatei setzen: `BANK=<hier>/skripte/out/yrsa.json node skripte/einbau.mjs <Quellordner> <Figur.glb> <HE_Captain.glb>`. Daneben entsteht die .json; height (1.85) und muzzle ([0, 1.35, .5]) einmal eintragen, sie bleiben erhalten, wenn die .json neben der Figurdatei liegt.
2. crowd.js, startCast: `const c = key === 'R' ? r.t.ult : r.t.clips['cast' + String(key).toLowerCase()] || r.t.cast;` Sonst spielt W dieselbe Bewegung wie Q.
3. `spiel/HE_Captain.glb` ist die ROHE Figur und nur zum Ansehen: Farben nur an den Punkten, keine Textur, keine Teammaske, eine einzige Detailstufe. Das Spiel zeigt sie ohne Anpassung nicht richtig. Auf die fertige Figur warten.

## Bekannt
- Beim gehobenen vorderen Knie (ready, walk, attack3) kommt der braune Oberschenkel durch den Federrock. Das ist Form oder Gewichtung, nicht Bewegung.
- Der Umhang bleibt seit 24.12., 01:05 UTC, in Kampfbewegungen dicht an den Beinen: der Saum steht höchstens 55 cm hinter der Hüfte statt bis 110 cm. Beim Rennen weht er weiter frei. Schalter: `near` in ymotion.py.
- Im dichten Gedränge können Schilde der Orcs weiter durch Umhang und Arme gehen (nach der Umhang-Änderung nicht neu im Testkampf gefilmt).
- Auf Paulos Grafikkarte nicht gemessen.

Neu rechnen: `python skripte/yrsa.py` (numpy, scipy, numba; etwa 30 Sekunden), Sprungprüfung: `python skripte/jumps.py`.

## Neu am 24. Dezember, 3 Uhr UTC: Schwert frei vom Körper
In idle, ready, walk und run (alle Varianten) steht die Klinge jetzt nach rechts außen, von vorn und hinten aus 50 Grad gesehen frei neben ihr (`bilder/sword-clear.jpg`, Zeilen: vorn, links, hinten, rechts). Im Ruhestand steht der linke Arm weiter von der Hüfte ab. In `ult` weht der Umhang nach hinten hinaus (`bilder/ult-cloak.jpg`). Gelenke, Clipnamen, Längen und Trefferpunkte sind gleich geblieben. Gültig sind `skripte/out/yrsa.bin` und `yrsa.json`; die Spieldateien HE_Captain in `spiel/` und in `../flut/spiel/` haben noch die alten Haltungen.
