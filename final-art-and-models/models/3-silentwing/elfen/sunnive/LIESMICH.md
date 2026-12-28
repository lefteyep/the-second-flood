# Sunnive Copperleaf (HE_Huntress), Evening Court design
Sheets: bilder/v5/elfen/blaetter/ergebnis/silentwing-a-11-sunnive.png and silentwing-a-koepfe-2.png. State 2026-12-24.

| Path | Content |
|---|---|
| spiel/HE_Huntress.glb + .json | game file for 0.8: about 165,000 / 92,000 / 49,000 / 27,000 / 14,500 triangles, fehlerMm 1.9 / 2.2 / 2.6 / 3.9 / 5.5, plus a 3,200 shadow level (100); 31 movements; textures 2048 |
| voll/ | full model, 953,000 triangles (npz: P N F U W, metres, +X forward, Z up) with 4096 textures |
| bilder/ | Sunnive-vergleich.jpg (painting above, model below), -kopf.jpg, -im-spiel.jpg |
| skripte/ | sunnive.py builds everything (30 s), figur.py is the framework for a figure from a sheet, paket.py the levels and game colours, bau.sh shadow level and movements, haltung.py shows poses without the game, vergl.py the labelled comparison, held.mjs photographs one hero in the real game |

Height 1.91 m (normal elf size; the game enlarges heroes itself). 36 joints in fig_sunnive.json. The bow hangs on itemL, limbT, limbB and string, the arrow on itemR. Head from kopf/ (faces thread).
Seen on the body: walk, run, attack, cast, castw, ult, block, victory, awe, three deaths. In the real game: idle, attack, cast, seen from behind.
Known: hands sit 3 cm off the wrist joint and are blended; the hood's back is painted only roughly near the lower fold.

## State 2, 2026-12-24 (replaces older numbers above)
Levels 162,522 / 99,916 / 49,310 / 27,031 / 14,673 triangles, fehlerMm 1.9 / 2.2 / 2.7 / 3.9 / 5.4, shadow level 3,225, full model 958,350.
Head from modelle/probe-gesicht/sunnive-kopf2/ (calmer eyes, freckles); hair copper, 30 fine strands per side.

## State 3, 2026-12-24 (replaces older numbers above)
Levels 164,532 / 93,168 / 48,058 / 26,487 / 14,811 triangles, fehlerMm 2.0 / 2.3 / 3.1 / 4.2 / 5.5, shadow level 3,184, full model 1,024,172.
Head and front hair from modelle/probe-gesicht/sunnive-kopf3/ (copy in kopf/v3/). `haar_zurueck` in sunnive.py moves that hair up to 6 cm back behind temple and cheek, as in the painted side view, and keeps it above the skin.
Real game: at ease, between shots, arrow ready, drawn bow from behind. Poses on the body: idle2, walk, attack, cast, hithard, run, death. Known: when she turns her head far, stretched stripes show on the collar under the jaw, close up only.

## State 4, 2026-12-24 (replaces older numbers above), after Paulo's point list
Levels 163122 / 94241 / 49893 / 26315 / 15005 triangles, fehlerMm 2.1 / 2.5 / 3.5 / 5.5 / 6.6, shadow level 3222, full model 1455449.
New: hood (smooth back, woven wool), thin crest, vine trim, collar and yoke. ranke.py draws the vines as height and colour, no longer projected from the painting. Head, ears, front hair and braid from modelle/probe-gesicht/sunnive-kopf4/ (copy in kopf/v4/), hair as one mesh with one colour table (haar_neu). paket.py: G.spiel_tuch darkens single team-cloth parts for the game sun.
Real game: at ease, between shots, arrow ready, drawn bow from behind. Poses on the body: idle2, walk, attack, cast, hithard, run, death.
Known: the hood reads slightly brighter than the cape in the game sun.

## State 5, 2026-12-24 (replaces the numbers of state 4)
Levels 163232 / 94328 / 49850 / 26233 / 15023 triangles, fehlerMm 2.1 / 2.6 / 3.5 / 5.5 / 6.7, shadow level 3216, full model 1455477. Joints and movements unchanged.
New: weave drawn as short raised threads in herringbone (ranke.gewebe), laid out evenly over the hood (wege in sunnive.py), hood narrower at the top from the front and curved at the back after the painted side view, ears slimmer below the tip and closer to the cloth. Hood darkened for the game sun (G.spiel_tuch .31), now close to the cape.

## State 6, 2026-12-24 (replaces the numbers of state 5), after Paulo's list on ears and bow poses
Levels 168140 / 94333 / 49631 / 26354 / 15018 triangles, fehlerMm 2.1 / 2.5 / 3.6 / 5.5 / 6.8, shadow level 3016, full model 1468654. Joints unchanged, ALL MOVEMENTS NEW: take .glb and .json together.
Ears: attached to the head again (skripte/ohr5.py makes kopf/v5/ from the heads v3 and v4, with rim and inner fold), the hood edge runs behind the ear root (HE and ohr_frei in sunnive.py).
Bow: arrow rests beside the grip, at ease it points forward and down; full draw with the hand at the cheek and the elbow behind; string thicker; a ball of cloth fills the bent elbow (ellbogen). After the shot the hand passes in front of the chest to the quiver. Braid swings more.
Movements: bewegungen/ here (sunnive.json/.bin, already untwisted) replaces modelle/bewegungen/sunnive/. Recompute: bewegungen/skripte/, plus motion.py, clips.py, mesh.json, rig.npz, u1.npz, u2.npz from modelle/bewegungen/fusssoldat/skripte/ in the same folder; FIG=sunn OMP_NUM_THREADS=1 python sunn.py (35 s), then modelle/bewegungen/werkzeug/untwist.py.
Real game: at ease, between shots, full draw from front and behind. Poses on the body: idle2, idle3, walk, attack 1, 2 and 4, cast, hithard, run, victory, death.
Known: while she takes a new arrow, her forearm dips into the breastplate for about 0.1 s.
