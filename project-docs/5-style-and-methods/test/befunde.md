# Play-test findings, newest first
The older list with all 30 points for version 0.6.1: [befunde-0.6.1.md](befunde-0.6.1.md). Numbers below in brackets refer to it.

## Rules package 20 on state 28, counted 2026-12-24

Rules-only matches between computer players, no pictures. 42 of 42 rule tests pass, no broken values, every match ends. Wins in %:
| | Steelcrown | Greentusk | Silentwing | Nightsworn | package 19, same order |
|---|---|---|---|---|---|
| Hard (360 matches, scatter 2.3 points) | 25 | 33 | 20 | 22 | 17 / 22 / 35 / 26 |
| Hard, alone (120, scatter 4) | 25 | 25 | 25 | 25 | |
| Hard, two per corner (120) | 30 | 38 | 13 | 20 | |
| Hard, three per corner (120) | 20 | 35 | 23 | 22 | |
| Sleepless Stag (96 each from here, scatter 4.5) | 26 | 22 | 24 | 28 | 35 / 33 / 8 / 23 |
| Anvil | 21 | 25 | 29 | 25 | 31 / 31 / 21 / 17 |
| Howling Jaw | 22 | 31 | 18 | 29 | 17 / 44 / 27 / 13 |
| First King | 34 | 14 | 30 | 22 | 27 / 33 / 19 / 21 |
| Wings of Falkenmark | 21 | 26 | 34 | 19 | 21 / 35 / 25 / 19 |

Better than package 19 on Hard, the Stag, the Anvil and the Jaw. Still open: Greentusk on Hard with two and three per corner, and First King, where Greentusk fell from 33 to 14.

## Release candidate 28 for version 0.8, with 26 and 27, tested 2026-12-24

### Must be fixed before release
**Nothing.** 28 may go on the private game page. Only a match on a real graphics card is still open.

### Found in 26 and 27, corrected in 28 and checked again on the built version
1. Switching the browser tab during a purchase scene opened the pause menu, but the match ran on behind it when the scene ended. Now it stays paused until Resume. ![](bilder/s26-sp-reiter2.jpg) (picture shows the old fault) `node werkzeug/sprung28b.mjs`
2. Esc to skip a purchase scene also opened the pause menu. Now it only skips. `node werkzeug/sprung28.mjs`
3. "Your team is out" now waits until the barracks collapse is over.

### Can wait
1. **Hard is out of balance with rules package 19**: Silentwing 35 %, Steelcrown 17 % (420 matches).
2. Rare: if the match ends within 2.5 s after your own barracks fell, the interface appears over the black bars of the last scene (seen in 26, not tried again in 28).
3. The word "Defeat" partly covers the fallen hero in the defeat scene.
4. A smooth grey candle tower behind the Nightsworn entrance looks unpainted. Orvell's robe is open and black at the front while he walks.

### Balance with package 19, wins in %
| | Steelcrown | Greentusk | Silentwing | Nightsworn | before (26), same order |
|---|---|---|---|---|---|
| Normal (120 matches) | 22 | 27 | 30 | 22 | 26 / 27 / 29 / 18 |
| Easy (120) | 28 | 24 | 23 | 26 | 25 / 21 / 25 / 29 |
| Hard (420, before 120) | 17 | 22 | 35 | 26 | 34 / 16 / 26 / 24 |
| Anvil (48 each from here, scatter 6 points) | 31 | 31 | 21 | 17 | 23 / 42 / 21 / 15 |
| Harbour | 21 | 31 | 25 | 23 | 29 / 27 / 17 / 27 |
| Sleepless Stag | 35 | 33 | 8 | 23 | 27 / 19 / 27 / 27 |
| Howling Jaw | 17 | 44 | 27 | 13 | 21 / 29 / 40 / 10 |
| Wings of Falkenmark | 21 | 35 | 25 | 19 | 23 / 23 / 35 / 19 |
| Walking Mountain | 19 | 35 | 19 | 27 | 27 / 33 / 19 / 21 |
| First King | 27 | 33 | 19 | 21 | not counted |

All seven races with package 19, Normal, 240 matches: Dunefang 33, Greentusk 27, Steelcrown 25, Tideshell 24, Silentwing 23, Bronzehorn 23, Nightsworn 20. Scatter 4 points. No broken values, every match ends.

Match length: average 18.4 min with package 19, 18.2 before (360 matches each); the longest tenth is 24 min or more in both. The numbers are from rules-only matches between computer players.

