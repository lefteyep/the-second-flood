# KIT: how to build characters
Python library in `tools/blender/kit`. One file per unit in `tools/blender/units/NAME.py`. Read this page, then open the example closest to your unit and copy it.

| You build | Copy from |
|---|---|
| armoured infantry | `units/HU_Footman.py` (gold standard) |
| bare-skinned orc, straps, torn cloth | `units/OR_Warrior.py` (gold standard) |
| rider on horse, caparison, lance | `kit/examples/ex_knight.py` |
| rider on boar, fur | `kit/examples/ex_boar.py` |
| big beast alone, 2048 textures | `kit/examples/ex_mammoth.py` |
| two-headed ogre, club | `kit/examples/ex_ogre.py` |
| cannon with two gunners | `kit/examples/ex_cannon.py` |
| hero: woman, loose hair, robe, cape, staff, cast + ult | `kit/examples/ex_mage.py` |

The examples show the technique. They are not finished designs: a final unit needs the detail level of the two gold standards.

## 1. Commands
```bash
cd /root/fw
.venv/bin/python tools/blender/units/NAME.py                 # draft: 512 px, about 32 s. shots/kit/NAME.jpg, NAME_game.jpg
.venv/bin/python tools/blender/units/NAME.py --noanim        # draft without clips
.venv/bin/python tools/blender/units/NAME.py --anim --zoom   # draft plus clip sheet and close-ups (slower)
.venv/bin/python tools/blender/units/NAME.py --final         # GLB + JSON into game/assets/units, then the three.js sheets
.venv/bin/python tools/blender/units/NAME.py --final --out game/dev/_t      # trial export outside the assets (delete it afterwards)
node tools/blender/kit/sheet.mjs NAME 1 anim,top             # sheets again, team 0 blue 1 red 2 green 3 yellow
```
`--final` writes these to `shots/kit/`: `NAME_3d.jpg` (4 sides), `_3dtop`, `_3dlow`, `_3danim` (7 frames per clip, attack frame 4 = hit), `_3dgame` (game camera, LOD0 row and LOD1 row).
**Judge the `_3d*` pictures.** They show the exported file in the game's own light. The draft pictures come from a point renderer: use them for shape only.
Interactive: `game/dev/kit.html?u=NAME&clip=walk&team=1&lod=0`. In the real game: `game/dev/crowd.html?only=NAME`.

Measured on this machine while other agents were working: soldier 80-100 s CPU, rider 85-110 s, 2048 px beast 150 s, draft 45 s CPU / 32 s wall. Peak memory 2.2-2.9 GB, so run one build at a time.

## 2. Conventions
- Metres, Z up, **the figure looks toward -Y, its LEFT is +X**. The exporter converts for the game.
- `b.T(x, y, z)` = point on the torso in units of body height, follows the hunch. `b.h(x, y, z)` = point on the head: z 0 chin, 1 crown, y negative = face. `b.J['elbow.L']` = joint. `H = b.H`.
- Materials are numbers returned by `c.mat(...)`. Ids 250 eye, 251 teeth/tusk, 252 mouth come from the head sculpture: map them with `c.alias = {250: eye, 251: tusk, 252: mouth}`.
- **Team colour**: `c.mat('cloth', team=1)`. The bake paints it light grey and writes the mask into the alpha of baseColor. Never paint blue or red yourself.
- `bind` of a part: `'head'` (rigid), `{'chest': .7, 'spine': .3}`, `'skin'` (automatic), `'skin:m_'` (animal), or `fn(V) -> {bone: weights}`.
- Bones: hips spine chest neck head, clav arm fore hand thigh shin foot toe `.L/.R`, `prop.R`, `prop.L`. At most 64, 4 weights per vertex.

## 3. Annotated recipe
```python
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *                       # A, X Y Z, FRONT, unit, rot, sstep, noise ...
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves
from kit.main import kit_main

def make(draft=False):
    # 1 body: race preset plus overrides. Heroic proportions: bigger head, hands, feet than real people
    b = Body(1.80, 'human', arm=1.3, leg=1.3, hd=1.12, hand=1.25, foot=1.15)
    c = Character('HU_Example', b, draft=draft); r = c.rig; H = b.H

    # 2 materials
    skin = c.mat('skin', crease=.6); steel = c.mat('steel'); gold = c.mat('gold'); lea = c.mat('leather'); team = c.mat('cloth', team=1)
    eye = c.mat('eye', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)]); teeth = c.mat('bone'); mouth = c.mat('skin', col='#7E4A3C')      # a black mouth looks toothless
    c.alias = {250: eye, 251: teeth, 252: mouth}

    # 3 sculpt FIRST: all plates and cloth are shot onto b.f, the sculpted field
    f = b.sculpt(h=.0055 if not draft else .009, hands='grip', skin=skin)
    m = f.multires([(b.h(-.6, -.62, -.12), b.h(.6, .55, 1.06), .0026 if not draft else .004)]);       # finer grid for the face
    below = (m.V[:, 2] < b.T(0, 0, .845)[2]) & ~b.hand_mask(m.V)
    m.at['mat'] = np.where(below, team, m.at['mat']); b.limb_uv(m)            # clothes painted onto the body
    p = Part('body', m, 'skin', tris=2200, keep='cull')                       # cull: hidden skin costs nothing
    hz = b.h(0, 0, -.02)[2]
    p.src = f.mesh()                                                          # low poly comes from the even mesh
    p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 2.0)]    # head: own charts, double texel density
    p.weight = lambda V: 1 + 1.2 * (V[:, 2] > hz)                             # ... and more triangles
    c.add(p)

    # 4 secondary bones BEFORE the cloth that uses them
    r.chain('tabF', 'hips', [(0, -.115, .565 * H), (0, -.150, .46 * H), (0, -.165, .345 * H)], stiff=.30)

    # 5 parts, from the inside to the outside
    c.add(ar.breastplate(b, steel, trim=gold))
    dirs = [unit(A(np.sin(t), -np.cos(t), 0)) for t in np.linspace(-.9, .9, 9)]
    top = [b.f.rays(np.array([[0, 0, .56 * H]]), d[None], 0, .4, first=False)[0] * d + A(0, 0, .565 * H) + d * .02 for d in dirs]
    q = c.add(cl.panel(top, -Z, lambda V: r.chain_weights(V, 'tabF', root_len=.05), L=.22 * H, name='tabF', n_folds=2, mat=team, out=dirs))
    q.trim(.012, .0018, gold)                                                 # stamps: free, no triangles
    c.add(ar.belt(b, lea, buckle_mat=gold))
    for S in 'LR': c.add(ar.pauldron(b, S, steel, trim=gold)); c.add(ar.glove(b, S, lea, plate_mat=steel)); c.add(ar.boot(b, S, lea))
    c.add(am.helm_open(b, steel, gold)); c.add(am.halberd(b, 'R', steel, c.mat('wood'), lea, gold))

    # 6 nothing may poke through: (inner, outer), names or 'prefix*'
    c.tuck('body', ['cuirass', 'pauldron*']); c.tuck('tabF', 'belt', .004)
    return c, b

def clips(c): return moves.make(c, 'polearm', walk=4.0)       # heroes: cast='raise', ult='slam'
if __name__ == '__main__': kit_main(make, clips)
```

