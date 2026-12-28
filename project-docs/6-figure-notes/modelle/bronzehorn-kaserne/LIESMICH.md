# Bronzehorn barracks (three stages and ruin)

After bilder/v4/ember/paulo-entwuerfe/kaserne.png. Pictures: bilder/.

**Second version, 24 December, after Paulo's list.** What each stage adds: stufen.json.

| | building | stone | resting oxen | guards | all triangles |
|---|---|---|---|---|---|
| halle1 | 12,779 | 5,328 | 16,462 | | 34,569 |
| halle2 | 29,604 | 17,730 | 16,462 | 14,286 | 78,082 |
| halle3 | 56,909 | 33,048 | 32,924 | 28,572 | 151,453 |
| ruine | 12,798 | 6,924 | | | 19,722 |

Parts per building: `BH_<name>`, `BH_<name>_stein`, `BH_Ochse` (lying riding ox), `BH_Wache1/2` (coarse level of the mask warrior, bronzehorn/maskenkrieger). Oxen and guards are instances; their places are also listed under `sockets` in the json (socket_ox_L/R, socket_gallery_01..04, 3x4 row matrices). The game may ignore `sockets`. When the ox or the warrior changes: rerun ruhe.py + pose.py or wache.py, then tex.py, build.py, webp.py.

## Into the game (tested in a private copy only)
1. Copy spiel/bau_bronzehorn.json and spiel/bronzehorn_c|n|x.webp to assets/arena/.
2. js/render/arena/index.js, ECKE: add `Bronzehorn: 'bronzehorn'`.
3. js/render/arena/arena-modul.js, four small changes:
   - cloth shader choice: `/^(elf|team)/` becomes `/^(elf|team|bronzehorn)/`
   - texture list: load bronzehorn_c, _n, _x when `ecken` includes 'bronzehorn'
   - where a part gets its index: if `q.ao` exists, expand it to a three-value `color` attribute (Uint8, normalized): soft baked shadow
   - that material needs `vertexColors: true` for this group
Not measured on the PC yet. Oxen and guards are the larger half of stage 3; leaving the guards away from afar is the first saving.

The zigzag is one unbroken band again (Paulo's wish), muted, on felt that sags between the poles. Fleeces and slanting ropes cover it at the back and sides, so it is not a closed ring from above: bilder/von-oben-2.jpg, game camera: bilder/spielkamera-2.jpg.
Traps: the arena loads textures flipped, so v = 1 - v. The cloth shader greys and darkens; skripte/webp.py undoes that.
Neighbouring barracks stand 14 m apart, so nothing may be wider than about 13 m.
Build: tex.py, ruhe.py, pose.py, build.py, webp.py (in skripte/).

- 24 December, 05:15 UTC: only the three webp pictures changed. Fur hems and the resting oxen are now warm cream like the riding ox (bilder/stufe-3-neue-farben.jpg). The json is the same.
- 24 December, third round: the three webp pictures changed again, warm cream for fur, zigzag and resting oxen in the light of quellstand-15-zwischen (bilder/stufe-3-neuestes-licht.jpg, spielkamera-neuestes-licht.jpg). That quellstand holds an older bau_bronzehorn.json (2.8 MB); replace it with spiel/bau_bronzehorn.json (6.1 MB), the shape after Paulo's list. Code changes 2 to 4 are already in that quellstand; both files ran there without a change.
