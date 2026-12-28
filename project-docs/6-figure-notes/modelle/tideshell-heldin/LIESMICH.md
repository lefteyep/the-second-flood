# Harpoon heroine of the Tideshell (working name Iva), 2026-12-24

Built by hand after keelkrieger-heldin-final-c (body), -portraet-final-b (head) and -harpune-final (weapon). Head: ICT scan head (MIT) fitted to the front and the exact side portrait.

| File | Content |
|---|---|
| voll/heldin-voll.glb, voll/texturen/ | 411,360 triangles, textures 4096 (C with team mask in alpha, O shade/roughness/metal, N green DOWN as baked) |
| spiel/TS_Harpooner.glb + .json | game file: 131,634 / 41,136 / 12,752 triangles, 34 movements from bewegungen/tideshell-heldin, one mesh and one material per level, head and hair included, one 2048 texture set, team mask in alpha, colours made for materials.js of quellstand-9-zwischen |
| bilder/ | files ending in -2 are the second version (crown, hair, neck, collar, skirt, shell after Paulo's notes of 24 December); heldin-ton-2 is clay. -3 is the third version (open crown waves, combed hair), -4 the fourth (fuller, wider hair with loose strands), -5 the fifth after the Gemini critique (tall closed crown, loose knot, darker plate gaps, olive skin) |
| skripte/ | everything needed to rebuild |

## Skeleton
32 joints. 0 to 23 as in bewegungen/SKELETT.md, then 24 neck, 25 padL, 26 padR, 27 skirtL, 28 skirtR, 29 sash1 (front), 30 sash2 (back), 31 hair. At most 3 per point. Harpoon with its rope is rigid on itemR. capeA, capeB and skirtB carry nothing, skirtF carries the tassels.
Every skirt plate has one set of weights and stays rigid; lower rows follow the leg more (ROW in irig.py), so the rows slide over each other.
Movements must set the loose joints: follow() in irig.py shows it. pads = 72 % of the upper arm's turn, skirtL/R = thigh, sash1/2 = left thigh, tassels = 45 % of both thighs, hair = half the head's turn back.
The game file has the 34 movements (put in with bewegungen/yrsa/skripte/write.mjs). In cast the harpoon waits under the ground between release and back: the game has to draw the flying one and its rope.

## Rebuild
Needs modelle/yrsa/skripte beside it (env YRSA), modelle/methode, pip bpy scikit-image mediapipe, ICT-FaceKit and the fit in skripte/gesicht (env GES).
1. LODS=.32,.10,.031 SIZE=4096 QH=.30 HQ=.28 TRIS=800000 python3 iexport.py OUT (about 10 minutes; do not run another Blender beside it, memory)
2. python3 farbe.py OUT (shell and sash to the colours of the painting), then FIG_OUT=OUT WEB=glb SUF=_voll python3 ifig2glb.py Iva 0 4096, then python3 ipaket.py OUT OUT/TS_Harpooner.glb 1,2,3 2048
   All of step 2 plus movements and pictures: fertig.sh OUT (paths at the top fit the first machine).
3. Look: pv.py (shape), pk.py (head), iview.py (finished file, also from 50 degrees), umriss.py (outline against the sheet)
Baking: iegame.py moves all parts apart, so no part is painted onto its neighbour. Colour for the game: SHELL, CLOTH, METAL in ipaket.py.

## Checked and open
Outline overlap with the sheet: see umriss.py, 83 to 85 % (target was 88 %); the hands hang closer to the body and the crown follows the portrait, not the body sheet.
Seen in the real game renderer without a graphics card, blue team: standing, lunge, throw. The other movements were only seen as stills by the animation thread. Rough poses walk, thrust and throw: skirt and sash cover the legs.
Joint positions unchanged since version 1. Open: frame time on the RX 5700 XT, other team colours, packing (meshopt).
Hair of the game file: every lock is ONE closed surface with combed grooves (comb() in kopf.py), baked onto a light tube on the same path that is never thinned out afterwards (keepall). Separate strands left gaps that baked as dots, and thinning out gave loose triangles.
Version 5 was photographed as HE_Iva in quellstand-29 with skripte/iva-foto.mjs (copy it into tools/; about 2 minutes).

## Entrance model (version 5)
`spiel/voll/HE_Iva.glb` (360,000 triangles, 4.3 MB) goes to `game/assets/units/voll/HE_Iva.glb` and belongs to `spiel/TS_Harpooner.glb` (131,634 triangles), which goes to `game/assets/units/HE_Iva.glb`. Always replace both together: the game compares the triangle count and otherwise shows the battle model in the entrance. Built with `szenen/skripte/voll-bau.mjs voll/heldin-voll.glb spiel/TS_Harpooner.glb <out> --hoechstens 360000`; checked in state 29 with `tools/szenen-helden.mjs Tideshell 1.0,1.9,3.0,4.2 960 0 "" HE_Iva` (picture `bilder/heldin-auftritt-5.jpg`).
