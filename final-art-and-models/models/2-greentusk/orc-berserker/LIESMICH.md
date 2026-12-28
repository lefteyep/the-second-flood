# Orc berserker (OR_Berserker), version 0.8
Built by hand after `bilder/v3/orcs-berserker-v4-modellblatt.png`: roaring head (the warrior's head sculpt, jaw torn open, one great tusk on his left), naked scarred body, iron spine with glowing stars, torn team cloth, shackles with torn chains, iron cleaver (right, itemR) and sickle (left, itemL).

| Path | What |
|---|---|
| `spiel/OR_Berserker.glb` + `.json` | game file: 92,000 / 46,000 / 20,000 / 8,000 triangles + 3,000 for the shadow only, `fehlerMm` on each, 31 movements, team mask in the alpha of the colour texture, own glow texture for the stars |
| `spiel/leicht/` | the same from 46,000 triangles down (6.5 MB instead of 9.8) |
| `stufen/OR_Berserker_voll_0.8.glb` | full model, 318,000 triangles |
| `texturen-4096/` | colour, normal, surface in 4096 |
| `bilder/0.8/` | comparison with the painting, four team colours from in front and behind, beside the others, battle |
| `skripte/` | everything it was built with |

Steps: `bers.py` (shape, in the pixels of the sheet) -> `malt_b.py` (colours; skin, scars and relief come from the three painted views, unseen places borrow from seen skin nearby) -> `game_bers.py` (skeleton, weights, export, about 8 minutes) -> `probe_b.sh` (textures, lighter levels with `modelle/methode/stufen.mjs`) -> movements from `bewegungen/orc-berserker/bers.json` with `einbau.mjs`.
`GLOW=1` for `orcglb_b.py` writes the glow texture; without it the stars stay dark.
The mane is made of solid grooved locks. A first version from thousands of thin hairs looked like wire from the battle camera.

Tested in a copy of quellstand-15: all four team colours, one fight scene and a whole match, no errors. Death poses only calculated, not watched in the game: the mane may sink up to 0.5 m into the ground. Frame rate on the PC not measured.
Still different from the painting: skin lighter and cooler, mane stiffer and more upright in front, jaw a little less open.

## 0.9 (2026-12-24, 23:40 UTC), nach der Kritik von Gemini
- Neue Spieldateien: `spiel-0.9/` (fein) und `spiel-0.9/leicht/`, gleiche Namen, gleiche Bewegungen. Die 0.8-Dateien in `spiel/` sind unverändert der Rückweg.
- Neu: Haare als schwere, nach hinten fallende Strähnen (maehne.py); Krieger kürzerer Bart, breite stumpfe Zähne; Berserker ein Hauer, offenes Maul, tiefer zerrissenes Tuch; Axtwerfer zerrissener Umhang mit langen Spitzen, matte Olivhaut, dunkles Eisen.
- Geprüft in quellstand-29 mit Licht- und Rand-Patch: vier Farben vorn und hinten, Kampf, 5 Minuten Partie, 0 Fehler. Bildzeit auf dem PC nicht gemessen.
- Bilder: `bilder/0.9/`. Skripte aller drei: `modelle/orc-berserker/skripte/0.9/`.