### Checked and good
- Three whole matches on the built version of 28 to the end screen, no page error (fast-forwarded, scripted player): 13:15 defeat, 7:35 and 8:44 victory. The gold graph is drawn. ![](bilder/s28-p-c-ende.jpg)
- 42 of 42 rule tests on 26 and with package 19, network tests on 27.
- Online match on 27, two tabs, second one without a 3D picture: same game in 933 of 933 comparisons. The opening entrance does play online.
- Entrances of all nine heroes, whole victory and defeat scenes (26 and 27). ![](bilder/s27-e-Human-b.jpg) ![](bilder/s26-e-Orc-b.jpg) ![](bilder/s26-e-Undead-b.jpg) ![](bilder/s27-s-b.jpg)
- Second hero files start loading at least 6.2 s before a computer player buys and 10.8 s before a player on Normal. Only a sudden gold jump leaves no time; then the first hero's figure stands in.
- Tamrin and Orvell in battle and falling. ![](bilder/s28-k.jpg)
- The Greentusk gate is corrected: new orcs step out clear of the two pillars, and orcs lined up around the gate stand in front of them (known fault since 23). `node werkzeug/pfeiler28.mjs` ![](bilder/s28-ph.jpg)
- Golden cloth of the yellow team on all four races. ![](bilder/s28-gelb.jpg) ![](bilder/s28-elf.jpg)

### Not tested
Speed on a real graphics card, online on 28, spells of Tamrin and Orvell in the battle pictures.

## Version 0.8, in-between builds 23, 24 and 25, tested 2026-12-24

### Must be fixed before release
**Nothing.** No crash, no page error, no missing file.

### Can wait
1. **Orcs walk through the feet of the two gate pillars** of the new Greentusk barracks at stage 3. The feet stand about 7.2 m from the centre (3.2 m to the side, 6.5 m to the front); soldiers are only kept out to 5.5 m plus half their width. The outer two of every four new soldiers also step out right at the pillar feet. Either set the feet about 1 m further back, or let soldiers walk around them. `node werkzeug/pfeiler.mjs` ![](bilder/s24-ph-b.jpg)
### Balance, wins in % (23, same rules in 24; before = 20 and 21)
| | Steelcrown | Greentusk | Silentwing | Nightsworn | weakest and strongest before |
|---|---|---|---|---|---|
| Easy (120 matches) | 25 | 21 | 25 | 29 | 20 to 32 |
| Normal (120) | 31 | 21 | 25 | 23 | 20 to 29 |
| Hard (120) | 27 | 23 | 28 | 23 | 21 to 33 |
| Anvil (48 each from here, scatter 6 points) | 17 | 29 | 29 | 25 | 17 to 35 |
| Harbour | 23 | 33 | 21 | 23 | 6 to 44 |
| Sleepless Stag | 29 | 21 | 25 | 25 | 19 to 31 |
| Howling Jaw | 25 | 27 | 21 | 27 | 15 to 38 |
| Wings of Falkenmark | 25 | 19 | 25 | 31 | 13 to 33 |
| Walking Mountain | 31 | 17 | 21 | 31 | 8 to 44 |

First King, 144 matches: 24 / 22 / 29 / 24. All seven races, Normal, 240 matches: Dunefang 32, Silentwing 30, Steelcrown 29, Bronzehorn 24, Greentusk 24, Tideshell 22 (was 47), Nightsworn 16. Scatter 4 points.

### Checked and good
- 44 of 44 rule tests. Median match length 17 to 21 minutes.
- Real-time match on the built version of 23 until 5:47: second hero bought at 5:01, alive and correct, no error (a white doll for some seconds, corrected in 25).
- Flood rules in eight matches (flood at 4:00 to 8:40): everyone in the water drowns, barracks and upgrades stay, armies are back after a minute, every match ends.
- Yrsa's falcon charge: the straight edge is gone. ![](bilder/s24-y-b.jpg)
- New Greentusk barracks: stages, collapse, ruin. ![](bilder/s24-ks-Orc-b.jpg)
- Newly painted figures up close: nine heroes, all Nightsworn soldiers, three orc fighters. ![](bilder/s24-nah-b.jpg)

### Also seen in 25 (rules identical to 23 and 24)
- Flood on the sundial map in pictures: wave on the horizon, wave over the bridges, high water with drifting wreckage, draining, new armies and a barracks upgrade afterwards. No error, nothing left over from the water. Drawn at 640 x 360 without a graphics card, so no word on speed. ![](bilder/s25-flut-b.jpg)
- Small maps of Harbour, Stag and Ox are real pictures now, team colours in the right corners. ![](bilder/s25-karten.jpg)
- **Second hero while its files are still loading** (built version of 25, bought at 5:00, files held back on purpose until 5:14): it looks like the player's first hero, never like a white doll, and changes to its own figure after loading. In 23 a white doll stood there. The small portrait shows the right hero all the time. ![](bilder/s25-held2-b.jpg)

