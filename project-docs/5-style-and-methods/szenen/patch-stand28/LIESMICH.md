# Hero scenes: two patches for state 28
Run in the root folder with `patch -p1 < ...`, in this order.

## 1. szenen-bilder-stand28.patch (visible faults, small, meant for 0.8)
Changes render/crowd.js, render/buildings.js, szenen/regie.js.
- **Defeat:** the hero's own body from the battle is hidden during the scene, for all races. Fallen soldiers within 7 m are hidden too. Flying rubble stays 6.5 m away from the figures.
- **Second hero:** no double figure in the very first picture. crowd.js now asks `crowd.ausblenden(r)` while drawing instead of reading a mark set before.
- **Victory and defeat:** the scene always plays in front of the middle barracks of the corner. The outer ones stand in corn, grass and bushes. With three barracks in the corner it plays 10 m further out, otherwise the outer ruins hide the army.

## 2. szenen-start-stand28.patch (for 0.8.1)
Changes main.js, ui/hud.js, ui/minimap.js, tools/szenen-ablauf.mjs. Same content as the old szenen-stand27.patch, which no longer fits main.js of state 28 (kept in alt-stand27/).
- Small map unpacked behind the loading picture (83 ms gap on the PC, not timed again yet).
- Second hero bought before its figure is ready: the entrance follows within 5 s, but not while the pause menu is open.

## New full models of Tamrin and Orvell
`../neu/game/assets/units/voll/HE_WarPriest.glb` and `HE_StormMage.glb` belong to the new battle files in modelle/steelcrown-helden/{tamrin,orvell}/spiel/. Only swap battle file and full model together, otherwise the scene falls back to the battle model.

## 33 ms at scene second 4.0
Counted picture by picture from second 3.2 to 4.7 with Yrsa: no new shader, texture or mesh, no upload, processor time even. What falls there is the hero's first sentence (audio.js, intro, 4.7 s after the scene is started behind the loading picture). That is a guess, not proven. Test on the PC: the same start with sound muted. Nothing was changed.

## Checked in the cloud, from source
- `tools/szenen-ablauf.mjs`: with patch 1 alone ablauf and sieg; with both ablauf, spaet and zuspaet. All good.
- Pictures on state 27 code: defeat as Human in three corners, as Undead in a corner with three barracks; victory as Orc in two corners with three barracks. Ground around the stage counted for all four corners on the sundial and six home maps: nothing within 5 m.
- Defeat as Orc and as Elf (three barracks) also looked at, with the code of state 28 and both patches.
- Not checked: the built version.
