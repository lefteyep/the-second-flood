import os
D='/root/w/paket/'; os.makedirs(D,exist_ok=True)
KEEP='''KEEP UNCHANGED: canvas size 1672 x 941, the position, scale, outline and pose of every object, and the position, size and outline of every part. Trace every inner line exactly where it is now: helmet spikes and broken stumps, helmet slits, barnacles, cracks, rivets, buckles, straps, rope strands, mail edges, cloth folds, torn hems and fringes stay in place. Do not add, remove, move, straighten, mirror or redesign anything. Keep the flat grey background as one single even colour, without gradient. Do not copy shapes, pose or proportions of any reference image. No text, no symbols, no emblem.'''
MAT='''CHANGE ONLY THE SURFACE PAINT:
- Shell plates (the pale parts: helmet, chest, shoulders, the framed forearm plates, hip plates, shin plates): thick old crab shell and bone, matte and chalky, warm grey-beige (about hex A79C88, never white), with brown and ochre salt stains in the hollows, fine growth lines, pits, hairline cracks, deep scratches and chipped edges, a little dark green algae near lower edges. Heavy, battered and rugged, not smooth, no pearl, no shine.
- Spikes and horn: same shell, darker brown-grey towards the tip, broken stumps show rough porous inside.
- Barnacles: pale grey-beige, dark holes.
- Iron (visor, rims, frames, buckles, rivets, hand plates, toe caps, the whole shield plate with rim and spiked boss, spear blade and collars): dark wrought iron, almost black grey, pitted, crossing scratches, brown-orange rust in the pits and along edges. No chrome, no gloss, no gold, no brass.
- Teal cloth (short cape, loin cloths, scarf, painted band on the shield): coarse heavy wool in one clear strong deep teal (about hex 0F7F68), visible weave, painted folds in darker teal of the same hue, muddy only at the torn hem, frayed threads in pale grey-green. Keep it clearly teal everywhere, not grey, not blue.
- Mail sleeves: dark iron rings, small and even, a little rust.
- Leather (jerkin, belts, straps, gloves, boots): dark brown, thick, cracked, worn pale at the edges. Trousers and hood: very dark brown-grey coarse wool. Rope: old hemp, grey-brown.
- Helmet slit: deep black, nothing visible inside.
- Dark painted seam line where parts overlap, slightly lighter top edges.

LIGHT: completely flat and even. No sun, no cast shadows, no highlights, no glow, no gradient. The same part must have the same colour in every view.'''
S={'blatt1-koerper':('his body without weapons, four orthographic views (front, left side, back, right side)',1),
'blatt3-schraeg-von-oben':('the same soldier without weapons seen from 45 degrees above, four sides (front, back, left, right)',2),
'blatt2-schild-speer':('his tower shield (front, inside, edge) and his spear (two sides). The shield is one thick old iron plate, dented and rusty, with a worn painted teal band across the middle and a square iron boss plate with a spike; three spikes of old horn on top; the inside is plain dark iron with rust and a leather-wrapped grip; the spear shaft is dark old wood with rope and leather wrapping',2),
'blatt4-kopf':('close-up of his closed helmet with scarf and shoulder plates, three orthographic views (front, left, right)',2)}
for n,(t,r) in S.items():
    ref='Use vorlage-krieger-a-final-b.png ONLY as the reference for surface quality, colours, materials and painting style.' if r==1 else 'Use blatt1-koerper-gemalt.png (the already painted sheet of the same soldier) as the reference for colours and materials, and vorlage-krieger-a-final-b.png for surface quality, so all sheets match.'
    open(D+f'auftrag-{n}.txt','w').write(f'''Edit the image {n}.png with your image generation tool (image edit, not a new image, not code). {ref}

This is a texture paint-over of a 3D model of a heavy, rugged sea soldier for a fantasy game: {t}. The result will be projected back onto the same 3D model, so geometry must match pixel for pixel.

{KEEP}

{MAT}

Save the untouched result as {n}-gemalt.png in this folder.
''')