### Not tested
Speed on a real graphics card, the flood on the home maps, the three new races with pictures in 25.

## Version 0.8, in-between builds 20, 21 and 22, tested 2026-12-24

### Must be fixed before release
**No crash, no page error, no missing file in any match.** Two balance points should be settled first; the rules thread has the numbers and works on them:
1. **Tideshell wins 47 %** of the seven-race matches on Normal (a fair share is 25 %). Only matters once the new races are switched on.
2. **Home maps with open ground** favour Greentusk and hurt Nightsworn, see the table.

### What was played
- 44 of 44 rule tests in 20, 21 and 22. In 20 also all network tests and two full four-player online matches (old and new races, bad lines): the game stayed identical on all four computers.
- 720 computer-only matches in 20 with shuffled corners and 336 on the home maps in 21. Nobody got stuck, no broken values, median 17 to 19 minutes.
- Whole matches with pictures: Tideshell, Bronzehorn, Dunefang, Silentwing (two per team, hard) in 20; all seven home maps in 21 and 22.
- Built version of 20 over a 20 Mbit line: 286 MB in all, the match starts after 108 MB. The 15 units still missing at the start all arrived before they were needed. Slower lines were not tried.
- Not tested: anything on a real graphics card, the flood, the Bronzehorn axe bearer up close, soldiers walking close past the hall towers in a picture (only counted in the rules).

### Balance, wins in %
| | Steelcrown | Greentusk | Silentwing | Nightsworn |
|---|---|---|---|---|
| Easy (120 matches) | 32 | 26 | 20 | 23 |
| Normal (240) | 29 | 20 | 25 | 26 |
| Hard (120) | 21 | 33 | 23 | 24 |
| First King (48 each from here, scatter 6 points) | 25 | 25 | 23 | 27 |
| Sleepless Stag | 25 | 31 | 25 | 19 |
| Wings of Falkenmark | 33 | 27 | 27 | 13 |
| Anvil | 23 | 35 | 17 | 25 |
| Howling Jaw | 29 | 38 | 19 | 15 |
| Walking Mountain | 27 | 44 | 21 | 8 |
| Harbour | 31 | 44 | 19 | 6 |

All seven races, Normal, 240 matches: Tideshell 47, Steelcrown 23, Nightsworn, Silentwing, Greentusk and Dunefang 21, Bronzehorn 20.

### Corrected, checked
- The heap in the front line: soldiers stand side by side and can be told apart. ![](bilder/s20-schlacht.jpg)
- Barracks grow out of the ground, nothing hangs in the air; no square dust edge, no outlines over the smoke, angular stones. The Steelcrown collapse is now seen in full. ![](bilder/s20-ks-Human-b.jpg)
- Cannon: ball size, loading, shot, fall of the crew. ![](bilder/s22-kanone-b.jpg)
- Silentwing hall: stages easy to tell apart, team cloth on the sides. In three matches no soldier came nearer than 5.96 m to its centre, 4 % of those nearby were under 7 m, so at worst a shoulder touches a tower. ![](bilder/s22-turm-b.jpg)
- Silentwing soldiers, floor, new Steelcrown soldiers.

### New and good
- Yrsa's cape and braid. ![](bilder/s22-yrsa-b.jpg)
- The battle is clearly closer to the painting; painting above, game below. ![](bilder/s22-vergleich-gemaelde.jpg)
- First King, Howling Jaw and Wings of Falkenmark are the most impressive maps. ![](bilder/s21-glocke-b.jpg) ![](bilder/s21-kiefer-b.jpg) ![](bilder/s22-falke-b.jpg)

### Can wait, most useful first
1. **Yrsa's falcon charge (R):** the orange glow on the ground ends in a straight, hard line, 0.2 to 0.5 s after the cast. Seen in two separate matches. ![](bilder/s22-y-HE_Captain-R-200.jpg) ![](bilder/s22-kante-b.jpg)
2. **Small map on Harbour and Sleepless Stag** is only a flat grey area, and on Walking Mountain nearly plain brown. The other maps have a real picture. ![](bilder/s21-hafen-b.jpg)
3. **A unit whose figure has not arrived yet** is shown as a white doll. It did not happen at 20 Mbit; on a very slow line another figure of the same race would look better. (My fast test matches show such dolls because they skip the late loading, that is not a fault.)

## Version 0.8, in-between builds 17, 18 and 19, tested 2026-12-24

### Must be fixed before release
**Nothing open.** No crash, no error message, no missing file.

