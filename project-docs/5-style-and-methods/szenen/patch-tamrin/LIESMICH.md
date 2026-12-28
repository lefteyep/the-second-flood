# Tamrin's face in the entrance
`patch -p1 < tamrin-gesicht.patch` in the root folder, one line in game/js/szenen/drehbuch.js. Apply after patch-shezra/. By hand: `HE_WarPriest: { ton: .98, zauber: ['victory', 'castw'] }`.
In the old movement his arms crossed the face at the start of the close-up. Now he raises the hammer with one arm and the face stays free. Orvell needs no change.
Checked with pictures from source (cloud), state 28 code with the new pairs of files: entrance, victory and defeat of both. Not checked: built version, PC.
Pairs: Tamrin battle 59eaa1d8 + full b1aeee58, Orvell battle 45d0ec3c + full d795a432.
