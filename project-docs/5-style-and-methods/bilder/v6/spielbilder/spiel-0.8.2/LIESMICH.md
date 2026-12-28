# Loading pictures and last painted icons, for 0.8.2 (24 Dec 2026)
Needs ../spiel/ first (0.8.1). Copy `game/` over the source, then `patch -p1 < ladebilder.patch` (js/ui/screens.js, css/ui.css). Order kompakt.patch, spielbilder.patch, ladebilder.patch applies cleanly on quellstand-28-zwischen.
- art/laden_Human, Orc, Elf, Undead.webp, 2560 x 1440, about 0.9 MB together, 4 new files.
- 9 icons with the same names as before, 232 x 232.
- The loading screen takes laden_<Race>.webp. If it is missing, the race picture shows, then the title. The dark veil over the picture is lighter.
Seen at 4K: the loading screen of all seven races (opened by a script, not during a real load). Not checked: loading time on the PC.
The three new races have theirs in ../spiel-neue-voelker/.
