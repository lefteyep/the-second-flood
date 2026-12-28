# 2D pictures for 0.8.1 (24 Dec 2026)
Base: quellstand-28-zwischen. Copy `game/` over the source, then `patch -p1 < spielbilder.patch`.
- `game/assets/ui/icons/` 106 icons, 232 x 232 webp (emblem_* 256, transparent). A 4K screen shows ability buttons 174 to 192 px high, so the old 128 px were soft.
- `game/assets/ui/art/` portrait_ 448, held_ 800 x 1120, volk_ 1756 x 1800, titel 3200 x 1800, new: sieg.webp and niederlage.webp 2560 x 1440 (behind the end table).
- `wappen-gross/` four newly painted crests (Bronzehorn, Tideshell, Dunefang, Nightsworn), 640 px, transparent. Not used by the game yet, meant for the interface.
- `spielbilder.patch`: shop, end table and ally list show the barracks of the player's own race (up_Tier<Race>, before always the human one); end screen gets the victory or defeat picture. Four files: js/ui/texts.js, screens.js, hud.js, css/ui.css.
Weight: assets/ui/icons and art together 5.0 MB before, 7.1 MB now.
Second round 14:40 UTC: 18 more icons painted (orders 12 to 14), same names and sizes, no code change.
Checked in 4K in a copy of state 28: title, race, hero and battle menu, battle display of ten heroes, both end screens; the three new races with ?voelker=neu in 1920 x 1080.
Not checked: loading time and speed on the PC, German texts over the new pictures.
The 24 painted icons of the three new races replace HE_Iva, HE_Anchor, HE_Tarek, HE_Nara, HE_Rauk, HE_Hekka when they are painted; until then the icons here are made from our own finished paintings.
HE_Anchor still shows the Tideshell soldier, his own sheet waits for Paulo's word.
Tools: ../werkzeug/ (gemalt.py cuts the painted sheets, symbole.py composes, helden_gross.py, volk_gross.py, titel_ende.py export).
