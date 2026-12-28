# Fur in the browser game: what works (24.12.2026)
Tested on two own test bodies (wolf 2.4 m, ox 3.4 m) in three.js r188, 4x MSAA, camera 38 degrees lens, 50 degrees pitch, inner picture 2918 x 1642 (4K at 0.76). The bodies are only test tools, not designs.
**Not measured yet:** time on the RX 5700 XT, moving skeletons, the real game light. `fell-messen.html` measures the time (open in Chrome, wait for "Done.").

## Decision
**Painted fur on the body plus slender solid locks where the fur is long.** No shells, no flat hair cards. Pictures: `bilder/wolf-comparison.jpg`, `bilder/ox-wool.jpg`.

| Wolf | triangles near / middle / far | pixels calculated per visible pixel, near / middle / far | shimmer at 13.5 m (middle level) |
|---|---|---|---|
| painted only | 16,000 / 5,000 / 1,500 | 1.07 / 1.07 / 1.07 | 1.7 |
| **slender locks (body included)** | **39,600 / 9,100 / 2,700** | **2.1 / 1.6 / 1.4** | **2.4** |
| slender locks, cut-out tips | same | 2.0 / 1.5 / 1.4 | 2.5 |
| broad clumps everywhere | 36,200 / 11,800 / 3,300 | 2.0 / 1.6 / 1.8 | 3.0 |
| flat cards, cut out (no cheaper level built) | 15,400 | 2.4 / 2.3 / 2.3 | 4.0 |
| shells, 16 near and 8 middle | 272,000 / 45,000 / none | 6.2 / 3.4 / - | 10.1 |

Shimmer: how much a pixel's error against a 16 times finer picture changes while the picture slides by one pixel (0 to 255, lower is calmer). The shells' strand pattern had no softening with distance; a better one would shimmer less, but would still cost more pixels.

## Recipe for one lock
- **Width in centimetres, not in proportion to the animal.** Near level: wolf mostly 2 to 4 cm (a broader under-layer up to 6), ox 4 to 7 cm. At 7 to 12 cm the ox looked like it had thorns or leaves instead of wool. A bigger animal gets more locks, not wider ones.
- Length 5 to 12 times the width. Widest at a third, long taper, narrow tip.
- Near level: 4 rows of 3 points (about 11 triangles). Middle and far: 3 rows (about 7).
- Cross-section only a very low ridge (height a quarter of half the width). Higher ridges look like leaves.
- **Normals: take the body's normal under the root**, tilted sideways by only about 11 degrees at the lock's edges. This is what makes many locks read as one coat. Do not use the lock's own face normals.
- The root starts slightly inside the body, the lock follows the comb direction and lies nearly flat: highest point about 14 % of its length above the skin on the wolf, 2 to 6 % for ox wool.
- Groups of 2 to 3 locks from almost the same root, length varying by a third, direction by about 10 degrees, plus a few long thin strays. Even spacing and equal size look like feathers or scales.
- **Colour:** the lock takes the painted colour of the skin below it. Root 0.6 times, tip 1.15 times. Darker roots (0.35) look like feathers.
- Roughness about 0.8, no metal.

## Where
- Locks: mane, collar, back ridge, chest, elbows, tail, and hanging wool. Legs, face and ears: painted only.
- Hanging wool of the ox: an own row of locks rooted just above the belly line, pointing down, in two staggered layers. No flat card strip needed.

## Amounts tested
| | near | middle | far |
|---|---|---|---|
| Wolf locks | about 2,000 (23,600 triangles) | 510 (4,100) | 150 (1,200) |
| Ox locks | about 3,800 (46,200) | 960 (7,700) | 260 (2,100) |

- Per level: a quarter of the locks, 1.6 to 1.8 times as wide.
- **Keep about 150 wide locks in the farthest level.** At 48 m the outline is still visibly furry with them and smooth without (`bilder/wolf-game-distances.jpg`), for 1,200 triangles.
- Shadow: use the middle or far level, never the near one.

## Technical
- **Everything opaque, one mesh, one material:** the team mask in the colour texture's alpha stays as it is.
- Cut-out tips look better only very near (ox at 8 m). They need the alpha channel and an own material, so: only for portrait, menu or a giant hero animal. Paint ragged tips into colour and normal first.
- Extra data per point: none needed. Bake root-to-tip shading into the colour texture. In the full model keep root-to-tip (0 to 1) and comb direction, for baking and for later sway; do not ship them.
- Bind a whole lock to its root's joints (same weights for all its points), so it does not stretch. From experience with rigid parts, not tested here.
- Order inside the mesh (body or locks first) changes the pixel cost by 5 to 15 %, but in opposite directions on wolf and ox. Test per figure, no general rule.
- Lock texture: 4 locks side by side, `bilder/lock-texture.png`, made by `probe/textur.py`. Own work.
- The scripts place the locks by comb direction and length: `probe/koerper.py` (wolf), `probe/ochse.py` (ox), last block "real0/1/2".

## What others report
- Capcom RE Engine: shell fur 1.2 ms for 16 layers and 2.5 ms for 32 on a PS4 at 1080p, one creature filling the picture; "slices visible from the side" named as the main drawback (docswell.com/s/CAPCOM_RandD/KENVMJ-RE2023).
- Guild Wars 2 chose shells with transparency because of its old engine (creativebloq.com, 18.04.2025). Good for few animals.
- Skyrim mod, October 2026: 12 shells on 7 figures 0.35 to 0.5 ms (github.com/alandtse/open-shaders/pull/964), on unknown hardware.
- Polycount, fur cards: taking the normals from the body improved the look, the same point as above.