### What was played
- 43 of 43 rule tests pass. Rules and online code are the same as in build 16, where 315 computer-only matches ran without errors.
- Whole matches: Silentwing and Nightsworn alone with a second hero (18), all four races with two players per team, 24 minutes (19).
- Race choice, hero choice, pictures, icons and English texts of Silentwing and Nightsworn; all active abilities of their six heroes in a real battle.
- Three barracks stages and the collapse for Greentusk, Silentwing and Nightsworn; for Steelcrown only the stages, its collapse was not seen in full.
- Three matches in one page, four races (19): memory stays level at about 8.2 GB (page and drawing together), loading 49, 30 and 32 s.
- Against 16, one match, two races, without a graphics card: loading 41 s instead of 36 s, memory 5.6 GB instead of 5.3 GB. One run each. Real loading times and frame rates can only be measured on the PC.
- Not tested: Tideshell, Bronzehorn, Dunefang in 18 and 19; I only looked at their figures in 17.

### Corrected, checked in 19
- Skeleton hands in Nightsworn spells are now candles and coffin lids. ![](bilder/s19-selka-neu.jpg)
- Eight wrong deviation values in six figure files: the larger one counts now, so the torn shadow-only shapes can't reach the picture. ![](bilder/s17-krabbe-stufen.jpg)
- Three-lobed flakes, Thessar's English texts, heroes in the crowd in all team colours.

### New and good
- Hadrek's March of the Dead is the most impressive spell in the game. ![](bilder/s18-trauerzug.jpg)
- The collapse of the Greentusk barracks and all three ruins.
- The calm floor: figures and team colours stand out at once.

### Can wait, most useful first
1. ~~"Your team is out" covers the fall of your own barracks~~: withdrawn. In real time it comes 2.8 s later, only my fast-forwarded test made it look immediate.
2. **Barracks upgrading:** single parts (roof with flag, chimneys) hang in the air for a moment before the walls arrive. Steelcrown and Greentusk.
3. **Dust ends in a square corner** beside a barracks. ![](bilder/s18-staub-eckig.jpg)
4. **Dark outlines of hidden parts** are drawn over the smoke of a falling barracks, and the flying stones are round low-corner balls. ![](bilder/s18-kaserne-sturz-linien.jpg)
5. **Greentusk barracks 2:** the chain on the cloth is painted on, so where the cloth is torn the chain breaks into loose pieces. ![](bilder/s19-kaserne-kette.jpg)
6. **Cannonball** is more than twice as thick as the barrel. The point where it starts is right.
7. **Silentwing barracks:** no team colour from behind, and stages 2 and 3 look almost like stage 1.
8. **Silentwing soldiers** in sunlight: hair, armour, shield and spear are all the same white and run together. ![](bilder/s18-elfen-weiss.jpg)
9. The ogre still has the old, brighter figure.

### The battle beside the painting (19)
Painting above, game below. ![](bilder/s19-vergleich-gemaelde.jpg)

The floor no longer competes, light is cool on the left and warm on the right, the footmen have bright feathers and blue. What is left:
1. **The floor is now darker than in the painting.** There it is a light blue-grey, so dark figures stand out too. In the game the crossbowmen and knights sink into floor and shadow.
2. **The front line is still one heap.** Rule package 17 in build 20 is meant to change that.
3. **Yrsa is small and closed.** In the painting the long blue cape and the flying red hair make her as large as Gorrak. ![](bilder/s19-schlacht-nah.jpg)

## Version 0.8, third in-between build (`quellstand-16-zwischen`), tested 2026-12-24

### Must be fixed before release
**Nothing open.** No crash, no error message, no missing file in a match with the races that can be played.

### Corrected since 15, checked
- **Hit sparks** no longer form a hand. They are thin, pointed and fly apart in many directions. ![](bilder/s16-funken.jpg)
- **Standing army** (seed 17) is gone. In 24 more matches no army of 20 or more stood still for longer than a second.
- **Small map** shows every race's own corner. ![](bilder/s16-ecken.jpg)
- **Halberdier** fits beside the other new figures. The Berserker still has the old, brighter figure.

### New and good
- **Flying axe:** the real axe leaves the hand, turns in the air and the hand is empty afterwards. ![](bilder/s16-axt.jpg)
- **Gorrak, Shezra and Urmok in a crowd:** Gorrak is found at once. Shezra is slim and as green as the soldiers and is mostly found by her ring. Urmok stands out by the glowing bowl on his back. ![](bilder/s16-menge.jpg)
- **Yrsa:** face and hair are much better close up. Among orcs she is still small and grey, her blue only shows from behind.
- **Iva's spells** are the best of the new ones: rope on the harpoon, ring of real water. ![](bilder/s16-zauber-iva.jpg)

