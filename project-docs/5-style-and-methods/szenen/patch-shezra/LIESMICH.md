# Shezra's face in the close-ups
`patch -p1 < shezra-gesicht.patch` in the root folder. Changes only game/js/szenen/drehbuch.js (state 28; independent of the two patches in patch-stand28/).
Her new victory movement starts with a bow, so the close-up in the entrance and in victory showed only hair. `HELD.HE_BladeDancer.ab = .7` starts it 0.7 s later. Other heroes are unchanged.
Belongs to battle file 609c2bfd and full model a4ec5486. Urmok (battle file 25918010, full model 9f2938b1) needs no change.
Checked with pictures from source (cloud): entrance and victory of both; defeat of both before this change, which doesn't touch it. Not checked: built version, PC.
