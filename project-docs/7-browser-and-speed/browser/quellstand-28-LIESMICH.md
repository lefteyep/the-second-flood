# State 28 = candidate for the release of version 0.8 (branch release-0.8, commit 26c06ed), 24 Dec 2026
Unpack teil1 and teil2-figuren into the same empty folder. Start as before.
## Exactly what changed since state 27: 3 files
- game/data/browser_tuning.json: rules package 19, numbers only (Steelcrown a bit weaker, Greentusk a bit stronger, corrections per map and difficulty).
- game/js/main.js: (1) the pause menu and a hero scene both hold the match; it goes on only when neither is open. Before, a scene that ended behind the pause menu started the match again. (2) "Your team is out" waits until the barracks fall scene is over.
- game/js/szenen/regie.js: Esc that skips a scene no longer reaches the pause menu.
## Not in, planned for 0.8.1
- Patch 11 (later loading of barracks units) and szenen-stand27.patch (small map, late second hero).
## Behind switches as in 27
- Flood (match.flut.an false), home maps, the three new races.
## Checked in the cloud
- 42 of 42 rule tests.
- The three fixes one by one in the running game: Esc in the opening and in a purchase scene opens no menu; a tab switch during a purchase scene leaves the match standing behind the menu until Resume; Esc without a scene still opens and closes the menu; the message comes after the barracks fall.
- Two whole matches on the built version without page errors, 1482 s and 1406 s (longer than the two of state 27, 997 s and 830 s; two matches prove nothing, please keep an eye on the length).
## Not checked
- PC.