### Can wait, most useful first
1. **Rune guard's death:** one leg comes through the closed coat and lies on top of it, knee and shin fully visible. It stays that way on the ground. The halberdier shows the same with the knee, less strongly. ![](bilder/s16-tod-bein.jpg)
2. **Fighters stand inside each other** where many attack one hero: soldiers, boar rider and Gorrak overlap completely (picture of the sparks).
3. **Crossbow bolts** are as long as an arm, clean and white, and are the brightest thing in the picture.
4. **Boar rider** still wears the old round helmet with cow horns.
5. **Dust animals** (hyenas, oxen) look like solid lumps of clay rather than dust, because they are not see-through. ![](bilder/s16-zauber-iva-rauk.jpg)
6. Yellow warning triangles float above heroes with borrowed figures (Nara, Anchor Man). They are meant as a reminder and must be off in the release.
7. Cloth scraps, ash flakes and the horse's thigh are unchanged, as the browser thread said.

### The battle beside the painting `bilder/v5/schlacht-sonnenuhr-v6.png`
Painting above, game below. ![](bilder/s16-vergleich-gemaelde.jpg)

1. **The humans lose their colours.** In the painting they are bright polished steel with a large blue shield, readable at once. In the game the footmen are grey-beige bundles of feathers, the same tone as the floor, and the shield is small and mostly hidden. The orcs with their red and green come very close to the painting.
2. **The floor competes with the figures.** In the painting it is calm, even and darker than the fighters, cool on the left and warm on the right. In the game cracks, dark joints, brown patches and bright puddles have as much contrast as the figures, and the light is the same on both sides.
3. **No order and no edge.** The painting gives every fighter free space and a big readable stance, and frames everything with the round edge, chains and the dark depth with waterfalls. In the game the front line melts into one heap, and from the normal camera only floor is visible.

### The load that once did not finish
It is not stuck, it is slow on a computer without a graphics card. Two loads at once:

| Round | First page | Second page |
|---|---|---|
| 1 | not finished after 173 s, then I stopped it | not finished after 176 s, then I stopped it |
| 2 | 230 s | 231 s |
| 3 | 255 s | 256 s |

The time goes into the step "Readying spells and troops" (`render/vorwaermen.js`), where every figure and spell is drawn once. The graphics process used one full processor core the whole time, no request was open, the page kept answering and the console was empty. `main.js` line 99 also shows an error page when nothing moves for two minutes, so nobody waits forever. On the PC this step should be short, but I can't measure it here.

### What was tested
| Check | Result |
|---|---|
| Rule tests in the package | 41 of 41, packing test passed |
| Online equality test, 4 players, 6 minutes of play, delays of 30 to 400 ms, 1 % loss | old races and new races with their spells: 73 of 73 comparisons equal in both |
| Computer-only matches, four old races | 210, all finished, no error. Wins: Steelcrown 34 %, Silentwing 30 %, Greentusk 20 %, Nightsworn 15 % (25 % would be even, random spread about 3 points) |
| Computer-only matches, all seven | 105, all finished, no error. Wins per match played: Tideshell 37 %, Steelcrown 28 %, Bronzehorn and Dunefang 25 %, Nightsworn 23 %, Silentwing 20 %, Greentusk 17 % (spread about 6 points) |
| Length | half of the matches end within about 16 minutes, longest 26.6 |
| Spells in a real battle | Iva, Anchor Man, Rauk, Hekka, Tarek, Nara: Q, W, R without errors |
| Whole matches with pictures | played to the end: Steelcrown (German), Greentusk (English), Tideshell (German), Dunefang (English). No errors. The shortest human loss was at 7:00, two minutes after the barracks lose their protection |

**Not testable here:** smoothness, sound, real online play.

## Version 0.8, in-between builds (`quellstand-14-zwischen`, then `quellstand-15-zwischen`), tested 2026-12-24
The rules are the same in 14 and 15, so matches played on 14 count for both. Pictures that start with s14 come from 14, s15 from 15.

### Must be fixed before release
**Nothing open.** One fault found on 14, corrected in 15:
- **Invisible enemies flickered instead of vanishing.** Two of three pictures showed them, with shadow, and the mouse could pick them. Cause: `crowd.js` line 306. Checked again on 15: the enemy stays gone picture after picture and comes back when the time is over. ![](bilder/s14-unsichtbar.jpg)

### Before the Elves are switched on
The menu does not offer them yet. I switched them on in my copy only. ![](bilder/s15-elfen.jpg)
1. **Missing files.** A match asks for these and does not find them:
   - `ui/art/volk_Elf.webp`, `ui/icons/up_RacialElf.webp`
   - `ui/art/portrait_` for `HE_MothSeer`, `HE_Huntress`, `HE_Warden` (`held_` is missing for all three as well)
   - `ui/icons/<hero>_Q, _W, _E, _R` for the same three, 12 icons

   With Maelis as hero and Sunnive as second hero that gives exactly eight missing files. Portraits and hero pictures lie ready in `bilder/v6/menue/fertig`. I did not look for race picture and icons elsewhere. The same hero files are missing for the three Undead heroes.
