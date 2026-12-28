# Small top bar and small shop, for state 28 (24.12.2026)
Paulo on the present display: top bar "i dont like this part and too big", shop "this is also too large, it cover to much of the screen".
Apply in the folder that holds game/: `patch -p1 < kompakt.patch` (game/css/ui.css, game/js/ui/hud.js, game/js/ui/widgets.js). No new files.
- Top bar: 96 px high with house marks before, now 52 px with small hero faces. The coloured line under a face is the health of that barracks. The bridge countdown shows only in the last 30 seconds and while it turns.
- Shop: 556 px wide before, now 252 px. Six tiles with key and price; names and effects in the hover text, which now stands left of the whole shop. Class .waren holds the six .ware buttons, all other class names are unchanged.
Tested in the cloud in one match (Steelcrown, 1920x1080) with hover text. Not tested: narrow windows (rules for them are in the patch), spectator view, online match, Paulo's PC.