## 4. Clips
`moves.make(c, cls, walk=, attack=1.0, death='back'|'front', cast=, ult=, heavy=0..1, stance={}, extra={}, custom=fn)`
- Classes: `sword_shield axe_shield dual polearm twohand throw crossbow bow staff unarmed gunner loader`. The hit is always at 40 % of attack.
- `cast` / `ult`: `raise point slam shout spin`. `heavy=.8` for ogres. `walk` below 2.4 m/s walks instead of running. The real speed goes into the JSON: read it there, very fast requests are capped by leg length.
- Main weapon in `'R'`. **Bow in `'L'`**. The second hand grabs the shaft by itself (polearm, twohand, crossbow).
- Own clip: `extra={'jubel': lambda st: track({0: st, .4: moves.put(st, handR=(.2, .2, .8)), 1.0: st}, 1.0)}` with `from kit.anim import track`.
- Pose channels (figure's own view, units of limb length): `hand` (out, forward, up from the shoulder), `wd` weapon direction, `el` elbow direction, `foot` offset, `hips` offset, `hipr spine chest head` = (pitch forward, roll, yaw) degrees. `wd` is relative to the chest: if the torso leans 25 deg forward, aim the weapon 25 deg up or it points at the ground.
- Cloth, hair, tails: `r.chain(name, parent, points, stiff)` moves in every clip without further work.

## 5. Animals, riders, crews
```python
q = Quad('horse', 1.66, rider=b).mount(c)       # after the rider's Character, before animal parts. 'horse' 'boar' 'mammoth'
q.part(c, dict(skin=coat, hoof=hoof, eye=eye2, mouth=dark, tusk=bone), tris=3800); c.add(q.tufts(hair))
def clips(c): return quad.make(c, 'lance', walk=7.)          # rider class: lance, drum, or any class of section 4; None = no rider
```
- Rider: `Body(..., legsp=5.5)` spreads the legs (7 for a boar). Feet are lifted into the saddle automatically; the export puts the hooves on the ground.
- Saddle, caparison, barding: `Wrap(q.f, q.P(front), q.P(back), th=(-118, 118), front=Z)` as in ex_knight. Bind to `m_spine`, `m_chest`, `m_hips`. `q.P(x, y, z)` is in units of the withers height.
- Coats: `c.mat('hide', ...)`; `points=` dark lower legs, `shag=1` long fur. `hair(root=coat colour)` for tufts.
- Several figures or machines: `multi.join`, `multi.view`, `multi.machine`, `multi.merge`, see ex_cannon.
- Two heads: `Body(2.9, 'ogre', twin=True)`. Build head gear normally with `b.h`, then `b.to_head(0, parts)` or `b.to_head(1, parts)`. Eyes: `b.head_point(i, x, y, z)`. Second head channel: `'bone:head2'`.

## 6. Budgets
| | LOD0 triangles | texture |
|---|---|---|
| soldier | 5000-8000 | 1024 |
| hero | 10000-16000 | 2048 (`Character(tex=2048)`) |
| rider, beast, crew | up to 12000 | 1024, big beast 2048 |

LOD1 (30 %) is made automatically. The export compresses geometry and clips with meshopt (`kit/pack.mjs`, needs node and the installed node_modules; `EXT_meshopt_compression`, so every loader needs `setMeshoptDecoder`, which the game has). Measured:

| file | size |
|---|---|
| HU_Footman, OR_Warrior | 433 KB, 359 KB |
| riders, gun crew | about 500-600 KB |
| beast at 2048 | about 880 KB |

**Budget: stay below 400 KB for a soldier, 600 KB for a rider or crew, 900 KB for anything at 2048.** All other assets already take about 31 MB of the 45 MB, so 36 units must average below 390 KB: use 2048 only for the biggest beasts and for heroes that need it. Over budget: lower `c.webp_q = dict(base=74, normal=64, orm=58)` (defaults at 1024; 66/50/50 at 2048), then triangles.
The log prints triangles per part. Too many: lower `tris`, `nu`, `nv`, tuft counts. Atlas below 55 % or below 190 px/m on a soldier: too many small parts.

## 7. Pitfalls (all of them happened)
- **Sculpt before plates.** `b.f` does not exist before `b.sculpt()`.
- **Long robes**: use `cl.robe_weights(b, r)` with chains `robF`, `robB`, and remove the legs with `p.crop(...)`. Otherwise knees come through. Short skirts: hips to thigh weights as in HU_Footman `skirt_w`.
- **ring_skirt on a rider** cuts into the mount. Use front and back panels.
- **Skirts and robes use `first=False`** in rays (outermost surface), or they fall between the legs.
- **Straps and cowls sink into big muscles** (trapezius, shoulder blades): pass the sculpted field `f = b.sculpt(...)` as `field`, not `b.f`, and check the back view close up. Long closed straps need `n=30`.
- **Skin and sleeve border**: use `b.hand_mask(V)`, never a limit on x.
- **Shield through the pauldron**: smaller pauldron on that arm, or `push=` larger.
- **Tuck** only what really overlaps. Every tuck pulls the surface in; the head above the chin is protected.
- **Region stamps** go on after `xf`, `to_head`; dots, lines, trims may come before.
- **Dark texture patches or stretched texture**: look for "overlap" in the log. Thin closed tubes are cut automatically.
- **Women and elves**: races `female elf orcfemale` have their own face. Use `skin(crease=.45)` and `sculpt(lip=mat)`; with the default crease they look old.
- **Toy look** comes from saturated colours, small heads of weapons, thin limbs and big empty areas. Break large areas with a strap, a seam, a pouch, wear. Weapons in this kit are oversized on purpose.
- Rivets, seams, runes, scars: stamps (`dots line trim studs emblem region`), not geometry.
- Emblems: `emblem.falcon()`, `emblem.tusks()`, or `emblem.Emblem(...)` from polygons, for the other races.
- Own designs only. Nothing from other games.

## 8. Checklist before you say "done"
1. `_3d`, `_3dtop`, `_3dlow` next to the reference picture: silhouette, face, hands, materials. Would it pass in Dota 2?
2. `_3danim`: weapon does not cut the body or the ground, hit pose in frame 4, dead figure lies on the floor, cloth does not show legs.
3. `_3dgame`: can you name the unit at 100 px, in both rows?
4. Sheet with team 0 and 1: team area clear, about 20-35 % of the figure, no tint on skin or metal.
5. Log: triangle budget, no "overlap" at the end, joints up to 64.
6. `game/dev/crowd.html?only=NAME`: no console error from your unit.
7. Trial exports in `game/dev/_t` deleted.

## 9. API
Generated from the source. Sizes in metres for a 1.8 m figure where not stated otherwise, scaled with the body.

### kit.body
```python
class Body
  .__init__(height=1.8, race='human', **over)
  .to_head(i, *parts)   # twin heads: moves parts that were built around the central head (hair, helmet, eyes) to head i (0 = the figure's left, 1 = right)
  .head_point(i, x, y, z)
  .T(x, y, z)
  .TR(z)
  .limb(a, b, fr=FRONT)   # point on limb a->b: fn(t, front, out) in units of H;  out = away from the body for .L
  .sculpt(h=0.005, head=True, hands='grip', feet=None, skin=1, muscles=True, neck=True, lip=None)   # returns the Field. skin = material id. hands: grip|fist|open|None (or (left,right)); feet: 'bare'|None (boots are separate)
  .hand_frame(S)   # origin = centre of the gripped handle; columns: d along the forearm, p palm side (toward the body), g grip axis (forward = thumb side)
  .hand(f, S, kind='grip', m=1, r=None, grow=0.0)   # four fingers and a thumb closed around a handle of radius r. grow = thickness of a glove
  .h(x, y, z)
  .hand_mask(V, back=0.015)   # True where a point belongs to a hand (skin) and not to the sleeve; back = metres of bare wrist
  .limb_uv(m)   # gives a sculpted mesh pattern coordinates (metres around / along every limb) for chain mail, quilting, weave
```

### kit.part
```python
class Part
  .__init__(name, hi, bind, lo=None, tris=300, dens=1.0, held=False, mat=None, uv='auto', keep=None, ao=1.0, group=0)
  .dots(P, r=0.006, h=0.003, mat=None)   # round rivets at points P
  .line(P, w=0.004, h=-0.002, mat=None, tint=None, soft=0.5, taper=False)   # groove (h<0) or ridge along a polyline; tint = colour multiplier
  .trim(w=0.012, h=0.0025, mat=None, at=0.0, line=True)   # raised band along the open borders of a plate, starting `at` metres from the edge
  .studs(at=0.012, pitch=0.035, r=0.0045, h=0.0025, mat=None)   # row of rivets parallel to the border (only plates made by hard.plate)
  .emblem(E, c, x, y, size, h=0.002, mat=None, n=None, team=None, outline=None, wear=0.35, depth=0.12, warp=None)   # stamps Emblem E: centre c, directions x (right) and y (up) in space, half size in metres; mat = material id of the figure
  .region(fn, mat=None, h=0.0, tint=None)   # fn(P)-> mask 0..1 in space: other material / height / tint there
  .crop(fn)   # removes faces for which fn(centroids) is True (legs under a long robe, a body under closed armour)
  .xf(R=None, t=None)
  .mirrored(name=None)   # copy on the other side (x -> -x), bone names .L <-> .R
```

### kit.hard
```python
plate(S, bind, name='plate', nu=8, nv=5, thick=0.006, bevel=None, lip=0.012, closed=False, mat=1, step=0.0055, dens=1.0, rim=True, us=None, vs=None, hi_us=None, double=False, **kw)   # S(u,v)->points for u,v in 0..1 is the OUTER surface.  nu x nv = low poly cells.  closed: u wraps around.
class Wrap
  .__init__(field, a, b, th=(-180, 180), front=FRONT, off=0.012, add=None, relax=2.0, convex=True, n=(72, 40), rmax=0.45, first=True)
  .radius(u, v)
edgecurve(S, lo=None, hi=None)   # S with curved borders: v runs from lo(u) to hi(u) instead of 0..1 (pointed plates, arched hems)
dome(c, R, r, span=((-90, 90), (0, 80)), shape=None)   # piece of an ellipsoid: centre c, frame R (columns: x' side, y' other side, z' pole), radii r.  u = azimuth range, v = polar angle range (deg).
smooth_poly(P, n=6, sharp=())   # rounds a polygon with Catmull-Rom except at the corner indices in `sharp`
slab(poly, bind, name='slab', thick=0.012, bevel=0.01, edge=0.0, prof=None, warp=None, mat=1, step=0.005, lo_step=0.03, lo_inner=0.06, simp=0.0015, back=None, dens=1.0, share=True, **kw)   # 2D outline (x,y in metres) -> two-sided body.  Thickness runs from `edge` (half thickness at the rim, 0 = razor) to thick/2 over `bevel` metres (or prof(dist)->half thick
bar(P, r, bind, name='bar', n=8, k=None, hi_n=28, flat=1.0, up=Z, mat=1, dens=1.0, twist=0, squash=None, cap=True, **kw)   # round bar along points with radii (handles, horns, tusks, spikes, hair locks). n sides and k rings in the low poly
blade(L, prof, bind, name='blade', thick=0.01, fuller=0.35, mat=1, tip=0.12, ridge=True, n=10, curve=0.0, dens=1.3, **kw)   # straight or curved sword blade along +Z from the origin, edges at +-X. prof = half width table from guard to tip; fuller = groove width (fraction)
strap(pts, bind, field=None, w=0.035, thick=0.006, off=0.009, name='strap', mat=1, n=None, normal=None, closed=False, stitch=True, dens=1.0, smooth_=3.0, **kw)   # leather belt along points; with a body field it is pressed onto the surface. w may be a table
buckle(c, x, n, bind, w=0.05, h=0.055, r=0.0045, mat=1, name='buckle', tongue=True, tris=90, **kw)   # rectangular frame buckle at c; x = direction of the strap, n = outward normal
rivet_ring(c, axis, r, n, start=0.0)
spike(base, d, L, r, bind, name='spike', mat=1, bend=0.0, n=6, k=2, up=Z, **kw)   # conical spike or horn with a small collar
```

### kit.armor
```python
side(S)
pauldron(b, S, mat, size=1.0, lames=3, trim=None, flare=0.01, ridge=0.006, collar=0.0, step=0.0035, tilt=0.0, nu=12, nv=5, thick=0.007, hang=0.62, wide=1.0, bind=None, jag=0.0, seed=0, spikes=None, studs=None, lame_mat=None)   # cap over the shoulder joint + overlapping lames down the upper arm.  collar = raised edge against the neck, jag = crooked orcish hems (m),
limb_plate(b, a, e, bind, mat, v=(0.0, 1.0), th=(-180, 180), front=None, off=0.008, ridge=0.0, flare=(0.0, 0.0), nu=10, nv=4, thick=0.006, trim=None, name='plate', point=0.0, relax=3, add=None, trimw=0.008, dens=1.0, convex=False, **kw)   # forged plate around a limb a->e (vambrace, greave, cuisse, bracer).  ridge = keel along the front, flare = widening at both ends, point = pointed upper border (m)
cop(b, joint, S, mat, trim=None, r=0.034, wing=0.0, off=0.004, name=None, front=None, squash=0.62, bind=None, point=0.01, dens=1.0, axis=None, nu=10)   # knee or elbow guard: pointed dome, optional side wing.  r in units of H
glove(b, S, mat, kind='grip', grow=0.0035, tris=420, plate_mat=None, trim=None, cuff=None, r=None, h=0.003, knuckles=True)   # hand (glove or bare) closed around the handle; plate_mat adds a segmented steel back
boot(b, S, mat, sole=None, top=0.115, cuff=0.012, tris=420, pointy=0.3, plates=None, plate_mat=None, bulk=1.0, bind=None, name='boot', h=0.0045, shaft=1.0)   # leather boot with welt, heel and ankle creases; plates=n makes an articulated sabaton.  top = shaft height in units of H
belt(b, mat, z=0.575, w=0.04, thick=0.009, name='belt', off=0.012, buckle_mat=None, bind=None, nu=18, tilt=0.0, lip=0.006, studs=None, sag=0.0, bw=1.0)   # waist belt on the outermost layer (b.f).  z in units of H, w in metres
breastplate(b, mat, trim=None, z=(0.835, 0.6), off=0.016, keel=0.012, th=(-180, 180), nu=18, nv=7, waist=0.01, thick=0.007, bind=None, neck=0.05, arm=0.055, name='cuirass', closed=True, add=None)   # cuirass around the torso with arm holes and a keel.  The upper border dips at the neck and under the arms
tassets(b, bind_fn, mat, n=4, z=(0.545, 0.43), th=(20, 150), trim=None, off=(0.02, 0.05), rows=3, thick=0.006, jag=0, name='tasset')   # hanging hip plates of overlapping rows on both sides
class Helm
  .__init__(b, h=0.0034, room=(0.62, 0.72, 0.62))
  .p(x, y, z)
  .ell(c, r, R=None, k=0.0, **kw)
  .mus(P, r, k=0.02, **kw)
  .box(c, h, R=None, r=0.01, k=0.0, **kw)
  .cut(c, n, k=0.004, **kw)
  .part(mats, name='helm', tris=700, bind='head', dens=1.5, it=2, **kw)
helm_sallet(b, steel, trim, dark, brow=1.0, visor=True, tail=1.0, grow=1.0)   # human foot soldier: pointed skull with keel, hinged visor with eye slit and breaths, short neck guard
shield_place(b, S='L', out=None, up=None, at=None, push=None)   # frame (R, t) of a shield strapped to the forearm: columns x, y, z(front)
shield_kite(b, S, face, rim, wood_, strap_, emblem=None, emblem_mat=None, h=0.86, w=0.5, bulge=0.075, bind=None, boss=None, name='shield', esize=0.46, line=None, dens=1.15, **place)
shield_round(b, S, wood_, iron, strap_, emblem=None, emblem_mat=None, r=0.33, bulge=0.055, bind=None, boss=True, name='shield', esize=0.68, planks=0.075, seed=3, crook=0.012, spikes=0, dens=1.15, **place)   # heavy round plank shield with iron rim, rivets, optional boss; slightly crooked
in_hand(b, S, parts, tilt=0.0, roll=0.0, flip=False, slide=0.0)   # puts weapon parts (built along +Z, cutting edge +X) into the closed hand; tilt degrees raises the tip, roll turns the edge
sword(b, S, steel, guard, grip, L=0.74, w=0.03, tilt=0.0, pommel=None, curve=0.0, prof=None, dens=1.4, fuller=0.34)
haft(L0, L1, r, mat, bind, name='haft', bend=0.0, n=7, k=4, wrap_mat=None, wrap=(-0.07, 0.07), knots=0.0, **kw)   # wooden shaft from -L0 to L1 with an optional leather wrapping at the grip
notch(P, spots, r=0.012)   # chips the outline: spots = [(index fraction 0..1, depth)]
axe(b, S, steel, wood_, wrap_=None, kind='bearded', L=(0.17, 0.4), size=1.0, r=0.0165, tilt=0.0, spots=((0.34, 0.012), (0.44, 0.02), (0.52, 0.01)), double=False, back='hammer', bind=None, roll=0.0, slide=0.0, band=None, spike_mat=None, bend=0.012, dens=1.3)
warp_y(z)
skull(c, n, up, size, bind, bone, dark, kind='human', tris=170, name='skull', **kw)   # small skull ornament facing n.  kind human|orc (tusks)|beast (long snout, horns)
hair_cap(b, mat, front=0.74, sides=0.5, back=0.18, thick=0.03, spikyness=0.02, tris=220, seed=0, bind='head', name='hair')   # short hair following the skull; hairline heights in head units
braid(P, r, bind, mat, tie=None, n=None, name='braid', tris=260, h=None)   # plaited hair along a curve (three strand look); r = radius table
cKD(C, V)
lock(P, r, bind, mat, name='lock', flat=2.2, n=5, k=4, up=Y, **kw)   # one strand of loose hair or a beard tuft
beard(b, mat, L=0.42, w=0.2, n=9, bind='head', seed=1, forked=False, name='beard')   # beard of tapering locks from the jaw line.  L length, w half width in head units
fur_trim(P, N, L, mat, bind, w=0.05, n=None, rows=2, name='fur', seed=0, droop=0.5, down=-Z)   # row of pointed fur tufts along points P with outward normals N
```

### kit.arms
```python
lathe(prof, bind, name='lathe', n=12, axis=Z, c=(0, 0, 0), mat=1, hi_n=48, dens=1.0, held=False, cap=True, **kw)   # turned body: prof = [(radius, height along axis)...] from bottom to top (barrels, hubs, drums, cups, columns)
torus(c, axis, R, r, bind, name='ring', mat=1, n=14, k=5, **kw)
spearhead(z, L, w, k, mat, name='spearhead', thick=0.018, barbs=0.0)
spear(b, S, steel, wood_, wrap_=None, L=(0.8, 1.1), head=0.32, w=0.054, r=0.0145, trim=None, barbs=0.0, butt=True, tilt=0.0, bind=None, pennon=None, extra=())   # spear / lance.  pennon=(cloth material, length, chain name or bind) hangs a swallow-tailed flag below the head
flag(top, out, L, h, bind, mat, name='flag', tail=0.35, nu=6, nv=2, down=-Z, depth=0.02, seed=0, held=False, **kw)   # swallow-tailed banner: attached along a vertical line at `top` (upper corner), flies along `out`
halberd(b, S, steel, wood_, wrap_=None, trim=None, L=(0.62, 1.28), size=1.35, r=0.015, tilt=0.0, bind=None, blade_out=None, glow_mat=None, spike=True, top=True, runes=None)   # halberd: axe blade, back spike, thrusting point.  blade_out = own outline (see armor.AXES); runes = Emblem stamped with glow_mat on the blade
staff(b, S, wood_, trim, gem=None, wrap_=None, L=(0.7, 0.92), r=0.0155, head='claw', size=1.35, tilt=0.0, bind=None, knots=0.004)   # mage staff.  head: claw (prongs around a crystal) | ring (gem in a ring, priest) | skull (use armor.skull on top) | crook
crystal(c, axis, L, r, mat, bind='head', name='crystal', n=6, **kw)   # faceted double-ended crystal (use a glowing material)
club(b, S, wood_, iron, L=(0.22, 0.95), size=1.0, spikes=14, tilt=0.0, bind=None, bands=2, wrap_=None)   # ogre club: knotty trunk with iron bands and spikes
hammer(b, S, steel, wood_, trim=None, wrap_=None, L=(0.25, 0.62), size=1.2, tilt=0.0, bind=None, spike_=True)   # war hammer with a fluted head
mace(b, S, steel, wood_, trim=None, wrap_=None, L=(0.16, 0.46), size=1.2, flanges=6, tilt=0.0, bind=None)
curved_sword(b, S, steel, guard, grip, L=0.78, w=0.026, curve=0.16, tilt=0.0, pommel=None)   # slender single-curved blade (blade dancer, elves)
crossbow(b, S, wood_, steel, string, trim=None, L=0.74, span=0.72, tilt=0.0, bind=None, bolt=None)   # stock along +Z (points at the enemy), steel or wooden bow across X, bolt laid in.  Hold it with class 'crossbow'
bow(b, S, wood_, string, trim=None, L=1.45, bend=0.2, tilt=0.0, bind=None, recurve=0.07)   # recurve bow: limbs along Z, belly toward -X?  the string lies toward the archer (local -X)
quiver(b, mat, trim, shaft, fletch, at=None, d=None, bind='chest', n=6, L=0.46, r=0.052)   # quiver with arrows; default on the back over the right shoulder
helm_kettle(b, steel, trim=None, brim=0.2, point=0.05, liner=None)   # kettle hat: skull with keel and wide sloping brim (gunners, crossbowmen)
helm_open(b, steel, trim, cheeks=True, brow=1.0, ridge=True, back=1.0)   # open helmet: face free, brow band, cheek plates, neck guard (halberdier, captain).  Add plume() or wings()
helm_great(b, steel, trim, dark, slit=True, crown=True, tris=700)   # tall closed knight's helmet with pointed face plate and gilded cross (rune guard, knight, captain).  Add wings() or plume()
helm_iron(b, iron, trim=None, nose=True, spikes=None, cheeks=True, liner=None, lift=0.0)   # orc iron cap: riveted bands, nose guard, cheek plates; spikes = material for a comb of spikes
helm_skull(b, bone, dark, horns=None, tris=620)   # beast skull worn as a helmet: upper jaw over the brow, optional horns
hood(b, mat, trim=None, open_=0.3, depth=0.012, peak=0.1, tris=520, bind=None, down=0.78, liner=None)   # cloth hood around head and shoulders; open_ = half width of the face opening in head units
wings(b, mat, z=0.6, L=0.62, spread=18, n=5, y=0.02, x=0.42, tris=None)   # pair of feathered metal wings at the temples
plume(b, mat, chain=None, rig=None, L=0.95, base=(0, 0.1, 1.06), w=0.13, up=0.3, socket=None)   # horse hair plume that falls back; with rig it gets simulated bones 'plume'
goggles(b, frame_, glass, strap_)
necklace(b, cord, tooth, n=7, z=0.8, drop=0.045, size=0.055, field=None, bind='chest', big=None)   # cord with teeth / claws lying on the chest
bones_row(b, bone, n=7, z=0.545, span=100, L=0.09, bind='hips', off=0.03, y=-1)   # small bones dangling from the belt
pouch(b, mat, at=(0.095, 0.0, 0.53), out=None, size=(0.075, 0.085, 0.04), bind='hips', trim=None, name='pouch')   # leather bag on the belt; at in body units (pushed out of the surface)
bandolier(b, mat, studs=None, pouch_mat=None, S=1, w=0.065, bind='skin', z=(0.862, 0.6))   # broad strap over one shoulder (S=1 left) with rivets or cartridges
chain_links(P, mat, bind, r=0.018, t=0.0045, name='chain')   # chain of rings along points (about 40 triangles per link)
wheel(c, axis, R, wood_, iron, bind, w=0.07, spokes=8, name='wheel', n=18)   # spoked wheel with iron tyre and hub (cannon, siege engines); bind it to its own bone and turn that in the walk clip
cannon_barrel(c, d, L, r, metal, trim, dark, bind, name='barrel', n=14)   # gun barrel along d (muzzle at c + d L)
```

### kit.cloth
```python
folds(u, v, n=5, depth=0.012, seed=0, start=0.0, sharp=1.5)   # vertical folds that deepen towards the hem; sharp > 1 gives narrow ridges and wide valleys
torn(n=7, depth=0.18, seed=1, notch=0.5)   # hem function u -> length factor 0..1 (jagged, irregular).  Returns (fn, corner us) - feed the us to the panel so that the low poly hits the points
panel(top, down, bind, L=0.5, name='panel', nu=8, nv=6, n_folds=3, depth=0.012, flare=0.15, hem=None, us=None, seed=0, thick=0.005, out=None, bulge=0.0, wave=0.0, mat=1, field=None, off=0.01, point=0.0, start=0.0, collide=None, gather=0.0, **kw)   # hanging cloth.  top = curve (points) at the belt, down = direction, L = length (m), flare = widening at the hem, hem = u->factor (cloth.torn) , point = extra length in th
ring_skirt(b, bind, z0, z1, off=(0.02, 0.05), name='skirt', nu=16, nv=5, n_folds=9, depth=0.01, th=(-180, 180), hem=None, us=None, mat=1, seed=0, center=None, squash=1.0, thick=0.005, legs=1.0, flare_pow=1.0, **kw)   # closed or partial skirt around the hips following the pelvis and opening towards the hem.  z0, z1 in units of H
cape(b, bind, width=0.2, L=0.6, z=0.815, name='cape', nu=10, nv=9, n_folds=4, depth=0.022, hem=None, us=None, mat=1, seed=2, y=0.055, lean=0.16, flare=0.35, wrap=0.5, **kw)   # cape from the shoulders; width/L/z in units of H.  Hangs away from the back so that it never cuts the legs
cowl(b, bind, r=(0.052, 0.115), z=(0.875, 0.79), name='cowl', nu=16, nv=6, mat=1, seed=4, rolls=3, depth=0.01, off=0.012, field=None, **kw)   # gathered cloth around the neck and shoulders (mantle, scarf).  r, z in units of H.  field = the sculpted body (what b.sculpt returned), so that no muscle pokes through
wraps(b, a, e, bind, turns=6, name='wraps', nu=10, nv=None, mat=1, off=0.006, amp=0.004, tilt=0.35, seed=0, v0=0.0, v1=1.0, **kw)   # bandages / leather strips wound around a limb from joint a to joint e
robe_weights(b, r, front='robF', back='robB', follow=0.8)   # weights for floor-length skirts: the middle of the front and back hangs on two simulated chains, the rest follows the legs (thigh, below the knee partly the shin), so tha
```

### kit.emblem
```python
class Emblem
  .__init__(polys, holes=(), n=768, rough=0.0, seed=3, box=1.12)
feather(x, y, ang, L, w, bend=0.0, n=9, tip=0.55)   # one pointed feather from (x,y) in direction ang (deg, 0 = right, 90 = up)
mir(P)
taper(P, w, n=24)   # ribbon along a curve with a width table
falcon()   # silver falcon, wings spread and raised, head turned
tusks(rough=0.0055)   # two crossed boar tusks with bound roots
polygon_star(n=8, r=0.5)
```

### kit.mats
```python
C(x)   # colour from '#rrggbb' or tuple
mix(a, b, t)
val(col, k)
scratches(P, seed=0, dens=0.5, L=0.09, w=0.0011)   # thin straight scratches in three directions, 0..1
steel(c, col='#8F98A4', rough=0.34, wear=1.0, dent=1.0, dirt=0.5, rust=0.0, hammered=0.0, metal=0.88, light=(0.9, 0.93, 0.97), scr=1.0, grad=0.42)
iron(c, col='#54565B', **k)
gold(c, col='#C79A4B', **k)
bronze(c, col='#A67838', **k)
leather(c, col='#523C2C', rough=0.62, wear=1.0, grain=1.0, light='#92745A', oil=0.3)
wood(c, col='#6B4A2E', rough=0.72, plank=0.0, axis=None, wear=1.0, light='#A07C52', ring=0.01)   # grain runs along c.uv v (or `axis` in space); plank = board width in metres (0 = one piece)
cloth(c, col='#8C8577', rough=0.88, team=0.0, weave=0.0, wear=0.6, dirt=0.6, light=1.18, stripe=None)   # team=1: painted as neutral light grey, takes the team colour
quilt(c, col='#6E6252', size=0.055, team=0.0, depth=0.006, stud=None, **k)   # padded gambeson: diamonds
mail(c, col='#80858C', size=0.0125, rough=0.42, dark='#1B1C20', rust=0.15)   # chain mail: overlapping ring rows
scale(c, col='#5D6066', size=0.032, metal=0.8, rough=0.42, light='#B9BDC4', **k)   # scale or lamellar armour
skin(c, col='#C08E6F', rough=0.56, blush='#B4614C', dark='#5E3A30', light=1.14, marks=0.0, wart=0.0, spots=None, vein=0.0, crease=1.0)   # crease = darkness of folds and sockets (faces of women, elves: .45)
orcskin(c, col='#606F39', **k)
bone(c, col='#D6C9A6', rough=0.55, dark='#5B4428', crack=1.0, root=None)   # root: name nothing or 't' to darken the start of the part (tusks, horns)
horn(c, col='#4A4038', tip='#CFC3A8', rough=0.45)
hair(c, col='#2B221D', light='#6E5A47', rough=0.52, size=0.0055, team=0.0, root=None)   # strands run along c.uv v; root = colour at the start of every lock (use the coat colour for fur tufts)
fur(c, col='#6B5846', light='#A89378', size=0.01, **k)
hide(c, col='#6A4327', light='#A9774A', dark='#2A1A12', points='#1E1512', leg=0.42, belly=0.0, dapple=0.0, shag=0.0, rough=0.62, size=0.01)   # short coat of animals (horse, ox, wolf).  points = colour of the lower legs up to `leg` metres; belly = lighter underside; dapple = grey horses; shag 0..1 = long matted f
stone(c, col='#77746E', rough=0.85)
crystal(c, col='#4FB4FF', glow=1.2, rough=0.15)
glow(c, col='#5CC0FF', power=1.4)
plain(c, col='#111111', rough=0.8, metal=0.0)
eye(c, iris='#5A3A1A', white='#D9D2C2', centers=None, fwd=FRONT, r=0.02, size=0.52, glow=0.0)   # painted eyeball; centres come from the head sculpture
```

### kit.quad
```python
class Quad
  .__init__(kind='horse', W=1.62, rider=None, bulk=1.0, **over)
  .P(x, y, z)
  .sculpt(h=None, skin=1, hoof=2, eye=250, mouth=252, tusk=251, shaggy=1.0)   # Field of the animal.  mat ids like the humanoid head: 250 eye, 251 tusk, 252 mouth (use c.alias)
  .weights_src(s)
  .tufts(mat, rows=None, L=None, w=None, seed=0, tris=None)   # separate pointed fur strands along the spine, neck and belly (boar, mammoth) or mane, forelock, tail (horse)
  .bones(r, parent=None)   # adds the animal's bones to Rig r
  .mount(c)   # joins animal and rider: bones, common root, lift at export.  Call before parts of the animal are added
  .part(c, skin_mats, tris=4000, h=None, dens=0.8, name='beast', shaggy=1.0, head_dens=1.35, **kw)   # sculpts and adds the body.  skin_mats = dict(skin=, hoof=, eye=, mouth=, tusk=) material ids
  .pattern(m)   # coordinates for hair: v along the hair (down and back), u around
  .pose(r, ch, f, W, P)   # fills W (rotations) and P (positions) for the animal bones
gait(q, speed, kind=None, fps=30)   # -> channels, seconds, real speed; hooves planted without sliding
idle(q, dur=2.0)
attack(q, dur=1.0, kind=None)
death(q, dur=1.2)
solve(c, qch, rch, fps=30, loop=False, speed=0.0, wind=0.0, settle=False)   # animal channels + rider channels (or None) -> Clip
make(c, cls=None, walk=6.0, gait_kind=None, attack_s=1.0, stance=None, idle_s=2.0, rider_attack=None, custom=None, death_s=1.3)   # clips of an animal, with rider if the Character has a body.  cls = weapon class of the rider ('lance','sword_shield','axe_shield','throw','drum',...)
```

### kit.multi
```python
join(C, c, off=(0, 0, 0), yaw=0.0, prefix='a_', group=None)   # moves all parts, bones and materials of Character c into C.  Bones get the prefix; yaw turns the figure in the clips (not in the bind pose)
view(C, c)   # gives sub-character c its share of the built mesh, so that its clips can be solved (falls need the vertices)
machine(C, keys, dur, loop=False, speed=0.0, n=None)   # clip of bones without a body.  keys = {time: {'gun': (pitch, roll, yaw), 'gun@': (x, y, z) metres, ...}}; n = frame count to match a crew clip
merge(C, base, subs, loop=False)   # machine clip + one clip per crew member (same order as join) -> Clip of the whole unit.  Shorter clips hold their last frame
```

### kit.moves
```python
gait(c, speed=4.0, dur=None, kind='run', lean=10, bounce=1.0, fps=30, width=0.0, crouch=0.05)   # leg, pelvis and spine arrays of one cycle, feet planted without sliding.  Returns (channels, seconds, real speed)
swing(ch, S, base, amp, phase=0.0, wd=None, wamp=(0, 0, 0))   # arm swing on top of a base pose, one oscillation per cycle
add(p, **d)
put(p, **d)
idle(c, st, dur=2.0, breath=1.0)
deaths(c, st, kind='back', dur=1.2)
make(c, cls, walk=4.0, kind=None, attack=1.0, idle_s=2.0, death='back', cast=None, ult=None, stance=None, lean=10, heavy=0.0, extra=None, custom=None, cast_s=1.0, ult_s=1.5)   # all clips of a two-legged figure.  walk = m/s it should run at; heavy 0..1 = slower, wider, more weight; stance = overrides for the guard pose;
slide(c, clip)   # test: horizontal speed error of the planted foot (m/s, median) of a walk clip
```

### kit.char
```python
log(*a)
decimate(m, tris, keep=None)   # collapse decimation; keep = per vertex importance (1 normal, 3 = keep three times the density)
unwrap(m, smin=0.02, zone=None, zdens=None)   # automatic charts: faces grouped by direction, small groups melted into their neighbours, every chart relaxed; result in metres.
corner_normals(V, F, deg=52.0)   # smooth normals split at hard edges; returns (m,3,3)
raster(UV, W)   # UV (m,3,2) in 0..1 -> face index image and barycentrics; faces listed first win.  Row 0 = v 0
class Character
  .__init__(name, body=None, rig=None, height=None, draft=False, tex=1024, team='#3F7BE0', gradient=(0.9, 1.06), shades=1.0)
  .mat(fn, **k)   # registers a material, returns its id.  fn = name in kit.mats or your own function(c, **k)
  .add(*ps)
  .tuck(inner, outer, gap=0.01, reach=0.035)   # pushes the surface of the inner parts below the outer ones, so that nothing pokes through (high poly now, low poly again after decimation).
  .pick(q)
  .lowpoly(s)
  .layout(s)   # one mesh, density weighted, packed by Blender
  .bake_ao(W, spp)
  .bake(ss=2, spp=40)
  .weights(s)
  .lod(ratio=0.3)
  .build(out=None, clips=None, meta=None, ss=None, spp=None)   # low poly -> atlas -> bake -> weights -> LOD1 -> clips -> <out>/<name>.glb + .json.  clips = dict name -> kit.anim.Clip
  .export(out)
mix_(a, b, t)
ix_first(inv, n)
corner_normals_parts(m, pf, deg=None)
curvatures(m, fine, broad)   # normal divergence, 1/m, positive on edges; two blur widths
```

### kit.rig
```python
class Rig
  .__init__(s)
  .add(n, parent, pos, tail=None, rad=0.05)
  .chain(name, parent, pts, stiff=0.35, damp=0.12, radius=0.03, gravity=1.0, collide=True)   # bones name1..nameN along points: driven by a small physics simulation in every clip (cloth, hair, tails).
  .chain_weights(V, name, root=None, root_len=0.04)   # weights along a chain by projection; the first root_len metres stay on the parent
  .sort(s)   # parents first (needed after re-parenting)
  .skin(m, blur=0.045, bones=None)   # nearest bone (distance / limb radius), then diffused along the surface over `blur` metres
humanoid(b, props=('R', 'L'))   # skeleton of a body.Body.  Bones: hips spine chest neck head, clav/arm/fore/hand/thigh/shin/foot/toe .L .R, prop.R, prop.L (grip centres)
```
