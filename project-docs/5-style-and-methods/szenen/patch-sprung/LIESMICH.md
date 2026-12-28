# Heads stay in the picture during the jumping entrances
`patch -p1 < sprung-kamera.patch` in the root folder, after patch-stand28 (both), patch-shezra and patch-tamrin. Changes game/js/szenen/drehbuch.js and regie.js.
Fault: in the jump (scene second 1.0 to 2.0) the head left the picture at the top, for all five jumping heroes (Gorrak, Urmok, Shezra, Rauk, Hekka).
Fix: `folgt` on that camera shot. Before the scene starts, spur() in regie.js reads the head height from the movement and lifts the camera just enough, smoothed. It counts the black film bars (.film in ui.css, 9vh each, constant FREI = .82): if the bars change, change FREI too. The shot also starts further back (7.0 instead of 5.6).
Checked from source in the cloud: ten pictures per hero with the bars drawn in (spruenge-mit-filmbalken.jpg); scene flow tests `ablauf` and `ohne` pass (they use human heroes, so no jump). Not checked: built version, PC.
