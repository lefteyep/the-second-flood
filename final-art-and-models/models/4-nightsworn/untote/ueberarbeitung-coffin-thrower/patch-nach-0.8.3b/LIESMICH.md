# Feuer des Coffin Thrower und Schlachtreste, für den Stand nach 0.8.3b
1. `patch -p1 < feuer-und-reste.patch` im Ordner, der `game/` enthält (ändert materials.js und arena-modul.js, neu: arena/reste.js).
2. UN_CoffinThrower.glb und .json zusammen mit dem Patch tauschen. Einzeln passen sie nicht: Das neue Netz GEIST hat nur 28 Dreiecke, die der neue Stoff zur Kamera aufstellt.
- `createUnitGhostMaterial` ist damit nur noch für Feuer da. Eine Figur mit Geisterbändern (archivierter Necromancer) braucht einen eigenen Stoff.
- Leichtere Stufen neu rechnen: stufen_geist.mjs mit GEIST=<T_CoffinThrower_O.png> GEISTTRI=1 GEISTSTUFE=0 FEUER=14.
- Nur ohne Grafikkarte geprüft, nicht unter Windows.
