# Round 2: rules for every agent
Goal of the owner: a footmen battle game at the visual level of the best commercial games in the browser. "Extremely high quality", "high-poly", **never childish, never generic**. Own designs, no other game's names, models, sounds, textures.

## Working together
- About 18 agents share 4 cores and 15 GB. **Every Blender build and every browser/node test over 5 s goes through `/root/fw/tools/q CMD`** (4 slots). Allow a Bash timeout of 600000 ms. Never start loops that hold a slot. Think and edit much, build little: aim for at most 25 builds per figure.
- Change only files you own (named in your task). Shared code (`tools/blender/kit`, `game/js`) belongs to someone else unless named: put helpers in your own unit file; if the kit has a real bug, fix it minimally, keep every signature and default, and report it. No git commands that change anything (the lead commits). Never delete or revert others' files. Kill only processes you started, by PID.
- No downloads, no paid services, no publishing, no messages to anyone. Do not start further agents.
- Look at your own pictures with the Read tool next to the reference, name what is worse than the reference, fix it, repeat. Stop when a critical art director would accept it, not when it merely works.
- Final report, under 200 words: files, what you checked and saw, numbers (triangles, KB), what is still weak. Be honest; "not checked" is a valid entry.

## Figures: raised bar
The two "gold standard" files in KIT.md show the technique, but they are **too plain**: large empty areas, wax-like skin, saturated colour, thin detail. Beat them clearly.
- References (look at them at full size, crop your unit with PIL, the design must be recognisably the same): `/mnt/project-files/footmen/bilder/voll/03-armee-menschen.jpg`, `04-armee-orcs.jpg`, `05-helden.jpg`, also `02-spielansicht-nah.jpg`, `12-modellblatt.jpg`. NOT the folder `v2`. Read-only.
- Layers: each body zone needs 3 readable levels: big shape, secondary parts (straps, lames, trims, pouches, stitched hems, cords), fine relief in the bake (engraving, seams, dents, rivets, weave, scars, pores).
- Embroidered or engraved ornaments on hems, trims and shields as stamps. Edge wear on metal, dirt toward the feet, cloth folds with real depth, strong AO.
- Proportions heroic, strong shoulders, readable from above (camera about 50 degrees down, unit about 90-130 px high). Heads and hands not doll-like, faces grim and adult. Relaxed asymmetry in guard pose.
- Colours restrained like the reference. Skin of orcs is olive with darker recesses, not bright green.
- **New budgets** (replace KIT.md section 6): soldier 8,000-11,000 triangles, 1024 px, up to 550 KB. Rider, crew, big beast up to 18,000, up to 1.0 MB (2048 px allowed). Hero 16,000-22,000, 2048 px, up to 1.2 MB. LOD1 as before.
- Animation counts as much as the model: weight, anticipation, follow-through, hit at 40 %. Heroes need `cast` and `ult`.
- Finish with `--final` into `game/assets/units/NAME.glb` + `.json`, check sheets for team 0 and 1, and `game/dev/crowd.html?only=NAME`.