2. **Moth shapes.** The Warden's shield carries a winged insect, Maelis' cape has the eye spots of a moth wing. Paulo does not want moths. Only Sunnive has her new figure.

### Can wait, most useful first
1. **Hit sparks sometimes look like a small white hand.** In their first moment they are a white fan of five or six bars. Paulo does not want hand symbols. More uneven lengths or fewer bars would solve it. ![](bilder/s15-treffer.jpg)
2. **Scraps of cloth look like flat red or blue blobs** (same picture, right). One colour, no folds, no light.
3. **Yrsa is hard to find in a crowd of orcs.** She is smaller than they are and as grey as her soldiers. Gorrak and Rauk stand out clearly. ![](bilder/s15-helden.jpg)
4. **Knight's death:** plays through well, horse and rider fall apart believably. Close up, the horse's thighs poke brown through the blue cloth, and one hind leg stays up in the air. ![](bilder/s15-rittertod.jpg)
5. **Halberdier and Berserker** still have their old, much brighter figures and look out of place beside the new ones. ![](bilder/s14-truppe.jpg)
6. **Crossbow bolts are very large and clean**, almost as long as a soldier's upper body. ![](bilder/s14-hieb2.jpg)
7. **Ash flakes are all the same three-leaf shape** (`umwelt/teilchen.js`, line 25).
8. The small points from 0.7 further down were not checked again.

### The three new races (`?voelker=neu`)
They play through without errors, in both languages, with their special keys and second heroes. The race choice with five columns looks right. ![](bilder/s15-wahl-en.jpg)

Missing or borrowed, seen in the match: ![](bilder/s14-neue-voelker.jpg)

| Race | Own figure | Borrowed |
|---|---|---|
| Tideshell | Shield soldier, harpoon crab, Iva, crab rider (new in 15) | Harpooner, shear fighter, tide priestess and Anchor Man, all with the shield soldier's figure. Harpooner and priestess carry a shield although they shoot |
| Bronzehorn | Mask warrior, ox rider, Tarek | Horn archer, axeman and amber caller with the mask warrior's figure, Nara as the ox rider, both big oxen as an enlarged ox |
| Dunefang | Hyena warrior, jaw hyena, gold wolf, mastodon, Rauk | Tusk thrower, salt caller and Hekka with the hyena warrior's figure, wolf blade as a small Rauk, barracks |

This agrees with `voelker-sichtbar/MISSING-ARTWORK.md`. Also borrowed: the small map shows the human corner for all three.

### What was tested
| Check | Result |
|---|---|
| Rule tests in the package | 39 of 39 on 14 |
| Computer-only matches, four old races | 90, all finished, no error, no mixed race. Wins: Steelcrown 31 %, Silentwing 29 %, Greentusk 21 %, Nightsworn 19 % |
| Computer-only matches, all seven | 105, all finished, no error. Wins per match played: Dunefang and Silentwing 30 %, Tideshell 28 %, Steelcrown 27 %, Bronzehorn 22 %, Nightsworn 20 %, Greentusk 18 % |
| Length | Half of the matches end within 15 minutes, longest 25.7 |
| Second hero | 18 matches: own race, never more than two, never before minute 5. Easy computers never buy one |
| Starts with the full loading path, then a second match in the same page | 26 of 27 loads fine, 16 of them on 15. One first load on 15 was not finished after 7 minutes, while another heavy test of mine was using the machine. 4 rounds of the same kind alone took about 100 seconds each, so I think it was the load on the machine, but I can't prove it. One start on 15 also reported one missing file; it did not come back, so I don't know which |
| Whole matches with pictures | Steelcrown (German) and Tideshell (English) on 14; Greentusk and Bronzehorn (German), Dunefang (English) on 15 |

The standing army from 0.7 (seed 17) is corrected by the rules thread in `regelpaket-14.patch`, which is not in 15 yet.

**Not testable here:** smoothness, sound, online play. Memory is worth a look on the PC with the three new races on: one match took about 6.7 GB here without a graphics card and with texture packing off, so the figure on the PC will be different.

## Version 0.7, release build (`browser/quellstand-13.tar.gz`), tested 2026-12-24
Most checks ran on snapshots 10 and 11. The rules are the same in all three. From 11 to 13 only four script files and the hero and race pictures changed, and those changes were checked on 13.

