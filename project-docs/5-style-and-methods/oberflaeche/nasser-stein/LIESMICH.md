# Wet stone in the flood: the whole interface (24 Dec 2026)

Paulo chose this look on a card. It is meant for the version after 0.8.2 and must not go live before Paulo has seen the pictures in `bilder/`.

Install on the 0.8.2 source: copy `game/` over it, then `patch -p1 < nasser-stein.patch`.

- New: `css/stein.css` (loaded after ui.css; without it the old look is back), 6 pictures in `assets/ui/stein/` (about 0.2 MB).
- Changed: index.html (one line), ui/hud.js, screens.js, lobby.js, widgets.js.
- Water: two strips that move by CSS transform only. `--pegel` 0 to 1 is the water level; in a match it rises over 20 minutes and drains when the great flood is announced; on the loading picture it follows the progress.
- Class names are unchanged, so tips and their outlines keep working. `.lehre` is back at 32rem.
- Shop hover texts now open above the shop, so hero and items stay free.

Seen in the cloud: matches with Steelcrown and Bronzehorn (second hero, race buttons, tips box, fallen hero), menus of all seven races, German and English, 1920x1080, 1280x720, 1366x768, 1024x768, 2560x1080, a 4K cut-out of the battle display. No page errors at the start of a match. Processor cost of the display about the same as before (0.41 against 0.36 ms per update, measured without a graphics card).
Checked by the browser thread: watching after a defeat (hero slab hidden, fix included), water level dropping in a started flood.
Not checked: graphics-card time on the PC, an online lobby with a server, touch devices.

`bau/` holds the Blender scripts of the slabs, water and sea.

## Follow-up patches (nasser-stein.patch already contains both)
- `nachtrag-wasserstand.patch`: water runs almost dry before the great flood. Already in 0.8.3b.
- `nachtrag-0.8.4-lesbarkeit.patch` (only css/stein.css, on 0.8.3b): soft dark shade behind clock, bridge line, centre line and ally names; the four command buttons F1, F2, A, G are back, small, beside the map (above it in narrow windows); life and mana bars fade while the hero is dead. Seen at 1920x1080, layout also at 1024x768, 1280x800, 1366x768.
- Speed on the PC, measured by the coordinator's measuring thread before the last patch: 10.21 ms per picture with the old look, 10.30 ms with the new one (4K, High, 173 units).
