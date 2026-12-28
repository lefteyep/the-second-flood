# Play-test findings, version 0.6.1
Tested 2026-12-24 with source `browser/quellstand-8-zwischen.tar.gz`, `index.html?roh`, no graphics card.
Newest source at the time of testing. Nothing in the game was changed.

**In short:** the game is stable. No crash, no script error, no mixed race in any corner, no wheel, moth or hand symbol among the figures and pictures looked at (points 11 and 12 need a look). The worst faults are what a player sees when their team is knocked out, and stone wells that heroes sink into.

## What was tested
- 27 matches, computers only, rules without picture (1, 2 and 3 players per team, all three difficulty levels): all finished.
- 6 full matches with picture, one per playable hero (Yrsa, Orvell, Tamrin, Gorrak, Shezra, Urmok). A script gave the orders and the time was fast-forwarded.
- By mouse and keyboard: all menus, all six tips, F1/F2, groups, box select, attack-move, stop, hold, map click, ping, 60 mixed keys in a row, pause, knocked out, watching, giving up, victory, "Noch einmal", five window sizes from 800x1000 to 2560x1080. All work except what is listed below.
- **Not tested:** smoothness, sound, real online play, fullscreen mouse lock, touch, a person's own feel for the fights. Those need the PC and a person. Elves and Undead cannot be chosen in this version.

## A. Clear faults, most important first (browser version)

### 1. Wrong messages when your team is knocked out
Picture: ![](bilder/01-out-messages.jpg)
- "Deine Kaserne ist gefallen / Dein Held kämpft weiter" appears although the hero is gone for good. Right above the window "Dein Team ist ausgeschieden".
- The list says "Der Turm ⚔ Du", as if a tower had killed the hero. The same happens for every other team that goes out ("Der Turm ⚔ Runa").
- Repeat: solo match, let your barracks fall.
- Place: `js/ui/hud.js` line 72 (fixed text), lines 51 and 66 (no killer is shown as "Der Turm").

### 2. Heroes sink into stone wells at the edge of the middle
Picture: ![](bilder/02-well-hero-inside.jpg)
The round stone rings in the railing look like open wells with a black floor, but nothing blocks them. The hero stands inside up to the chest.
- Repeat: walk the hero to the edge of the middle disc between two bridges, for example x 0, z -15.3 at the start position of the bridge.
- Fix idea: make them obstacles that turn with the disc, or remove the rings.

### 3. After going out, the screen still looks like you are playing
Picture: ![](bilder/04-spectator-panel.jpg)
The portrait says "bis zur Rückkehr" (no return is coming), and shop prices stay listed. Pressing Q says "Dein Held ist gefallen". Better: hide hero and shop, show "Du schaust zu".

### 4. White scroll bar in the pause window
Picture: ![](bilder/03-pause-scrollbar.jpg)
A plain white bar lies under "Hauptmenü". Seen at 1280x720.
- Repeat: Esc in a match. Place: `.fenster > .inhalt` in `css/ui.css` line 114 (`overflow: auto`); probably the diamonds on the button sides stick out.

### 5. Hero name and black bars cover the loading screen
Picture: ![](bilder/05-loading-covered.jpg)
At match start the film title lies on top of the loading bar and the tip, up to about 2.5 s here. It should be shorter on a fast PC. Place: `begin()` adds the curtain before the loading screen goes.

### 6. Esc does nothing in the main menu
Settings and controls do not close with Esc on the title page, and there is no step back in race choice and lobby. In a match Esc works everywhere.

### 7. "Kaserne von Du ist gefallen"
Wrong German; should be "Deine Kaserne ist gefallen". The name "Du" is put into every sentence. Place: `hud.js` line 72 and the "wird angegriffen" line.

### 8. The small map shows the old world
Picture: ![](bilder/06-minimap-old.jpg)
Bright blue lake and plain green and red woods. The battlefield has a dark misty canyon and a land per race. In the first moment of a match a second, simpler map flashes up.

### 9. Big announcements cover your own hero
Picture: ![](bilder/07-text-over-hero.jpg)
"Eine Kaserne ist gefallen" lies over the hero's name and life bar in the middle of the fight. It should sit higher.

### 10. Good news in red
Picture: ![](bilder/08-toast-red.jpg)
"Dein Held ist zurück" and "Stellung halten" use the same red as errors such as "Nicht genug Mana".

## B. Look and names, for a decision or the art threads

11. **Orc shield:** a round shield with a white four-pointed star. From above it can read as a disc with spokes. ![](bilder/09-orc-shield-star.jpg)
12. **Human barracks banner:** a ring with dots around it, sun-like, also close to the banned kind. It is not the agreed emblem (one closed wing). ![](bilder/10-barracks-banner.jpg)
13. **Orcs look like humans from above:** in the same picture as point 11, silver helmets and grey shoulders on both sides. In a crowd only the cloth colour helps, and that shows the team, not the race.
14. **New race names are not in yet:** the menu still says "Menschen" and "Orcs" (now Steelcrown and Greentusk). ![](bilder/11-race-names.jpg)
15. **Old names in the data files:** "Maelis Mottenlicht", "Mottenschwarm", "Mottenmal", `HE_MothSeer`. Players cannot see them while the Elves are switched off; they must go before the Elves are switched on.
16. **Computer players' names:** Orcs are called Gerlind, Konrad or Sigrun, because there is one shared list (`AI_NAMES`).
17. **Same hero several times:** with two races, two corners often have the same race and hero.
18. **Yrsa and Gorrak differ between title and hero choice** (Yrsa with loose hair on the title, with winged helmet everywhere else).
19. **Trees in the Orc land look like smooth pipes.** ![](bilder/12-orc-trees.jpg)
20. **High grass and tree tops hide soldiers.** They do not fade when units stand behind them. ![](bilder/13-tall-grass.jpg)

## C. Texts that do not match the rules
21. Yrsa's "Sammelruf" says 11 % more damage; the game gives 10 %.
22. Hero items say only "Der Held wird um 20 % stärker". They also give soldiers near the hero 8 % more damage each.
23. "Die Mitte ist frei" also shows while several teams fight there. "Umkämpft" would be clearer.
24. Tip 3 asks for a spell at the very start, with no enemy near. Tip 4 says press 2 for weapons (350 gold) while the player has about 100.

## D. Pace and fun (rules thread)
From the 27 computer-only matches; people will play differently.
25. Matches last 10.3 to 22.8 minutes. **About half are decided only by the barracks fire around minute 20 to 22**, not by an attack.
26. The first barracks falls between minute 5.7 and 20.1. In several matches nothing falls until minute 12 to 20.
27. **Long wait after going out:** a team can be out at minute 6 to 7 while the match runs past 20. In one solo match on normal the test player was out at 7:00.
28. The middle belongs to nobody 32 to 63 % of the time, although it is meant to be the main prize.
29. A few soldiers stand still for 45 to about 95 s at the canyon edge beside the bridge heads, and then walk on. Computer-only match 7: (-44.7, -11.1) at 784 s, (-45.8, -4.9) at 1125 s; match 8: (-17.2, 42.7) at 845 s. Others that stood still were resting at the gathering point, which looks intended.
30. Wins: 14 Humans, 13 Orcs. Looks even, but 27 matches are too few to judge balance.

## Good
Tips 1 to 6 all complete, the interface adapts to every window size tried, pause really stops the time, "Noch einmal" starts cleanly, 60 mixed key presses broke nothing.