### Must be fixed before release
**Nothing technical found.** No crash, no hang while loading, no broken rule.

### Open: four figures do not match their pictures yet
The new pictures stay in 0.7. The coordinator says they show the design that counts and the figures follow. Until then the hero choice and the panel show someone else than the match. Each picture below: portrait, hero page picture, figure from the normal game camera (50 degrees, normal distance, snapshot 13, blue team).

| Hero | The picture shows | The figure still has |
|---|---|---|
| **Tamrin** (`HE_WarPriest`) ![](bilder/figur-und-bild/tamrin.jpg) | Bald, dark-skinned, black full beard. Cream wool coat with hood, blue front panel with one golden wing, grey feather shoulders, dark gloves, long dull iron hammer. No book. | Light skin, brown hair tied back. Bright plate armour with round shoulders, blue tunic with a white cross-like emblem, square shiny hammer, golden book. |
| **Orvell** (`HE_StormMage`) ![](bilder/figur-und-bild/orvell.jpg) | Short grey hair, short beard. Dark coat with belt and strap, blue panels, feather shoulders, slim dark staff with two prongs and a small blue spark. | Long white beard, slicked-back hair. Wide bright blue robe with gold trim, golden staff head with a large crystal. |
| **Shezra** (`HE_BladeDancer`) ![](bilder/figur-und-bild/shezra.jpg) | Tusks, long wild black mane with a comb of blades, ear rings, torn red cloth, chains, one long jagged blade. | Human-like face, headband, one metal shoulder, white rope belt, two smooth curved swords. |
| **Urmok** (`HE_Shaman`) ![](bilder/figur-und-bild/urmok.jpg) | Bare face with white paint and glowing eyes, long grey hair, big tusks, glowing kettle on the back, bells on chains, wrapped forearms, empty hands. | Skull mask with antlers, fur and feathers, torch staff. |

Yrsa and Gorrak are close enough for now.

### Can wait, most useful first
1. **Small windows only: "The center is contested" covers the name and part of the bar of the tallest heroes (9).** At 1280x720 the name is hidden, in lower windows the bar too. At 1920x1080 it is clear. See it: Urmok, press F1 twice. ![](bilder/s11-5-label-small-window.jpg)
2. **Some answers are wrong once you are out.** While watching, 2 says "Already at maximum", F3 says "Buy your second hero with key 6", F1 says "Your Hero Has Fallen", 6 says "Both heroes are already fighting" if you had two. With a fallen barracks and your team still in, 6 also says "Already at maximum". Better: no message, or "Your barracks has fallen".
3. **F3 on a fallen second hero says "Dein Held ist gefallen"** although the first one is alive. The hero's name would be clearer.
4. The English message list still mixes Title Case and normal case. Known.
5. The source holds a stray file, `game/js/render/materials.js.orig`. Make sure it is not published.

### Found on snapshot 11, fixed on 13
Esc in the opening flight no longer opens the pause menu with the same key press. Skipping early no longer throws a sound error. Hero names are right in a second and third match in the same page. The hero outline through pillars is off again on purpose, so heroes behind lamp pillars are hidden as before.

### What was tested
| Focus | Result |
|---|---|
| Many starts in a row | 20 loads through the full path (menu, texture packing, match), from a fresh page and as a second match in the same page: 12 on snapshot 11, 4 on 13, 4 on 10. Clicked at once, after a few seconds and after 20 s in the menu; two with slow files. None hung. Without a graphics card one takes 1 to 5 minutes. One start in snapshot 10 ran over my own time limit after loading, while three pages shared the machine; the picture shows a loaded match. |
| The loading hang itself | `tests/render/packen.mjs`: the old code fails here, this build passes, 260 of 260 (snapshot 10: three runs out of three) |
| Heroes and barracks gates | They fit. Soldiers and heroes appear in front of the gate and never walk through it, and the building stops them about 6 m from its centre. The gates stay above the heads of Tamrin, Yrsa, Shezra and of Urmok with his antlers, the tallest hero. ![](bilder/s11-1-gate-steelcrown.jpg) ![](bilder/s11-2-gate-greentusk.jpg) |
| Second hero, by hand | Steelcrown in German, Greentusk in English: too early (message), choice window, Esc, purchase for 2,500, F1, F3, small picture, moving each one alone, casting with each, F2 for all, each one dead, both dead, bringing both back for 180. All right. ![](bilder/s11-3-second-hero.jpg) |
| Second hero, computer | 18 matches: easy never buys one, normal and hard buy between minute 5.7 and 10.7. Always their own race, never the same hero twice, never more than two. |
| Rules | 45 computer-only matches, all finished, 8.1 to 24.8 minutes, no mixed races. The rule tests in the source pass. |
| Turning bridge | Every visible part (about 1,000) sits where it should, before and during the turn. ![](bilder/s11-6-bridge-turning.jpg) |
| Damaged and falling barracks | Checked in two corners, all parts right, rubble and ruin appear. ![](bilder/s11-7-barracks-fall.jpg) |
| Shadows while panning and zooming | Three places: the picture after 14 pan steps is the same as after zooming out and in again. |
| The ten faults of 0.6.1 | 1 to 8 and 10 are fixed, 9 is left in small windows only (point 1). |
| Flood | switched off (`match.flut.an` is false) |

