import os
D='/root/w/paket_k/'; os.makedirs(D,exist_ok=True)
KEEP='''KEEP UNCHANGED: canvas size 1672 x 941, the position, scale, outline and pose of every object, and the position, size and outline of every part. Trace every inner line exactly where it is now: the growth ridges and horns on the limpet hat, the holes of the iron mask, every tooth of the claws, the joint between the two claw fingers, the many tiny warts on the plates, barnacles (each has exactly one hole), cracks, rivets, buckles, straps, rope strands, mail edges, cloth folds, torn hems and fringes stay in place. Do not add, remove, move, straighten, mirror or redesign anything. Keep the flat grey background as one single even colour, without gradient. Do not copy shapes, pose or proportions of any reference image. No text, no symbols, no emblem.'''
MAT='''CHANGE ONLY THE SURFACE PAINT:
- Shell plates (the pale parts: limpet hat, both claws, chest, layered shoulder plate, shin plates): thick old crab shell and bone, matte and chalky, warm grey-beige (about hex A79C88, never white), with brown and ochre salt stains in the hollows, fine growth lines, pits, hairline cracks, deep scratches and chipped edges, ochre-yellow plate edges and warts, a little dark green algae near lower edges. Heavy, battered and rugged, not smooth, no pearl, no shine. The hat is an old limpet shell with uneven growth ridges, it must never look like straw. The claws have net-like brown stains between grey-beige islands, darker and more worn towards the tips.
- Claw teeth and thorns: old horn, ochre-beige, darker brown towards roots and points, rough.
- Barnacles: pale grey-beige, dark holes.
- Iron (mask, arm bands, rims, buckles, rivets, toe caps, boot plates): dark wrought iron, almost black grey, pitted, crossing scratches, brown-orange rust in the pits and along edges. No chrome, no gloss, no gold, no brass.
- Teal cloth (loin cloths, big scarf, short cloak): coarse heavy wool in one clear strong deep teal (about hex 0F7F68), visible weave, painted folds in darker teal of the same hue, muddy only at the torn hem, frayed threads in pale grey-green. Keep it clearly teal everywhere, not grey, not blue.
- Mail sleeves and mail skirt: dark iron rings, small and even, a little rust.
- Leather (jerkin, belts, straps, bracers, arm bands, boots): dark brown, thick, cracked, worn pale at the edges. Trousers and hood: very dark brown-grey coarse wool. Rope: old hemp, grey-brown.
- Dark painted seam line where parts overlap, slightly lighter top edges.

LIGHT: completely flat and even. No sun, no cast shadows, no highlights, no glow, no gradient. The same part must have the same colour in every view.'''
S={'blatt1-koerper':('his body without the claws, four orthographic views (front, left side, back, right side); his arms end in empty leather and iron cuffs where the claws are taken off',1),
'blatt2-grosse-schere':('his great crab claw alone, four orthographic views (first flat side, back of the movable finger with barnacles, second flat side, underside)',2),
'blatt4-kleine-schere-und-hut':('his small crab claw in four views, then his limpet shell hat with the iron mask from the front and from above',2),
'blatt3-schraeg-von-oben':('the same man without claws seen from 45 degrees above, four sides (front, back, left, right)',2)}
for n,(t,r) in S.items():
    ref='Use vorlage-scherenkaempfer.png ONLY as the reference for surface quality, colours, materials and painting style.' if r==1 else 'Use blatt1-koerper-gemalt.png (the already painted sheet of the same man) as the reference for colours and materials, and vorlage-scherenkaempfer.png for surface quality, so all sheets match.'
    open(D+f'auftrag-{n}.txt','w').write(f'''Edit the image {n}.png with your image generation tool (image edit, not a new image, not code). {ref}

This is a texture paint-over of a 3D model of a heavy, rugged claw fighter of the sea people for a fantasy game: {t}. The result will be projected back onto the same 3D model, so geometry must match pixel for pixel.

{KEEP}

{MAT}

Save the untouched result as {n}-gemalt.png in this folder.
''')
