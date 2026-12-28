# Bewegungen des Orc-Kriegers
26 eigene Bewegungen, 30 Bilder je Sekunde, 30 Gelenke, 1412 Bilder (47 s). Nichts stammt vom Fußsoldaten. Gleiche Namen wie beim Fußsoldaten, deshalb läuft er mit derselben `crowd.js` (fusssoldat/spiel/).

- `spiel/OR_Warrior.glb` + `.json`: rohe Figur mit allen Bewegungen, drei Detailstufen. Farbe und Oberfläche der Figur sind noch nicht endgültig.
- Kampfstand nach `bilder/v3/orcs-krieger-v4-kampfhaltung.png`: `ready`, `ready2` (wippt vor dem Sprung), `ready3` (droht).
- Stehen: `idle`, `idle2` (schnüffelt, schüttelt die Mähne), `idle3` (stampft). Gehen: `walk` 0,91 m/s, `walk2` 0,89 (Axt erhoben). Laufen: `run` 3,58 (Schild als Ramme), `run2` 3,37 (Galopp auf allen vieren).
- Schläge: `attack` (Hieb des Blatts bis zum Boden), `attack2` (Mähhieb), `attack3` (Schildstoß), `attack4` (Rückhand von unten), `attack5` (Hauer und Amboss-Schulter), `attack6` (Sprunghieb). Moment des Treffers je Schlag in der JSON unter `hit`.
- `hit1`, `hit2`, `hithard`, `block1`, `block2`, `death` (aufs Gesicht), `death2` (auf den Buckel), `death3` (Knie, letztes Brüllen, zur Seite), `victory` (brüllt), `victory2` (stampft, schlägt auf den Schild).

Er ist viel breiter als ein Mensch. Im Test brauchte er etwa 1,1 m Abstandsradius statt 0,85, sonst stecken die Orcs ineinander.

## In eine neue Figur einsetzen
Gleiche 30 Gelenke vorausgesetzt: `BANK=.../skripte/out/orc.json node ../fusssoldat/skripte/einbau.mjs SPIEL IN.glb AUS.glb`.
Neu rechnen: `dump.mjs` (Punkte der Figur für die Bodenprüfung), `orc.py`. `omotion.py` braucht `motion.py` und `clips.py` aus fusssoldat/skripte im Ordner darüber. `settle()` lässt die Toten wirklich liegen (Ergebnis in `lie_*.npz`).

Cleaver (2026-12-24, after Paulo's verdict): in idle and ready the haft points outward and the blade lies nearly flat, broad side to the 50 degree camera from all four sides (`bilder/cleaver-four-sides.jpg`). Old data: `skripte/out/vor-verdict/`.
