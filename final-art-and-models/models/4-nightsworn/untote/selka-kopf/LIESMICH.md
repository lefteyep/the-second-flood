# Selka: new head

Replaces schaedel, kiefer, rachen, haut, kieferhaut, wachstraenen, haarkappe, locken, haarfein from kopfteile.npz (your file, unchanged). hals, halskern, kamm and kammreif stay.

| File | Triangles | face, teeth, wax | hair |
|---|---|---|---|
| kopf_voll.npz | 407,350 | 220,400 | 186,950 |
| kopf_0.npz | 31,213 | 14,039 | 17,174 |
| kopf_1.npz | 9,968 | 4,910 | 5,058 |
| kopf_2.npz | 3,504 | 1,920 | 1,584 |
| kopf_3.npz | 1,244 | 730 | 514 |

Second round: thinner wax (two runs per eye), longer and fuller hair down to the upper chest. The first round is in runde1/.

- Same place and axes as kopfteile.npz: metres, Z up, facing +X, her left +Y.
- Parts: schaedel (bone and skin in one), zahn_o, rachen, wachs, haar on joint "head"; kiefer, zahn_u on joint "jaw". The list is also in the field `joints`.
- Fields per part: `_v`, `_f` (triangles), `_n`, `_uv` (v from the bottom).
- Textures: T_SelkaKopf_C/N/O.png 2048 x 2048 (all parts except hair), T_SelkaHaar_C/N/O.png 1024 x 512. O: red occlusion, green roughness. Colours are painted to match the sheet, not the game sun.
- kopf_voll has colour, occlusion and roughness per point (`_c` linear, `_ao`, `_rauheit`) instead of a texture; its hair uses the hair texture.
- Jaw: stands open by 22 degrees round the point [-0.095, 0.014, 2.328]. Closing by more than 22 degrees pushes the lower teeth into the upper ones.
- Pictures: vergleich.jpg, stufen.jpg. Checked in Blender only, without body, veil and coffin lids, not in the game light, not in motion.

Scripts: s_form.py 0.13 (shape), s_flaeche.py (relief, colour, wax), s_haar.py (hair), s_paket.py (sizes, UV, textures), s_schau.py (pictures). They expect kopfteile.npz and the sheet as M.png in the working folder and write to aus/.
