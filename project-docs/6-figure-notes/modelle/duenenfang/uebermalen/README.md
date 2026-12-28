# Paint-over sheets for the five upright Dunefang (24.12.2026)
Purpose: let the image model paint richer surfaces over our own 3D figures, then put that paint back on them. One folder per figure:
- `0-painting-to-match.png`: the approved painting, for look and materials.
- `1-front-back.png`, `2-sides.png`, `3-head.png`: our 3D figure, no perspective, even light, 1536 x 1024. These get painted over.
- `views.json`: camera data for the way back. Do not change.
- `painted/`: put the results here **under the same file names**. Start with `3-head`, then `1`, then `2`.

## Text for the image model
Attach the sheet first, then the painting.
> Paint over the first image. Keep the picture frame, both figures, their position, size, pose and outline exactly as they are; do not move, turn, crop or redraw anything. Only make the surfaces look like the second image: photo-real painted fur with single hairs and dirt, cracked worn leather, old woven cloth with frayed edges, pitted rusty iron, yellowed ivory with cracks. Same even light, no cast shadows, no new light direction, plain grey background. Keep the golden cloth golden. No new objects, symbols, wheels, bells or text.

Add per figure:
- hyaene-krieger: "A spotted hyena, not a bear: narrow dark muzzle, dusty tan coat with dark spots, nearly black mane. Chain mace old and rusty."
- salzhyaene: "Weathered bone mask with cracks, glassy pale rose salt crystals on the back, chain mace old and rusty."
- klingenwolf: "A lean grey wolf, pale face with dark stripes, rusty notched sabre with a bright edge."
- stosszahnwerfer: "A spotted hyena, not a bear: narrow dark muzzle. Spears tipped with old ivory tusks."
- salzrufer: "A hyena with a pale painted face, white salt crystals, dusty dark coat, old wooden staff."

## Putting the paint back
Unpack `../arbeitsstand/<figure>.tar` in /root/dune with the scripts of `../skripte-aufrecht/`, copy the figure folder of this directory to `/tmp/z/<hyk|salz|wolf|werf|rufer>`, then:
1. `python3 uebermalen_zurueck.py <Name> /tmp/z/<short name>` (Names: DunefangWarrior, SkullHyena, BladeWolf, TuskThrower, SaltCaller) writes `back/T_<Name>_C.png`. About 2 minutes; two at once can run out of memory.
2. Look at it without a rebuild: `TEX=<that file> python3 uebermalen.py <short name> <Name> /tmp/look`.
3. `MAL=/tmp/z bash alle.sh <short name>` builds the game file and keeps the paint (without MAL the scripts paint over it). `sichern.sh` saves it.

How it works:
- It prints how well the outlines match for every view. Below 0.95 the picture was moved or redrawn: ask for a new one. The fifteen sheets of 24.12.2026 reached 0.958 to 0.997.
- It always starts from the state the sheets show (files ending in `blatt`), so it can be repeated.
- Only the change is transferred, so light and shade of the render don't end up in the texture. Paint counts only where picture and texture have a similar colour, otherwise scarf colour tints the fur behind it.
- The fur locks hide the skin; paint on a lock goes to the coat it borrows its colour from. The head's right side borrows the left one, which is painted close up.
- Team cloth takes brightness only, otherwise the four team colours break. Weapons are cut off by the sheets and keep their own texture. The eyes have their own small picture.

## Shape
The heads of warrior, tusk thrower and salt caller were rebuilt on 24.12.2026 (longer muzzle, narrow skull, tall ears) and all three sheets of these figures were made again afterwards. Older pictures of these sheets no longer fit the figures.
