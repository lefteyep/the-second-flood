# Director's pass over the hero scenes (24 Dec 2026)
Two versions, use only one, in the root folder of state 29 with addenda 1 and 2:
- With the new scene light: first `lichtkraft/auftritt/auftritt-licht.patch`, then `regie-mit-licht.patch`.
- Without it: `regie.patch`. The light patch does not apply on top of this one (both change dimme() in regie.js).

 Changes game/js/szenen/drehbuch.js and regie.js, adds tools/szenen-bewegungen.mjs (pictures of single movements, helps choosing them). No files, shaders or textures added.
- Before the jump the camera aimed at the landing spot while the hero still stood 2.6 m behind it: all jumping heroes stood at the right edge. Now it aims at the hero.
- Haldor, Bram, Batur, Varga: own movements, distances and brightness (table HELD). Bram ends with the anchor in front of the body (the entry was still made for the stand-in); Batur faces the camera on the beat; Varga snarls, then howls, and the camera follows the head (`mit`).
- Entrance, last shot (all sword-style heroes): closer and lower, so less ground and more hero.
- Victory, wide shot (all heroes): closer and lower, the hero stands larger than the army.
- Defeat: `tot` and `lage` turn the four new heroes towards the camera.
- During scenes the drifting mist (umwelt:nebel) is hidden like the flakes (umwelt:luft): close up its flat sheets cut straight edges into buildings and doorways.
Checked from source in the cloud: entrances of the heroes except Nara and Warden, victory of 11 heroes, defeat of the four new ones, flow tests `ablauf` and `sieg`. Not checked: built version, PC.

With the new scene light: 8 victories and the 4 defeats looked at (mit-neuem-licht.jpg), good. The flow tests ran without that light.
