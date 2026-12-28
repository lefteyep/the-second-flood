import os
D='/root/w/paket_h/'; os.makedirs(D,exist_ok=True)
KEEP='''KEEP UNCHANGED: canvas size 1672 x 941, the position, scale, outline and pose of every object, and the position, size and outline of every part. Trace every inner line exactly where it is now: the knobs on the helmet, eyes, brows, iron cheek plates and nose guard, beard locks, the many tiny warts on the plates, barnacles (each has exactly one hole), cracks, rivets, buckles, straps, rope strands, mail edges, cloth folds, torn hems and fringes stay in place. Do not add, remove, move, straighten, mirror or redesign anything. Keep the flat grey background as one single even colour, without gradient. Do not copy shapes, pose or proportions of any reference image. No text, no symbols, no emblem.'''
MAT='''CHANGE ONLY THE SURFACE PAINT:
- Shell plates (the pale parts: helmet, chest, layered shoulder plates, hip plates, shin plates, the broken slab on his back): thick old crab shell and bone, matte and chalky, warm grey-beige (about hex A79C88, never white), with brown and ochre salt stains in the hollows, fine growth lines, pits, hairline cracks, deep scratches and chipped edges, ochre-yellow plate edges and warts, a little dark green algae near lower edges. Heavy, battered and rugged, not smooth, no pearl, no shine.
- Knobs on the helmet and the curved horn arms of the harpoon bow: old horn, ochre-beige, darker brown rings and tips, rough.
- Face between helmet and iron plates: weathered brown skin with pores and wrinkles, tired eyes with natural brown iris, dark brows. Beard: dark brown with a few grey hairs, coarse single locks.
- Barnacles: pale grey-beige, dark holes.
- Iron (cheek plates, nose guard, rims, buckles, rivets, hand plates, toe caps, boot plates, fittings of the bow): dark wrought iron, almost black grey, pitted, crossing scratches, brown-orange rust in the pits and along edges. No chrome, no gloss, no gold, no brass. Harpoon heads: same iron, ground to lighter grey steel along the cutting edges.
- Teal cloth (loin cloths, big scarf, painted band across the back slab): coarse heavy wool in one clear strong deep teal (about hex 0F7F68), visible weave, painted folds in darker teal of the same hue, muddy only at the torn hem, frayed threads in pale grey-green. Keep it clearly teal everywhere, not grey, not blue.
- Mail sleeves: dark iron rings, small and even, a little rust.
- Leather (jerkin, belts, straps, long bracers, gloves, boots): dark brown, thick, cracked, worn pale at the edges. Trousers and hood: very dark brown-grey coarse wool. Rope: old hemp, grey-brown.
- Wood (bow stock, harpoon shafts): dark old ship timber with grain, scratches and salt.
- Dark painted seam line where parts overlap, slightly lighter top edges.

LIGHT: completely flat and even. No sun, no cast shadows, no highlights, no glow, no gradient. The same part must have the same colour in every view.'''
S={'blatt1-koerper':('his body without the harpoon bow, four orthographic views (front, left side, back, right side); on his back a bundle of harpoons tied with rope and a broken shell slab with a teal band',1),
'blatt3-schraeg-von-oben':('the same man without the bow seen from 45 degrees above, four sides (front, back, left, right)',2),
'blatt2-harpunenbogen':('his harpoon bow (a heavy crossbow of ship timber with iron fittings and two horn arms) and one loose harpoon, four orthographic views (top, left, underside, right)',2),
'blatt4-kopf':('close-up of his open round helmet, face, iron cheek plates, beard and scarf, three orthographic views (front, left, right)',2)}
for n,(t,r) in S.items():
    ref='Use vorlage-harpunier-final-b.png ONLY as the reference for surface quality, colours, materials and painting style.' if r==1 else 'Use blatt1-koerper-gemalt.png (the already painted sheet of the same man) as the reference for colours and materials, and vorlage-harpunier-final-b.png for surface quality, so all sheets match.'
    open(D+f'auftrag-{n}.txt','w').write(f'''Edit the image {n}.png with your image generation tool (image edit, not a new image, not code). {ref}

This is a texture paint-over of a 3D model of a heavy, rugged harpoon shooter of the sea people for a fantasy game: {t}. The result will be projected back onto the same 3D model, so geometry must match pixel for pixel.

{KEEP}

{MAT}

Save the untouched result as {n}-gemalt.png in this folder.
''')
