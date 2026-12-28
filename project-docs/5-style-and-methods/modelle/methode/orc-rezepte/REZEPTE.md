# Orc surfaces: skin, cloth, iron, paint (Greentusk soldiers)
Look to match: modelle/orc-krieger/bilder/0.8/ (warrior) and the v4 sheets in bilder/v3. All colours are linear, before the game's light. Scripts are copies in `skripte/`; the function to read is named in brackets.

| Surface | Colour | Roughness / metal | How |
|---|---|---|---|
| Skin | sheet colour x (1.62, 1.86, 1.45), max 0.6 | about .62 / 0 | take it from the painted sheet; raised folds lighter and slightly yellower, hollows x .65, pale scars (.19, .15, .07) [feinschliff.farben, umhang2.tausch] |
| Team cloth | grey, median .30, range about .15 to .47 | .84 / 0 | team mask near 1 or 0, never between (turns pastel). FEW straight folds, visible weave, no folds that follow the muscles, or green and yellow read as bare skin. Dark woven bands and a dark leather hem in the paint, team mask 0 there [umhang2.quelle, umhang2.tausch, feinschliff.tuch] |
| Leather | (.030, .0155, .0085), worn edges + (.055, .036, .022) | .62 / 0 | .06 already looks pale pink in the game's sun [feinschliff.farben: gurt, lame1, lame2] |
| Dark iron | about .04 to .055 grey, slightly blue; edges up to .34 | .66 to .86, edges .4 / .48 to .85 | below roughness .6 on broad faces it turns to pale stone in low sun; rust (.09, .036, .015) in broad patches [feinschliff.farben: eisen, lame0; amboss.py] |
| Bright cutting edge | .46 to .50 | .34 / .95 | narrow band, uneven [umhang2.axt] |
| Horn, tusks, teeth | HORN in feinschliff.py | .45 / 0 | darker at the root |
| Hair | nearly black | .8 / 0 | the game shows it far brighter; darkened after the export [haarton.py] |
| War paint | team mask on worn iron, base .42 | as the iron | rough smear, no symbols [ruestung.schild] |

## Head
From a head sheet with front, exact side and back at one scale: sculpt in sheet pixels, project all three paintings, own hair roots [neukopf3.py]. No head sheet: project front and side of the model sheet the same way.

## Traps
- Hair needs its own small texture share (DENSITY in game_orc.py, mane .17), otherwise it eats half the atlas.
- Flat pale spots on forehead or ears: squeezed texture pieces. `kit.py` here lays such pieces flat (search `bad =`).
- Judge from behind with GREEN and YELLOW teams at 50 degrees; red hides cloth faults.
- One big export at a time (memory).
- Lighter levels: modelle/duenenfang/skripte-aufrecht/stufen.mjs. Goal about 92,000 / 46,000 / 20,000 / 8,000 + 3,000 shadow only, `fehlerMm` on each.
- Not allowed: wheels, gears, moths, hand symbols.