By hand on snapshot 10, not repeated on the final build: the second hero with every key, the gates, wells, pause window, menu Esc, good-news colour. 

**Not tested:** smoothness, sound, online play, fullscreen mouse, and starts on a real graphics card. This machine has none, so the start on the PC should be tried a few times before release.

### Pace, for the rules thread
Nobody holds the middle 37 to 67 % of the time (before 38 to 69 %). In 1 of 27 matches (seed 17, hard, 3 per team) a whole army of 72 stood at home for 236 seconds while one enemy hero was near its corner. In the others the longest standstill of an army was 12 seconds. The rules thread has the details. See it: `node steht17.mjs`, `node stehalle.mjs 1 27`.

## Snapshot 9 (`browser/quellstand-9-zwischen.tar.gz`), tested 2026-12-24
**In short:** no crash and no script error. Of the ten clear faults, eight are fixed, two are partly fixed. Most of what is left is about looks. Nothing in the game was changed.

Tested: 27 computer-only matches, 6 matches with picture (one per hero, five in English or German with the interface checked, fast-forwarded by a script), menus, pause, knocked out, watching, loading screen, the 23 rule tests that come with the source (all pass). All 450 fixed interface sentences have an English version.
Not tested: smoothness, sound, online play, touch, fullscreen mouse. No graphics card here.

### Still open or new, most important first
1. **New: Yrsa is hard to recognise in battle.** Dark hair, long scaly coat, no helmet and no visible sword. From above she reads as a man in a fur coat. The portrait right below shows a woman with a shining winged helmet. ![](bilder/s9-1-yrsa.jpg)
   See it: start Steelcrown with Yrsa, normal camera, medium graphics.
2. **New: yellow orc warriors look like bees from behind.** Bright yellow cloaks with dark stripes fill their whole back. Red, blue and green look fine. A darker, dirtier yellow or less cloak would help. ![](bilder/s9-2-yellow-cloaks.jpg)
3. **Announcements still cover the hero's name and bar (9), partly fixed.** They sit higher now, but the second line crosses the bar, and the title touches the "The center is contested" label. That label also covers the hero's name when the hero is large. ![](bilder/s9-3-text-overlap.jpg)
4. **New: heroes vanish behind the lamp pillars** at the ends of the bridges (same picture). Pillars do not fade. The same is still true for high grass and trees (20).
5. **Minimap (8), partly fixed.** The land is dark and split into four now. The canyon is still a plain blue ring, without the mist and waterfalls.
6. **Both races fly the same banner sign.** A pale wedge with two bars hangs on the Steelcrown and the Greentusk barracks. It is not the agreed Steelcrown wing. ![](bilder/s9-4-banner-orc.jpg)
7. **Orvell, Shezra and Gorrak on the hero page and title** were not compared again. Yrsa on the title still differs from the hero page (18).
8. **`HE_MothSeer` is still an internal name (15).** The visible Motten names are gone. Players never see this one.
9. Small: pressing Q while watching says "Dein Held ist gefallen". In the English message list some lines are in Title Case ("The Bridge Is Turning"), others are not.

### Fixed, checked in the game
Messages when a team goes out (1), heroes sinking into the wells (2), "Du schaust zu" instead of hero and shop (3), scroll bar in the pause window (4), film title over the loading screen (5), Esc in settings and race choice (6), "Deine Kaserne ist gefallen" (7), good news no longer in red (10), old sun sign on the Human banner (12), orcs and humans now easy to tell apart (13, 11), new race names (14), orc names for orc players (16), "Die Mitte ist umkämpft" (23).
Fixed, read in the source only: Sammelruf 10 % (21), item text with 8 % (22), tips 3 and 4 wait for an enemy and for gold (24).

### Pace, unchanged because the rules package is not in yet
27 matches lasted 9.9 to 22.6 minutes. First barracks fell between minute 5.6 and 18.9. Nobody holds the middle 38 to 69 % of the time. The points for the rules thread (25 to 29) stay open.

### Good
The new middle with chains, waterfalls and puddles looks much richer, and there is no wheel in it. ![](bilder/s9-5-new-middle.jpg)
