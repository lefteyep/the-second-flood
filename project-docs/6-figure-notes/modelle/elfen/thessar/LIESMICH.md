# Thessar (HE_Warden), Evening Court design
Sheets: bilder/v5/elfen/blaetter/ergebnis/silentwing-a-10-thessar.png and silentwing-a-koepfe-2.png. State 2026-12-24.

| Path | Content |
|---|---|
| spiel/HE_Warden.glb + .json | game file for 0.8: about 165,000 / 109,000 / 50,000 / 26,000 / 17,000 triangles with fehlerMm in extras (3.9 / 4.7 / 5.7 / 6.4 / 8.7), plus a 3,100 shadow level (100); 33 movements; textures 2048 |
| voll/ | full model, 1,939,000 triangles (npz: P N F U W, metres, +X forward, Z up) with 4096 textures |
| bilder/ | Thessar-vergleich.jpg (painting above, model below), -kopf.jpg, -im-spiel.jpg |
| skripte/ | thessar.py builds everything (30 s without shadows, about 2 min with levels), the rest is the same framework as for Sunnive, in its newest state; held.mjs photographs one hero in the real game (yaw in radians, A = attack, Q W E R = spells) |

Height 2.03 m (the game enlarges heroes itself). 40 joints in fig_thessar.json. The hammer hangs on itemR only: head centre 1.05 m above the grip, radius 0.13 m, so it rests on the ground at ease. Head from kopf/ (faces thread).
Own game brightness per part: G.spiel in thessar.py (roots, silver, skin, beard).
Seen on the body: ready, walk, run, attack, cast, idle, ult, victory, death. In the real game: at ease, from behind, attack, great spell.
Known: small beard and hair strands are left out from the second level on; the hair shows a jagged shadow edge close up; hands sit up to 5 cm off the wrist joint and are blended; the back of the upper right shoulder plate is painted only roughly.

Round 2 (2026-12-24): hair with volume over the head (ob*), wavy strands in front of the shoulders (wel*, bound to head, neck and chest), brows as tufts (braue*), deeper folds, arm without the baked shadow. Hair never gets darker than 50 to 75 % by baked shadows (G.ao_min). AO_ALT=1 reuses the shadows of unchanged parts.

## State 3, 2026-12-24 (replaces older numbers above)
Levels 164,158 / 90,512 / 47,844 / 26,258 / 14,914 triangles, fehlerMm 3.8 / 4.4 / 5.1 / 6.7 / 8.9, shadow level 3,225, full model 1,922,020.
Hair and beard come from modelle/probe-gesicht/thessar-haar/ (faces thread), built in by haar_echt() in thessar.py; the own parts kappe, haar, str, vor, ob, wel, bart are dropped. Head band 1.5 cm lower in front. Game brightness of the hair: G.spiel_fremd.

## State 4, 2026-12-24 (four points from the Gemini review; replaces older numbers above)
glb md5 fee2ee171067bc75bd26fef256db62ce. Levels 167,929 / 90,609 / 48,344 / 26,519 / 14,783 triangles, fehlerMm 3.6 / 4.1 / 4.8 / 6.1 / 8.3, shadow level 3,097, full model 2,286,684. Skeleton, 33 movements, height and muzzle unchanged.
- Back hair: rueckhaar.py builds wavy bunched strands with pointed ends from the centre lines of the old hair, over a dark under layer; texture part 'haarhinten' (dark strip on top, strands below). Hair colour warmer everywhere (WARM in thessar.py).
- Root shoulder: 17 own roots (strang*) run from the silver band up into three higher tips (STUMPF), the dome below is lower and dark.
- Game brightness: roots WO .50/.365/.25, shoulder roots .47/.375/.285, silver .53, hammer roots WO x .92 and its silver .44, back hair .86 of the other hair.
- held_ph.mjs photographs the attack at a chosen moment (A:-0.92 = 92 % of the way to the hit).

## State 5, 2026-12-24 (replaces the numbers of state 4)
Battle file md5 05d4bada6b979f8f150403632d1a104c, 167,943 / 90,765 / 48,352 / 26,571 / 14,783 triangles, fehlerMm 3.6 / 4.1 / 4.8 / 6.1 / 8.3. Movements unchanged.
- Shoulder armour hangs almost only on the chest (SCH_ = .06 in thessar.py, before about .5 on the arm), so it stays in place when he lifts the hammer. Root tips rounded.
- spiel/voll/HE_Warden.glb: full model for the scenes, 359,905 triangles, md5 251b9b042c82a02ca63170f20dc16474, goes to game/assets/units/voll/ and fits only this battle file. Built with szenen/skripte/voll-roh.py and voll-bau.mjs --hoechstens 360000. Seen in state 29: entrance (full model loaded) and victory scene, bilder/Thessar-szenen.jpg.
