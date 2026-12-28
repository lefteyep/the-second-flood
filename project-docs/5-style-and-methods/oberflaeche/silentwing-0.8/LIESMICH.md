# Silentwing pictures and icons for 0.8 (24 December 2026)
Paths below each folder match game/. Copy the content of its assets/ over game/assets/.

- silentwing/ : race picture, cut-out heroes, portraits, 12 ability icons, passive icon, crest. No code change needed.
- nightsworn/ : the same for Nightsworn. Ten ability icons are the older metal reliefs; HE_GraveKing_W and HE_Mourner_R are newly painted.
- replacements/ : five pictures without birds, hands or rays (Captain R, StormMage Q, WarPriest E, Shaman W, Steelcrown crest).

Why icons were missing: the game reads assets/ui/icons (128 x 128) and had no Silentwing or Nightsworn files there. assets/ui2/symbole alone has no effect in the normal game.
Sizes: held_ 480 x 672, portrait_ 288 x 288, volk_ 1053 x 1080, icons 128 x 128, emblem_ 256 x 256, ui2/symbole 232 x 232, ui2/bilder 300 x 300.
Sources: bilder/v6/menue/einheit/fertig and bilder/v6/symbole/fertig. Paulo has not judged these pictures yet.

Checked in a private copy of quellstand-15-zwischen with both races switched on (PLAYABLE in main.js): race choice, hero choice of both races, one match start with Maelis. No picture file missing. Views in ansichten/.

Seen on the way, not changed here:
- In English, ability texts of both races appear in German. English versions exist in js/texte/en.js for the wording in js/ui2/texte.js, but the hero choice shows the wording from abilities.csv.
- Both races lack the short grey line under the race name.
- That snapshot still has the old Maelis figure with the eye-spot cloak.
- It has no figure files for six Nightsworn units, HE_Gaoler and HE_Mourner (16 files, .glb and .json).
